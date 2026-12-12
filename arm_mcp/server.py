"""Claud-eyes arm MCP server: lets an AI agent move the SO-101 arm and take photos with its camera head.

Claude Code starts this file as a child process (see .mcp.json) and talks to it over
stdin/stdout. Never print() here: stdout carries the protocol. Log to stderr instead.

Every safety rule lives in this file, not in the agent: joint limits, the keep-out corner,
the torque rule, and the fixed speed in the backend.
"""
import json
import pathlib
import time

import numpy as np
from mcp.server import MCPServer
from mcp.server.mcpserver import Image
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from PIL import Image as PILImage

from sim import SimArm

HERE = pathlib.Path(__file__).resolve().parent
POSES_FILE = HERE / "poses.json"
REST_TOL_DEG = 10.0  # torque may only be cut this close to the "rest" pose

poses: dict[str, dict[str, float]] = json.loads(POSES_FILE.read_text())
# Folded far at the elbow with the wrist tilted far, the camera head hits the upper arm. wrist_flex at or above
# the line through these points (elbow_flex, wrist_flex) is off limits. Made by keepout.py from the arm's shape.
KEEP_OUT: dict[str, list[float]] = json.loads((HERE / "keepout.json").read_text())

# Backend. Only the simulator exists so far; the real arm replaces this line later.
# Starts like the real arm after power-up: folded in the rest pose, motors off.
arm = SimArm(start=poses["rest"])
arm.set_torque(False)

mcp = MCPServer(
    "claud-eyes-arm",
    instructions=(
        "Controls a 4-joint SO-101 desk arm (shoulder_pan, shoulder_lift, elbow_flex, wrist_flex) with a camera head "
        "on the wrist; the lens looks along the head, so wrist_flex aims it (currently a MuJoCo simulation). "
        "Typical session: arm_set_torque(on=true), arm_go_to_pose('look-down'), arm_capture, "
        "adjust with arm_move_joints, then arm_go_to_pose('rest') and arm_set_torque(on=false). "
        f"Keep-out corner: with elbow_flex above about {KEEP_OUT['elbow_flex'][0]:.0f} and wrist_flex high, the head would hit the upper arm, "
        "so such moves are refused; lower wrist_flex before folding the elbow far. Folding the elbow far (about 80 or more) "
        "can also put the head on the shoulder block at many shoulder_lift angles; that stops the move and is reported as Blocked. "
        "Angles are degrees. Call arm_get_state for joint names, limits, the keep-out table and saved poses."
    ),
)

READ_ONLY = ToolAnnotations(read_only_hint=True)


def _into_corner(e: float, w: float) -> float:
    """How far wrist_flex is into the keep-out corner at this elbow_flex, degrees (below 0: outside)."""
    return w - np.interp(e, KEEP_OUT["elbow_flex"], KEEP_OUT["wrist_flex"], left=np.inf)


def _check_path(targets: dict[str, float]):
    """Refuse a move that enters the corner on the way, not only at the target.

    The backend moves every named joint at the same speed at once, so elbow and wrist trace this path. A move
    may start inside the corner (a limp arm can fall anywhere): it is then allowed if it goes no deeper.
    """
    now = arm.read()["angles_deg"]
    start = np.array([now["elbow_flex"], now["wrist_flex"]])
    goal = np.array([targets.get("elbow_flex", start[0]), targets.get("wrist_flex", start[1])])
    path = [start + np.clip(goal - start, -t, t) for t in np.arange(0, np.abs(goal - start).max() + 0.5, 0.5)]
    depth = [_into_corner(*p) for p in path]
    if max(depth) >= 0 and max(depth) > depth[0]:
        e, w = path[int(np.argmax(depth))]
        where = "at the target" if np.allclose((e, w), goal) else "on the way"
        raise ToolError(
            f"Refused, nothing moved: {where} (elbow_flex {e:.0f}, wrist_flex {w:.0f}) the camera head would hit the upper arm. "
            f"At that elbow angle keep wrist_flex below {w - _into_corner(e, w):.0f}. Lower wrist_flex first in its own move, "
            f"then fold the elbow."
        )


