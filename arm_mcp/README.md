# arm_mcp: MCP server for the Claud-eyes arm

Lets Claude Code (or any MCP client) move the SO-101 arm and take wrist-camera photos.
Right now it drives a MuJoCo simulation; the real arm will replace the backend in `server.py`.

## Setup (once per machine)

```
pip install mcp                 # into the Claud-eyes venv
python arm_mcp/fetch_model.py   # downloads the official SO-101 MuJoCo model into arm_mcp/model/
python arm_mcp/test_server.py   # prints "ok"
```

`.mcp.json` in the repo root tells Claude Code how to start the server. Its `command` is the
Mac venv path; change it on another machine. Claude Code asks once to approve the server.

## Tools

| Tool | Does |
|---|---|
| `arm_get_state` | Motor on/off, joint angles, load, joint limits, saved pose names |
| `arm_set_torque` | Motors on or off. Off only in the `rest` pose |
| `arm_move_joints` | Move named joints to angles in degrees. Refused outside limits |
| `arm_go_to_pose` | Move to a pose from `poses.json` |
| `arm_save_pose` | Save the current angles under a name |
| `arm_capture` | Wrist-camera photo, returned to the agent and saved in `arm_mcp/out/` |

## Files

- `server.py`: the tools and every safety rule.
- `sim.py`: MuJoCo backend. A real backend needs the same members: `joints`, `limits`, `torque_on`, `read`, `move`, `set_torque`, `render`.
- `poses.json`: saved poses. `rest` is where the arm may go limp.
