# Strength: loads, part shapes, filament and print settings

Written 2026-12-05. Sections 1 and 4 to 6 were redone on 2026-12-06 for the arm with four servos and no claw
([parts-needed.md](parts-needed.md)). **Nothing here has been measured on our printers or on a built arm yet.** The loads are
calculated (`mech/loads.py` and the checks inside the part scripts). The material numbers come from data
sheets and published tests, listed under [Sources](#sources) and cited as [n]. Data sheets from different
makers use different specimens and print settings, so trust a comparison within one maker more than one
across makers.

## Short version

- **The arm is not strength-limited as a set of beams.** With a servo stalled against them, the two long links
  see about 6 MPa at most, even counting only two walls of plastic. The weakest filament compared here holds
  12 MPa across its layers and 23 MPa along them.
- **What does limit it:** the bond between layers at servo pockets and screw bosses (the failures people
  report on this arm) and screws stripping the plastic. Heat from the shoulder servo was a worry on the
  six-servo arm; with the lighter end it is estimated at 36 °C.
- **Every loaded part and component has a number now** (sections 1.1, 1.3, 1.7 and 1.8); section 1.6 lists
  what has none. The hardest-working servo holds 57 % of its rated load. With a servo stalled against it,
  every printed part that was checked keeps a safety factor of 2 or more. The lowest are in the
  camera head: its horn screws tearing out (2.1) and its neck (2.2). **Two things can take the head under 2**
  (section 1.3): horn screws that have worked loose, so that only two of the four carry the torque (1.2 on
  the head, 1.7 on Rotation_Pitch), and a head that does not fit its horns exactly (1.3 even with a perfect
  print, since the screws pull each side wall in by 0.05 mm). Neither breaks anything at stall. Limiting the
  wrist-tilt servo to half its torque, which it never needs, helps with both but does not bring every case
  back to 2 (section 6, item 13). **So the head is not yet shown to hold a factor of 2 once its fit is counted:
  the fit on the horns is to be redesigned before the head's final print.** The bought
  parts (screws, driver board, cables, power supply, ring light, clamps) are each checked against their own
  limit.
- **Filament:** print the load-bearing arm parts in a PLA+ or a standard PLA, not a matte PLA. The matte
  PLA sheets give 12 to 24 MPa across layers; the better standard PLA and PLA+ sheets give 31 to 37. Matte
  PLA is fine for the camera head and covers; our own parts are shaped to pass on its numbers.
- **Settings:** 220 °C nozzle, 0.20 mm layers, 4 walls on the load-bearing parts, door open and top cover
  off for PLA. The slices in [print-day.md](print-day.md) use all of these (re-sliced 2026-12-05 with 4 walls).
  Two of its plates must be sliced again for the camera arm (section 6, item 9), and the camera head prints
  with 100 % infill.
  The 0.28 mm FAST slices were dropped because they trade away layer bond.
- **The end of the arm is a new part.** The claw, its two servos and three printed parts are gone. One
  printed camera head holds the camera and the ring light on the wrist-tilt servo (section 1.3).
- **The ring light must run at a tenth of its power.** At its full 4.8 W it would soften the plastic it sits
  on. A 100 ohm resistor in series keeps it under 0.36 W (section 1.8).

## 1. Loads

### 1.1 What each servo has to hold

`python mech/loads.py` builds the four-servo arm of `mech/assembly.py`, gives every part its weight, and finds
the torque each servo must hold against gravity over the whole joint range in 10° steps, end stops included.

Weights used: the printed parts as sliced with 4 walls ([print-day.md](print-day.md)); the head printed solid
(30 g); each servo 64 g (55 g on the data sheet [41] plus an estimated 9 g for its two horns and screws); the
camera 20 g, the ring light 8 g and the cable 35 g per metre, all three estimates until the parts are weighed.
The moving part of the arm weighs 463 g and the whole arm 680 g with its driver board. The head with camera,
light and its share of the cable weighs 61 g.

| Joint | Worst pose, N·m | `home` | `rest` | `look-down` |
|---|---|---|---|---|
| shoulder_lift | 0.56 | 0.29 | 0.12 | 0.25 |
| elbow_flex | 0.22 | 0.22 | 0.22 | 0.21 |
| wrist_flex | 0.02 | 0.02 | 0.01 | 0.01 |
| shoulder_pan | 0.00 | 0.00 | 0.00 | 0.00 |

The six-servo arm with its claw was estimated at 0.98 to 1.13 N·m on shoulder_lift, on the official simulation
model's weights. Taking the claw and two servos off the end about halves the load on that servo.

Each servo option against the worst pose. "Rated" is the maker's rated load; the data sheets do not define it
further [41].

| Servo | Stall, N·m | Rated, N·m | Worst hold as a share of rated | of stall | Current | Estimated temperature in a 25 °C room | A move needs | Result |
|---|---|---|---|---|---|---|---|---|
| **C018 at 12 V** | 2.94 | 0.98 | 57 % | 19 % | 0.52 A | 36 °C | 45 % of stall | passes all four checks |
| C001 at 7.4 V | 1.91 | 0.49 | 114 % | 29 % | 0.73 A | 53 °C | 75 % of stall | over its rated load in 13 % of the poses |
| C001 at 6 V | 1.62 | 0.39 | 143 % | 35 % | 0.73 A | 53 °C | 78 % of stall | over its rated load in 27 % of the poses |
| C001 at 5 V, the official supply | not published | | | | | | | cannot be checked |

The four checks: the worst hold is within the rated load; the stall torque is at least twice the worst hold;
the estimated temperature is at most 60 °C, the top of the operating range [41]; and holding plus bringing the
arm and the motor's own rotor to full speed in a quarter of a second (an assumed time) stays under 80 % of stall, where the servo's overload
protection cuts in after 2 seconds [41].

- **The 12 V servo (C018) is the pick.** It is the only option that passes all four checks in every pose.
- **The 7.4 V servo (C001) fails only the rated-load check**, and only with the arm stretched out: it stays
  within its rating in the three saved poses, and in every pose with shoulder_lift between -60° and 40° at
  7.4 V (-40° to 10° at 6 V), on the 10° grid. It is $0.81 cheaper per servo on the shopping list, which does not pay for
  that. On the official 5 V supply no torque figure exists at all: the data sheet has 6 V and 7.4 V columns
  only [41], and the official README says "slightly less" [42].
- **How the temperature is estimated.** Current = torque / torque constant (11 kg·cm per amp for C018, 7.8 for
  C001); heat = current² x winding resistance (1.0 and 2.5 ohm) [41]. Each watt warms the servo 16 °C, on top
  of 7 °C that a powered, unloaded servo sits above the room. Those two numbers are a third party's fit to
  40 hours of temperature readings from ten 12 V servos in a walking robot [49], not a maker's figure. Check:
  a bench test of the 12 V servo holding 15 kg·cm read 48 °C, steady for over an hour [43]; this estimate
  gives 62 °C for that case, so it errs high. By the data sheets' winding resistances the 7.4 V servo makes about five times
  the heat of the 12 V one for the same torque; the 12 V sheet's 1.0 ohm does not agree with its own stall
  current, so take that ratio as rough.
- **Do not count on the servo to save itself from heat.** The data sheet says torque is switched off above
  70 °C [41], but Feetech's own test page describes only an alarm [48], and the bench test saw no cut-off at
  71 °C [50].
- PLA softens under load at 52 to 58 °C on the data sheets [1][2][9], and loaded PLA parts gave way at 60 to
  65 °C in oven tests [23][25]. A 36 °C servo leaves 15 °C or more. PETG softens at 68 to 78 °C [5][12], ASA at
  92 to 103 °C [7][13].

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
  servos' own play allows. (The sag figures were estimated for the heavier six-servo arm; the camera arm
  sags less.)
