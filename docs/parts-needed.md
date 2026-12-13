# Board-camera arm engineering reference

> **The current build uses an iPhone 14 Plus in a case.** Use the [phone shopping list](shopping-list.md)
> for purchases and its preliminary load estimate. The camera head, light, cabling and load checks below
> describe the earlier design. The phone holder needs its own fit and load checks.

Rewritten 2026-12-06 for the arm with **four servos and no claw**. The arm now carries a camera and a ring
light and nothing else. This is the engineering list: what the design needs, the numbers each part must meet
to fit and to be strong enough, where it sits and what holds it. The December 12 estimate for the previous
board-camera design (section 2, rows 1–12) was **$160.94**
with economy shipping to the US, before tax and tools. Section 3 compares it with the old list.

**Nothing has been bought, printed or measured yet.** The numbers come from three scripts that check
themselves: `mech/camera_mount.py` (the printed head), `mech/assembly.py` (the whole arm put together) and
`mech/loads.py` (weights and strength; explained in [strength.md](strength.md)).

![The assembled arm with numbered parts](img/assembly.png)

Numbers 1 to 10 are in the picture. To redraw it: `python mech/assembly.py`, then copy
`mech/out/assembly.png` and `assembly_lens.png` to `docs/img/`.

## 1. What changed

| | Six-servo arm (before) | This arm |
|---|---|---|
| Servos | 6 | **4**: turn the arm (shoulder_pan), lift it (shoulder_lift), elbow (elbow_flex), tilt the camera (wrist_flex) |
| At the end of the arm | wrist-roll servo, claw servo, two jaws, a camera mount on the side | one printed **camera head** on the wrist-tilt servo |
| Printed parts | 11 official parts and the camera mount | 8 official parts and the camera head. The updated slices use about 375 g of PLA including one coupon (section 7). |
| Weight at the end of the arm | two servos, three printed parts, camera | 61 g: head 30 g, camera 20 g, ring light 8 g, cable 4 g (camera and light are estimates until weighed) |
| Hardest-working servo (shoulder_lift) holds at most | 0.98 to 1.13 N·m, estimated on the official simulation model's weights | **0.56 N·m**, on the weights as sliced: 57 % of that servo's rated load |

What is lost:

- **The claw.** The arm cannot pick anything up.
- **Wrist roll.** The lens looked along the roll axis, so that servo only turned the picture, which software
  does for free. The lens still tilts from straight down to straight ahead anywhere the arm reaches. It cannot
  lean sideways.
- To get roll back later: one more servo, the official Wrist_Roll_Pitch part, and a new head for that servo's
  single horn. Not designed.

## 2. What to buy

Every row gives the numbers a part must meet. A cheaper part that meets them is as good as the one named.

