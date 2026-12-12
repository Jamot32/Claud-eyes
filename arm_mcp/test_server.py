"""Self-check: drives the server through a real MCP client, in-process. Run: python arm_mcp/test_server.py"""
import asyncio
import base64
import io
import json
import pathlib
import tempfile

import numpy as np
from mcp import Client
from PIL import Image

import keepout
import server
from sim import loads

server.POSES_FILE = pathlib.Path(tempfile.mkdtemp()) / "poses.json"  # keep the real file clean
arm = server.arm


def deepest():
    """How far the deepest contact overlaps now, metres (0: none)."""
    return min([c.dist for c in arm.d.contact[:arm.d.ncon]], default=0.0)


async def main():
    async with Client(server.mcp) as c:
        async def call(tool, **args):
            r = await c.call_tool(tool, args)
            return r.is_error, r.content[0].text, r

        async def angles():
            return json.loads((await call("arm_get_state"))[1])["angles_deg"]

        names = {t.name for t in (await c.list_tools()).tools}
        assert names == {"arm_get_state", "arm_set_torque", "arm_move_joints", "arm_go_to_pose", "arm_save_pose", "arm_capture"}, names

        # Four joints, with the limits of the official arm.
        err, text, _ = await call("arm_get_state")
        assert not err and json.loads(text)["limits_deg"] == {
            "shoulder_pan": [-110.0, 110.0], "shoulder_lift": [-100.0, 100.0], "elbow_flex": [-96.8, 96.8], "wrist_flex": [-95.0, 95.0]}, text

        err, text, _ = await call("arm_move_joints", targets={"shoulder_pan": 10})
        assert err and "Motors are off" in text, text

        # A typical session.
        err, text, r = await call("arm_set_torque", on=True)
        assert not err and json.loads(text)["torque_on"], text
        err, text, r = await call("arm_go_to_pose", name="look-down")
        assert not err, text
        assert abs(json.loads(text)["angles_deg"]["wrist_flex"] - 85) < 1, text
        err, text, r = await call("arm_capture")
        assert not err and r.content[1].type == "image" and r.content[1].mime_type == "image/png", text
        # The stand-in board is drawn where the lens looks: its black chip in the middle, green board around it.
        pic = np.asarray(Image.open(io.BytesIO(base64.b64decode(r.content[1].data))).convert("RGB")).astype(int)
        h, w = pic.shape[0] // 2, pic.shape[1] // 2
        assert pic[h, w].max() < 120 and np.ptp(pic[h, w]) < 10, pic[h, w]
        for y, x in ((h, w + 45), (h, w - 45), (h + 60, w), (h - 60, w)):
            g = pic[y, x]
            assert g[1] > g[0] + 30 and g[1] > g[2] + 30, (y, x, g)
        err, text, _ = await call("arm_go_to_pose", name="rest")
        assert not err, text
        err, text, r = await call("arm_set_torque", on=False)
        assert not err and not json.loads(text)["torque_on"], text
        limp = await angles()
        err, text, r = await call("arm_set_torque", on=True)
        assert not err, text
        # The limp arm rests its forearm on the shoulder. Lifting would grind it in: stopped near the start.
        err, text, _ = await call("arm_move_joints", targets={"shoulder_lift": -60})
        assert err and "Blocked" in text and (await angles())["shoulder_lift"] < -70 and deepest() > -0.0005, text
        err, text, _ = await call("arm_go_to_pose", name="look-down")  # leaves from wherever the limp arm ended up
        assert not err, f"from {limp}: {text}"

        err, text, _ = await call("arm_move_joints", targets={"elbow_flex": 140})
        assert err and "outside its limit" in text, text
        err, text, _ = await call("arm_move_joints", targets={"elbo": 10})
        assert err and "Unknown joint" in text, text
        err, text, _ = await call("arm_set_torque", on=False)
        assert err and "would drop" in text, text
        for name in ("rest", "look-down"):  # the server needs both as they are
            err, text, _ = await call("arm_save_pose", name=name)
            assert err and "fixed" in text, text
        err, text, _ = await call("arm_save_pose", name="spot")
        assert not err and server.POSES_FILE.exists(), text

        # No false contacts: the head collides as a hull, which fills the U round the wrist servo.
        # Saved poses and the whole wrist range stay contact-free, and the load is what mech/loads.py says.
        weighed = loads.Arm()
        touching = []
        arm.on_step = lambda: touching.append(arm.d.ncon)
        for target in ("home", {"wrist_flex": -95}, {"wrist_flex": 95}, "home", "rest", "look-down"):
            err, text, _ = await (call("arm_go_to_pose", name=target) if isinstance(target, str) else call("arm_move_joints", targets=target))
            assert not err, (target, text)
            if isinstance(target, str):
                load = json.loads(text)["load_nm"]
                expect = -weighed.hold(server.poses[target])[0]  # the motor pushes back against gravity
                assert np.allclose([load[j] for j in arm.joints], expect, atol=0.02), (target, load, expect)
        arm.on_step = None
        assert max(touching) == 0, "contact in a move that should be free"

        # The head driven into the desk, or into the shoulder, is stopped and reported.
        def touching(name):
            return any(arm.m.body(arm.m.geom_bodyid[k]).name == name or arm.m.geom(k).name == name
                       for c in arm.d.contact[:arm.d.ncon] for k in (c.geom1, c.geom2))

        for target, what in (({"shoulder_lift": 60}, "desk"), ({"elbow_flex": 80}, "shoulder")):
            err, text, _ = await call("arm_go_to_pose", name="look-down")
            assert not err, text
            err, text, _ = await call("arm_move_joints", targets=target)
            assert err and "Blocked" in text and touching(what) and touching("head"), (target, text)
            # Stopped at the first touch, so it holds lightly; pushed on at full force it would hold about 1.2 to 1.7 N*m.
            (name, _), = target.items()
            load = json.loads((await call("arm_get_state"))[1])["load_nm"][name]
            assert abs(load) < 0.8, (target, load)
            err, text, _ = await call("arm_go_to_pose", name="rest")  # straight from the blocked pose: that is when an agent calls it
            assert not err, text
        # 'rest' is folded, so the server raises the arm and sets the wrist before it folds. It must arrive from a low,
        # forward pose, and from just under the keep-out line, where folding at once would cut the corner.
        for away in ({"shoulder_lift": 15, "elbow_flex": 30}, {"shoulder_lift": -50, "elbow_flex": 81.5, "wrist_flex": 94.5}):
            err, text, _ = await call("arm_move_joints", targets=away)
            assert not err, text
            err, text, _ = await call("arm_go_to_pose", name="rest")
            assert not err, text

        # Keep-out corner at the target. This was the old "Blocked" test: now refused before anything moves.
        before = await angles()
        err, text, _ = await call("arm_move_joints", targets={"shoulder_lift": -100, "elbow_flex": 96, "wrist_flex": 75})
        assert err and "hit the upper arm" in text and "at the target" in text, text
        assert await angles() == before, "something moved"

        # Keep-out corner on the way: start and target are both outside it, the path between them is not.
        start, goal = {"elbow_flex": 81.5, "wrist_flex": 94.5}, {"elbow_flex": 84.5, "wrist_flex": 85}
        assert server._into_corner(*start.values()) <= 0 and server._into_corner(*goal.values()) <= 0
        err, text, _ = await call("arm_move_joints", targets=start)
        assert not err, text
        err, text, _ = await call("arm_move_joints", targets=goal)
        assert err and "on the way" in text, text
        for step in ({"wrist_flex": 85}, {"elbow_flex": 84.5}):  # what the refusal says to do instead
            err, text, _ = await call("arm_move_joints", targets=step)
            assert not err, text

        # Starting inside the corner (where a limp arm could fall): going deeper is refused, leaving is allowed.
        arm.d.qpos[arm.joints.index("wrist_flex")] = arm.d.ctrl[arm.joints.index("wrist_flex")] = np.radians(92)
        assert server._into_corner(84.5, 92) > 0
        err, text, _ = await call("arm_move_joints", targets={"wrist_flex": 93})
        assert err and "hit the upper arm" in text, text
        err, text, _ = await call("arm_move_joints", targets={"wrist_flex": 70})
        assert not err, text

        err, text, _ = await call("arm_go_to_pose", name="rest")
        assert not err, text
        err, text, r = await call("arm_set_torque", on=False)
        assert not err and not json.loads(text)["torque_on"], text

    # The keep-out table still matches the head's shape. If this fails, run: python arm_mcp/keepout.py
    assert keepout.measure() == server.KEEP_OUT, "keepout.json is out of date: run python arm_mcp/keepout.py"
    print("ok")


asyncio.run(main())