- **The 4-wall column reads low.** The script takes the shell as a line on the outline. An independent check
  with a rastered 1.6 mm shell gave 3.2 MPa (Upper_arm) and 3.4 MPa (Under_arm), a safety factor of about 7,
  and 5.2 to 5.9 MPa (about 4) near the end of the link if the prong on the driven horn carries the whole
  torque alone. None of this is near the limit.

### 1.3 Camera head (`mech/camera_mount.py`)

One U-shaped part replaces the claw, its two servos and the old camera mount. Its two side walls bolt to the
two horns of the wrist-tilt servo with eight M3x6 screws, the camera sits inside behind a front plate, and the
ring light slides into two rails on the front ([parts-needed.md](parts-needed.md), section 4). It prints
with the U's outline flat on the bed: both side walls and the lens plate stand upright, 45 mm tall, and the
ring's slot opens upwards. So the layers run along both side walls and across the plate.

**Loads.** A servo cannot push harder than its stall torque (2.94 N·m), so every force is that torque over the
lever the push has:

- **71 N across the lens** at the front of the head: the wrist-tilt servo, 41.6 mm from its axis. The same
  71 N is used for a sideways push, which comes from the pan servo and stays under 71 N as long as the
  contact is 41 mm or more from the pan axis.
- **90 N along the lens**: the arm pressing the head onto the desk. `mech/loads.py` tries every pose in which
  the head touches the desk and finds 63 N at most before one of the three lift servos stalls; the wrist-tilt
  servo alone can press the head's far end with 84 N.
