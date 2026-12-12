"""Watch the arm move, live, driven through the real MCP tools.

Run (macOS needs mjpython for a live window): mjpython arm_mcp/demo.py
"""
import asyncio
import time

import mujoco.viewer
from mcp import Client

import server

CALLS = [
    ("arm_set_torque", {"on": True}),
    ("arm_go_to_pose", {"name": "home"}),
    ("arm_go_to_pose", {"name": "look-down"}),
    ("arm_move_joints", {"targets": {"shoulder_pan": 40}}),
    ("arm_move_joints", {"targets": {"shoulder_pan": -40}}),
    ("arm_move_joints", {"targets": {"elbow_flex": 140}}),  # refused: outside limit
    ("arm_move_joints", {"targets": {"elbow_flex": 90, "wrist_flex": 90}}),  # refused: head would hit the upper arm
    ("arm_go_to_pose", {"name": "rest"}),
    ("arm_set_torque", {"on": False}),
]


async def main():
    arm = server.arm
    with mujoco.viewer.launch_passive(arm.m, arm.d) as viewer:
        steps = 0

        def show():  # slow the simulation down to real time and redraw at about 60 fps
            nonlocal steps
            steps += 1
            time.sleep(arm.m.opt.timestep)
            if steps % 8 == 0:
                viewer.sync()

        arm.on_step = show
        async with Client(server.mcp) as client:
            for tool, args in CALLS:
                r = await client.call_tool(tool, args)
                print(("REFUSED " if r.is_error else "ok      ") + f"{tool} {args}\n         {r.content[0].text[:160]}", flush=True)
                time.sleep(1)
        print("Done. Close the window to quit.", flush=True)
        while viewer.is_running():
            time.sleep(0.1)


asyncio.run(main())
