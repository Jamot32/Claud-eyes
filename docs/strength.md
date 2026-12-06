# Strength: loads, part shapes, filament and print settings

Written 2026-12-05. **Nothing here has been measured on our printers or on a built arm yet.** The loads are
calculated (`mech/loads.py` and the checks inside the part scripts). The material numbers come from data
sheets and published tests, listed under [Sources](#sources) and cited as [n]. Data sheets from different
makers use different specimens and print settings, so trust a comparison within one maker more than one
across makers.

## Short version

- **The arm is not strength-limited as a set of beams.** With a servo stalled against them, the two long links
  see at most 5.6 MPa, even counting only two walls of plastic. The weakest filament compared here holds
  12 MPa across its layers and 23 MPa along them.
- **What does limit it:** the bond between layers at servo pockets and screw bosses (the failures people
  report on this arm), heat from the shoulder servo, and screws stripping the plastic.
- **Filament:** print the load-bearing arm parts in a PLA+ or a standard PLA, not a matte PLA. The matte
  PLA sheets give 12 to 24 MPa across layers; the better standard PLA and PLA+ sheets give 31 to 37. Matte
  PLA is fine for the camera mount, cable clips and covers; our own parts are now shaped to pass on its numbers.
- **Settings:** 220 °C nozzle, 0.20 mm layers, 4 walls on the load-bearing parts, door open and top cover
  off for PLA. The slices in [print-day.md](print-day.md) use all of these (re-sliced 2026-12-05 with 4 walls).
  The 0.28 mm FAST slices were dropped because they trade away layer bond.
- **Our own parts changed shape.** Camera mount: the gussets now run the full plate length, which cuts the
  crash stress from 15 to 4.4 MPa. Cable clip: the ring now stands on a stem, which cuts the snap-on strain
  from about 6 % to 1.9 %.

## 1. Loads

### 1.1 What each servo has to hold

Gravity torque per joint from the official SO-101 MuJoCo model, over the whole joint range in 10° steps
(`python mech/loads.py`). The first number is the model as it is (35 g camera and mount). The second adds
50 g at the wrist for the ring light, cables and a heavier camera; none of these has been weighed.

| Joint | Worst pose, N·m | `look-down` pose, N·m | Worst pose vs 12 V servo (rated / stall) | Worst pose vs 7.4 V servo (rated / stall) |
|---|---|---|---|---|
| shoulder_lift | 0.98 / 1.13 | 0.45 / 0.53 | 100 to 116 % / 33 to 39 % | 199 to 231 % / 51 to 59 % |
| elbow_flex | 0.53 / 0.63 | 0.39 / 0.47 | 54 to 64 % / 18 to 21 % | 107 to 128 % / 28 to 33 % |
| wrist_flex | 0.14 / 0.18 | 0.01 / 0.02 | 15 to 18 % / 5 to 6 % | 29 to 36 % / 8 to 9 % |
| wrist_roll | 0.02 / 0.05 | 0.00 | 2 to 5 % / under 2 % | 3 to 11 % / under 3 % |
| shoulder_pan, gripper | 0.00 | 0.00 | 0 | 0 |

Servo data [41]: the 12 V STS3215 (C018) stalls at 30 kg·cm (2.94 N·m) and is rated for 10 kg·cm (0.98 N·m).
The 7.4 V one (C001) stalls at 19.5 kg·cm (1.91 N·m) and is rated for 5 kg·cm (0.49 N·m). Both weigh 55 g, may
run up to 60 °C, and switch their torque off above 70 °C.

- Only the shoulder-lift servo works near its rated torque: about its full rating with the arm stretched out
  level, about half in the `look-down` pose. The 7.4 V servo would need twice its rating for the same
  stretch, which supports the 12 V choice.
- A bench test of this 12 V servo holding 15 kg·cm, 1.3 to 1.5 times our worst case, settled at 48 °C after
  10 minutes and stayed there for over an hour. The same servo swinging a load without pause reached 71 °C
  after about 110 minutes [43]. So held poses should keep our shoulder servo under about 48 °C. Hours of
  non-stop motion would not.
- PLA softens under load at 52 to 58 °C on the data sheets [1][2][9], and loaded PLA parts gave way at 60 to
  65 °C in oven tests [23][25]. That is only 5 to 10 °C above a 48 °C servo. PETG softens at 68 to 78 °C
  [5][12], ASA at 92 to 103 °C [7][13].

### 1.2 The two long links

Bending stress in the weakest cross-section of each link when a servo pushes on it with its 12 V stall torque
(2.94 N·m). Cross-sections are cut from the official STL files. "Walls only" counts just the outer skin and
treats the infill as carrying nothing.

| Link | Bending | Solid, MPa | 2 walls only, MPa | 4 walls only, MPa |
|---|---|---|---|---|
| Upper_arm | joint torque (about the joint axis) | 2.0 | 4.5 | 2.3 |
| Upper_arm | sideways push | 0.5 | 2.0 | 1.0 |
| Under_arm | joint torque (about the joint axis) | 2.4 | 5.6 | 2.8 |
| Under_arm | sideways push | 0.6 | 2.2 | 1.1 |

- On the official plate both links print lying flat, with the joint axis level, so this stress runs along
  the layers, the strong direction. Even matte PLA holds 23 to 30 MPa that way [1][9].
- Held loads are lower still: gravity alone gives about 2 MPa or less. PLA crept to failure in hours at
  15 MPa [30], so 2 MPa is well clear of that.
- **Link bending is a real share of the sag, but not the largest.** By hand estimate, with the arm stretched
  out level, bending of the two links lowers the camera about 1.7 mm with 2 walls of matte PLA and about
  0.8 mm with 4 walls (walls only, infill ignored). The 0.5° of backlash allowed in one servo [41] moves it
  about 2.6 mm at 0.3 m reach. So more walls and a stiffer filament do steady the camera, but less than the
  servos' own play allows.

### 1.3 Camera mount (`mech/camera_mount.py`)

- **Load case:** the arm drives the far edge of the camera plate into the desk. A wrist servo at stall
  (2.94 N·m) acting over the 68 mm from the wrist axis to that edge gives 43 N. The check uses 50 N, in
  either direction along the lens axis.
- **Before:** the gussets stopped 60 % of the way along the plate. Beyond them the bare 3 mm plate, with the
  lens bore in it, reached 15.2 MPa by the same calculation. The mount prints with its contact face on the bed, so that stress pulls
  the layers apart. Against 12 MPa (the weakest matte PLA sheet [9]) it breaks; against 22 MPa (Bambu PLA
  Matte [1]) the safety factor is 1.4.
- **Now:** the gussets taper over the whole plate length. Peak stress is 4.4 MPa, a safety factor of 2.7 on
  12 MPa and 5.0 on 22 MPa, for 0.9 cm³ (about 1.2 g) more plastic. The script asserts a factor of at least 2.
- **Stiffness is not the limit.** The plate with 60 g on it has its first resonance near 1.9 kHz, far above
  anything the arm does. No material was added for stiffness.
- **Screws:** the same 50 N puts 72 N on each M3 screw when the plate is pushed towards the wrist, and 225 N
  when it is pulled towards the tool tip, because the screws sit only 4.9 mm from the pad edge on that side.
  Under the screw heads that is at most 17 MPa, which PLA carries.
- **Not changed:** the print orientation, the ring seat and the camera standoffs. The new gussets do close in
  more of the two sides under the plate, so the camera's cable has to leave towards the open far edge.
- **Ring light heat:** [shopping-list.md](shopping-list.md) picks a 12 V, 4 W ring with a dimmer. A similar
  bare LED ring "will get hot" if left on for more than a minute, according to its seller [45]. The seat is
  plastic that softens at 52 to 58 °C, so run the ring dimmed. Its inner diameter and thickness are still
  unmeasured; the mount assumes 20 mm and 1.6 mm.

### 1.4 Cable clip (`mech/cable_clip.py`)

- **Before:** the ring was fused to the clamp arm, so only its two jaw tips could bend. A rigid 6 mm cable
  pushed through the mouth strained them 6 to 8 %. PLA yields at about 3 % [16].
- **Now:** the ring stands on a 1.2 mm stem and its whole arc bends. Its wall is 1.6 mm (was 2.0), the mouth
  is 90 % of the cable diameter (was 80 %), the bore is a sliding fit so nothing stays strained once the cable
  is in, and the inside corners have a 0.8 mm radius. That is half the wall, the least one design guide
  allows [36]. Sharp corners are where such parts crack [35], and notched PLA lasted about half as many load
  cycles as smooth PLA [34]. The strain is now 1.9 %.
- **Limit:** 2.0 %, which is 70 % of the 2.9 % yield strain on the Prusament PLA sheet [16]. 70 % is the
  Bayer rule for a snap that is assembled once [35]. No source gives a tested value for printed PLA, so this
  is a design value, not a measurement. A braided bundle squashes, so the real strain is lower.
- **Clamp:** the press fit holds the two arms bent at 0.36 % strain. The grip will relax over time, but it
  starts at 5 to 8 N per arm by hand estimate, far more than a clip and its cable weigh. The inside corners of the clamp are rounded too, so the link now stops 0.8 mm
  short of the back wall.
- **What this costs:** the mouth went from 4.8 to 5.4 mm and the bore from 6.2 to 6.6 mm, so the ring holds
  the cable less tightly than before. The strain check assumes a rigid 6 mm cable, which is the worst case
  for strain but the best case for holding. A soft or thinner bundle may slip out, and nothing checks that.
- The clip prints lying on its profile, so the layers run along every part that bends. Keep it that way.
- A thinner cable strains the ring more. The script stops with a message at 4 mm; raise `SNAP_OPEN` for that.

### 1.5 Design values in `mech/printer.py`

| Name | Value | From |
|---|---|---|
| `Z_TENSILE` | 12 MPa | lowest across-layer strength on a matte PLA sheet: Polymaker Panchroma Matte 12.2 [9]; Bambu PLA Matte is 22 ± 4 [1] |
| `SNAP_STRAIN` | 2.0 % | 70 % [35] of PLA's 2.9 % yield strain [16] |
| `SAFETY` | 2 | strength divided by stress in the part checks |

### 1.6 What was not calculated

The local stress at the servo pockets, the screw bosses and the horn mounts of the 11 official parts. That
needs a finite-element run on the real CAD, and those are the places where people report failures (section 4).
The advice for those parts therefore rests on the published tests, not on a stress number.

## 2. Filaments, ranked

### 2.1 What the printers can run

The 2020 X-Max shipped with two print heads. The one fitted as standard is PTFE-lined and good to 240 °C; the
second is all-metal and good to 300 °C [38][39]. Which one is on the lab's four printers is still unticked in
[printer.md](printer.md). The enclosure is not heated; it reached 59 °C during an ABS print in one review [38].
QIDI says to take the top cover off and open the door for PLA [40].

### 2.2 Strength across layers

Sorted by tensile strength across layers (Z), the direction printed parts break in. "Stock head" means it
prints at or below 240 °C.

| # | Filament | Across layers, MPa | Along layers, MPa | Stiffness, MPa | Softens (0.45 / 1.8 MPa), °C | Nozzle, °C | Stock head? | Src |
|---|---|---|---|---|---|---|---|---|
| 1 | Polymaker PolyLite PETG | 42.8 | 50.8 | 2117 | 78 / 75 | 230 to 260 | no: sheet says all-metal hot end | [12] |
| 2 | Polymaker PolyLite PLA Pro | 36.5 | 49.8 | 2932 | 59 / 58 | 190 to 230 | yes | [10] |
| 3 | eSUN PLA+ | 36.4 | 70.4 | not given | 54 / not given | 210 to 230 | yes | [14] |
| 4 | eSUN PETG-Basic | 35.8 | 68.4 | not given | 74 / not given | 250 | no | [15] |
| 5 | Bambu PETG Basic | 35 ± 6 | 51 | 2780 | 71 / 68 | 230 to 260 | at 235 to 240 | [5] |
| 6 | Polymaker PolyMax PLA (tough) | 32.4 | 41.3 | 2151 | 55 / 52 | 190 to 230 | yes | [11] |
| 7 | Polymaker ASA | 32 | 43.8 | 2379 | 103 / 100 | 230 to 260 | no; closed enclosure | [13] |
| 8 | Bambu PLA Basic | 31 ± 3 | 35 | 2580 | 57 / 54 | 190 to 230 | yes | [2] |
| 9 | Bambu ASA | 31 ± 4 | 37 | 2450 | 100 / 92 | 240 to 270 | no | [7] |
| 10 | Bambu PETG-CF | 29 ± 4 | 35 | 2460 | 74 / 68 | 240 to 270 | no; hardened nozzle | [8] |
| 11 | Bambu ABS | 28 ± 2 | 33 | 2200 | 87 / 84 | 240 to 270 | no | [6] |
| 12 | Bambu PLA-CF | 26 ± 2 | 38 | 2790 | 55 / 54 | 210 to 240 | yes; hardened nozzle | [8] |
| 13 | Elegoo PLA+ | 24 ± 2 | 38 | not given | 56 / not given | 200 to 230 | yes | [17] |
| 13 | Elegoo PLA Matte | 24 ± 3 | 30 | not given | 55 / not given | 190 to 230 | yes | [17] |
| 15 | Bambu PETG HF | 23 ± 4 | 34 | 1810 | 69 / 62 | 230 to 260 | at 235 to 240 | [4] |
| 16 | **Bambu PLA Matte** (the pick in sourcing.md) | 22 ± 4 | 30 | 1960 | 58 / 52 | 190 to 230 | yes | [1] |
| 17 | Bambu PLA Tough+ | 20.9 | 34.9 | 1860 | 61 / 58 | 220 to 250 | yes | [3] |
| 18 | Polymaker Panchroma Matte (was PolyTerra) | 12.2 | 23.2 | 1997 | 58 / 52 | 190 to 230 | yes | [9] |

How to read it:

- **Matte costs strength.** Within Bambu, Matte holds 22 MPa across layers and Basic 31; within Polymaker,
  Panchroma Matte holds 12.2 and PLA Pro 36.5. An independent test of ten colours from one PLA found matt
  black the weakest in tension and near the weakest in layer bond (32 MPa against 41 for natural) [24].
- **eSUN's numbers** use a different standard and are not comparable along the layers (70 MPa is far above
  every other PLA here). The Elegoo values come from product pages that name no test standard.
