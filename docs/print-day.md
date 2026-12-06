# Print day: SO-ARM101 follower on four QIDI X-Max printers

Four identical QIDI X-Max printers (0.4 mm nozzle, PLA) print the 11 follower parts at the same time,
plus our clearance coupon and 4 cable clips. All the numbers below come from real slices made
on 2026-12-05. Nothing was added up from the single-part times in [print-list.md](print-list.md).

G-code and a matching `.3mf` project for every plate are in `C:\Users\syoun\Desktop\Claud-eyes-print\`:
`P1-official.gcode` … `P4-official.gcode`, `P1-fast.gcode` … `P4-fast.gcode`, `coupon.gcode`, `clips.gcode`.
The G-code is not committed.

## Slicer settings

| | OFFICIAL | FAST |
|---|---|---|
| Slicer | OrcaSlicer 2.5.3 CLI | same |
| Printer / filament | `Qidi X-Max 0.4 nozzle`, `Generic PLA @Qidi` (220 °C / 60 °C, 1.24 g/cm³) | same |
| Process | `0.20mm Standard @Qidi XMax` | the same preset with only `layer_height` set to 0.28. The G-code header still says "0.20mm Standard". |
| Layer height | 0.20 mm (first layer 0.20) | 0.28 mm (first layer 0.20) |
| Infill | 15 % (SO-ARM101 guide) | 15 % |
| Supports | on, `normal(auto)`, threshold 45°, everywhere (not build-plate only) | same |

The profiles are the same as in print-list.md: the Qidi profiles from the OrcaSlicer v2.5.3 source (02.04.00.22),
with their `inherits` chains flattened. Every file was checked for these values, read back from its G-code footer.
The parts are in the official orientation. Each part was cut out of `Prusa_Follower_SO101.stl` by matching its
mesh shells to the individual files' triangle counts. Moving_Jaw is two shells, and both stay together in one
object. The slicer arranged each plate with auto-arrange. The largest plate footprint is 152 x 155 mm, well inside 280 x 230.

## Plates per printer

| Printer | Plate | Parts | OFFICIAL time | OFFICIAL g | FAST time | FAST g |
|---|---|---|---|---|---|---|
| 1 | P4 | Wrist_Roll_Pitch, Wrist_Roll_Follower, Motor_holder_SO101_Wrist | 12h 37m | 88.4 | 10h 24m | 90.0 |
| 2 | P1 | Base, Base_motor_holder | 12h 34m | 88.9 | 9h 58m | 91.8 |
| 3 | P3 | Rotation_Pitch, Under_arm, WaveShare_Mounting_Plate | 11h 17m | 86.8 | 9h 19m | 90.0 |
| 4 | coupon | clearance_coupon (always 0.20 mm) | 0h 54m | 6.9 | 0h 54m | 6.9 |
| 4 | clips | 4 x cable_clip (always 0.20 mm) | 0h 30m | 3.2 | 0h 30m | 3.2 |
| 4 | P2 | Upper_arm, Moving_Jaw (both shells), Motor_holder_SO101_Base | 10h 28m | 78.8 | 8h 46m | 81.5 |

| Totals | OFFICIAL | FAST |
|---|---|---|
| **Wall-clock** (the longest printer chain; heat-up and plate swaps not included) | **12h 37m** (printer 1, P4) | **10h 24m** (printer 1, P4) |
| Printer 4 chain: coupon, then clips, then P2 | 11h 51m | 10h 10m |
| Machine-hours over all four printers | 48h 19m | 39h 50m |
| Filament, arm plates only | 342.9 g | 353.3 g |
| **Filament for the whole day** (with coupon and clips) | **353.0 g** | **363.4 g** |

- **The starting split was kept.** On the real slices the four printers finish within 1h 20m of each other
  (OFFICIAL) or 1h 05m (FAST). P1 and P4 come out within 4 minutes of each other. Moving one small part would
  only change which plate is the longest. By estimate (not sliced) that saves less than 15 minutes.
- **FAST uses more filament than OFFICIAL on every plate (1.6 to 3.2 g more).** It saves about 2h 13m of
  wall-clock. Probably the settings that keep a fixed number of layers, such as the 3 support interface layers and the
  shell layer counts, come out thicker at 0.28 mm. The SO-ARM101 guide calls for 0.20 mm, so print OFFICIAL
  unless the time matters more than matching the guide.
- **FAST also costs strength.** In a published test, parts loaded across their layers held about half as much
  at 0.3 mm layers as at 0.15 mm ([strength.md](strength.md), section 3). Use OFFICIAL for the load-bearing plates.
- **The clip G-code is out of date.** `mech/cable_clip.py` changed shape after these slices (strength.md, section 1.4).
  Re-slice `clips.gcode` from a fresh `mech/out/cable_clip.stl` before print day. strength.md also recommends
  4 walls on the load-bearing plates, which these slices do not have.
- Every plate needs under 100 g, so one 1 kg spool per printer is plenty.

## Order of the day

1. **Before starting:** level and clean all four beds (glue stick if you use it). Load PLA.
   Copy the files onto each printer's USB stick: printer 1 `P4-*`, printer 2 `P1-*`, printer 3 `P3-*`,
   printer 4 `coupon`, `clips`, `P2-*`.
2. **0:00** Start **P4** on printer 1, **P1** on printer 2 and **P3** on printer 3, the three longest plates.
   At the same time, start **coupon** on printer 4. Watch every first layer.
3. **0:54** When the coupon finishes, take it off printer 4 and start **clips**. Measure the coupon while
   the clips print (next section).
4. **1:24** When the clips finish, start **P2** on printer 4.
5. **About 11h 17m to 12h 37m (OFFICIAL)** or **9h 19m to 10h 24m (FAST)**: the plates finish. Scrape the
   parts off with a putty knife and remove all support material.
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
  1. Open `C:\Users\syoun\Desktop\Claud-eyes-print\P<n>-<variant>.3mf` in OrcaSlicer. It already has the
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
