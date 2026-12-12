# arm_mcp: MCP server for the Claud-eyes arm

Lets Claude Code (or any MCP client) move the arm and take photos with its camera head.
Right now it drives a MuJoCo simulation; the real arm will replace the backend in `server.py`.

The simulated arm is the one `mech/assembly.py` builds: the SO-101 with its hand taken off and our printed
camera head on the wrist-tilt servo. Four joints: `shoulder_pan`, `shoulder_lift`, `elbow_flex`, `wrist_flex`.
Every part weighs what `mech/loads.py` says, so the motor load the server reports is the real arm's.
The head and the desk are solid: driving into them stops the move with "Blocked".

## Setup (once per machine)

```
pip install mcp build123d scipy   # into the Claud-eyes venv (the server imports mech/assembly.py and mech/loads.py)
python arm_mcp/fetch_model.py     # downloads the official SO-101 MuJoCo model into arm_mcp/model/
python arm_mcp/test_server.py     # prints "ok" (about 10 s)
```

The server needs the `mech/` folder next to `arm_mcp/`. It takes about 3 s to start, because it builds the arm.

`.mcp.json` in the repo root tells Claude Code how to start the server. Its `command` is the
Mac venv path; change it on another machine. Claude Code asks once to approve the server.

## Tools

| Tool | Does |
|---|---|
| `arm_get_state` | Motor on/off, joint angles, load, joint limits, the keep-out table, saved pose names |
| `arm_set_torque` | Motors on or off. Off only in the `rest` pose |
| `arm_move_joints` | Move named joints to angles in degrees. Refused outside limits or into the keep-out corner |
| `arm_go_to_pose` | Move to a pose from `poses.json`. To `rest` it raises the arm and sets the wrist first, then folds |
| `arm_save_pose` | Save the current angles under a name |
| `arm_capture` | Photo from the camera head, returned to the agent and saved in `arm_mcp/out/` |

## Keep-out corner

With the elbow folded far and the wrist tilted far, the camera head hits the upper arm. `keepout.json` holds the
line where that starts, wrist angle against elbow angle (2 mm before the parts touch, measured the way
`mech/assembly.py` measures), and `arm_get_state` shows it. The server refuses a move whose target, or the way
there, is inside that corner, before anything moves. All named joints move at the same speed at once, so a move
from one safe pose to another can still cut through the corner: split it, wrist first. A move that starts
inside the corner (a limp arm can fall anywhere) may still leave it.

Folding the elbow far (about 80 or more) can also put the head on the shoulder block, at many `shoulder_lift`
angles. That depends on three joints, so it is not in the table: the simulation stops the move at the first touch and
reports "Blocked", the same as for the desk.

The table comes from the shape of the head. When the head changes (`mech/camera_mount.py`), run:

```
python arm_mcp/keepout.py    # rewrites arm_mcp/keepout.json (about 6 s)
```

`test_server.py` fails until you do.

## Files

- `server.py`: the tools and every safety rule.
- `sim.py`: MuJoCo backend. A real backend needs the same members: `joints`, `limits`, `torque_on`, `read`, `move`, `set_torque`, `render`.
- `poses.json`: saved poses. `rest` is where the arm may go limp. `look-down` points the lens straight down; the
  server places the stand-in circuit board from it, so `arm_save_pose` will not overwrite either.
- `keepout.py`, `keepout.json`: the keep-out corner, and the script that measures it.