- **Bambu PLA Basic:** an older V2.0 sheet gives 39 / 35 MPa; the table uses V3.0.
- **Prusament** measures layer bond with its own method, so it cannot be merged into the table: PC Blend 21,
  PETG 18, PLA 17, ASA 11 MPa [16].
- **Real parts are weaker across layers than data-sheet coupons.** Printed hooks standing up held 55 % (PLA),
  46 % (PETG) and 29 % (ASA) of what they held lying down [23]. That is why `Z_TENSILE` is set low.

### 2.3 The other properties

- **Stiffness:** PolyLite PLA Pro (2932 MPa), Bambu PLA-CF (2790) and Bambu PETG Basic (2780) lead; the matte
  PLAs (1960 to 2000) and PETG HF (1810) trail. By section 1.2, going from matte PLA to the stiffest one takes
  about a third off the links' share of the sag.
- **Heat:** ASA 92 to 103 °C, ABS 84 to 87, PETG 62 to 78, every PLA 52 to 61. In oven tests under load, PLA
  gave way at 60 to 65 °C, PETG at 80 to 85, ASA at 110 to 120 [23].
- **Impact** (a crash or a drop): Bambu PLA Tough+ absorbs 25.9 kJ/m² across layers against 13.8 for PLA
  Basic and 6.6 for PLA Matte [1][2][3]. PolyMax PLA was about four times tougher than standard PLA in an
  independent test, but less stiff and weaker in tension [25].