- This bounds what the arm does to itself. It does not bound a hand forcing a powered joint: that turns the
  gears backwards, which takes two to three times the stall torque (an estimate from typical gear losses).
  Switch the torque off before moving the arm by hand.

| Load case | Stress, MPa | Direction | Strength used, MPa | Safety factor |
|---|---|---|---|---|
| Stall torque through the neck of one side wall | 10.4 | along the layers | 23 | 2.2 |
| 90 N on the ring, passed to the front plate: back face | 6.4 | along the layers | 23 | 3.6 |
| the same: front of the ring's cradle | 16.4 | compression | 40 | 2.4 |
| 71 N sideways, along the wrist axis | 8.4 | along the layers | 23 | 2.7 |
| 90 N on the far end of the wide part | 4.1 | across the layers | 12 | 3.0 |
| Horn screws pressing on their holes | 17.5 | compression | 40 | 2.3 |
| Horn screws tearing out to the edge | 5.1 | shear at an angle to the layers | 10.5 | 2.1 |
| Ring pushed down into its cradle: contact pressure | 7.5 | compression | 40 | 5.4 |
| the same: the cradle shearing off the plate | 1.8 | shear between layers | 6.9 | 3.9 |
| Ring dragged towards the open end, held by its small screw | 2.1 | shear between layers | 6.9 | 3.3 |

- The script asserts a factor of 2 or more on every row, with every wall counted solid. **Print the head with
  100 % infill**: with 4 walls and sparse infill the 6 mm side walls are hollow in the middle and the neck
  falls to about 1.9. Printed on any other face, the neck's stress runs across the layers and the factor is
  about 1.2.
- The neck case gives the whole torque to one side wall, because only one horn is driven; the other turns
  freely. The section is cut through two screw holes and their counterbores.
- **Horn screws.** The channel for the horn's centre screw runs between the two holes nearest the tip and
  leaves 0.15 mm beside each, as on the official part. That skin does not print, so those two holes are open
  to the channel, and whichever of them pushes towards it has only 1 mm of plastic behind it. The check
  shares the torque between the four screws in proportion to the plastic behind each, like a group of
  springs: the weak screw takes 53 N, its neighbours 134 N. Tear-out is shear on the two planes from a hole to
  the nearest edge; those planes cross the layers at an angle, so the strength is a mix of pulling the layers
  apart and shearing them. Friction is not counted: at the tightening in section 5 it alone carries 1.5 N·m,
  half the stall torque, for as long as the screws stay tight.
  **This sharing is the favourable case.** The holes are 3.4 mm for 3.0 mm screws, so print tolerance decides
  which screws touch first, and the plastic then gives until the others seat. An independent check of the
  unfavourable cases, without friction: with equal shares the weak screw presses with 36 MPa (a factor of
  1.1) and tears out at 1.75; with only two opposite screws touching, bearing is 23 MPa (1.7) and tear-out
  1.2 to 1.9. With the screws tight, friction takes half of the torque first: the two-screw case is then at
  3.5 in bearing and 2.5 in tear-out, and equal shares at 2.3. So a factor of 2 at this joint needs the screws
  kept tight (section 5) or the torque limit of section 6, item 13.
- **In normal use** the wrist-tilt servo holds 0.02 N·m, under 1 % of its stall torque.
- **The neck's shape comes from clearance, not strength.** The forearm's side walls turn about 1.3 mm outside
  the 12 mm round ends of the official part, so the head's necks cannot be wider than that part's. They are
  21 mm wide (the official ears are 24.8) and 6 mm thick (the official ones 3) to make up for it.
  `mech/assembly.py` sweeps the forearm past the head at every wrist angle: 1.3 mm at the closest.
