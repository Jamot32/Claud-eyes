# Phone holder: design brief and phone facts

Written 2026-12-12 as the handoff for the rebuild. The arm's head changes from a USB camera with a ring light to a
holder for the user's own phone. This file carries what was decided, what was measured in simulation, what the
holder must do, and the published facts about the phone. Nothing here has been printed or measured on real parts.

## 1. What changes

- The head on the wrist-tilt servo (servo 4) becomes a **holder for an iPhone 14 Plus in a thin case**. The phone's
  rear main camera is the arm's camera. The phone's own **Lightning cable stays plugged in** while it is on the arm
  (the user owns one).
- Gone: the USB camera board, the ring light, the 100 ohm resistor, the light's two-core wire and the camera's USB
  extension. The arm keeps its four servos (shoulder_pan, shoulder_lift, elbow_flex, wrist_flex).
- The case has not been measured yet. Every phone and case size is a named parameter; section 6 lists what to measure.

## 2. What exists (the house style to follow)

- `mech/camera_mount.py`: the current head. All sizes are named parameters, `check()` asserts walls, overhang, fit and
  strength, and it exports STEP, STL, a print-oriented STL and a PNG. Frame (mm): origin on the wrist-tilt axis midway
  between the two horns, **X along the axis, +Z where the lens looks** (radially away from the axis), Y completes it.
- `mech/printer.py`: print rules and PLA strength values shared by every part.
- `mech/assembly.py`: the whole arm on the official SO-101 MuJoCo model, with clearance sweeps and the saved poses.
- `mech/loads.py`: weights, servo torques, strength of every part, bought components.
- `arm_mcp/`: the MCP server and its MuJoCo simulation. `docs/`: parts-needed.md, strength.md and the rest.
- At commit c8dbac6 all four pass: `python mech/camera_mount.py`, `python mech/assembly.py`, `python mech/loads.py`,
  `python arm_mcp/test_server.py`.

## 3. The horn interface stays as it is

It is governed by the servo's stall torque, not by what the head carries, and it is checked against the official part.
Keep from `camera_mount.py`: the ear outline inside radius KEEP_OUT, EAR_T 6, x_in = HORN_SPAN / 2 + FIT_GAP, four M3
holes per ear on a 9.9 mm square with 3 mm of plastic under the head and a counterbore, the hub relief (8.4 x 2 mm) and
its 6.2 mm channel, NECK_R 12, NECK_BED 10, NECK_TOP 11, NECK_FILLET 3, and the functions horn_joint, under_heads, fit,
measure_interface, overhang, _strips, to_ref.

- **Nothing but the two necks may come closer to the wrist axis than KEEP_OUT = 23 mm.** The forearm and its motor
  holder sweep through that space.
- The neck is strong only when it is printed with the layers running along both ears (today: the face at y = -10 on the
  bed, the U standing on its edge). Printed any other way its safety factor falls from 2.2 to about 1.2.

## 4. Layout study (simulation, a phone-sized box as the head)

Tool: `python mech/whatif_phone.py <layout or box> [phone_g] [holder_g]` (about 5 minutes, prints one JSON line).

Chosen layout: the phone lies **landscape**, long side along X (the wrist axis), centred on x = 0. It is a plate square
to Z with its **back (the rear cameras) facing +Z, outward**, and its screen facing the wrist. The plate starts at
z >= 23 and is offset to +Y. In the `look-down` pose the head's +Z points straight down, +Y points forward (away from
the base) and +X sideways, so the phone hangs **below** the holder, back down, about 188 mm above the desk.

First run, with a box of x -85..85, y -10..78, z 23..39 and a 299 g head (phone and case 235 g, holder 60 g, cable share):

| Check | Result |
|---|---|
| Forearm against the box, whole wrist_flex range | clear: 1.2 mm at -95 deg, 3.5 mm or more elsewhere |
| Upper arm against the box | about as today: blocked for elbow_flex 87 with wrist_flex 90..95, and elbow_flex 97 with wrist_flex 70..95 |
| Saved poses home, rest, look-down | all still clear; rest is 116 mm above the desk |
| shoulder_lift holding torque, worst pose | 1.24 N*m = **126 % of the servo's rated 0.98 N*m**, 42 % of its 2.94 N*m stall |
| A move from that pose | needs 80 % of stall, which is the limit |
| Winding temperature there | 53 C (limit 60) |
| Share of sampled poses inside the rated load | about 82 %; every pose with shoulder_lift between -50 and 20 deg |
| look-down | holds 0.68 N*m |

Other layouts lost: centred in Y, or offset to -Y, hits the arm in the rest pose and blocks wrist_flex 91..95; portrait
and a "paddle" (phone sticking straight out past the wrist) need 86 to 92 % of stall to move.