| # | Part | Qty | It must be | Why (from the checks) | Check when it arrives |
|---|---|---|---|---|---|
| 1 | Feetech STS3215 servo, **C018** | 4 | 12 V, 30 kg·cm, 1/345 gear. All four the same. Sold with 2 metal horns, 18 screws and a 3-pin cable each [3][4]. | The hardest joint holds 0.56 N·m: 57 % of this servo's rated load and 19 % of its stall torque, at about 36 °C. The 7.4 V servo (C001) would run at 114 % of its rated load in stretched-out poses (143 % at 6 V), has no published torque at the official 5 V, and is only $0.81 cheaper each on the current list. | Each box: 2 horns, 9 M3x6 machine screws, 8 small pointed screws, 1 larger pointed screw, 1 cable. The arm needs every one of the 36 M3x6. |
| 2 | Waveshare Bus Servo Adapter (A) | 1 | This board: the official printed plate has its hole pattern (37 x 28 mm) [5]. | Its limit is 5 A; the arm's 2-second peak is 3.5 A. | Four brass standoffs on its corners (Waveshare's parts list has them, M2.5 x 6.5 [5]). The plate's holes are 5.0 mm, which suits pressing those standoffs in, but no guide says how the board is fixed. If they do not hold: 4 M2.5 x 10 screws with nuts and washers. Both jumpers on **B** (USB) [1]. |
| 3 | Table clamp | 2 | Clamping force **445 N (100 lb) or more** each. Reach (throat) 30 mm or more. Opens to the desk's thickness plus 20 mm. The jaw that sits on the ear, pad included, stands no more than 50 mm above it. Either a screw clamp (C-clamp, G-clamp) with a screw 8 mm thick or more, or a one-hand trigger clamp that its maker rates at 100 lb or more. Whichever is cheaper. | In free motion each clamp must hold 139 N: a servo driving the arm at full torque tips the base backwards. With a factor of 2 that is about 280 N, and strength asks for no more. The rest keeps the arm in its place in a crash. If the arm drives its head onto the desk until a servo stalls, holding the base flat takes 377 N per clamp on a slippery desk and about a quarter more on a grippy one. Past the clamp's force the front of the base lifts and the arm loses its place; nothing breaks. A 40 lb mini clamp (178 N) fails in free motion; a 75 lb one (334 N) passes that and gives way in a hard crash; a 100 lb 6-inch trigger clamp gives 445 N [11]. A screw clamp needs no rating: 1 N·m of hand torque on an 8 mm screw presses with about 600 N (force = torque / (0.2 x screw diameter)). | Read force, reach and opening off the listing. Put the pad on the rear of the ear with its front edge no more than 33 mm in front of the desk's back edge: further forward the turning shoulder touches it, further back the clamp needs more force. Tighten a screw clamp until the base cannot be shifted by hand and stop: the ear's ribs are good for about 1.8 kN. |
| 4 | USB camera on a 32 x 32 mm board | 1 | Four holes on a 28 mm square. A small phone-style lens with autofocus, 15 mm across or less. **Not** a screw-in M12 lens: its 18 mm holder does not fit. Works as a standard USB camera (UVC) with MJPEG. Cable 0.8 m or longer ending in a USB-A plug, socket at one edge of the board. Field of view 84° or less across the diagonal (the head is drawn for 78°): a wider lens sees the head's own rim. 5 megapixels or more for print 1 mm tall and up, 8 comfortable, 16 only if print 0.5 mm tall must be read (below). What counts is the frame the camera sends over USB as MJPEG, not the sensor's megapixels: read the listing's resolution table (2592 pixels across or more). A cable with fine stranded wires, since it bends at two joints. | The head is drawn for this board (section 8). Resolution decides how small a marking the arm can read. | Hole spacing, board thickness, lens width, how far the socket and parts stick out behind the board, closest focus distance (the maker does not give it [6]), weight. |
| 5 | LED ring light, 12 V | 1 | 40 mm outside, 24 mm hole, 2.0 to 2.5 mm thick, white, on an aluminium board (sold as "COB angel eye 40 mm") [9]. One sold with its two wires already fitted saves soldering. | The head's rails are drawn for these sizes. | Outside, hole and thickness with calipers; then section 8. |
| 6 | Resistor | 1 | **100 ohm, 5 W**, 5 % or better, wire-wound or cement, with wire leads | At its full 4.8 W the ring would run far above 100 °C on the plastic head, and PLA softens from about 55 °C. In series with the ring this resistor keeps any ring under 0.36 W, and the head then stays under about 47 °C (50 °C if the supply and the resistor are both 5 % off). A real ring takes 0.1 to 0.3 W through it and puts roughly 80 to 190 lux on a board 190 mm below: dimmer than office lighting, but steady, with no flicker bands in the picture [10]. It replaces the dimmer. If the ring or its wires short, the resistor itself carries 1.7 W for as long as the power is on, hence 5 W. | After 30 minutes the ring should be warm, not hot. If the picture is too dark, 82 ohm gives more light, but the heat check does not cover it (a ring could then take 0.44 W): keep it only if the ring measures under 50 °C. The resistor hangs in free air at the driver board, not against plastic and not under tape. |
| 7 | Power supply | 1 | **12 V DC, 5 A** (4.5 A or more), regulated, 5.5 x 2.1 mm plug with the centre positive, with a safety mark (UL or ETL). | One servo blocked while the other three hold, plus the light and the board: up to 3.5 A for 2 seconds, counting the 10 % spread the data sheet gives on stall current. 4.5 A leaves 20 % spare. Not above 5 A, the board's limit. | Centre pin positive, with a multimeter, before plugging it into the board. |
| 8 | Thin two-core wire, **stranded** | 1 m | 26 AWG or thicker, fine strands. Not solid-core: it bends at two joints every time the arm moves, and a solid wire breaks there after a few thousand swings. | Feeds the ring light along the arm: 0.12 A at the most. | — |
| 9 | Cable tie | 6 | 2.5 mm wide, 150 mm long | Four go round the arm's fork tines (96 to 103 mm round), two through the head's slots (4 x 2 mm). | — |
| 10 | USB-C cable that carries data | 1 | USB-C on the board's end, the computer's port on the other. As long as the base is from the computer, plus 0.3 m. | Driver board to the computer. | — |
| 11 | USB extension, A socket to the plug the computer takes | 1 | As long as the base is from the computer, plus 0.3 m | The camera's own 1 m cable is used whole; 0.74 m of it runs along the arm, so about 0.25 m is left past the base. | — |
| 12 | M3x6 pan-head machine screw | 10 | Steel, head 5.0 to 5.6 mm across (a standard pan head or socket head) | Spares. The four servo boxes hold exactly the 36 the arm uses, so one lost or stripped screw would stop the build. | — |
| 13 | Power strip or in-line switch | 1 | With a switch. Only if the desk has none already. | It is the arm's off switch (section 5). | — |