- **The ring's holders.** The ring rests in a round cradle that fills the two lower corners between the rails,
  so a push on its rim spreads over a strip about 12 mm wide. That push also bends the 2 mm cradle wall: about
  8 MPa (a factor of 2.8) for a ring 2.5 mm thick lying against the plate, by an independent check that is
  not in the script. The 1.2 mm lips over its rim only keep an 8 g
  ring in; a pointed hit on one lip can chip it, and the rest still holds the ring.
- **Fit on the horns: the head's weakest point.** The gap between the side walls is the horn distance
  (`HORN_SPAN`, to be measured) plus 0.1 mm, so the screws pull each wall in by 0.05 mm. That bends the neck
  where it is thinnest, through the screw holes: 6.7 MPa for good, and 17.1 MPa with the stall torque on top,
  a factor of 1.3. The same 6.7 MPa adds to the sideways push in the table (8.4 MPa, the same section and
  direction): 15.1 MPa, a factor of 1.5, and the pan servo drives that case. A wall that has to bend 0.1 mm
  carries 13.5 MPa (up to 16.7 by an independent check that counts the wide part of the wall as stiffer), and
  23.8 MPa with the stall torque: a factor of 1.0, no margin. This stress comes from a forced bend, so it relaxes as PLA creeps; the script
  prints it and does not assert it. Three rules follow. Check the fit with a sheet of paper before the screws
  go in ([parts-needed.md](parts-needed.md), section 8). Print the head again if it is off; do not pull a gap
  shut with the screws. And limit this servo to half its torque in software (section 6, item 13): the fitted
  neck is then at 1.9, and at 1.2 in the 0.1 mm case; the sideways case does not change. **Before the final
  print the fit has to be redesigned** so that the screws do not bend the side walls at all, for example with
  one side wall as a separate piece on slotted holes.
- **Screws into plastic.** The eight M3 screws thread into the aluminium horns. The five small pointed screws
  cut their own thread in the plastic; they hold the camera (20 g) and close the ring's slot.
- **Not calculated:** heat from the camera board (about 1 W) into its four bosses.
- **Ring light heat:** section 1.8.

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
- **Not used on this arm.** The clip grips a flat edge 3 to 5 mm thick, and the SO-101 links have none: they
  are solid bars 24 mm thick. Six cable ties hold the cable instead ([parts-needed.md](parts-needed.md),
  section 4). The strain numbers above hold for the ring; the clamp would need a new shape.
- The clip prints lying on its profile, so the layers run along every part that bends. Keep it that way.
- A thinner cable strains the ring more. The script stops with a message at 4 mm; raise `SNAP_OPEN` for that.

### 1.5 Design values in `mech/printer.py`

| Name | Value | From |
|---|---|---|
| `Z_TENSILE` | 12 MPa | lowest across-layer strength on a matte PLA sheet: Polymaker Panchroma Matte 12.2 [9]; Bambu PLA Matte is 22 ± 4 [1] |
| `XY_TENSILE` | 23 MPa | along-layer strength on the same sheet: 23.2 [9] |
| `Z_SHEAR` | 6.9 MPa | shear between layers, taken as `Z_TENSILE` / √3. No data sheet gives it; a pin test on another PLA measured 46 MPa [51] |
| `BEARING` | 40 MPa | pressure under a screw shank, a screw head or a clamp pad. PLA under washers held 40.9 MPa for 7 days and lost about 3 % of the bolt's torque [31]; pins tore out of flat-printed PLA at 107 MPa [52] |
| `SNAP_STRAIN` | 2.0 % | 70 % [35] of PLA's 2.9 % yield strain [16] |
| `E_STIFF` | 2932 MPa | bending modulus of the stiffest filament in section 2 (PolyLite PLA Pro [10]); used where a part is bent a set distance |
| `SAFETY` | 2 | strength divided by stress in the part checks |

### 1.6 What was not calculated

- Stress at the rounded corners and inside the ribs of the 8 official parts. That needs a finite-element run
  on the real CAD. Section 1.7 treats the places where people report failures as simple shapes instead.