# shortcut: a move blocks the server until it ends, so nothing can interrupt it. Fine in the
# simulator (moves take milliseconds); the real arm needs interruptible moves and a stop tool.
def _move(targets: dict[str, float]) -> dict:
    if not arm.torque_on:
        raise ToolError("Motors are off. Call arm_set_torque(on=true) first.")
    for name, deg in targets.items():
        if name not in arm.limits:
            raise ToolError(f"Unknown joint '{name}'. Joints: {', '.join(arm.joints)}.")
        lo, hi = arm.limits[name]
        if not lo <= deg <= hi:
            raise ToolError(f"Refused, nothing moved: {name}={deg} is outside its limit {lo}..{hi} degrees.")
    _check_path(targets)
    missed = arm.move(targets)
    if missed:
        raise ToolError(
            f"Blocked before arriving (collision or overload). Off target by degrees: {missed}. "
            f"The arm stopped and holds at {arm.read()['angles_deg']}. Back off or pick another target."
        )
    return arm.read()


@mcp.tool(annotations=READ_ONLY)
async def arm_get_state() -> dict:
    """Read the arm: motor on/off, the four joint angles (degrees), motor load (N*m), joint limits, saved pose names,
    and the keep-out table: wrist_flex at or above the line through its points (elbow_flex, wrist_flex) is
    refused because the camera head would hit the upper arm."""
    return {**arm.read(), "limits_deg": arm.limits, "keep_out": KEEP_OUT, "poses": sorted(poses)}


@mcp.tool()
async def arm_set_torque(on: bool) -> dict:
    """Turn the motors on (hold position) or off (arm goes limp).

    Off is refused unless the arm is in the 'rest' pose, because a limp arm drops.
    This does not cut the 12 V supply; only the physical e-stop does that.
    """
    if not on:
        now = arm.read()["angles_deg"]
        off = {n: round(now[n] - d, 1) for n, d in poses["rest"].items() if abs(now[n] - d) > REST_TOL_DEG}
        if off:
            raise ToolError(f"Refused: the arm would drop. Call arm_go_to_pose('rest') first. Off rest by degrees: {off}.")
    arm.set_torque(on)
    return arm.read()


@mcp.tool()
async def arm_move_joints(targets: dict[str, float]) -> dict:
    """Move one or more joints to absolute angles in degrees, at a fixed slow speed. Waits until arrived.

    Joints: shoulder_pan, shoulder_lift, elbow_flex, wrist_flex. Example: {"shoulder_pan": 20, "wrist_flex": 75}.
    Joints not named stay put; named ones all move at once. Refused if any target is outside its limit, or if
    the target or the way there is in the keep-out corner (elbow folded far with the wrist tilted far: see
    arm_get_state). Returns the final state.
    """
    return _move(targets)


@mcp.tool()
async def arm_go_to_pose(name: str) -> dict:
    """Move to a saved pose such as 'home', 'rest' or 'look-down'. Returns the final state.

    To 'rest' it first raises shoulder_lift and sets wrist_flex, then folds, so it works from low, forward poses too.
    """
    if name not in poses:
        raise ToolError(f"No pose '{name}'. Saved poses: {', '.join(sorted(poses))}.")
    if name == "rest":
        # rest is folded. Raise the arm and set the wrist first: folding at once from a low pose lands the forearm
        # on the shoulder block, and from a high wrist angle it cuts the keep-out corner.
        _move({j: poses["rest"][j] for j in ("shoulder_lift", "wrist_flex")})
    return _move(poses[name])


@mcp.tool()
async def arm_save_pose(name: str) -> str:
    """Save the current joint angles under a name, for arm_go_to_pose. Kept across restarts."""
    if not name or name in ("rest", "look-down"):
        raise ToolError("Pick another name. 'rest' and 'look-down' are fixed: the torque-off safety rule needs 'rest', "
                        "and the server places the stand-in circuit board (and checks it can start) from 'look-down'.")
    poses[name] = arm.read()["angles_deg"]
    POSES_FILE.write_text(json.dumps(poses, indent=2) + "\n")
    return f"Saved pose '{name}': {poses[name]}"


@mcp.tool(annotations=READ_ONLY, structured_output=False)
async def arm_capture() -> list:
    """Take a photo with the camera on the head. Returns the image and the path of the saved PNG."""
    path = HERE / "out" / f"capture_{time.strftime('%Y%m%d_%H%M%S')}.png"
    path.parent.mkdir(exist_ok=True)
    PILImage.fromarray(arm.render()).save(path)
    return [f"Saved {path}", Image(path=path)]


if __name__ == "__main__":
    mcp.run()  # stdio transport