**How small a marking each camera class can read.** The picture's long side is 1.3 times the lens's height
above the board (65.8° across [6]). Letter height in pixels for print 0.5 mm tall (an assumed size for small
chip markings; for 1 mm print, double every number). Reading software needs 8 pixels as a bare minimum and
20 to 30 to be reliable [8].

| Sensor (pixels across) | From 100 mm, a common closest focus [7] | From 189 mm, the `look-down` pose |
|---|---|---|
| 16 megapixels (4656) | 18 px | 9 px |
| 8 megapixels (3280) | 13 px | 7 px |
| 5 megapixels (2592) | 10 px | 5 px |
| 1080p (1920) | 7 px | 4 px |

So what the arm has to read decides the camera, and **nobody has yet said how small that is**: 0.5 mm is an
assumption. For print 1 mm tall or larger, a 5-megapixel autofocus board is enough (20 px from 100 mm) and an
8-megapixel one comfortable (25 px). For 0.5 mm print even 16 megapixels is marginal: 18 px from 100 mm,
under the 20 that is reliable, and only if that camera focuses as close as 100 mm, which its maker does not
state [6]. Buy the cheapest autofocus board that meets row 4 and the print size really needed. The table
uses one lens's field of view for every sensor; another lens changes the numbers in proportion. The
innomaker U20-16MP-AF on the current shopping list fits every number in row 4 that its maker publishes.

**Already in the servo boxes, nothing to buy:** every screw on the arm (section 6), the eight horns and the
four 3-pin cables. Filament is on hand.