**That box was a little small and light.** The phone is 160.84 x 78.07 x 7.80 mm (11.22 over the camera) and 203 g; thin
cases on sale run up to 165.7 x 82.2 x 12.4 mm and about 43 g (section 7).

Second run, the largest thin case with 3 mm of holder round it: box x -86..86, y -10..78.5, z 23..40.5, phone and case
246 g, holder 50 g (`python mech/whatif_phone.py -86,86,-10,78.5,23,40.5 246 50`):

| Check | Result |
|---|---|
| Forearm against the box | still clear: 1.2 mm at wrist_flex -95 deg, 3.5 mm or more elsewhere |
| Upper arm against the box | unchanged: elbow_flex 87 with wrist_flex 90..95, elbow_flex 97 with wrist_flex 70..95 |
| Saved poses | all clear; rest 115 mm and look-down 187 mm above the desk |
| shoulder_lift, worst pose | 1.24 N*m = 127 % of rated, 42 % of stall; elbow_flex 0.64, wrist_flex 0.12 N*m |
| A move from the worst pose | 81 % of stall, just over the 80 % limit: one more reason for the rule in section 6 |
| Inside the rated load | 82 % of sampled poses; every pose with shoulder_lift between -50 and 20 deg |
| home / rest / look-down hold at shoulder_lift | 0.73 / 0.03 / 0.68 N*m, all inside rated |

Not in that box: the Lightning plug and cable, which stand out past the phone's bottom edge along X, and any latch.
**Sweep the real envelope again once the design is fixed**, and treat `mech/assembly.py` with the real holder as the
check that counts. Two checks have not been run at all with a phone on the arm: the table clamps (445 N each) and the
crash push (PUSH_N = 90 N).

## 5. What the holder must do

- H1 Horn interface unchanged (section 3).
- H2 Stay inside the swept envelope. Anything outside it (a latch, the plug, the cable) gets its own box and its own sweep.
- H3 PLA, 0.4 mm nozzle, 0.2 mm layers, **no supports** (overhang 45 deg at most, bridges 20 mm at most), walls as in
  `mech/printer.py`, inside 280 x 230 x 280 mm. Safety factor 2 or more on `printer.py` values in every load case.
- H4 Phone and case sizes are named parameters with defaults from section 7. The fit takes up about 1 mm of case
  variation either way without rattling.
- H5 **The phone is captured in every orientation**: look-down (it hangs below), lens forward (it stands on a long edge),
  wrist at -95 deg (it lies on top), fast pan moves, and a limp arm dropping. Friction or an open cradle is not enough:
  the phone must not be able to leave until the user opens something on purpose. Nothing may rely on a PLA flexure
  staying loaded, since PLA creeps.
- H6 The main rear camera, the flash and the rear microphone are uncovered, with room for the case and for print error,
  and no part of the holder is inside the main camera's view (Apple's keep-out cone is 80.25 deg). Say whether the
  ultra-wide lens is clear too.
- H7 The Lightning plug fits with the phone mounted, the cable has a tie point on the holder, and no rail or lip sits on
  the side button, the volume buttons or the ring switch.
- H8 Only hardware already on the list: the eight M3x6 horn screws, up to ten spare M3x6, up to nine spare small
  pointed screws (pilot 1.7 mm in plastic), 2.5 mm cable ties. No nuts, inserts, magnets, metal springs, glue or tape.
- H9 As light as it can be. Target 45 g or less for the holder, 60 g at the very most: every gram is paid for at the
  shoulder servo.
- H10 The phone goes in and comes out in well under a minute. Write down the steps.
- Wanted, not required: the screen can be seen and touched while mounted; one printed piece; another phone by changing
  parameters only.

Loads to check, besides the existing horn and neck cases:

- PUSH_N (90 N today; `mech/loads.py` derives the real figure) along the lens axis anywhere on the outward face,
  including the far corners: bending of the plate, its root on the necks, and twisting of the U.
- The wrist-tilt servo's stall torque as a force at the far edge.
- The phone's weight times a shock factor of 5 on whatever captures it (a limp arm stopped by the desk).

## 6. Servo load rule

A phone is about four times the weight of the old head, so the shoulder servo is over its rated load when the arm is
stretched out. The rated load, the safety factor and the strength values do not change. Instead the arm is not allowed
to go there:

- `arm_mcp/server.py` refuses a move whose target, or any point on the way, needs more holding torque than the servo's
  rated load at any joint (the torque comes from `loads.Arm.hold`, with the real weights). The refusal names the joint,
  the torque and the limit, and says what to do instead. A move that starts outside the limit (a limp arm can fall
  anywhere) is allowed if it does not go further out.
