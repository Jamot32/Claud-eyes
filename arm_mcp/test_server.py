"""Self-check: drives the server through a real MCP client, in-process. Run: python arm_mcp/test_server.py"""
import asyncio
import json
import pathlib
import tempfile

from mcp import Client

import server

server.POSES_FILE = pathlib.Path(tempfile.mkdtemp()) / "poses.json"  # keep the real file clean


async def main():
    async with Client(server.mcp) as c:
        async def call(tool, **args):
            r = await c.call_tool(tool, args)
            return r.is_error, r.content[0].text, r

        names = {t.name for t in (await c.list_tools()).tools}
        assert names == {"arm_get_state", "arm_set_torque", "arm_move_joints", "arm_go_to_pose", "arm_save_pose", "arm_capture"}, names

        err, text, _ = await call("arm_get_state")
        assert not err and json.loads(text)["limits_deg"]["elbow_flex"] == [-96.8, 96.8], text

        err, text, _ = await call("arm_move_joints", targets={"shoulder_pan": 10})
        assert err and "Motors are off" in text, text

        err, text, r = await call("arm_set_torque", on=True)
        assert not err and json.loads(text)["torque_on"], text

        err, text, r = await call("arm_go_to_pose", name="look-down")
        assert not err, text
        assert abs(json.loads(text)["angles_deg"]["wrist_flex"] - 80) < 1, text

        err, text, _ = await call("arm_move_joints", targets={"elbow_flex": 140})
        assert err and "outside its limit" in text, text

        err, text, _ = await call("arm_move_joints", targets={"elbo": 10})
        assert err and "Unknown joint" in text, text

        err, text, _ = await call("arm_set_torque", on=False)
        assert err and "would drop" in text, text

        err, text, r = await call("arm_capture")
        assert not err and r.content[1].type == "image" and r.content[1].mime_type == "image/png", text

        err, text, _ = await call("arm_save_pose", name="rest")
        assert err, text
        err, text, _ = await call("arm_save_pose", name="spot")
        assert not err and server.POSES_FILE.exists(), text

        # Folding too far hits the arm itself: reported, not silently accepted.
        err, text, _ = await call("arm_move_joints", targets={"shoulder_lift": -100, "elbow_flex": 96, "wrist_flex": 75})
        assert err and "Blocked" in text, text

        err, text, _ = await call("arm_go_to_pose", name="rest")
        assert not err, text
        err, text, r = await call("arm_set_torque", on=False)
        assert not err and not json.loads(text)["torque_on"], text
    print("ok")


asyncio.run(main())