- **Creep at room temperature:** in 3-hour tests at 10 MPa, PLA stretched most (about 70 µm), then tough PLA
  (34), ABS (27) and a co-polyester of the PETG family (11). At 40 °C: 130, 85, 63 and 60. At 60 °C everything
  but polycarbonate broke [29]. These values were read off a figure.
- **Screw preload:** an M6 bolt clamping printed parts lost 3.3 % of its torque in PLA and 11.5 % in PETG over
  7 days [31]. PLA holds a bolted joint better; PETG holds a steady pull better.

### 2.4 Ranked for this arm

This order is a judgement from the numbers above, not a test result.

1. **PLA+ / "PLA Pro" class** (PolyLite PLA Pro, eSUN PLA+), white or grey. It is what the SO-ARM101 guide
   specifies [42]. It runs on the stock head, it has 1.5 to 3 times the layer bond of matte PLA, and PLA Pro is
   half again as stiff.
2. **Standard PLA** (Bambu PLA Basic or similar). About 85 % of the layer bond of group 1, same process. If
   the PLA already on hand is a plain, non-matte, non-silk PLA, it belongs here and is good enough.
3. **PETG** (Bambu PETG Basic, PolyLite PETG), only for the three parts on the shoulder servo, and only if
   that servo runs hot (section 6). It adds 13 to 20 °C of heat margin and creeps less, but it needs 235 °C
   or more, the top of the stock head's range, and it loses screw preload faster.
