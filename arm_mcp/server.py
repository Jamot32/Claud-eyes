"""Claud-eyes arm MCP server: lets an AI agent move the SO-101 arm and take wrist-camera photos.

Claude Code starts this file as a child process (see .mcp.json) and talks to it over
stdin/stdout. Never print() here: stdout carries the protocol. Log to stderr instead.

Every safety rule lives in this file, not in the agent: joint limits, the torque rule,
and the fixed speed in the backend.
"""
import json
import pathlib
import time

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

# Backend. Only the simulator exists so far; the real arm replaces this line later.
# Starts like the real arm after power-up: folded in the rest pose, motors off.
arm = SimArm(start=poses["rest"])
arm.set_torque(False)

mcp = MCPServer(
    "claud-eyes-arm",
    instructions=(
        "Controls a 6-joint SO-101 desk arm with a wrist camera (currently a MuJoCo simulation). "
        "Typical session: arm_set_torque(on=true), arm_go_to_pose('look-down'), arm_capture, "
        "adjust with arm_move_joints, then arm_go_to_pose('rest') and arm_set_torque(on=false). "
        "Angles are degrees. Call arm_get_state for joint names, limits and saved poses."
    ),
)

READ_ONLY = ToolAnnotations(read_only_hint=True)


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
    missed = arm.move(targets)
    if missed:
        raise ToolError(
            f"Blocked before arriving (collision or overload). Off target by degrees: {missed}. "
            f"The arm stopped and holds at {arm.read()['angles_deg']}. Back off or pick another target."
        )
    return arm.read()


@mcp.tool(annotations=READ_ONLY)
async def arm_get_state() -> dict:
    """Read the arm: motor on/off, joint angles (degrees), motor load, joint limits and saved pose names."""
    return {**arm.read(), "limits_deg": arm.limits, "poses": sorted(poses)}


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

    Example: {"shoulder_pan": 20, "wrist_flex": 75}. Joints not named stay put.
    Refused if any target is outside its limit. Returns the final state.
    """
    return _move(targets)


@mcp.tool()
async def arm_go_to_pose(name: str) -> dict:
    """Move to a saved pose such as 'home', 'rest' or 'look-down'. Returns the final state."""
    if name not in poses:
        raise ToolError(f"No pose '{name}'. Saved poses: {', '.join(sorted(poses))}.")
    return _move(poses[name])


@mcp.tool()
async def arm_save_pose(name: str) -> str:
    """Save the current joint angles under a name, for arm_go_to_pose. Kept across restarts."""
    if not name or name == "rest":
        raise ToolError("Pick another name. 'rest' is fixed: the torque-off safety rule depends on it.")
    poses[name] = arm.read()["angles_deg"]
    POSES_FILE.write_text(json.dumps(poses, indent=2) + "\n")
    return f"Saved pose '{name}': {poses[name]}"


@mcp.tool(annotations=READ_ONLY, structured_output=False)
async def arm_capture() -> list:
    """Take a photo with the wrist camera. Returns the image and the path of the saved PNG."""
    path = HERE / "out" / f"capture_{time.strftime('%Y%m%d_%H%M%S')}.png"
    path.parent.mkdir(exist_ok=True)
    PILImage.fromarray(arm.render()).save(path)
    return [f"Saved {path}", Image(path=path)]


if __name__ == "__main__":
    mcp.run()  # stdio transport