**Tools the build needs** (buy only what is missing): a Phillips #0 precision screwdriver with a shaft of
40 mm or more (the small screws; two of the camera's sit deep between the head's side walls), a Phillips #1
(M3), a small flat screwdriver (the board's screw terminal), calipers (section 8), a multimeter (section 5),
a scale that reads 1 g (section 8), wire strippers and cutters. For the light's wiring, either a soldering
iron with solder and heat-shrink or, with a ring that comes with its wires fitted, three lever connectors (the
kind sold as Wago 221, for two wires each) and no soldering at all. The computer needs two free USB ports, or a hub: one for the
driver board, one for the camera.

**Optional, not needed:**

- A braided sleeve (6 mm, 0.8 m) over the cable. The ties already hold it.
- Two 200 mm servo cables (3-pin, 5264 plug). The boxed ones are 150 mm, and the straight line from one
  servo to the next comes within a few millimetres of that at the ends of the shoulder and elbow ranges
  (section 10).
- Four M2.5 x 10 screws with nuts, if the driver board's standoffs do not hold (row 2).
- A 5.5 x 2.1 mm barrel splitter (one socket to two plugs), only if the board's screw terminal shows no 12 V
  (section 5).
- A red stop button. See section 5.

## 3. What changed in shopping-list.md

The December 12 board-camera estimate used section 2. The table below is the
difference from the old list for the six-servo arm, kept as
[shopping-list.old-2026-12-05.md](shopping-list.old-2026-12-05.md), at that list's prices.

| On the list | Price there | Now | Why |
|---|---|---|---|
| 6 servos | $88.20 | **4**: $58.80 | Two joints are gone. |
| 40 mm ring light | $4.86 | keep | Its sizes are now known: 40 / 24 mm, 2.0 to 2.5 mm thick [9]. One with its wires fitted is better. |
| 100 M3 heat-set inserts | $4.75 | **drop** | Nothing in the design uses one. |
| 3 DC cables | $3.38 | **drop** | The power supply plugs straight into the board. |
| 2 mini bar clamps, 75 lb | $7.74 | **replace** | 75 lb (334 N) is under the 445 N of row 3: it holds in free motion and gives way in a hard crash. Look at small screw clamps first. |
| Silicone wire, 2 x 8 m | $5.59 | keep, or any 1 m of stranded two-core wire | It is stranded and thick enough (row 8). Only the ring light needs wire. |
| 3 USB-C cables | $3.85 | 1 | One is used. |
| PWM dimmer | $3.05 | **drop**; one 100 ohm 5 W resistor instead | Row 6. |
| Braided sleeve, 10 m | $1.93 | optional | |
| Camera | $32.00 | keep, or a cheaper one that meets row 4 | |
| 12 V 5 A power supply | $15.99 | keep | Row 7. |
| Waveshare adapter | $12.47 | keep | |
| E-stop box | $9.99 | **drop**, if the desk has a power strip with a switch (row 13) | Section 5. |
| M3 screw assortment | $9.99 | **drop**; ten M3x6 instead | The servo boxes hold every screw, with none spare (row 12). |
| not listed | | **add**: 6 cable ties, a USB extension for the camera, the resistor, ten M3x6 screws, and whatever is missing of the tools and the switch | Rows 6, 9, 11 to 13 and the tools paragraph. |

The board-camera list came to **$160.94** with economy servo shipping, a **$42.85** saving against $203.79.
Standard servo shipping brings the parts total to **$171.08**. Both estimates exclude sales tax and tools.

## 4. Where each part goes

| # | Part | Where | Held by |
|---|---|---|---|
| 1 | Servo x 4 | One per joint, counted from the base: 1 in Base (turns the arm), 2 in Rotation_Pitch (lifts it), 3 in Upper_arm (elbow), 4 in Under_arm (tilts the head). Give each its number before building it in, as the official guide does [1]. | Small pointed screws from its own box: 6 at servo 1, 4 at each of the others. |
| 2 | Driver board | On the printed WaveShare_Mounting_Plate, which slides into the back of Base. Set the base so this plate is flush with the back edge of the desk; the board and its plugs then hang free. | Its standoffs (row 2 above). |
| 3 | Table clamp x 2 | One on the rear corner of each flat ear of Base, coming in over the back edge of the desk. | Its own grip. |
| 4 | Camera | Inside the head, behind the front plate, lens through the bore. Its socket points to the head's open end. | 4 small pointed screws (part 8) from behind into the four bosses. |
| 5 | Ring light | On the front of the head, around the lens. It slides in from the open end between two grooved rails, down into a round cradle. | The rails' lips, the cradle, and one small screw (part 8) that closes the open end behind it. No tape. |
| 6 | Camera head (printed, ours) | On the two horns of servo 4, where the official arm has Wrist_Roll_Pitch. Push it over the horns from the front; a channel lets the horn's centre screw pass. | Part 7. |
| 7 | M3x6 screw x 8 | Four through each side wall of the head into a horn. | Fingertips on a thin precision screwdriver, about 0.14 N·m: stop when the head of the screw seats. Check again after a week. |
| 8 | Small pointed screw x 5 | Four hold the camera, one stops the ring light. They are the servo boxes' spare case screws (the guide calls them M2x6). | Phillips #0 with a shaft of 40 mm or more, into 1.7 mm holes in the plastic. Stop the moment the head touches: these strip the plastic easily. |
| 9 | Cable bundle: the camera's cable and the ring light's two wires | From the camera's socket out of the head's open end, down the outside of one side wall, across the wrist close to its axis, along one fork tine of Under_arm and of Upper_arm, then in a free loop to the driver board. Leave 75 mm of free cable across the wrist and 90 mm across the elbow, measured with the joint straight, so the bend stays gentle (a radius of 40 mm or more). | Part 10. |
| 10 | Cable tie x 6 | Two on the head: through the slot by the open end and through the two slots near the hinge. Four on the arm: a quarter and three quarters of the way along Upper_arm, a quarter and 0.6 of the way along Under_arm, each round one fork tine. | Itself. |

On the desk, not in the picture: the power supply (11), the resistor at the driver board (12), the USB-C
cable (13) and the camera's USB extension (14).

Order for the head: join the two wires to the ring light, screw the camera to the bosses, plug in its cable, slide the ring light in and fit its
screw, push the head over the horns, fit the eight M3x6 screws, then tie the cable.

## 5. Wiring and switching off

```
wall socket with a switch -- power supply, 12 V --(its own plug)--> driver board, DC jack
                                                                      |
          servo 1 -> 2 -> 3 -> 4  <--(3-pin cables from the boxes)--- servo socket
          ring light +  <--(wire in the bundle)-- 100 ohm resistor <-- screw terminal +
          ring light -  <--(wire in the bundle)----------------------- screw terminal -

computer <--(USB-C cable)-- driver board
computer <--(USB extension)--(camera's own cable, in the bundle)-- camera
```

- **Light.** One leg of the resistor goes straight into the board's plus screw terminal; join the other leg
  to the plus wire (solder and heat-shrink, or a lever connector). Join the two wires to the ring: solder to
  its pads, or lever connectors on its own leads. Leave the resistor's body bare and in free air: with a
  shorted ring it carries 1.7 W. Tie the light's wire to the board's plate next to the terminal, so a pull on
  the cable loop does not reach the resistor's leg. The light is on whenever the arm has power.
- **Check first:** with the supply plugged into the jack, the screw terminal should show 12 V on a multimeter.
  The board's circuit drawing says the two are joined [5]; Waveshare does not say so in words. If it shows
  nothing, take the light's 12 V from a barrel-plug splitter instead.
- **Servo cables** are not made for plugging in under power [12]. Switch off first.
- **Switching off.** Use a wall socket or power strip with a switch, within reach of the hand that is not near
  the arm. That cuts everything, and the switch is built for what it switches. The e-stop box on the old list
  did the same job on the 12 V side for $13 more and four wire joints, and its listing gives no rating for
  direct current [13]. It can still be added if a big red button is wanted.
- When the power goes, the arm goes limp and drops. Keep the space under it clear. Powered, it cannot push
  harder than about 10 N at full reach, or about 70 N close in (stall torque over the distance), except when
  the arm is nearly straight and pushes along its own length.
- **Do not move the arm by hand while it is powered.** Switch the torque off first. Forcing a powered joint
  turns its gears backwards against the motor, which takes two to three times the stall torque, and the
  strength checks stop at the stall torque.

## 6. Screws

Counted from the official guide [1] and the head's script. All of them come in the four servo boxes [4].

| Screw | Where | Count |
|---|---|---|
| M3x6 machine screw | Through the middle of each driven horn | 4 |
| M3x6 machine screw | Horns to printed parts: 8 at each of the four joints. The 8 at joint 4 hold the head. | 32 |
| Small pointed screw ("M2x6") | Servo cases to printed parts: 6 at joint 1, 4 at each of joints 2 to 4 | 18 |
| Small pointed screw | Camera to head | 4 |
| Small pointed screw | Ring light stop | 1 |

The boxes hold 36 M3x6 (36 used, none spare, hence the ten spares in section 2) and 32 small screws (23 used,
9 spare). The rear horn of each servo gets no centre screw, as in the guide. No nuts on the arm, no inserts,
no tape.

Tighten the M3 screws to about 0.14 N·m: fingertips on a thin precision screwdriver, not a full-size handle
in the fist. That presses 19 MPa under the screw head, half of what PLA held for a week in a published test.
The small pointed screws cut their own thread in the plastic: stop the moment the head touches.

## 7. What to print

| Part | From | Note |
|---|---|---|
| Base, Base_motor_holder, Rotation_Pitch, Motor_holder_SO101_Base, Upper_arm, Under_arm, Motor_holder_SO101_Wrist, WaveShare_Mounting_Plate | the official SO-101 files | 4 walls, as in [print-day.md](print-day.md). In the slicer's preview, check that the two flat ears of Base are filled solid where the clamps press. |
| Camera head | `mech/out/camera_mount_print.stl`, which already lies on the right face | 24 cm³, about 30 g. **100 % infill**, 0.20 mm layers, no supports. Seen from above, the bed shows the U-shaped outline, 48.5 x 53.6 mm: both side walls and the lens plate stand upright, 45 mm tall, and the ring's slot opens upwards. Printed any other way up, the neck's safety factor falls from 2.2 to about 1.2. With 4 walls and sparse infill the 6 mm side walls are hollow in the middle and the strength check no longer holds. Supports off (the plates' profile has them on). Elephant-foot compensation 0.15 mm: the side walls' inner faces start on the bed, and a squashed first layer would narrow the gap for the horns. Print it on the printer whose coupon was measured. **Print it last**, after section 8. |
| Clearance coupon | `mech/out/clearance_coupon.stl` | One per printer and filament. |

Omit Wrist_Roll_Pitch, Wrist_Roll_Follower, Moving_Jaw and the cable clips. The
[December 6 plate plan](https://github.com/Jamot32/Claud-eyes/blob/5153c1e5f6e0ee9631d9abd248cf92c0a149800e/docs/print-day.md)
supersedes the local six-servo plates. It includes solid clamp pads and a provisional 29.1 g head.
Resolve the fit issue in section 10, item 13 before the final head print.

## 8. Measure before printing the head

Cameras and ring lights differ between sellers. When the parts arrive, measure them, set these names at the
top of `mech/camera_mount.py`, and run it and `mech/assembly.py` again. Both stop with a message if
something no longer fits.

| Measure | Name | Drawn for |
|---|---|---|
| Camera board edge | `CAM_BOARD` | 32 mm |
| Camera hole spacing | `CAM_HOLE_PITCH` | 28 mm |
| Camera board thickness | `CAM_BOARD_T` | 1.6 mm |
| Widest part of the lens | `CAM_LENS_D` | 15 mm |
| Tallest part on the back of the board, socket included | `CAM_REAR` | 5 mm |
| Tallest part on the front, other than the lens | `CAM_STANDOFF` | 4 mm |
| Ring light outside, hole, thickness | `RING_OD`, `RING_ID`, `RING_T` | 40, 24, 2.5 mm (a 2.0 mm ring rattles in rails drawn for 2.5: set its real thickness) |
| The lens's field of view across the diagonal | `CAM_FOV` | 78° (must stay under about 84°) |
| Across the outer faces of the two horns on servo 4, once it is in Under_arm | `HORN_SPAN` | 36.4 mm, as in the official model. The official part's gap is 36.2; Waveshare's drawing of its own servo says 37.25. The head's gap is this plus 0.1 mm. |

Also weigh the camera and the ring light and put the grams in `MASS_G` in `mech/loads.py`; weigh 1 m of the
cable bundle and put that in `CABLE_G_PER_M`.

**After printing the head, before screwing it on:** push it over the two horns. It should slide on by hand.
One sheet of paper (0.1 mm) may fit between a side wall and its horn on one side. A folded sheet must not
fit, and the walls must not have to spread. If either happens, correct `HORN_SPAN` and print again: the
screws would otherwise bend a side wall for good, and each 0.1 mm of that adds 13 MPa to a neck that
carries 10 MPa at stall and is good for 23 ([strength.md](strength.md), section 1.3).

## 9. What putting it together showed

From `python mech/assembly.py`, which builds the arm on the official SO-101 model with the hand removed.

| Check | Result |
|---|---|
| Head on the two horns | The side walls are 36.5 mm apart, the horns in the model 36.4. The horn's centre screw stands 1.5 mm proud; its relief is 2.0 mm deep. |
| Head, camera and ring against the forearm, at every wrist angle | 1.3 mm at the closest (at least 0.7 mm after the measuring error). That is at the round ends of the side walls, which have the official part's radius of 12 mm; the forearm's wall turns about 1.3 mm outside it on the official arm too. Everything else stays 3.8 mm or more away. |
| Cable on the head against the forearm | 3.9 mm at the closest. |
| Head against the upper arm | Clear at every wrist angle while the elbow is below 77°. Folded further, the head meets the upper arm when the wrist is above 75° too. Keep out of that corner. |
| Table clamps against the turning shoulder | 6.9 mm at the closest. |
| The saved poses `home`, `rest` and `look-down` | The head stays 3.8 mm or more from the rest of the arm and 114 mm or more above the desk. |
| What the lens sees in `look-down` | 189 mm above the desk, straight down, a 246 x 184 mm patch. None of the arm is in the picture, whichever way round the camera board sits. |
| Cable, driver board to camera | 493 mm along the arm, plus slack for the four joints, plus 10 %: 0.74 m. |

![What the lens sees in the look-down pose](img/assembly_lens.png)

The green board in both pictures is a stand-in, drawn where the lens looks. The grey patch in the corner of
this one is the arm's shadow on the desk, not the arm.

## 10. Not done, and not checked

1. **The arm's software still has six joints.** `arm_mcp` simulates the official arm with its claw and its own
   camera, and the saved poses were taught for that arm. It needs four joints and the new head before its
   pictures mean anything.
2. **The head slice is provisional** pending measurements and the fit revision (sections 7 and 8, item 13 below).
3. **How the driver board is fixed to its plate** (row 2).
4. **The real horn-to-horn distance** (section 8). The head is printed again if it does not fit within a sheet
   of paper.
5. **The ring light at 100 ohm**: its brightness and temperature are calculated, not measured. Its makers
   publish no curve of current against voltage.
6. **The camera's closest focus distance** and its weight.
7. **Selling.** The official arm's files are under the Apache 2.0 licence [14]: a kit made from them may be
   sold, with a copy of the licence, a note of which files were changed, and without using the makers' names as
   the product's name.
8. **Heat from the camera board.** A 16-megapixel board draws about 1 W inside the head, and its corners sit
   on plastic bosses. Not calculated. After 30 minutes of streaming the bosses should be comfortable to touch;
   if not, print the head in PETG.
9. **Whether the 150 mm servo cables reach** at the ends of the shoulder and elbow ranges. The official arm
   uses the same cables in the same places. With the arm built, move both joints to their stops and look. The
   servo listing on the shopping list pictures 20 cm cables: measure them when the boxes arrive.
10. **How long the cables last at the joints.** Stranded cable bent no tighter than a 40 mm radius is the usual
    rule for moving cables; their life here is not calculated.
11. **How each servo is held in its printed pocket** (four small screws and thin walls): not calculated
    ([strength.md](strength.md), section 1.6).
12. **Torque limits in software.** When `arm_mcp` is redone, set the wrist-tilt servo's torque limit to about
    half. It holds 0.02 N·m, so it loses nothing, and every load on the head halves.
13. **The head's fit on its horns has to be redesigned before the final print.** The screws pull each side wall
    in by 0.05 mm, and that alone takes the neck from a factor of 2.2 to 1.3 at stall, and the sideways push
    from 2.7 to 1.5 ([strength.md](strength.md), section 1.3). One way: one side wall as a separate piece with
    slotted holes, so it takes the place the horns give it.

## Sources

Opened 2026-12-05 and 2026-12-06.

1. LeRobot SO-101 assembly guide: https://huggingface.co/docs/lerobot/so101
2. SO-ARM100 README, parts list: https://github.com/TheRobotStudio/SO-ARM100/blob/main/README.md
3. Feetech STS3215 data sheets, 12 V C018: https://akizukidenshi.com/goodsaffix/STS3215-C018.pdf ; 7.4 V C001: https://files.seeedstudio.com/products/Feetech/108090023_STS3215-C001_Datasheet.pdf
4. What is in a servo box: the photo on page 8 of the C018 data sheet [3], and a seller's list: https://witmotion-sensor.com/products/feetech-sts3215-servo-7-4v-12v-20kg-30kg-360-magnetic-encoding-feedback-serial-bus-ttl-servo-for-so-arm100-robot-arm-diy-progra
5. Waveshare Bus Servo Adapter (A): product page https://www.waveshare.com/bus-servo-adapter-a.htm ; current limit https://docs.waveshare.com/Bus_Servo_Adapter_A/FAQ ; circuit drawing https://files.waveshare.com/wiki/Bus-Servo-Adapter-(A)/Bus%20Servo%20Adapter%20(A)-Sch.pdf ; parts list with the standoffs https://files.waveshare.com/wiki/Bus_Servo_Adapter_A/Bus_Servo_Adapter_A.pdf
6. innomaker U20-16MP-AF manual: https://raw.githubusercontent.com/INNO-MAKER/U20-16MP-AF/main/U20-16MP-AF%20Usermanual.pdf
7. Arducam B0560, a 32 x 32 mm autofocus board that focuses from 10 cm: https://cdn.arducam.com/downloads/datasheet/B0560_4K_HDR_USB_Camera_Datasheet.pdf
8. Pixels needed to read text: Cognex OCRMax (8 x 8 pixels at least) https://docs.cognex.com/is_580/web/EN/ezb/Content/EasyBuilder/Inspect_ID_ReadTextOCRMax_Param_Segmentation.htm ; Vadzo Imaging (20 to 30 pixels) https://www.vadzoimaging.com/post/high-resolution-embedded-camera-ocr-applications
9. The [previous ring listing](https://www.aliexpress.us/item/3256808377170070.html) showed 40 mm, 24 mm, 2 mm, 400 mA at most. A [distributor](https://kamami.pl/en/led-rings/1185820-led-ring-type-cob-cold-white-40mm-5906623400775.html) lists 2.5 mm thickness.
10. Dimmers and flicker bands on camera: https://support.enttec.com/pixel/pixel-general-knowledge/why-do-leds-flicker-on-camera ; https://quinled.info/2018/09/08/pwm-dimming-and-its-frequency/
11. Bessey trigger clamps, force and reach: https://besseytools.com/getmedia/88405ae5-d85a-4b19-82a7-cf8615fe8534/BESSEY_EHK-Trigger-clamp_EN.pdf.aspx
12. Molex Mini-SPOX, the servo plug family: https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/526/5264/52641001-PS-000.pdf
13. The e-stop box on the old list: https://www.amazon.com/dp/B07RGFG3KP
14. SO-ARM100 licence: https://github.com/TheRobotStudio/SO-ARM100/blob/main/LICENSE