4. **Matte PLA** for the camera mount, cable clips, WaveShare plate and anything that carries no load. It
   keeps glare away from the lens ([decisions.md](decisions.md)). For the whole arm it would probably still
   work, since the beam stresses are low, but it leaves the least margin exactly where failures are reported.
5. **ASA / ABS**: only with the all-metal head and the enclosure closed. Nothing in the numbers calls for it.
   A passive enclosure near 50 °C gave ABS 23 MPa across layers against 29 MPa in an actively heated 65 °C
   chamber [26], and our enclosure is passive.
6. **Carbon-fibre filled**: no. They need a hardened nozzle [8], these are shared printers, and they are not
   stronger across layers.

## 3. Print settings, ranked by measured effect

| # | Setting | Use | What the tests found | Src |
|---|---|---|---|---|
| 1 | Nozzle temperature | PLA and PLA+ 220 to 230 °C. PETG 235 to 240 °C on the stock head. | PLA across layers: 20 MPa at 190 °C, 37 at 200, 39 at 210, 40 at 230, 37 at 250. PETG: 18 at 200, 30 at 230, 32 at 245. | [18] |
| 2 | Walls before infill | 4 walls and 15 % infill on load-bearing parts. The X-Max profile default is 2 walls [47]. | At equal weight, 5 walls with 10 % infill was about 22 % stronger than 2 walls with 42 %. Standing hooks: 20 kg with 2 walls, 33 kg with 4. Four walls also halve the links' bending (section 1.2). | [19][20] |
| 3 | Layer height | 0.20 mm or less. Not the 0.28 mm FAST slices for load-bearing parts. | Standing hooks peaked at 0.15 mm; at 0.3 mm they held half. Lying hooks did not care. | [21] |
| 4 | Filament type | Not matte, not silk, for load-bearing parts. | Section 2.2. | [1][2][24] |
| 5 | Line width | 0.5 mm walls from the 0.4 mm nozzle, if you want more. | Standing hooks: 3 walls at 133 % width held 37 kg, against 33 kg for 4 walls at normal width. | [19] |
| 6 | Enclosure | PLA: door open, top cover off. ABS and ASA: closed. | QIDI's own advice. PLA strength did not change in a chamber up to 60 °C, so the reason is jams and soft parts, not strength. | [40][32] |
| 7 | Speed | Leave the profile alone (walls at 30 mm/s). | Layer bond stayed at 34 to 36 MPa until the flow passed what the hot end could melt. Our profile is far below that. | [22][47] |
| 8 | Infill pattern | Profile default. | Grid, hexagonal and gyroid each won one test. No clear winner. | [33] |
| 9 | Drying | Dry PETG and ASA as their sheets say. For PLA it matters less. | One test found no effect of wet PLA, PETG or ASA on strength. | [37] |
| 10 | Annealing | Don't. | Parts changed size by up to 10 %, and layer bond did not improve. | [27] |