- `mech/loads.py` checks "rated", "heat" and "move" over the allowed poses only, prints the share of sampled poses that
  are refused and the shoulder_lift band that is always allowed, and asserts that home, rest and look-down are allowed.
  The stall check (safety 2 on the worst holding torque) stays over every pose.
- A design value may only move to the safe side (a higher load, a lower strength). If the clamps need more than 445 N,
  or the crash push comes out above PUSH_N, that is a changed part or a stronger holder, written into the docs, not a
  smaller number in the script.

## 7. Phone facts (published sources, opened 2026-12-12)

## Sources and frame
- **[S1] Apple dimensional drawing "iPhone 14 Plus"** (3 sheets, dated 2022-09-21). Read from the vector PDF. Tolerances on sheet 1: ±0.05 below 2 mm, ±0.08 for 2–10, ±0.10 for 10–50, ±0.20 for 50–100, ±0.30 for 100–200. The sheet says DO NOT SCALE. Values I measured off the vector paths are marked "vector-scaled, low".
- **Back-view frame (the one the task asks for):** look at the back with the top edge up.
  - X is measured from the LEFT long edge. That is the **side-button (power) edge**, the edge next to the camera.
  - Y is measured down from the TOP edge.
  - Z is height above the back glass.
  - Sheet 1 Detail A and sheet 3 use this datum directly (0.00 lines on the left and top edges).
  - The bottom-edge dimensions in S1 start from the **volume-side edge** (the view sits under the front view). I checked this: the camera plateau shows at 43–77 mm in that view. I converted those values below.

## Body
| Item | Value | Datum / note | Src | Conf |
|---|---|---|---|---|
| Length | 160.84 mm (Apple spec 160.8) | overall | S1, S2 | high |
| Width | 78.07 mm (78.1) | overall | S1, S2 | high |
| Thickness | 7.80 mm | front glass to back glass, bump not included | S1, S2 | high |
| Thickness over camera | 11.22 mm | derived: 7.80 + 3.42 | S1 | high (derived) |
| Mass | 203 g | "varies by configuration" | S2 | high |
| Corner, plan view (all 4) | not one radius. Detail D points (along width, along length): (0,-15.96) (0.17,-11.32) (1.35,-6.85) (4.10,-3.14) (8.10,-0.85) (12.67,-0.07) (17.32,0) | from the outer edges | S1 | high |
| Corner, equivalent radius | about R12.4 (45° point sits 3.62 mm in from each edge) | | S1 vector-scaled | low |
| Side band profile | flat band ±2.71 mm about mid-thickness. Edge steps at ±3.14 / 3.55 / 3.79 / 3.82, set in 0.01 / 0.14 / 0.49 / 0.91 | Detail B | S1 | high |
| Flat back starts | 1.15 mm in from the outside edge, all round | | S1 | high |

## Rear camera plateau and openings (back-view frame, mm)
| Item | X (from side-button edge) | Y (from top edge) | Size | Src | Conf |
|---|---|---|---|---|---|
| Plateau outer outline (base) | 1.28 … 36.57 | 1.28 … 36.57 | 35.29 square | S1 Detail A | high |
| Plateau inner outline (probably the top flat) | 3.88 … 33.97 | 3.88 … 33.97 | 30.09 square | S1 | high (values); medium (which is top and which is base) |
| Plateau corner radius | not dimensioned. Continuous-curvature corners; equivalent radius at the 45° point is outer about R11.5, inner about R8.8 | | | S1 vector-scaled | low |
| Plateau height above back glass | 1.85 | | | S1 | high |
| Lens cover glass height above back glass | 3.42 | no separate dimension for the lens ring; the outermost drawn profile ends at this line | | S1 | high (glass); medium (ring = 3.42) |
| Rear camera 1 = **ULTRA-WIDE** (upper-left) | 12.55 | 12.55 | ring Ø14.38 outer | S1 | high (position) |
| Rear camera 2 = **MAIN / WIDE** (lower-right) | 25.30 | 25.30 | ring Ø14.38 outer | S1 | high (position) |
| Flash | 26.97 | 10.87 | Ø6.28 | S1 | high |
| Rear mic | 11.29 | 26.56 | Ø2.10 | S1 | high |
| Compass (no magnets near it) | 66.36 | 9.88 | — | S1 sheet 2 | high |
| MagSafe zone | 39.04 | 80.42 (product centre) | Ø57.50 (no metal); wider no-magnet zone R52.49 | S1 | high |

**Which lens is the main one (inferred, medium-high).** The S1 keep-out cones are 129.61° for camera 1 and 80.25° for camera 2. Apple's spec page [S2] gives the ultra-wide a 120° field of view and the main lens 26 mm, which works out to about 79.5° diagonal. So camera 1 is the ultra-wide and camera 2 is the main lens.