- The servo's own gears, shafts and case screws. The maker gives no limit on side load.
- How PLA creeps under the screw heads over months.
- **How each servo case is held in its printed pocket.** Each servo is fixed by four small screws (six at the
  base) and sits in thin walls that enclose only part of its case. Which of them carries the joint's torque
  cannot be read from the meshes. A rough bound that puts all of it on one 3 mm holder wall in bending comes
  out near or under a factor of 1; with the screws sharing, far above. The official arm, built many times
  over, is the evidence here, not a calculation.
- **The pan servo stalled against something close to the pan axis.** A contact 30 mm from that axis means
  98 N sideways on the upper arm, which bends the two arms of Rotation_Pitch. A rough estimate puts their
  safety factor between 0.9 and 2.3, depending on how hollow the part prints. Keep things away from the foot
  of the arm.
- **Cables flexing at the joints**, the pull on the camera's USB socket, the horn's spline (a rough estimate
  gives a factor of about 5) and the driver board's standoffs under the push of a plug.
- **Loads from outside the arm:** a hand forcing a powered joint, or the arm dropping onto the desk when the
  power goes.
- **Heat from the camera board** into the head (section 1.3).

### 1.7 Where the printed parts meet the servos

Each place is checked at the stall torque of the servo that loads it (2.94 N·m, the 12 V servo). Sizes are
measured on the official STEP files.

| Place | How it is loaded | Stress, MPa | Strength used, MPa | Safety factor |
|---|---|---|---|---|
| Horn screws in Rotation_Pitch, Upper_arm and Under_arm, pressing on their holes | four screws on a 7 mm radius [53] share the torque in proportion to the plastic behind each: 3.5 mm, but 1.5 mm (Rotation_Pitch) or 2.0 mm (the links) where the slot for the horn's centre screw runs. With equal shares instead, the slot-side screw of Rotation_Pitch presses with 23 MPa (1.7). Friction of the tight joint is counted in neither. | 14.0 (Rotation_Pitch), 12.7 (links) | 40 | 2.9 and 3.1 |
| The same screws tearing out to the edge of the 12 mm round end | shear on the two planes from the hole's front edge to the rim, held to the weakest way the layers could cross them | 2.6 (Rotation_Pitch), 2.4 (links) | 6.9 | 2.6 and 2.9 |
| A servo case in its printed pocket (all four servos) | not calculated: section 1.6 | | | |
| The two long links bending (section 1.2) | 4-wall shell only | 2.3 to 2.8 by the script; 3.2 to 3.4 by a rastered check | 23 | 7 to 10 |
| The camera head (section 1.3) | its lowest row: horn screws tearing out | 5.1 | 10.5 | 2.1 |

- Only the driven horn is given torque, and friction under the screw heads is not counted. Both make the
  numbers err high.
- **Fatigue.** In normal use the highest torque in the arm is 0.56 N·m, 19 % of stall. Scaled to that, the most
  loaded case above is at 9 % of its strength. Flat-printed PLA lasted 2 million load cycles at 10 % [54].
  That test loaded the plastic along its layers, as the head's neck is.

### 1.8 Bought components

From `python mech/loads.py`, for the 12 V servos.

| Component | What it sees | Its limit | Safety factor |
|---|---|---|---|
| M3x6 horn screw, in shear | at most 166 N with the servo stalled (its neighbour carrying nothing) | 1075 N at the thread root for class 4.8 steel, the weakest common grade (the maker names no grade) | 6 |
| Aluminium thread in the horn, 2.1 mm deep in the thinner horn [53] | 275 N of clamp when the screw is tightened to 0.14 N·m [55] | strips at about 1535 N | 5.6 |
| PLA under an M3 screw head | 19 MPa at 0.14 N·m under a 5.5 mm head (the maker gives no head size; a 5.0 mm head gives 26) | 40 MPa; PLA held 40.9 for a week [31] | 2.1 |
| Driver board | 3.5 A for up to 2 s: one servo blocked, three holding, the light | 5 A [56] | 1.4 |
| The board's servo socket | 0.86 A steady: all four holding in the worst pose | 3 A per contact (a seller's figure for that part) | 3.5 |
| First servo cable, which carries all four servos | 0.86 A steady | 2.0 A if its wire is the thinnest the plug is rated for [57]; the maker does not give the wire size | 2.3 |
| Power supply | 3.5 A peak | 4.5 A or more: buy 5 A | 1.4 at 5 A |
| Ring light on the plastic head | at most 0.36 W behind the 100 ohm resistor | 0.41 W keeps it under 50 °C | see below |
| The 100 ohm resistor | at most 0.36 W in use; 1.7 W for as long as the ring or its wires are shorted | 5 W | 3.0 |
| Table clamp, each | 139 N in free motion; up to 377 N if the head is driven onto the desk until a servo stalls | 445 N asked for (100 lb) | 3.2 and 1.2 |
| Base ear under a clamp pad | 445 N: 2.7 MPa on the ear's top (164 mm² of plastic under an 18 mm pad), 4.8 MPa in the ribs that stand on the desk (93 mm²) | 40 MPa | 8 |