The profile's PETG default is 250 °C [47], which is above the stock head's 240 °C. Lower it before any PETG
print on that head.

## 4. Part by part

Reported failures on this arm, all second-hand and without the material named [44]: layer separation on "the
two long arms", screws stripping the print, and the optional printed table clamp breaking along its layers.
A search of the project's GitHub issues found no report of a cracked part.

| Part | Job | Heaviest load | What governs | Print it in |
|---|---|---|---|---|
| Rotation_Pitch | sits on the pan servo, holds the shoulder-lift servo | the whole arm: 1.0 to 1.1 N·m held, 2.94 N·m at stall | heat and creep at the seat of the hardest-working servo; horn screws | group 1 or 2, 4 walls. First part to move to PETG if that servo runs hot. |
| Motor_holder_SO101_Base | clamps the shoulder-lift servo in | a clamp force held for life, on the warmest servo | creep and heat | same filament as Rotation_Pitch |
| Upper_arm | shoulder to elbow, holds the elbow servo | 1.0 to 1.1 N·m held at the shoulder end; at most 4.5 MPa at stall | layer bond at the servo pocket and screw bosses | group 1 or 2, 4 walls, flat as on the official plate. PETG together with Rotation_Pitch. |
| Under_arm | elbow to wrist, holds the wrist-flex servo | 0.5 to 0.6 N·m held; at most 5.6 MPa at stall | same | group 1 or 2, 4 walls, flat |
| Base | holds the pan servo, clamps to the desk | passes the whole arm's moment into the desk clamps | the clamp ears; an 11 hour print, so a failure costs the most | group 1 or 2, 4 walls |
| Wrist_Roll_Follower | fixed jaw, gripper servo, camera pad | a camera crash: 72 to 225 N on each M3 nut behind a 3.5 mm wall | that wall | group 1 or 2, 4 walls |
| Wrist_Roll_Pitch | on the wrist-flex servo, holds the wrist-roll servo | under 0.2 N·m held | weight, since it sits far out | any PLA, profile walls |
| Base_motor_holder, Motor_holder_SO101_Wrist | keep a servo in place | small, cool servos | nothing critical | any PLA, profile walls |
| Moving_Jaw | gripper jaw, idle on an inspection arm | none | nothing | any PLA |
| WaveShare_Mounting_Plate | holds the driver board | none | nothing | any PLA; matte is fine |
| camera_mount (ours) | camera and ring light on the wrist | 50 N crash: 4.4 MPa across layers | layer bond; heat from the ring light | matte PLA passes. 4 walls, so the plate and gussets print solid, as the check assumes. 0.12 to 0.20 mm layers. |
| cable_clip (ours) | snaps over a link edge and a cable | 1.9 % strain once, 0.36 % held | strain, not stress | matte PLA passes; PETG or a tough PLA if clips crack |
| clearance_coupon (ours) | calibrates fits | none | — | the same filament, temperature and printer as the parts it calibrates |