**Keep-out cones (S1 sections L-L, M-M, N-N):**
- Main lens: 80.25° full angle (half-angle 40.1°).
- Ultra-wide: 129.61° full angle (half-angle 64.8°).
- Flash: inner cone 112.01°, outer cone 157.00°.
- The sections also give 8.51, 8.76, 9.05 and 11.11 mm "keepout cone to cover glass". I could not tell what these are measured from. Confidence: low.

**Back limit.** The case back may be at most 2.1 mm thick (S1 note 8).

**Other back zones (S1).** No metal or conductive material in these zones; plastic is fine.
- Top band: X 14.00–64.07, Y 0–15.97, plus a block reaching Y 25.84 on the right.
- Bottom band: Y 130.01 / 130.71 down to 146.84 and on to the bottom edge, X 14.00–64.07.
- Sheet 3 zones, given as centre (X, Y) and size. Any non-metal material over them must be of even thickness.
  - Zone 1: (43.43, 18.15), 12.52 × 7.52, cone 80°.
  - Zone 2: (57.03, 16.04), 9.40 × 13.22, cone 80°.
  - Zone 3: (59.45, 34.05), 26.87 × 10.05, cone 120°.

## Side controls (Y = centre measured from the top edge; all centred in thickness at 3.90 mm)
| Control | Long edge (back view, top up) | Centre Y | Length | Width (across thickness) | Stands out | Src | Conf |
|---|---|---|---|---|---|---|---|
| Side (power) button | LEFT (camera side) | 52.53 | 18.34 (2 × 9.17) | 3.31 | 0.45 | S1 | high |
| mmWave antenna window (no metal) | LEFT | 103.09 | 25.10 (2 × 12.55) | 5.26 | — | S1 sheet 2 | high |
| Ring/silent switch (pocket) | RIGHT | 31.98 | 5.92 (2 × 2.96) | 2.35 | 0.60 | S1 | high |
| Volume + | RIGHT | 45.43 | 11.84 (2 × 5.92) | 3.31 | 0.45 | S1 | high |
| Volume − | RIGHT | 59.63 | 11.84 | 3.31 | 0.45 | S1 | high |
| SIM tray | RIGHT | 110.70 | 15.94 (2 × 7.97) | 2.56 | flush | S1 | high |

- The "2X" and "4X" values are half-lengths about each centre. I checked this against the drawing scale: the volume button measures about 11.6 mm.
- The drawing shows a SIM tray, but Apple's spec page [S2] lists the tray only for models sold outside the US. US models are eSIM-only.

## Bottom edge (all centred in thickness at 3.90 mm from the front)
| Item | From volume edge (S1) | Back-view X (from side-button edge) | Size | Conf |
|---|---|---|---|---|
| Lightning opening | 34.81 … 43.26 | 34.81 … 43.26 (centred on 39.04) | 8.45 long × 2.70 high, rounded ends | high (length); medium (2.70) |
| Lightning mating-plug keep-out | centred | centred | 13.65 × 6.85 with R3.40 ends; must stay clear and flush with the surface for **14.0 mm** outward | high |
| Bottom screws | 32.64, 45.43 | 45.43, 32.64 | Ø1.50 | high |
| Mic group (4 holes, includes bottom mic 1) | 20.16 … 28.46 | 49.61 … 57.91 | 10 holes in total at Ø1.53 | high |
| Speaker (5 holes) + bottom mic 2 (6th hole, at 62.42) | 49.62 … 62.42 | 15.65 … 28.45 | Ø1.53 | high |

**Apple case rules from the Accessory Design Guidelines [S3]:**
- Lightning opening in a case must be at least 12.05 × 6.30 with fully rounded ends; 13.65 × 6.85 is recommended.
- Case thickness below the phone's bottom edge at most 1.8 mm (for docks).
- A "thin case" means 2.25 mm or less. Its speaker and mic openings should sit at least 2.0 mm from each port edge.
- With the case on, the phone's glass must stay at least 0.85 mm (ideally 1.00) off a flat surface. So the front lip is at least 0.85 above the cover glass, and the camera rim is at least 0.85 above the lens glass (at least 4.27 above the back glass). This last step is my inference.

