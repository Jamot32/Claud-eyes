"""Open a 3D window with the simulated arm. Run: python arm_mcp/view.py [pose]

Drag the Control sliders (right panel) to move joints. This is a separate copy of the
arm: it does not show moves made through the MCP server.
"""
import json
import pathlib
import sys

import mujoco.viewer

from sim import SimArm

poses = json.loads((pathlib.Path(__file__).resolve().parent / "poses.json").read_text())
arm = SimArm(start=poses[sys.argv[1] if len(sys.argv) > 1 else "look-down"])
mujoco.viewer.launch(arm.m, arm.d)