"Group 1 or 2" refers to section 2.4.

## 5. Screws and inserts

- **Screws straight into plastic strip early.** M3 screws threaded into printed PLA and PETG stripped at about
  1 N·m; heat-set inserts took 3 to 4 N·m [28]. Tighten the servo screws by hand and stop when they seat.
- **Pull-out** is closer: in PLA a direct M3 screw held 142 kg and a good insert 181 kg; a nut in a pocket
  under the load held 166 kg in PETG [28]. The camera mount uses nuts in the wrist's own recesses, the
  strongest of these.
- **Heat-set insert holes** must not print larger than 4.1 mm: for the M3 inserts tested, pull-out strength
  dropped sharply between 4.1 and 4.2 mm, and printed holes came out about 0.25 mm small [28]. The 4.0 mm in
  `mech/printer.py` is on the safe side; confirm it on the coupon's 4.0 mm hole.
- **Recheck the two camera mount screws after the first week.** Plastic under a screw head relaxes [31].

## 6. Still to check

1. Which print head is on the lab printers. It decides whether PETG and ASA are possible at all.
2. The shoulder-lift and elbow servo temperatures after 30 minutes in the usual poses (the servos report it
   over the bus). Above 45 °C, print Rotation_Pitch, Motor_holder_SO101_Base and Upper_arm in PETG. 45 °C is
   my threshold: about 10 °C under where PLA softens.
3. Done: the load-bearing plates are re-sliced with 4 walls; print-day.md has the new times and grams.
4. Measure the real cable bundle, run `mech/cable_clip.py` with that diameter, print one clip and check that
   it holds the bundle. The clip G-code in print-day.md already uses the new shape at the default 6 mm bundle; re-slice if the bundle differs.
5. Print one clearance coupon per printer and per filament before trusting fits.
6. Weigh the camera, ring light and cables, and put the total in `EXTRA_WRIST_KG` in `mech/loads.py`. The
   camera listing says 68 g, which probably includes its 1 m cable [46].
7. Measure the ring light (inner diameter, thickness) and on which side the camera's connector sits; then
   rerun `mech/camera_mount.py`.
8. `HEAT_SET_M3` in `mech/printer.py` is 5.5 mm deep. That suits the 5 mm inserts in shopping-list.md but
   not the 5.7 mm ones in sourcing.md.

## Sources

All opened on 2026-12-05.

**Filament data sheets**