- **Currents.** A holding servo draws torque / torque constant plus 30 mA of its own [41]. A blocked servo
  draws its stall current, 2.7 A ± 10 %, until its protection cuts in after 2 seconds [41]. Ratings of contacts and
  wires are for steady current, because they are set by how warm the part gets; the 2-second peak of 3.3 A
  warms a 26 AWG wire by about 6 °C.
- **Two servos blocked at once** (the arm driven into the desk) would ask for 6.2 A for 2 seconds, over
  the board's 5 A. A supply of 4 to 5 A cannot give much more than that. Do not fit a bigger one.
- **Ring light.** It is a 12 V, 4.8 W ring whose sellers say to add a heatsink [58]. On the head it sheds heat
  from its front face to the air (8.0 mW for each °C above the room, taking 10 W/m²K for still air) and
  through the 4 mm plate to the air behind it (3.5 mW/°C): 11.5 mW/°C together. At full power that means far
  over 100 °C. To stay under 50 °C it may take 0.41 W, counting 30 % of the power as leaving as light (an
  assumption). A source of 12 V behind a resistor R can deliver at most 12² / 4R to anything connected to it,
  so 100 ohm caps any ring at 0.36 W and 47 °C at exactly 12 V and 100 ohm. With the supply 5 % high and the
  resistor 5 % low it is 0.42 W and 50 °C, the limit; 56 °C if no heat at all left through the plate. A real ring whose LED strings drop 9 to 11 V takes 10 to 30 mA through it, 0.1 to 0.3 W, and puts
  roughly 80 to 190 lux on a board 190 mm below (at an assumed 80 lumen per watt). That is dimmer than office
  lighting (300 to 500), which is the price of running it on plastic. If the ring or its wires short, the
  resistor carries up to 1.7 W for as long as the power is on, so it is a 5 W part, mounted in free air.
