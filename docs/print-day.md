# Print day: SO-ARM101 follower on four QIDI X-Max printers

> **Stale since 2026-12-06.** The arm now has four servos and no claw ([parts-needed.md](parts-needed.md),
> section 7). Wrist_Roll_Pitch, Wrist_Roll_Follower, Moving_Jaw and the cable clips are no longer printed, and
> the camera head is new. Plates P2 and P4 and `clips.gcode` below have to be sliced again before print day,
> without those parts. P1, P3 and the coupon are unchanged; in P1's preview, check that the two flat ears of
> Base are filled solid where the table clamps press. If they are not, put a 100 % infill modifier over each ear
> and slice P1 again.
>
> **The camera head gets its own slice:** `mech/out/camera_mount_print.stl` (made by
> `python mech/camera_mount.py`), which already lies on its print face. 100 % infill, 0.20 mm layers,
> supports switched off (the plates' profile has them on), elephant-foot compensation 0.15 mm (the side walls'
> inner faces start on the bed and must not come out closer together), the same temperatures as the other
> plates. Print it on the printer whose coupon was measured. Do not turn it: on any other face its neck is about half
> as strong ([strength.md](strength.md), section 1.3). It is drawn for a 32 x 32 mm camera, a 40 mm ring light
> and horns 36.4 mm apart, none of them measured yet: print it last, after
> [parts-needed.md](parts-needed.md), section 8.

Four identical QIDI X-Max printers (0.4 mm nozzle, PLA) print the 11 follower parts at the same time,
plus our clearance coupon and 4 cable clips. All the numbers below come from real slices made
on 2026-12-05, after the strength review ([strength.md](strength.md)). Nothing was added up from the
single-part times in [print-list.md](print-list.md).

