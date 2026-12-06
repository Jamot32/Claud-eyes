# Claud-eyes Hardware Workflow

How we design, check, and build the camera arm with Claude Code. Every loop ends at a human approval before anything is printed, ordered, or powered on.

## Machines

| Machine | Role | Notes |
|---|---|---|
| Mac (main) | Planning, build123d parts, KiCad boards, firmware | Claude Code sessions run here by default |
| Windows desktop (MSI, RTX 4060 Ti) | Heavy work: MuJoCo simulation, renders, large slicing jobs, Fusion 360 when needed | Reached through Orca (paired environment `192.168.1.208`) |

The GitHub repo (`Jamot32/Claud-eyes`) is the single source of truth. Both machines pull and push; no files are copied by hand.

## Tools per machine

| Tool | Mac | Desktop |
|---|---|---|
| build123d 0.14, MuJoCo 4.1, PlatformIO 6.2 | venv at `~/Documents/GitHub/Claud-eyes-venv` | venv at `C:\Users\syoun\orca\Claud-eyes-venv` |
| MCP Python SDK (`mcp` 2.3.0), for `arm_mcp/` | installed in the venv | not installed yet |
| KiCad 10.0.8 (`kicad-cli`) | `/Applications/KiCad` | on user PATH |
| KiCad MCP (`kicad-mcp-pro`, write mode) | registered as `kicad` | registered as `kicad` |
| OrcaSlicer 2.5.3 (CLI) | `/Applications/OrcaSlicer.app` | on user PATH |
| arduino-cli 1.6.0 | `~/.local/bin` | on user PATH |
| Fusion 360 | installed; main CAD tool; MCP on (registered as `fusion`, port 27182) | installed; MCP pending sign-in |
| Blender | installed, not connected to Claude Code | connected (`blender-mcp`), rarely used |

Printers: four identical QIDI X-Max at a print lab, used in person. Specs, size limits and design rules are in [printer.md](printer.md).

## Repo layout

```
docs/        requirements, decisions, measurements (this file lives here)
mech/        build123d scripts: one .py per part, exports STEP + STL
pcb/         KiCad project
sim/         MuJoCo model of the SO-101 + test scripts
arm_mcp/     MCP server: lets an agent move the arm and take photos (simulated arm for now)
firmware/    PlatformIO projects (only if we add a microcontroller)
```

Generated files (STEP, STL, 3MF, Gerbers, renders) go in an `out/` folder inside each area and are not committed, unless a specific version is needed for ordering.

## Fusion sync

The Fusion project **Claud-eyes** mirrors this repo through Fusion's local MCP server (free, no cloud API). Fusion must be open with Preferences > General > API > Fusion MCP Server turned on.

| Fusion folder | Owner | Direction |
|---|---|---|
| `repo` | part scripts in `mech/` and the SO-101 files | repo to Fusion; view only in Fusion, edits there are overwritten |
| `fusion` | designs made in Fusion | Fusion to repo, exported to `mech/fusion/` as `.step` + `.f3d` |

Commands (any Python 3):

```
python3 tools/fusion_sync.py status   # is Fusion reachable?
python3 tools/fusion_sync.py push     # rebuild parts, upload changed files to Fusion "repo"
python3 tools/fusion_sync.py pull     # export new/changed Fusion designs into mech/fusion/
python3 tools/fusion_sync.py sync     # both
```

- After every `git pull` or merge, the `.githooks/post-merge` hook runs `push` automatically. Enable it once per clone: `git config core.hooksPath .githooks`.
- After designing in Fusion: run `pull`, then commit `mech/fusion/`.
- If Fusion is closed, the sync prints a note and exits cleanly; it never blocks git.
- Each machine keeps its own sync state in `.fusion_sync/` (not committed).
- Re-uploading a file to Fusion makes a duplicate, so `push` deletes the old copy in `repo` first. Never put your own designs in `repo`.

## Loop 1: Mechanical part

1. **Describe** the part: what it holds, what it attaches to, key dimensions.
2. **Model**: Claude writes `mech/<part>.py` in build123d. All dimensions are named parameters at the top of the script; clearances and wall rules come from `mech/printer.py` (see [printer.md](printer.md)). Every part must fit the printer design limits.
3. **Self-check**: the script asserts wall thickness, hole sizes, and no collision with the servo / camera reference models. It also checks its load cases against the strength values in `mech/printer.py` (see [strength.md](strength.md)). `mech/assembly.py` then puts the camera head on the whole arm with the bought parts and checks it against the parts that move next to it (see [parts-needed.md](parts-needed.md)); a new part has to be added to that script by hand. `mech/loads.py` weighs that arm and checks every part and bought component against its load.
4. **Export**: STEP + STL, plus a rendered image Claude and the user can look at.
5. **Slice**: OrcaSlicer CLI produces the 3MF and reports print time and filament.
6. **Approve** (user): only then print.
7. **Measure**: user measures the printed part with calipers; values go into `docs/measurements.md`, and Claude adjusts the clearances for the next version.

Use Fusion instead of build123d for complex curved shapes or full-assembly motion checks.

## Loop 2: PCB (later)

1. **Schematic** through the KiCad MCP, then ERC.
2. **Layout**, then DRC.
3. **Fit check**: export the board STEP and check it against its enclosure (build123d or Fusion).
4. **Export** Gerbers + BOM.
5. **Approve** (user): user places the JLCPCB order. Claude never orders.

## Loop 3: Simulation (desktop)

- Load the SO-101 model in MuJoCo; check reach, collisions, and camera viewpoints.
- Record safe joint limits in `docs/decisions.md`; the arm-control software later enforces them.

## Loop 4: Hardware bring-up

1. Set servo IDs and calibrate, one servo at a time.
2. Move one joint at a time at low speed, the power strip's switch within reach (parts-needed.md, section 5).
3. Flash firmware with PlatformIO or arduino-cli if a microcontroller is used.
4. **Approve** (user) before the first full-arm power-on.

## Rules

- Print, order, and power-on steps always wait for user approval.
- Every measurement and decision is written to `docs/` so any machine or session can continue.
- Heavy jobs (simulation, renders) are sent to the desktop through Orca; results come back through git.
- Later, each loop may become a Claude skill or slash command (`/new-part`, `/check-pcb`). Not yet.

## First run

Wrist camera mount through Loop 1: small, useful, and it tests the whole chain.
