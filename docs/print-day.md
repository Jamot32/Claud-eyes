# Print day: SO-ARM101 camera arm on four QIDI X-Max printers

Four identical QIDI X-Max printers (0.4 mm nozzle, PLA) print the 8 official parts of the camera arm at the same
time, plus our clearance coupon. The printed camera head has its own file and prints last
([Camera head](#camera-head)). Wrist_Roll_Pitch, Wrist_Roll_Follower, Moving_Jaw and the cable clips are not
printed any more ([parts-needed.md](parts-needed.md), section 7).

All the numbers below come from real slices: P3 and the coupon from 2026-12-05, after the strength review
([strength.md](strength.md)); P1, P2, P4 and the camera head from 2026-12-06. Nothing was added up from the
single-part times in [print-list.md](print-list.md).

G-code and a matching `.3mf` project for every plate are in `C:\Users\syoun\Desktop\Claud-eyes-print\camera-arm\`:
`P1.gcode` … `P4.gcode`, `coupon.gcode` and `camera-head.gcode`, each with its `.3mf`. `P3` and `coupon` are
unchanged copies of the 2026-12-05 files. `P1` was sliced again with solid clamp ears
([below](#bases-clamp-ears-p1)).
The files one folder up, and their copy on OneDrive, are the 2026-12-05 slices for the six-servo arm with the
claw. Print nothing from there: `P2`, `P4` and `clips` hold parts that are gone, and that `P1` has hollow clamp
ears. The G-code is not committed.

## Printer to file

| Printer | Uses file(s), in this order | Parts | Time | Filament |
|---|---|---|---|---|
| 1 | `P2.gcode` | Upper_arm | 7h 22m | 62.1 g |
| 2 | `P1.gcode` | Base, Base_motor_holder | 17h 01m | 129.5 g |
| 3 | `P3.gcode` | Rotation_Pitch, Under_arm, WaveShare_Mounting_Plate | 13h 41m | 110.4 g |
| 4 | `coupon.gcode`, then `P4.gcode` | clearance_coupon (0h 54m, 6.9 g); Motor_holder_SO101_Base, Motor_holder_SO101_Wrist (5h 16m, 37.0 g) | 6h 10m | 43.9 g |
| 4, last | `camera-head.gcode`, once it is final | camera head | 3h 41m | 29.1 g |

| Totals | |
|---|---|
| **Wall-clock** (the longest printer; heat-up and plate swaps not included) | **17h 01m** (printer 2, P1) |
| Machine-hours over all four printers, without the head | 44h 14m |
| Filament, arm plates only | 338.9 g |
| Filament with the coupon | 345.8 g |
| **Filament with the coupon and the head** | **374.9 g** |

- **P1 sets the length of the day.** Base and Base_motor_holder stay on one plate, as before, and no other
  printer comes near its 17h 01m. P3 is second with 13h 41m. Re-planning the other parts cannot shorten the day;
  it only decides when the two spare printers are free. Moving Base_motor_holder to printer 1 would shorten
  the day, by about 2½ hours at a guess; P1's content was kept as asked and that move was not sliced.
- **The spare printers are free after 7h 22m.** Upper_arm prints alone on printer 1 (7h 22m); the coupon and
  then both motor holders print on printer 4 (6h 10m). The other split that was sliced, Upper_arm with
  Motor_holder_SO101_Base (9h 57m, 80.6 g) and Motor_holder_SO101_Wrist alone (2h 40m, 18.5 g), keeps printer 1
  busy 2h 35m longer.
- **The coupon goes first on printer 4** because the camera head prints on the printer whose coupon was measured.
- **The head is not part of the day's wall-clock.** If its measurements are in, it can start on printer 4 at
  6h 10m and is done at 9h 51m, long before P1.
- **There is no FAST variant.** 0.28 mm layers lose layer bond (strength.md, section 3).
- Every plate needs under 130 g, so one 1 kg spool per printer is plenty.

## Base's clamp ears (P1)

The P1 of 2026-12-05 did not print the two clamp ears solid, so P1 was sliced again.

- **What was wrong:** each ear is a slab 15 mm thick. Behind its four walls it had 15 % infill: under an 18 mm
  clamp pad, 59 % of the volume was plastic ([strength.md](strength.md), section 1.8, counts it solid).
- **The fix:** a 100 % infill modifier over each ear, a box that covers the pad plus 3 mm and reaches from the
  ear's top to the desk face. Both are in `P1.3mf`, named "clamp pad solid ear y+" and "y-". Now there is no
  sparse infill under either pad, and 98 % of the volume is plastic.
- **The cost:** 33 minutes and 5.5 g (16h 28m and 124.0 g before).
- **What else changed:** the layout, walls, supports, layer height and temperatures are the same. The infill of
  the Base outside the two boxes is not quite the same: on 49 of its 435 layers there is less solid infill and
  a little more sparse infill, mostly in the strip that runs from ear to ear. That is 0.2 cm³ less plastic in a
  104 cm³ plate. It does not happen without the modifiers; why the slicer does it was not established. The
  motor holder is unchanged.

## Camera head

`camera-head.gcode` is sliced from `mech/out/camera_mount_print.stl` (made by `python mech/camera_mount.py`)
exactly as it lies: standing on the closed end of the U, both side walls upright. Do not turn it: on any other
face its neck is about half as strong ([strength.md](strength.md), section 1.3).

- **This slice is provisional.** The head is drawn for a 32 x 32 mm camera, a 40 mm ring light and horns
  36.4 mm apart, none of them measured yet. Measure them first ([parts-needed.md](parts-needed.md), section 8).
  If a number changes, run `mech/camera_mount.py` again and slice the new STL with the same settings.
- **Print it last, on printer 4**, the printer whose coupon was measured.
- **Settings:** 100 % infill, 4 walls, 0.20 mm layers, supports off, elephant-foot compensation 0.15 mm, 220 °C
  nozzle and 60 °C bed. The elephant-foot compensation is there because the side walls' inner faces start on
  the bed and must not come out closer together.
- **Checked in the G-code:** the part is not rotated (48.5 mm in X, 53.6 mm in Y, 226 layers up to 45.2 mm;
  the mesh is 48.50 x 53.60 x 45.13 mm with its lowest point at z = 0). There is no support and no sparse
  infill. The first layer is 0.15 mm inside the second on every face, so the gap between the side walls is
  36.8 mm on the bed and 36.5 mm above it. The plastic comes to 29.1 g against 29.8 g for the solid mesh
  (24.05 cm³); most of the difference is the profile's flow ratio of 0.98.
- **Without supports** the head has bridges on nine layers. The longest bridging move is 8.8 mm;
  [printer.md](printer.md) allows 20 mm.

## Slicer settings

| | SO-101 plates P1 to P4 | coupon | camera head |
|---|---|---|---|
| Slicer | OrcaSlicer 2.5.3 CLI | same | same |
| Printer / filament | `Qidi X-Max 0.4 nozzle`, `Generic PLA @Qidi` (1.24 g/cm³) | same | same |
| Process | `0.20mm Standard @Qidi XMax` | same | same |
| Layer height | 0.20 mm (first layer 0.20) | same | same |
| Walls | **4** (`wall_loops`) | 2 (the profile default) | **4** |
| Infill | 15 % (SO-ARM101 guide) | 15 % | **100 %** |
| Nozzle | 220 °C, first layer too | same | same |
| Bed | 60 °C, first layer too | same | same |
| Supports | on, `normal(auto)`, threshold 45°, everywhere (not build-plate only) | same | **off** |
| Elephant-foot compensation | 0 | 0 | **0.15 mm** |
| Sliced | P3 on 2026-12-05; P1, P2 and P4 on 2026-12-06 | 2026-12-05 | 2026-12-06 |

The profiles are the same as in print-list.md: the Qidi profiles from the OrcaSlicer v2.5.3 source (02.04.00.22),
with their `inherits` chains flattened. The parts are in the official orientation. Each part was cut out of
`Prusa_Follower_SO101.stl` by matching its mesh shells to the individual files' triangle counts. The slicer
arranged each plate with auto-arrange; P1 keeps the layout of 2026-12-05. The largest plate footprint is
139 x 149 mm (P3, with skirt and supports), well inside 280 x 230.

The stock profile would heat the bed to 45 °C and print the first layer at 210 °C, as the slices in `old` did.
The filament profile used here has every bed temperature set to 60 and every nozzle temperature to 220.

The flattened profiles, the parts and the scripts that made and checked these files are in the `slicing`
subfolder of `camera-arm`. To slice the head again, run `python slice.py head.json` there. It calls
`orca-slicer.exe --slice 0 --arrange 1 --orient 0` with the three profiles and these changes to the process:
`wall_loops` 4, `sparse_infill_density` 100%, `enable_support` 0, `elefant_foot_compensation` 0.15. Arranging
only moves the head to the middle of the bed. `head.json` names the STL by its full path in the worktree that
made it; change that path if the STL is somewhere else. The solid ears of P1 were made by `p1-ears\reslice.py`, which adds
the two modifiers to a copy of the 2026-12-05 `P1.3mf`; the CLI has no option for modifiers.

**Every file was checked by parsing its moves and commands**, not by reading its settings. The checker was
written separately from the slicing and tried first on `old\P1-official.gcode`, where it found 2 walls, a 45 °C
bed and a 210 °C first layer, which is what that file does. In the six files of `camera-arm` it found:

- **Walls:** counted across thick sections of every part, 4 loops on P1 to P4 and the head, 2 on the coupon.
- **Layers:** every part layer is 0.20 mm, the first included. Supports have some layers of their own in between.
- **Temperatures:** one `M190 S60` and one `M109 S220` before the first move, then nothing until the heaters
  go off at the end.
- **Infill:** about 14 to 15 % by volume in the plates and the coupon. The method tells 15 % from 10 or 20 %, not from 14 or 16 %.
  No sparse infill in the head, and none under the two clamp pads of P1.
- **Supports:** on P1 to P4. None in the head. The coupon needs none and has none.
- **Filament:** the grams added up from the extrusion moves equal the slicer's figure in every file.
- **Content:** each plate holds the parts in the table above and none of the parts that are gone. Every move
  is inside the bed. The G-code inside each `.3mf` is the same file, byte for byte.

The print times are the slicer's own. A rough estimate from the moves comes out 0.5 to 2.3 % shorter.

OrcaSlicer stores one warning in every `.3mf`: the 60 °C bed is above the 45 °C at which the profile says PLA
softens. That is the bed temperature these slices are meant to have. The start and end G-code are the stock
Qidi X-Max profile's; they were not tried on the printers.

## Order of the day

1. **Before starting:** level and clean all four beds (glue stick if you use it). Load PLA.
   Copy the files onto each printer's USB stick: printer 1 `P2.gcode`, printer 2 `P1.gcode`, printer 3 `P3.gcode`,
   printer 4 `coupon.gcode` and `P4.gcode`. `camera-head.gcode` goes on printer 4's stick only once the head's
   measurements are in.
2. **0:00** Start **P1** on printer 2, **P3** on printer 3 and **P2** on printer 1. At the same time, start
   **coupon** on printer 4. Watch every first layer.
3. **0:54** When the coupon finishes, take it off printer 4 and start **P4**. Measure the coupon while P4
   prints (next section).
4. **6h 10m** P4 finishes on printer 4. **7h 22m** P2 finishes on printer 1.
5. **13h 41m** P3 finishes. **17h 01m** P1 finishes.
   Scrape the parts off with a putty knife and remove all support material.
   Clear the horizontal screw holes too (see below).
6. **The camera head**, on printer 4, any time after 6h 10m: only when the coupon is measured and the camera,
   the ring light and the horns are measured too ([Camera head](#camera-head)). It takes 3h 41m.

The coupon calibrates **our own** parts (`mech/printer.py`), and the camera head is the only one of them on
this arm. It does not gate the SO-101 plates, which use the official geometry. For an SO-101 fit check, the guide
offers `STL/Gauges/Gauge_0.STL` and `Gauge_tight_1.STL` to test against an STS3215 servo. They are not in today's files.

## What to measure on the coupon

From `mech/clearance_coupon.py`. Write the results in `docs/measurements.md`, then update `mech/printer.py` and
the table in `docs/printer.md`.

- **11 vertical through holes, 2.0 to 4.0 mm in 0.2 mm steps**, modelled at nominal size. Measure each one with
  calipers, or with drill shanks or pin gauges. The average undersize gives `VERTICAL_HOLE_COMP`
  (now 0.2 mm). Also check that an M2, M2.5 and M3 screw pass freely through the 2.4, 2.8/3.0 and 3.4 holes
  (`SCREW_CLEARANCE`).
- **5 square slots for a 5.0 mm peg**, with 0.1 to 0.5 mm clearance per side, labelled `.1` to `.5`, plus 5 loose pegs.
  Measure the pegs first (nominal 5.0 x 5.0 x 8.0 mm, which also checks X/Y and Z scale). Then press a peg into each slot.
  The **loosest slot that still holds** is `PRESS_FIT` (now 0.1). The **first slot that slides freely** is
  `SLIDE_FIT` (now 0.3).
- **Plate thickness** (3.0 mm nominal) and whether the 6 mm labels are readable (`printer.md` text rule).
- **The coupon has no elephant-foot compensation; the head has 0.15 mm.** The coupon's first layer may be
  squashed wider than the layers above it, so measure holes and slots from the top face, not the bed face.

## Support blockers in the horizontal screw holes (do this in the OrcaSlicer GUI)

The SO-ARM101 README: *"There should be no supports in the screw holes with horizontal axes."* The CLI cannot
add support blockers, so **`P1.gcode` to `P4.gcode` still have support inside the horizontal screw holes.**
The camera head has no supports at all. There are two ways to deal with the plates:

- **Print as is**, and push or drill the support out of those holes during cleanup. This is the quickest, and
  the files are ready.
- **Block it in the GUI** and export again. Time and grams then drop slightly below the table.
  For each plate:
  1. Open `P<n>.3mf` from `C:\Users\syoun\Desktop\Claud-eyes-print\camera-arm\` in OrcaSlicer. It already has the
     plate, settings and layout. `P1.3mf` also has the two infill modifiers on Base. It was read back by the
     CLI only, not opened in the GUI: check that both are listed under Base before you export.
  2. **Paint:** select a part and press **L** (support painting). Hold the **right mouse button** to paint
     *Block supports* inside each horizontal screw hole. **Shift + left button** erases. The left button alone
     *enforces*, so don't use it here. Use a small Circle brush, and turn on "Highlight overhangs" to find the holes.
     This works with the `normal(auto)` support used here.
  3. **Or add a blocker volume:** right-click the part, choose **Add Support Blocker**, then a **Cylinder**
     (Cube also works). Move and scale it so it fills the hole, one per hole.
  4. **Slice plate**. In the preview, check that no support is left in the holes. Then **Export G-code** under
     the same name, and check the new time and grams.

The menu and mouse wording was checked against the OrcaSlicer v2.5.3 source (`GLGizmoFdmSupports.cpp`,
`GUI_Factories.cpp`, `Shortcuts.cpp`), not in the running app.