G-code and a matching `.3mf` project for every plate are in both `C:\Users\syoun\Desktop\Claud-eyes-print\`
and `C:\Users\syoun\OneDrive\바탕 화면\Claud-eyes-print\` (the two copies are identical):
`P1.gcode` … `P4.gcode`, `coupon.gcode`, `clips.gcode`, each with its `.3mf`. The earlier 2-wall slices
(`P1-official`, `P1-fast`, …) are kept in the `old` subfolder of each. Don't print them. The G-code is not committed.

## Printer to file

| Printer | Uses file(s), in this order | Parts | Time | Filament |
|---|---|---|---|---|
| 1 | `P4.gcode` | Wrist_Roll_Pitch, Wrist_Roll_Follower, Motor_holder_SO101_Wrist | 15h 04m | 109.7 g |
| 2 | `P1.gcode` | Base, Base_motor_holder | 16h 28m | 124.0 g |
| 3 | `P3.gcode` | Rotation_Pitch, Under_arm, WaveShare_Mounting_Plate | 13h 41m | 110.4 g |
| 4 | `coupon.gcode`, then `clips.gcode`, then `P2.gcode` | clearance_coupon (0h 54m, 6.9 g); 4 x cable_clip (0h 30m, 3.5 g); Upper_arm, Moving_Jaw (both shells), Motor_holder_SO101_Base (12h 46m, 99.8 g) | 14h 10m | 110.2 g |

| Totals | |
|---|---|
| **Wall-clock** (the longest printer; heat-up and plate swaps not included) | **16h 28m** (printer 2, P1) |
| Machine-hours over all four printers | 59h 22m |
| Filament, arm plates only | 443.9 g |
| **Filament for the whole day** (with coupon and clips) | **454.3 g** |

- **Four walls cost about 3h 50m of wall-clock and 101 g.** The 2-wall slices finished in 12h 37m with 353.0 g.
  Every SO-101 plate now has 4 walls, as [strength.md](strength.md) recommends for the load-bearing parts.
- **The split is the same as before.** The printers now finish within 2h 47m of each other. P1 (Base) gained
  the most time. Moving Base_motor_holder from P1 to P3 might even this out, but the split was kept as asked
  and that move was not sliced.
- **There is no FAST variant.** 0.28 mm layers lose layer bond (strength.md, section 3).
- **The clips are the new shape** from `mech/cable_clip.py` (the ring on a stem), regenerated before slicing.
  **Skip `clips.gcode` for now:** the assembled model shows the clip has no edge to grip on the SO-101 links
  ([parts-needed.md](parts-needed.md), section 7). Cable ties hold the cable instead.
- Every plate needs under 125 g, so one 1 kg spool per printer is plenty.

## Slicer settings

| | SO-101 plates P1 to P4 | coupon and clips |
|---|---|---|
| Slicer | OrcaSlicer 2.5.3 CLI | same |
| Printer / filament | `Qidi X-Max 0.4 nozzle`, `Generic PLA @Qidi` (1.24 g/cm³) | same |
| Process | `0.20mm Standard @Qidi XMax` | same |
| Layer height | 0.20 mm (first layer 0.20) | same |
| Walls | **4** (`wall_loops`) | 2 (the profile default) |
| Infill | 15 % (SO-ARM101 guide) | 15 % |
| Nozzle | 220 °C, first layer too | same |
| Bed | 60 °C, first layer too | same |
| Supports | on, `normal(auto)`, threshold 45°, everywhere (not build-plate only) | same |

The profiles are the same as in print-list.md: the Qidi profiles from the OrcaSlicer v2.5.3 source (02.04.00.22),
with their `inherits` chains flattened. The parts are in the official orientation. Each part was cut out of
`Prusa_Follower_SO101.stl` by matching its mesh shells to the individual files' triangle counts. Moving_Jaw is two
shells, and both stay together in one object. The slicer arranged each plate with auto-arrange. The largest plate
footprint is 152 x 155 mm, well inside 280 x 230.

Every file was checked twice: the settings in its footer (`wall_loops`, `layer_height`, `sparse_infill_density`,
supports), and the temperatures in the G-code commands themselves (`M190 S60`, `M109 S220`).
**The earlier slices really heated the bed to 45 °C and the first layer to 210 °C**, although their footer
listed 60 °C. The profile's bed type is "Cool Plate", which uses `cool_plate_temp` (45), and its first-layer
nozzle temperature was 210. This time every bed temperature is set to 60 and the first layer to 220.

## Order of the day

1. **Before starting:** level and clean all four beds (glue stick if you use it). Load PLA.
   Copy the files onto each printer's USB stick: printer 1 `P4.gcode`, printer 2 `P1.gcode`, printer 3 `P3.gcode`,
   printer 4 `coupon.gcode`, `clips.gcode` and `P2.gcode`.
2. **0:00** Start **P4** on printer 1, **P1** on printer 2 and **P3** on printer 3, the three longest plates.
   At the same time, start **coupon** on printer 4. Watch every first layer.
3. **0:54** When the coupon finishes, take it off printer 4 and start **clips**. Measure the coupon while
   the clips print (next section).
4. **1:24** When the clips finish, start **P2** on printer 4.
5. **From 13h 41m to 16h 28m** the plates finish: P3 first, then printer 4 at 14h 10m, P4 at 15h 04m, P1 last.
   Scrape the parts off with a putty knife and remove all support material.
   Clear the horizontal screw holes too (see below).

The coupon calibrates **our own** parts (`mech/printer.py`). It does not gate the SO-101 plates, which use
the official geometry. For an SO-101 fit check, the guide offers `STL/Gauges/Gauge_0.STL` and `Gauge_tight_1.STL`
to test against an STS3215 servo. They are not in today's files.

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

## Support blockers in the horizontal screw holes (do this in the OrcaSlicer GUI)

The SO-ARM101 README: *"There should be no supports in the screw holes with horizontal axes."* The CLI cannot
add support blockers, so **every G-code file above still has support inside the horizontal screw holes.**
There are two ways to deal with that:

- **Print as is**, and push or drill the support out of those holes during cleanup. This is the quickest, and
  the files are ready.
- **Block it in the GUI** and export again. Time and grams then drop slightly below the table.
  For each plate:
  1. Open `P<n>.3mf` from `C:\Users\syoun\Desktop\Claud-eyes-print\` in OrcaSlicer. It already has the
     plate, settings and layout.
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