## Thin case references (limits and what the pages show; none of these is a measurement)
| Case | Outside size | Added per side | Thickness | Mass | Src | Conf |
|---|---|---|---|---|---|---|
| Apple rules (any case) | — | — | back ≤ 2.1, bottom ≤ 1.8, thin ≤ 2.25 | — | S1, S3 | high (these are limits) |
| Spigen Ultra Hybrid, 14 Plus (TPU + PC; variant id 41715803717679) | 3.23 × 6.49 × 0.43 in = 82.0 × 164.8 × 10.9 mm | about 2.0 at the sides and about 2.0 at each end | 10.9 overall as listed (less than the 11.22 phone + bump, so probably rounded or measured differently) | 1.3 oz = 36.9 g (the store's shipping weight is 62 g) | S4 | medium |
| Clear PC/TPU case (fkaysmartphone listing) | 82.2 × 165.7 mm | about 2.07 at the sides, 2.43 at each end | "2 mm" | 43 g | S5 | low |
| agood "iPhone 14 Plus" case table | 81.2 × 163.7 × 12.4 mm | about 1.57 at the sides, 1.43 at each end | 12.4 overall | — | S6 | low |
| Apple Silicone Case with MagSafe, 14 Plus | No usable figure on any page that opened. The only one gives 19.45 × 9.61 × 1.7 cm and 1 g, which looks like the box size and a data error. | — | — | — | S7 | none |

**Camera-hole size in a case.** No source gives it. It has to be larger than the 35.29 mm plateau outline plus clearance (inferred).

Sources for the geometry:

1. S1 https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-14-plus.pdf (iPhone 14 Plus Dimensional Drawings, 3 sheets)
2. S1 index: https://developer.apple.com/accessories/dimensional-drawings/
3. S2 https://support.apple.com/en-us/111854 (iPhone 14 Plus Tech Specs)
4. S3 https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf (ADG 2026-10-30, ch. 5 Cases: 5.1.1, 5.1.2.4, 5.1.3, 5.2.3.1, 5.7)
5. S4 https://www.spigen.com/products/iphone-14-plus-case-ultra-hybrid (variant metafields: 3.23 x 6.49 x 0.43 in, 1.3 oz)
6. S5 https://www.fkaysmartphone.co.ke/shop/iphone-14-plus-clear-case-19451
7. S6 https://www.agood.com/pages/our-iphone-case-dimensions
8. S7 https://deepakmalaudh.com/product/apple-iphone-14-plus-silicone-case-with-magsafe-product-red/ (packaged-size listing, unusable)
9. https://forums.macrumors.com/threads/question-about-camera-bump-on-iphone-14-non-pro.2364062/ (forum post giving 3.42 mm protrusion for iPhone 14, matches S1)

### Camera, capture and cable

Source numbers [n] point to positions in `sources` (1-based). "computed" means my own arithmetic, not a published value.

## 1. iPhone 14 Plus rear cameras

| Item | Value | Src | Conf |
|---|---|---|---|
| Main (wide) camera | "12MP Main: 26 mm, f/1.5, sensor-shift OIS, 100% Focus Pixels". Apple gives no FOV for it | 1 | high |
| Ultra-wide | "12MP Ultra Wide: 13 mm, f/2.4 aperture and 120° field of view" (diagonal) | 1 | high |
| Photo pixels | 12 MP = 4032 x 3024 (4:3). Apple's page says only "12MP"; the pixel count is from a generic 12 MP table | 1, 30 | medium |
| Video | 4K at 24/25/30/60, 1080p at 25/30/60, 720p at 30; 8 MP stills while recording 4K | 1 | high |
| Phone body | 160.8 x 78.1 x 7.80 mm, 203 g, Lightning port | 1 | high |
| **Main FOV, 4:3 photo** (computed from 26 mm, 35 mm-diagonal convention) | H 67.3°, V 53.1°, D 79.5° | computed | medium |
| Main FOV, H, other evidence | 69° H measured by a blog on an iPhone 14 (that is what you get if 26 mm is matched to the 36 mm width). AVFoundation `videoFieldOfView` reads 67.1° for the 13 Pro Max main camera (supporting only) | 3, 4 | medium |
| **Main FOV, 16:9 video** (computed, full sensor width with top and bottom cropped) | H 67.3°, V 41.1°, D 74.7°. This is an **upper bound**: video stabilization crops further and nothing I opened gives the stabilized or Continuity crop | computed | low |
| Ultra-wide FOV (computed from 13 mm) | 4:3: H 106.2°, V 89.9°, D 118.0°. 16:9: V 73.7°, D 113.6°. Blog measured 108° H, 120° D | computed, 3 | medium |
| **Apple keep-out cones** (iPhone 14 Plus dimensional drawing, sheet 2, Sections L-L, M-M, N-N) | Rear camera 1: **129.61°** cone, 8.51 mm to cover glass. Rear camera 2: **80.25°** cone, 8.76 mm. Flash: inner 112.01°, outer 157.00° (9.05 mm and 11.11 mm). Camera 1 = upper-left lens (nearer the corner), camera 2 = lower-right lens (Detail F) | 2 | high |
| Which lens is which | Going by the cone angles (129.61° fits the 120° ultra-wide, 80.25° fits the main's ~79.5° diagonal), camera 2 (lower-right) is the main and camera 1 is the ultra-wide. The drawing does not name the lenses, so this is my inference | 2 + inference | medium |
| Other drawing data | Camera bump region about 35.53 mm from the top and side datums; "do not obstruct" metal/magnetic zones around the bump; MagSafe zone 57.50 mm diameter at product centre (39.04, 80.42) | 2 | high |
| Closest focus, main camera | **No published figure for the 14 / 14 Plus.** Lux (Halide) gives 150 mm for the iPhone 13 Pro wide camera and 200 mm for the 14 Pro. A 14 Plus = 13 Pro main-sensor link is claimed only on pages I could not open. No macro mode on the 14 Plus | 5 | low |
| How to read it on the phone | Apple DTS: use `AVCaptureDevice.minimumFocusDistance` (in mm) and do not hard-code it | 6 | high |

## 2. Mac taking a picture from a cabled iPhone 14 Plus (status: not built)

**Requirements, Apple:** macOS 13+, iOS 16+, iPhone XR or later [7][9]. WWDC22 says both devices "must be signed into the same Apple ID using two-factor authentication" before it splits wired from wireless [9]. So same Apple ID applies to USB too. Wired: "connected to Mac over USB". For USB the iPhone must trust the Mac [7][8]. Wireless: Bluetooth and Wi-Fi on, close by, and the Mac not using AirPlay or Sidecar [7]. Phone must be locked, stable and near the Mac, with the rear cameras unobstructed [7]. Unlocking the iPhone pauses the stream; lock it again to resume [7][8]. Automatic selection happens when the phone is "on a stationary stand in landscape orientation, the screen is off, and either connected over USB ... or within a close range" [9]. It "works with all four orientations" [9]; portrait is allowed [7]. If the iPhone has not been unlocked since its last restart, unlock it once, then lock it [7]. After a disconnect, re-plug and re-mount [7]. It can be switched off in iPhone Settings > General > AirPlay & Continuity [7].

**A. Continuity Camera as a video device (ffmpeg / OpenCV frame grab).** The Mac gets a video stream, not phone photos. Formats are three 16:9 ones from 640x480 up to 1920x1080, plus one 4:3 format at 1920x1440, each at 30 or 60 fps [9]. A developer listed them from `AVCaptureDevice.formats` as 640x480, 1280x720, 1920x1080 and 1920x1440, at 30 and 60 fps, with 1920x1080 at 30 fps as the default [10]. The stream can open at 1280x720 and then switch to 1920x1080 [11]. So the best frame is about 2.8 MP (1920x1440). FFmpeg's avfoundation device adds `AVCaptureDeviceTypeContinuityCamera` only in builds targeting macOS 14+ (older builds use `AVCaptureDeviceTypeExternalUnknown`) [12]. A working project uses `ffmpeg -f avfoundation -list_devices true -i ""`, picks the device whose name contains "iPhone" and ends in "Camera" (skipping Desk View), waits 1.5 s for exposure, then grabs one frame. It needs camera permission for the terminal app [14]. OpenCV: index-based `cv2.VideoCapture` on macOS 15 fails or is fragile. The suggested fixes are the `NSCameraUseContinuityCameraDeviceType` Info.plist key and `cv2.CAP_AVFOUNDATION`, none of them confirmed by maintainers [13]. Portrait, Center Stage and Studio Light effects can be applied to the stream [8][9].

**B. Continuity Camera through a small native macOS app (AVFoundation photo output).** "Starting with macOS 13, you will be able to capture up to 12 megapixel photos with Continuity Camera". You set `highResolutionCaptureEnabled` on `AVCapturePhotoOutput` before the session starts and `highResolutionPhotoEnabled` on each photo's settings [9]. This is the only path I found to full 12 MP stills from the Mac side with no human touching the phone. It needs a Swift/ObjC helper (ffmpeg and OpenCV only see video), camera permission, and the same lock, Apple ID and trust conditions as above. Desk View is a separate device (`DeskViewCamera`, 1920x1440 at up to 30 fps) [9].

**C. Third-party webcam app (for example Camo).** Phone app plus Mac app. The Mac app makes the feed available to other apps (Zoom, FaceTime). It advertises "1080p and super hi-res streaming", needs iOS 15.6+ and macOS 12.3+, and is free to try with a paid Pro tier. The page does not say which resolutions are free or whether USB is used [15]. It is still a video feed, and the phone app has to be running on the phone.

**D. Shortcuts automation on the phone.** Personal automations can be set to run without asking [17]. A worked example (2026) uses a Message trigger ("Message Contains" a keyword) → Take Photo (camera Back or Front, "Show Camera Preview" off) → Send Message (compose sheet off) with "Run Immediately". It reports that this works with the phone locked [16]. The Mac would trigger it by sending an iMessage and get the photo back in Messages. Not documented: the photo's resolution after Messages, timing, and whether it runs while Continuity Camera holds the camera. Another route is to save to Photos and pull the files over the cable with Image Capture / ImageCaptureCore. Image Capture imports from a cabled iPhone, but "you may be asked to unlock the device with a passcode or to trust the device" [18].

## 3. Apple Lightning cables, plug and bend

| Item | Value | Src | Conf |
|---|---|---|---|
| Apple published cable diameter, mass, plug length | **None published.** Apple's store page and retailer pages list length and part number only (1 m USB-C: MUQ93AM/A, MM0A3ZM/A; 2 m USB-C: MQGH2; 1 m USB-A: MXLY2) | 28, 29 | high (that none is published) |
| Lightning plug blade | 6.7 x 1.5 mm | 20 | medium |
| Apple-required space at the port (iPhone 14 Plus drawing, Detail C) | Recommended connector keep-out 13.65 x 6.85 mm, 2x R3.40 ends, centred at 39.04 mm (product centre) and 3.90 mm from the back face. "Mating connector keepout area flush to product surface required outward **14.0 mm**" | 2 | high |
| Case opening rule (ADG, 2026-10-30) | Lightning opening "shall be at least 12.05 mm by 6.30 mm", "should be at least 13.65 mm by 6.85 mm" | 19 | high |
| Overmold max (forum claim) | "MFi ... max thickness is 6.25mm and 12mm for width" (one poster, not Apple) | 27 | low |
| Third-party cable OD | Tripp Lite MFi USB-A to Lightning 1.83 m: OD **3.2 mm**, PVC. Lindy MFi USB-C to Lightning 0.5 m: jacket **3.5 mm** | 21, 22 | medium (not Apple) |
| Third-party plug body | Lindy Lightning end: 37.5 x 10.6 x 6 mm overall (not Apple) | 22 | medium |
| Mass | Apple 1 m USB-A (MXLY2): one retailer lists 0.036 kg (box-sized dimensions given, so possibly packaged). StarTech angled 1 m USB-A Lightning cable: 26 g. No trustworthy figure for Apple 1 m or 2 m USB-C | 26, 23 | low |
| Minimum bend radius | No Apple figure. Vendor rule: "The minimum bending radius of a USB cable is 10 times of the cable diameter" → about 32 mm at 3.2 mm OD (computed). StarTech strain reliefs are rated 10,000+ bends at 180° | 25, 23 | low-medium |
| Stand-out from phone bottom before a 90° turn (computed formula) | **S = L + R + OD/2**, measured from the phone's bottom face (or case face) to the outer surface of the turned cable. L = rigid overmold plus stiff strain relief outside the phone/case; R = bend radius of the cable centreline. Example: OD 3.2, R 32 → S = L + 33.6 mm. L is unmeasured; Apple reserves at least 14.0 mm straight out | computed from 2, 21, 25 | low |
| Right-angle Lightning parts | Exist off the shelf. StarTech RUSBLTMM1MBR 1 m angled Lightning to USB-A, MFi, 26 g, 135 mm "product width", **$24.14** at BCI. Search results (pages not opened) also showed 90° cables at about $3-9 on eBay, Walmart and Amazon, and an XSDtech 90° male-to-female Lightning adapter 2-pack | 23, 24 | medium (StarTech) / low (prices) |


Sources for the camera, capture and cable:

1. https://support.apple.com/en-us/111854
2. https://developer.apple.com/download/files/accessories/dimensional-drawings/iphone-14-plus.pdf (listed on https://developer.apple.com/accessories/dimensional-drawings/ )
3. https://pixelcraft.photo.blog/2023/06/16/the-real-info-regarding-angle-of-view-on-iphone-cameras/
4. https://developer.apple.com/forums/thread/714978
5. https://www.lux.camera/iphone-14-pro-camera-preview-the-hardware-changes/
6. https://developer.apple.com/forums/thread/769268
7. https://support.apple.com/en-us/102546
8. https://support.apple.com/guide/mac-help/use-iphone-as-a-webcam-mchl77879b8a/mac
9. https://developer.apple.com/videos/play/wwdc2022/10018/
10. https://github.com/nainajnahO/PushUpsMac/issues/81
11. https://github.com/CapSoftware/Cap/pull/2629
12. https://github.com/FFmpeg/FFmpeg/blob/master/libavdevice/avfoundation.m
13. https://github.com/opencv/opencv/issues/26371
14. https://github.com/mikhin/claude-iphone-cam
15. https://camo.com/camera
16. https://www.idownloadblog.com/2026/01/23/thief-catcher-ios-automation/
17. https://support.apple.com/guide/shortcuts/intro-to-personal-automation-apd690170742/ios
18. https://support.apple.com/guide/image-capture/import-images-from-a-camera-or-iphone-imgcp1003/mac
19. https://developer.apple.com/accessories/Accessory-Design-Guidelines.pdf (dated 2026-10-30, section 5.1.2.4)
20. https://en.wikipedia.org/wiki/Lightning_(connector)
21. https://assets.tripplite.com/product-pdfs/en/m100006bk.pdf
22. https://www.lindy.eu/Cables-Adapters/0-5m-USB-Type-C-to-Lightning-Cable-White
23. https://docs.rs-online.com/4448/A700000006703081.pdf (StarTech RUSBLTMM1MBR angled Lightning cable datasheet)
24. https://bciimage.com/product/1-m-3-ft-usb-to-lightning-cable-right-angle-iphone-ipad-ipod-charger-cable-90-degree-lightning-to-usb-cable-apple-mfi-certified-black/
25. https://www.admesy.com/faq/what-is-the-minimum-bending-radius-for-a-usb-cable-what-to-consider-when-space-is-tight/
26. https://hedmontech.com/product/apple-lightning-to-usb-cable-1m/
27. https://forums.macrumors.com/threads/lightning-cable-connector-thickness.1806536/
28. https://www.apple.com/shop/product/MUQ93AM/A/usb-c-to-lightning-cable-1-m
29. https://www.bechtle.com/de-en/shop/apple-lightning-usb-type-c-cable-1m--4591797--p
30. https://lifecache.ai/blog/how-big-can-you-print-iphone-photo/

## 8. Measure before printing

On the real phone, case and cable:

- Outside size of the phone in the actual case: length, width and thickness at the flat back and over the camera rim (calipers, 3 places each; case size varies about ±1 mm)
- Case back-wall thickness (Apple's limit is 2.1 mm) and case thickness at the side walls and at the bottom
- Case front lip height above the screen glass, and the camera rim height above the back of the case
- Case camera cut-out: size, corner radius and position from the case's top and camera-side edges
- Mass of phone plus case on a kitchen scale (Apple gives 203 g for the phone alone)
- Apple Silicone Case (if that is the case in use): mass and wall thicknesses. No usable published figure
- Which lens is the main one: cover the lower-right lens (back view) with a finger in the Camera app at 1x. If the picture goes dark, the lower-right lens is the main one (inferred from the keep-out cones, not confirmed)
- Lightning plug in use: overmold width × thickness × length and strain-relief length, and the bend radius of the cable you own
- Case cut-outs for the side button, volume buttons and ring switch: positions and lengths (they move with the case)
- Whether the phone is a US model (eSIM only, no SIM tray) or has a SIM tray at 110.70 mm
- Lightning plug on the user's own Apple cable: length of the rigid overmold outside the port, plus the stiff part of the strain relief (L in S = L + R + OD/2), with the phone in its case
- Cable outer diameter and mass of the user's actual cable (1 m or 2 m, USB-C or USB-A)
- Smallest bend radius the user's cable takes without kinking or springing back hard at the strain relief end
- Case: thickness at the bottom edge, size of the Lightning opening (compare with 12.05 x 6.30 mm minimum and 13.65 x 6.85 mm recommended), whether the plug seats fully
- Case: outer dimensions, and the camera-bump cutout size and position relative to the lens cones
- Real closest focus distance of the main camera (no published 14 Plus figure; Halide says 150 mm for the 13 Pro wide camera and 200 mm for the 14 Pro). Can be read via AVCaptureDevice.minimumFocusDistance or by a test
- Real FOV of the main camera for 4:3 photo, 16:9 stabilized video and the Continuity Camera 1920x1080 / 1920x1440 stream (the computed 67.3 x 53.1 deg is the unstabilized 4:3 value only)
- Which rear lens is main vs ultra-wide in Apple's drawing (camera 1 = 129.61 deg cone, camera 2 = 80.25 deg cone; assignment inferred from the angles only)
- Whether Continuity Camera stays connected and auto-selected while the arm moves or tilts the phone (Apple only says a stationary stand)
- Device name and index the Mac's ffmpeg build and OpenCV actually see for the iPhone over USB, and whether the ffmpeg build targets macOS 14+
- Whether Center Stage / Portrait effects are on in the Mac's Video Effects menu (they crop or alter the frame)
- Shortcuts route: whether Take Photo runs with the phone locked on the arm, the resolution of the photo that arrives on the Mac, how long it takes, and whether it conflicts with Continuity Camera