- **Clamps.** In free motion the base feels the arm's weight and the reaction of whichever servo is driving
  the arm, at most its stall torque. Force each of the two clamps must then give, without the safety factor:
  23 N against tipping forwards, 139 N backwards, 30 N to either side, and 133 N to stop the base turning on
  the desk when the pan servo stalls (friction 0.3 [59], turning about the point between the clamps).
  Backwards is the worst because the clamps sit only 11 mm in front of the back edge of the base; with the
  pad 4 mm further back it is 220 N, 4 mm further forward 102 N. **A crash is harder on them:** if the arm
  drives the head onto the desk until a lift servo stalls, the desk pushes back with up to 63 N far in front
  of the base, and holding the base flat takes up to 377 N per clamp (no friction counted; friction on the
  desk adds roughly a quarter, by an independent check). Hence 445 N (100 lb) per clamp: a factor of 3.2 in
  free motion. It holds that crash on a slippery desk (1.2); on a grippy desk the hardest crash can still
  lift the front of the base. The arm then loses its place; nothing breaks. Maker figures: a 40 lb mini trigger clamp gives 178 N, a 100 lb 6-inch one 445 N [60]. A screw
  clamp gives more than either: about 600 N for 1 N·m of hand torque on an 8 mm screw (force = torque /
  (0.2 x screw diameter), the usual rule for dry steel threads). So do not wind it far past snug: the ear's ribs reach a factor of 2 at
  1.8 kN.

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
4. **Matte PLA** for the camera head, WaveShare plate and anything that carries no load. It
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
| Rotation_Pitch | sits on the pan servo, holds the shoulder-lift servo | the whole arm: 0.56 N·m held, 2.94 N·m at stall | horn screws (safety factor 2.6 on tear-out, friction not counted); the seat of the hardest-working servo, estimated at 36 °C | group 1 or 2, 4 walls. Still the first part to move to PETG if that servo runs hot. |
| Motor_holder_SO101_Base | clamps the shoulder-lift servo in | a clamp force held for life | creep | same filament as Rotation_Pitch |
| Upper_arm | shoulder to elbow, holds the elbow servo | 0.56 N·m held at the shoulder end; 2.3 MPa at stall | layer bond at the servo pocket and screw bosses; horn screws (2.9) | group 1 or 2, 4 walls, flat as on the official plate |
| Under_arm | elbow to wrist, holds the wrist-tilt servo | 0.22 N·m held; 2.8 MPa at stall | same | group 1 or 2, 4 walls, flat |
| Base | holds the pan servo, clamps to the desk | the two clamps: 445 N each, 4.8 MPa in the ribs under the ears | the clamp ears, which must print solid; about a 14 hour print at 4 walls, so a failure costs the most | group 1 or 2, 4 walls |
| Base_motor_holder, Motor_holder_SO101_Wrist | keep a servo in place | a share of the joint's torque, not calculated (section 1.6) | unknown | the same filament and 4 walls as the part they sit on |
| WaveShare_Mounting_Plate | holds the driver board | none | nothing | any PLA; matte is fine |
| camera head (ours, `camera_mount.py`) | camera and ring light on the wrist-tilt servo | its servo at stall: 10.4 MPa in the neck | horn screws (2.1) and the neck (2.2); the fit on the horns; heat from the ring light | matte PLA passes. **100 % infill**, 0.20 mm layers, no supports, lying as `mech/out/camera_mount_print.stl` lies: the U's outline on the bed, side walls and lens plate upright, 45 mm tall. |
| cable_clip (ours) | snaps over a link edge and a cable | 1.9 % strain once, 0.36 % held | strain, not stress | not used on this arm (section 1.4) |
| clearance_coupon (ours) | calibrates fits | none | — | the same filament, temperature and printer as the parts it calibrates |
| Wrist_Roll_Pitch, Wrist_Roll_Follower, Moving_Jaw | were the wrist roll and the claw | — | — | **not printed any more** |

"Group 1 or 2" refers to section 2.4.

## 5. Screws and inserts

- **Screws straight into plastic strip early.** M3 screws threaded into printed PLA and PETG stripped at about
  1 N·m; heat-set inserts took 3 to 4 N·m [28]. Tighten the servo screws by hand and stop when they seat. The 23 small
  pointed screws (servo cases, camera, ring) all cut into PLA; a rough estimate puts their stripping torque
  at 0.2 to 0.5 N·m, which a firm hand reaches.
- **Pull-out** is closer: in PLA a direct M3 screw held 142 kg and a good insert 181 kg; a nut in a pocket
  under the load held 166 kg in PETG [28]. The camera head needs none of these: its eight M3 screws thread
  into the aluminium horns.
- **Tighten the M3 horn screws to about 0.14 N·m**: fingertips on a thin precision screwdriver (30 N on a
  9 mm handle), not a full-size handle in the fist. That puts 19 MPa under the screw head, a factor of 2 on
  the 40 MPa design value (section 1.8). Much harder crushes the plastic or strips the horn's thread.
- **Heat-set insert holes** (for later projects; this arm uses none) must not print larger than 4.1 mm: for the M3 inserts tested, pull-out strength
  dropped sharply between 4.1 and 4.2 mm, and printed holes came out about 0.25 mm small [28]. The 4.0 mm in
  `mech/printer.py` is on the safe side; confirm it on the coupon's 4.0 mm hole.
- **Recheck all 32 horn screws after the first week**, the head's and Rotation_Pitch's first. Plastic under a
  screw head relaxes [31], and friction in these joints is the reserve the checks do not count.

## 6. Still to check

1. Which print head is on the lab printers. It decides whether PETG and ASA are possible at all.
2. The shoulder-lift and elbow servo temperatures after 30 minutes in the usual poses (the servos report it
   over the bus). The estimate is 36 °C at worst (section 1.1). Above 45 °C, print Rotation_Pitch,
   Motor_holder_SO101_Base and Upper_arm in PETG. 45 °C is my threshold: about 10 °C under where PLA softens.
3. Done: the load-bearing plates are re-sliced with 4 walls; print-day.md has the new times and grams. Two of
   them need slicing again for the camera arm (item 9).