1. Bambu Lab PLA Matte, TDS V3.0: https://store.bblcdn.com/s7/default/5b061f2feeac4ba88f355a33248bbda7/Bambu_PLA_Matte_Technical_Data_Sheet.pdf
2. Bambu Lab PLA Basic, TDS V3.0: https://store.bblcdn.com/s1/default/58b85d0f3db94878854a28fdb8a0006e/Bambu_PLA_Basic_Technical_Data_Sheet.pdf
3. Bambu Lab PLA Tough+, TDS V3.0: https://store.bblcdn.com/s1/default/788ce5d74ab94508a6e3fcfee11159a5/Bambu_PLA_Tough_Technical_Data_Sheet.pdf
4. Bambu Lab PETG HF, TDS V1.0: https://store.bblcdn.com/3a230e260a3a47c2b0db0156e07eef91.pdf
5. Bambu Lab PETG Basic, TDS V3.0: https://store.bblcdn.com/s1/default/cb94589bf7994fdcbfa833badefae9cd/Bambu_PETG_Basic_Technical_Data_Sheet.pdf
6. Bambu Lab ABS, TDS V3.0: https://store.bblcdn.com/s7/default/23b4cf2b83d5470bb96d19970b5f3ae8/Bambu_ABS_Technical_Data_Sheet_V3.pdf
7. Bambu Lab ASA, TDS V3.0: https://wiki.bambulab.com/filament-acc/abs-asa-pc/6eaf4c432d1d4014a1975e55a55ed00b.pdf
8. Bambu Lab PLA-CF: https://store.bblcdn.eu/s8/default/aefa8303ad8d40248b0d86dfdad46518/Bambu_PLA-CF_Technical_Data_Sheet_V3.pdf ; PETG-CF: https://store.bblcdn.com/626e4f424bf345ae965ad0ddfcaf2459.pdf ; hardened nozzle: https://wiki.bambulab.com/en/filament/pla
9. Polymaker PolyTerra PLA (now Panchroma Matte), TDS V6.0: https://polymaker.com/wp-content/uploads/TDS_PolyTerra_PLA_V6.0_2026-06-08_EN.pdf
10. Polymaker PolyLite PLA Pro, TDS: https://cdn.shopify.com/s/files/1/0548/7299/7945/files/Polylite_PLA_Pro_TDS_EN_V5.4.pdf
11. Polymaker PolyMax PLA, TDS: https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyMax_PLA_TDS_EN_V5.4.pdf
12. Polymaker PolyLite PETG, TDS V6.0: https://polymaker.com/wp-content/uploads/TDS_Polymaker_PolyLite-PETG_V6.0_2026-06-09_EN.pdf
13. Polymaker ASA, TDS: https://cdn.shopify.com/s/files/1/0548/7299/7945/files/PolyLite_ASA_TDS_EN_V5.4.pdf
14. eSUN PLA+, TDS February 2026: https://www.esun3d.com/media/esun/catalog/certification/product/PLA/PLA_-TDS-en.pdf
15. eSUN PETG-Basic, TDS: https://www.esun3d.com/media/esun/catalog/certification/product/PETG-Basic/PETG_Basic_TDS.pdf
16. Prusament PLA: https://www.prusa3d.com/file/808277/prusament-pla-technical-data-sheet.pdf ; PETG: https://www.prusa3d.com/file/2765253/prusament-petg-technical-data-sheet.pdf ; ASA: https://storage.googleapis.com/prusa3d-content-prod-14e8-wordpress-prusament-prod/2024/05/bc8551ef-tds_prusament-asa_2024_en.pdf ; PC Blend: https://www.prusa3d.com/file/690443/technical-data-sheet-prusament_pcblend.pdf
17. Elegoo PLA Matte: https://us.elegoo.com/products/pla-matte-filament-1-75mm-colored-1kg ; PLA+: https://us.elegoo.com/products/elegoo-pla-plus-3d-printer-filament-1-75mm-colored-1kg

**Published tests**

