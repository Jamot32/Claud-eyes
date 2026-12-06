# SO-ARM101 follower arm: print list for the QIDI X-Max

> **Changed 2026-12-06.** The camera arm prints 8 of these 11 parts: Wrist_Roll_Pitch, Wrist_Roll_Follower and
> Moving_Jaw are left out, and our own camera head is added ([print-day.md](print-day.md);
> [parts-needed.md](parts-needed.md), section 7).

Source: [TheRobotStudio/SO-ARM100](https://github.com/TheRobotStudio/SO-ARM100), README section
"Printing the Parts". Get the files with `python mech/so101/fetch.py`. It saves them to
`mech/so101/stl/`, which git ignores.

The follower is 11 printed parts, one of each: the 9 "Common Parts" plus the 2
"Follower-Specific Parts". The official all-in-one plate `Prusa_Follower_SO101.stl` holds
exactly these 11 parts (96,584 triangles, the same as the 11 individual files added together).

## Slicer settings used

| Setting | Value |
|---|---|
| Slicer | OrcaSlicer CLI (`orca-slicer.exe`, 2.5.3 per the G-code header) |
| Printer | `Qidi X-Max 0.4 nozzle` (bundled Qidi profile 02.04.00.22) |
| Process | `0.20mm Standard @Qidi XMax`: 0.4 mm nozzle, 0.2 mm layers, **20 % infill** |
| Filament | `Generic PLA @Qidi` (1.75 mm, 1.24 g/cm³) |
| Supports | On, `normal(auto)`, threshold 45°, everywhere (not build-plate only) |
| Size limit checked | 280 x 230 x 280 mm |

## Parts

All parts are sliced in the official print orientation from `Prusa_Follower_SO101.stl`
(z up, set by the designers to minimise supports). "Print size" is X x Y footprint x Z
height in that orientation. Time and filament are for **each part printed alone**.

| Part (file) | Qty | Print size (mm) | Fits 280x230x280 | Print time | Filament (g) | Supports | Batch |
|---|---|---|---|---|---|---|---|
| Base_SO101.stl | 1 | 110.9 x 72.0 x 87.0 | yes | 11h 3m | 76.7 | yes | P1 / A |
| Upper_arm_SO101.stl | 1 | 142.1 x 67.3 x 24.5 | yes | 6h 30m | 54.7 | yes | P1 / B |
| Rotation_Pitch_SO101.stl | 1 | 84.2 x 59.8 x 46.0 | yes | 5h 35m | 42.3 | yes | P1 / A |
| Under_arm_SO101.stl | 1 | 130.7 x 64.4 x 24.0 | yes | 5h 18m | 44.2 | yes | P1 / B |
| Wrist_Roll_Pitch_SO101.stl | 1 | 35.7 x 77.8 x 62.3 | yes | 5h 24m | 39.9 | yes | P1 / A |
| Wrist_Roll_Follower_SO101.stl | 1 | 105.4 x 52.0 x 65.2 | yes | 5h 22m | 37.7 | yes | P1 / A |
| Moving_Jaw_SO101.stl | 1 | 92.3 x 48.2 x 22.3 | yes | 2h 26m | 16.0 | yes | P1 / B |
| Motor_holder_SO101_Base.stl | 1 | 38.1 x 55.1 x 28.0 | yes | 2h 21m | 15.0 | yes | P1 / B |
| Motor_holder_SO101_Wrist.stl | 1 | 36.9 x 56.6 x 28.0 | yes | 2h 20m | 14.8 | yes | P1 / B |
| Base_motor_holder_SO101.stl | 1 | 80.2 x 47.6 x 31.4 | yes | 2h 17m | 18.0 | yes | P1 / B |
| WaveShare_Mounting_Plate_SO101.stl | 1 | 7.6 x 51.0 x 42.0 (on edge) | yes | 1h 12m | 8.2 | yes | P1 / A |
| **Total (11 parts, printed one by one)** | **11** | | **11 / 11** | **49h 48m** | **367.4** | | |

Every part made support material at these settings. The largest part (Upper arm, 142 mm)
is about half the bed, so nothing is close to the limit.

## Batches

Every batch below was sliced as one real plate, not added up from the single-part numbers.

| Plan | Plate | Parts | Plate size used (mm, with skirt) | Print time | Filament (g) |
|---|---|---|---|---|---|
| **One plate (P1)** | P1 | All 11: the official `Prusa_Follower_SO101.stl`, layout unchanged, centred by the slicer | 267.8 x 224.2 x 87.0 | 50h 43m | 370.5 |
| Two plates | A (tall parts) | Base, Rotation_Pitch, Wrist_Roll_Pitch, Wrist_Roll_Follower, WaveShare plate | 171.9 x 221.0 x 87.0 | 28h 38m | 204.6 |
| Two plates | B (flat parts) | Upper_arm, Under_arm, Moving_Jaw, both Motor_holders, Base_motor_holder | 202.6 x 215.4 x 31.4 | 21h 11m | 162.5 |
| | | **Two-plate total** | | **49h 49m** | **367.1** |

- "A few batches" came down to **one plate**: the whole follower fits on the X-Max in one go
  (267.8 x 224.2 mm, inside 280 x 230). That is the least hands-on work: one file, no arranging.
- **Two plates** take about the same total time (49h 49m vs 50h 43m). A failure costs less, and
  you can check Plate B's fit before you start the 87 mm tall Base. To make them in OrcaSlicer,
  load `Prusa_Follower_SO101.stl`, use *Split to objects*, and move the Plate A parts to a second
  plate. Don't rotate anything. *Split to objects* gives 12 objects, not 11, because Moving_Jaw is two separate
  shells. Keep both Moving_Jaw pieces together on Plate B. (The A/B numbers were sliced from the same
  geometry, split by part with a script, not through the GUI.)
- Batching does not cut machine time. One-by-one totals 49h 48m. What batching saves is
  starts, plate swaps and hands-on time.

## Official printing notes (SO-ARM101 README)

- **Material:** PLA+. **Nozzle/layer:** 0.4 mm at 0.2 mm (or 0.6 mm at 0.4 mm). **Infill:** 15 %.
  Tested on Prusa MINI+, UP Plus 2, Ender 3 and Bambu Lab A/P/X.
- **Orientation:** "All the parts for the leader or follower are for easy 3D printing already
  contained in a single file, correctly orientated for z upwards to minimize supports." Use
  `Prusa_Follower_SO101.stl` (205 x 250 mm beds) or `Ender_Follower_SO101.stl` (220 x 220 mm beds).
  On the X-Max, use the Prusa plate. Not every file in `STL/SO101/Individual/` is in print
  orientation. For example, Upper_arm and Under_arm come standing on edge. If you print the
  individual files, rotate each one to match the "Print size" column above.
- **Supports:** "Set for supports everywhere but ignore slopes greater than 45 degrees to the
  horizontal." "There should be no supports in the screw holes with horizontal axes."
- **Printer setup:** calibrate and level the bed. Clean it free of dust and grease, and dry it
  if you used liquid. Use a thin even layer of glue stick if your printer recommends it.
- **Check accuracy first:** print `STL/Gauges/Gauge_0.STL` and `Gauge_tight_1.STL` and test them
  against an STS3215 servo, or use the Lego gauges. Only print the arm once the fit is right.
- **After printing:** scrape the parts off with a putty knife and remove all support material.

## Differences from the official guide, and caveats

- **Infill and material:** 20 % infill and generic PLA, as this task asked. The guide says
  15 % and PLA+. At 15 % the time and filament come out a little lower.
- **Walls:** these slices use the profile's wall count (2 in the OrcaSlicer source profile).
  [strength.md](strength.md) recommends 4 walls on the load-bearing parts, which adds time and filament.
  Not re-sliced yet.
- **Supports in horizontal screw holes were not blocked.** The CLI can't paint support blockers,
  so the numbers above include that support, and time and grams run slightly high. Before
  printing, add support blockers or paint "no support" on the horizontal screw holes in the
  OrcaSlicer GUI.
- **Profiles:** this OrcaSlicer install keeps its profiles in a packed `Qidi.opc` file, so the
  CLI was fed the same Qidi profiles from the OrcaSlicer v2.5.3 source, with their `inherits`
  chains flattened. That source's profile version, 02.04.00.22, matches the installed bundle.
- **Bed:** the bundled X-Max profile bed is 300 x 250 x 300. All fit checks used the stricter
  280 x 230 x 280, measured on the extrusion moves in the G-code.
- **Revisions:** `Motor_holder_SO101_Wrist` and `Moving_Jaw_SO101` in the plate file are
  0.2–0.3 mm bigger in their bounding box than the individual files. Both files come from the same
  upstream commit (d04fa97, 2025-04-28), so print the plate as the guide says.
- The times are OrcaSlicer's "normal mode" estimates at the original X-Max profile speeds.
- The one-plate slice used the slicer's auto-arrange. With arrange off, the CLI quit with an error
  (exit -102) on this file. Auto-arrange moves the plate as one object and keeps the official layout.