4. Give the cable clip a clamp that fits the SO-101 links: it has no edge to grip on them (section 1.4), so do
   not print it as it is. Then measure the real cable bundle, run `mech/cable_clip.py` with that diameter,
   print one clip and check that it holds the bundle.
5. Print one clearance coupon per printer and per filament before trusting fits.
6. Weigh the camera and the ring light and put the grams in `MASS_G` in `mech/loads.py`; weigh 1 m of the
   cable bundle for `CABLE_G_PER_M`.
7. Measure the camera, the ring light and the distance across the two horns of servo 4
   ([parts-needed.md](parts-needed.md), section 8); then rerun `mech/camera_mount.py` and `mech/assembly.py`.
8. `HEAT_SET_M3` in `mech/printer.py` is unused: no part of the camera arm takes an insert.
9. Slice the plates again: three parts are gone and the camera head is new ([print-day.md](print-day.md)).
   The head gets its own slice: `mech/out/camera_mount_print.stl`, 100 % infill.
10. The ring light behind its 100 ohm resistor: after 30 minutes it should be warm, not hot, and the picture
    bright enough. Both are calculated, not measured (section 1.8).
11. After printing the head, check its fit on the horns with a sheet of paper before screwing it on
    ([parts-needed.md](parts-needed.md), section 8).
12. The camera board's temperature at its four bosses after 30 minutes of streaming (section 1.3).
13. **Set the wrist-tilt servo's torque limit to half** when `arm_mcp` is redone for four joints. It holds
    0.02 N·m, so it loses nothing, and every stall load on the head halves. The head's fit on the horns and its
    horn screws need this for a factor of 2 in their unfavourable cases (section 1.3).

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

**Added 2026-12-06 for the camera arm**

48. Feetech's own STS3215 test page (protection behaviour): https://www.feetechrc.com/2020-05-13_56655.html
49. Fit of servo heating to 40 hours of readings on a 12 V walking robot (third party): https://github.com/tomwhipple/biped-robot/blob/main/docs/design-v6/2026-11-25-servo-thermal.md
50. Robonine, bench tests of the 12 V STS3215 (the tests that [43] sums up): https://robonine.com/testing-of-feetech-sts3215-servomotor-backlash-repeatability-and-torque/
51. Shear test of printed PLA pins across their layers, Polymers (2022): https://pmc.ncbi.nlm.nih.gov/articles/PMC8747663/
52. Pin-bearing strength of printed PLA (ASTM D5961): https://pmc.ncbi.nlm.nih.gov/articles/PMC10097255/
53. Feetech horn drawing (four M3 holes on a 14 mm circle; flange 2.5 and 2.1 mm): https://www.feetechrc.com/Data/feetechrc/upload/image/20240428/6384991407529170385921862.png
54. Ezeh and Susmel, fatigue of printed PLA, Int J Fatigue (2019): https://eprints.whiterose.ac.uk/id/eprint/146276/1/3D-printed%20PLA_plain%20Fatigue_IJFatigue.pdf
55. Bossard, preload and tightening torque tables (VDI 2230): https://assets.eu.ctfassets.net/0vp0u5uh75zd/3S40LEUM235Qk3rJk2phR1/c715f9f45232756c12b59aa681c7fede/060_074_Preload_tightening_torques_Fastening_EN_01_2025.pdf
56. Waveshare Bus Servo Adapter (A), FAQ: https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ
57. Molex Mini-SPOX, the servo plug family: https://www.molex.com/content/dam/molex/molex-dot-com/en_us/pdf/datasheets/987651-8703.pdf
58. The 40 mm COB ring at a distributor (12 V, 400 mA at most, heatsink required): https://kamami.pl/en/led-rings/1185820-led-ring-type-cob-cold-white-40mm-5906623400775.html
59. Friction: printed PLA on steel, 0.30: https://tribology.rs/journals/2024/2024-1/9-1546.pdf ; wood on hard smooth surfaces, 0.3 to 0.5: https://research.fs.usda.gov/download/treesearch/62243.pdf
60. Bessey trigger clamps, maker's force figures: https://besseytools.com/getmedia/88405ae5-d85a-4b19-82a7-cf8615fe8534/BESSEY_EHK-Trigger-clamp_EN.pdf.aspx