18. CNC Kitchen, extrusion temperature and layer adhesion (2020): https://www.cnckitchen.com/blog/the-influence-of-extrusion-temperature-on-layer-adhesion
19. CNC Kitchen, extrusion width (2019): https://www.cnckitchen.com/blog/the-effect-of-extrusion-width-on-strength-and-quality-of-3d-prints
20. 3ders on CNC Kitchen's walls-against-infill test (2019): https://www.3ders.org/articles/20190208-stefan-at-cnc-kitchen-experimenting-with-smart-infill-for-stronger-3d-prints.html
21. CNC Kitchen, layer height (2019): https://www.cnckitchen.com/blog/the-influence-of-layer-height-on-the-strength-of-fdm-3d-prints
22. CNC Kitchen, flow rate and layer strength (2023): https://www.cnckitchen.com/blog/cht-high-flow-nozzle-for-the-bambulab-x1-amp-p1p
23. CNC Kitchen, PLA against PETG against ASA (2020): https://www.cnckitchen.com/blog/comparing-pla-petg-amp-asa-feat-prusament
24. CNC Kitchen, PLA colours (2023): https://www.cnckitchen.com/blog/how-the-color-of-pla-filament-influences-3d-printed-part-strength
25. CNC Kitchen, PLA against PLA+ (2020): https://www.cnckitchen.com/blog/the-difference-of-pla-and-pla-tested-feat-polymaker
26. CNC Kitchen, heated chamber, ABS on a QIDI X-Max 3 (2023): https://www.cnckitchen.com/blog/does-a-heated-chamber-make-your-3d-prints-stronger
27. CNC Kitchen, annealing PLA (2019): https://www.cnckitchen.com/blog/better-performing-3d-prints-with-annealing-but-part-1-pla
28. CNC Kitchen, threaded inserts in PLA (2019): https://www.cnckitchen.com/blog/threaded-inserts-for-3d-prints-cheap-vs-expensive ; inserts, Helicoils and nuts in PETG (2020): https://www.cnckitchen.com/blog/helicoils-threaded-insets-and-embedded-nuts-in-3d-prints-strength-amp-strength-assessment ; insert hole size (2026): https://www.cnckitchen.com/blog/are-our-heat-set-insert-datasheets-wrong
29. Dogan, creep of printed PLA, tough PLA, ABS, CPE and PC, SV-JME (2022): https://www.sv-jme.eu/?ns_articles_pdf=%2Fns_articles%2Ffiles%2Fojs30%2F191%2F63073da9a438a.pdf&id=6869
30. Waseem et al., creep of printed PLA, Polymers (2020): https://pmc.ncbi.nlm.nih.gov/articles/PMC7764475/
31. Amza et al., creep and bolt preload in printed PLA and PETG, Polymers (2021): https://pmc.ncbi.nlm.nih.gov/articles/PMC8659210/
32. Chamber temperature and PLA strength, JAMT (2026): https://jamt.utem.edu.my/jamt/article/download/7087/4123
33. Infill pattern: https://pmc.ncbi.nlm.nih.gov/articles/PMC12788003/ ; https://pmc.ncbi.nlm.nih.gov/articles/PMC9331637/ ; https://www.cartesiancreations.com.au/gyroid-infill-tests/
34. Seifollahi and Kabir, notches in printed PLA, Polymers (2025): https://pmc.ncbi.nlm.nih.gov/articles/PMC12787623/ (a 2 mm hole cost 8 % of static strength; notched samples lasted about half as many fatigue cycles)
35. Bayer, "Snap-Fit Joints for Plastics": https://cdn.sparkfun.com/assets/home_page_posts/1/4/1/0/Plastic_Snap_fit_design.pdf
36. Hubs, snap-fit joints for 3D printing: https://www.hubs.com/knowledge-base/how-design-snap-fit-joints-3d-printing/
37. Tom's 3D, wet filament (2021): https://toms3d.org/2021/11/23/how-bad-is-wet-filament-really/

**Printer and hardware**

38. 3DPrintBeginner, QIDI X-Max review: https://3dprintbeginner.com/qidi-x-max-review/
39. 3DPrinterly: https://3dprinterly.com/qidi-tech-x-max-review/ ; the3dprinterbee: https://the3dprinterbee.com/qidi-tech-x-max-review-test/
40. QIDI X-Max user manual (third-party copy): https://www.manualslib.com/guide/4249050/qidi-x-max-3d-printer-user-manual.html ; QIDI wiki, printing with the door open: https://wiki.qidi3d.com/en/software/qidi-studio/expand/print-with-door-open
41. Feetech STS3215 data sheets, 12 V C018: https://akizukidenshi.com/goodsaffix/STS3215-C018.pdf ; 7.4 V C001: https://files.seeedstudio.com/products/Feetech/108090023_STS3215-C001_Datasheet.pdf
42. SO-ARM100 README, "Printing the Parts": https://github.com/TheRobotStudio/SO-ARM100/blob/main/README.md
43. SO-ARM100 issue 134, bench test of the 12 V STS3215: https://github.com/TheRobotStudio/SO-ARM100/issues/134
44. DC Additive Pros, SO-101 printed parts material guide (a print shop's blog quoting user reports from Printables and MakerWorld, which were not opened): https://dcadditivepros.com/blogs/news/so-101-printed-parts-material-guide
45. Adafruit 5137 LED ring, product page: https://www.adafruit.com/product/5137
46. innomaker IMX298 camera listing: https://www.amazon.com/dp/B0G2VZP6SL
47. OrcaSlicer v2.5.3 Qidi profiles (`0.20mm Standard @Qidi XMax`, `fdm_filament_pla`, `fdm_filament_pet`): https://github.com/SoftFever/OrcaSlicer/tree/v2.5.3/resources/profiles/Qidi
