"""Camera head for the Claud-eyes SO-ARM101 inspection arm: the camera and its ring light, nothing else.

It replaces the whole SO-ARM101 hand: Wrist_Roll_Pitch, the wrist-roll servo, Wrist_Roll_Follower, the
gripper servo and Moving_Jaw. The head is one U-shaped part. Its two side walls (ears) bolt to the two horns
of the wrist-tilt servo (servo 4, joint wrist_flex) with the eight M3x6 screws that hold Wrist_Roll_Pitch
there on the official arm. A 32 x 32 mm USB camera board sits inside the U behind a front plate, with its
lens through a bore. The LED ring light slides into two grooved rails on the front of that plate, down into a
round cradle, and one small screw closes the open end behind it.

Why no wrist roll: the lens looks along the old roll axis, so that servo only turned the picture.

Frame of this script (right-handed, mm): origin on the wrist-tilt axis, midway between the two horns.
X runs along the axis, Z is where the lens looks, Y completes it. to_ref() moves a shape into the native
frame of mech/ref/Wrist_Roll_Pitch_SO101.step, the part this one replaces, and the exports are in that
frame so they overlay it in CAD.

Measured interface (from the reference STEP, see measure_interface()):
  wrist-tilt axis: along X through y = 0, z = 28
  horn faces at x = +-18.1 (the inner faces of the reference part's two ears)
  4x M3 clearance holes per ear on a 9.9 mm square about the axis, 3.0 mm of plastic under the screw head
  a relief 8.4 mm across and 2.0 mm deep around the axis for the horn's centre screw, with a 6.2 mm wide
  channel leading to it
  the reference ears are 24.8 mm wide and rounded R12 about the axis: the forearm's side walls turn 1.3 mm
  outside that radius, and at the joint's two end stops they come to 12.3 mm from the axis beside the ear

Shape: near the axis each ear is a neck a little narrower than on the reference part, because the forearm
and its motor holder pass on both sides when the wrist tilts. Nothing else comes closer to the axis than
KEEP_OUT. The wide part of the head starts beyond that and reaches further to +Y than to -Y, so the lens sits
LENS_Y off the axis. mech/assembly.py sweeps the forearm past the head and asserts the clearance.

Print: lay the flat side (y = -NECK_BED) on the bed, so the U stands on its edge. Then every wall is vertical,
the layers run along both ears and across the plate, and nothing needs support: check() measures the
overhangs. The screw holes, the lens bore and the tie slots are short horizontal bridges.
0.20 mm layers and 100 % infill: the strength check counts every wall as solid, and 4 walls alone leave the 6 mm ears
hollow in the middle (docs/strength.md). out/camera_mount_print.stl already lies on the right face.
Assembly order: screw the camera board to the four bosses from behind (4 small screws) with its cable socket
towards the open end, plug in its cable, slide the ring light in from the open end and drive one small screw
into the hole above it, push the head over the two horns, then fit the eight M3x6 screws. Tie the cable at
the two slots near the hinge and at the slot by the open end.
Hardware: 8x M3x6 and 5 of the small self-tapping screws (PA2.0; the SO-101 guide calls them M2x6), all from
the servo boxes. Nothing else.
Cameras and ring lights differ between sellers: measure the real parts, set the sizes below and rerun before
printing.
"""
import sys
from math import atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import printer  # noqa: E402
from build123d import (  # noqa: E402
    Align, Box, CenterOf, Circle, Cylinder, Plane, Polygon, Pos, Rectangle, Rot,
    export_step, export_stl, extrude, import_step,
)

LO, C = Align.MIN, Align.CENTER
ALONG_X = (1, 0, 0)       # extrude direction for outlines drawn in (y, z), whichever way their points wind

# ---------------------------------------------------------------- parameters
# Camera module (defaults: the common 32 x 32 mm UVC board)
CAM_BOARD = 32.0          # board edge length
CAM_BOARD_T = 1.6         # PCB thickness
CAM_HOLE_PITCH = 28.0     # M2 holes on a square of this spacing
CAM_LENS_D = 15.0         # lens barrel diameter
CAM_STANDOFF = 4.0        # gap between board front and front plate (clears parts on the board's front)
CAM_REAR = 5.0            # room behind the board for its connector (not on any seller's page: measure)
CAM_FOV = 78.0            # diagonal field of view, degrees
M2_PILOT = 1.7            # blind pilot for the M2 screws (not in printer.py)
M2_PILOT_DEPTH = 5.0      # from the boss face into boss and plate

# LED ring light
RING_ID = 24.0
RING_OD = 40.0
RING_T = 2.5              # thickness at its edge: sellers give 2.0 to 2.5
RING_LIP = 1.2            # how far each rail's lip reaches over the ring's edge, and how thick the lip is
RING_POST_HEAD = 4.0      # head of the small screw that closes the open end
RING_POST_ANGLE = 22.0    # where it sits, degrees round from the middle of the open end, where the ring's wires leave

# Wrist-tilt servo interface (measured from mech/ref/Wrist_Roll_Pitch_SO101.step)
REF_STEP = HERE / "ref" / "Wrist_Roll_Pitch_SO101.step"
REF_AXIS_Z = 28.0         # the wrist-tilt axis in the reference frame: along X through y = 0, z = 28
HORN_FACE = 18.1          # inner faces of the reference part's two ears, either side of the middle: only compared with the STEP
HORN_SPAN = 36.4          # across the two horn faces of the real wrist-tilt servo, once it sits in the forearm: MEASURE it.
                          # 36.4 is the official simulation model; the reference part's ears are 36.2 apart
FIT_GAP = 0.05            # air left on each side between ear and horn
FIT_TOL = 0.1             # how far an ear may have to bend to meet its horn: a sheet of paper is this thick
HORN_HOLE = 4.95          # the four M3 holes sit at (+-4.95, +-4.95) from the axis
HORN_WALL = 3.0           # plastic under the screw head: leaves 3 mm of an M3x6 for the horn (2.1 mm of thread in the thinner horn)
M3_SHANK = 3.0
HUB_D = 8.4               # relief for the horn's centre screw
HUB_DEPTH = 2.0
HUB_SLOT = 6.2            # channel that screw head travels along when the head is pushed on
SCREW_HEAD_D = 5.4        # counterbore in the reference part
NECK_R = 12.0             # round tip of each ear, as on the reference part: the forearm's side wall turns just outside it
NECK_BED = 10.0           # from the axis to the neck's flat on the bed side
NECK_TOP = 11.0           # and to its other side: at the joint's two end stops the forearm's wall comes to 12.3 mm here

# Room the arm needs
KEEP_OUT = 23.0           # only the two necks come closer to the axis than this: the forearm and its motor
                          # holder sweep up to 20.0 mm out on the +Y side (mech/assembly.py checks it)

# Body
EAR_T = 6.0               # ear thickness: HORN_WALL plus a 3 mm counterbore
FRONT_T = 4.0             # front plate
BOSS_WALL = printer.STRUCT_WALL
NECK_FILLET = 3.0         # inside corner where a neck meets the wide part
TIE_SLOT = (4.0, 2.0)     # along Z, along Y: slots for cable ties through each ear
TIE_EDGE = 2.5            # plastic between the slot by the open end and that edge
TIE_HINGE_Y = 4.0         # the two slots near the hinge sit this far either side of the ear's middle
STALL_NM = 2.94           # stall torque of the 12 V STS3215; the 7.4 V one is weaker
PUSH_N = 90.0             # the hardest the arm can press the head against the desk along the lens (mech/loads.py checks it)
RING_EDGE = 1.0           # thickness of the ring light's board at its rim (thin on purpose: a thin rim presses harder)
RING_MU = 0.3             # friction of something dragging across the ring's face

# ---------------------------------------------------------------- derived
m3_hole = printer.SCREW_CLEARANCE["M3"]            # horizontal in print, no comp
cbore_d = SCREW_HEAD_D + 2 * printer.SLIDE_FIT
lens_hole = CAM_LENS_D + 2 * printer.SLIDE_FIT
seat_d = RING_OD + 2 * printer.SLIDE_FIT
board_env = CAM_BOARD + 2 * printer.SLIDE_FIT
boss_d = M2_PILOT + 2 * BOSS_WALL
x_in = HORN_SPAN / 2 + FIT_GAP                     # inner face of each ear
x_out = x_in + EAR_T
x_plate = max(x_out, seat_d / 2 + printer.MIN_WALL)   # half width of the plate and the ring rails
y_bed = -NECK_BED                                  # the face that lies on the printer bed
y_stop = y_bed + 2.0                               # lowest point of the ring's cradle
LENS_Y = y_stop + RING_OD / 2                      # the ring rests in the cradle
post_r = RING_OD / 2 + printer.SLIDE_FIT + RING_POST_HEAD / 2      # the screw's head just clears the ring's edge
post_x, post_y = post_r * sin(radians(RING_POST_ANGLE)), LENS_Y + post_r * cos(radians(RING_POST_ANGLE))
y_top = post_y + M2_PILOT / 2 + printer.MIN_WALL
tip_c = sqrt(NECK_R ** 2 - NECK_BED ** 2)          # the bed-side face ends on the round, this far from the axis: a 45 degree flat runs on from there
z_board_back = KEEP_OUT + CAM_REAR
z_board_front = z_board_back + CAM_BOARD_T
z_plate_in = z_board_front + CAM_STANDOFF
z_plate_out = z_plate_in + FRONT_T
z_ring_top = z_plate_out + RING_T + printer.SLIDE_FIT
z_far = z_ring_top + RING_LIP                      # the farthest point from the axis along the lens
tie_y = y_top - TIE_EDGE - TIE_SLOT[1] / 2         # the slot by the open end
tie_z = z_board_back - 1.0                         # beside the room behind the board, clear of the bosses
tie_hinge_z = KEEP_OUT - 1.0 - TIE_SLOT[0] / 2     # the two slots near the hinge: as near the axis as the servo leaves room
cam_holes = [(sx * CAM_HOLE_PITCH / 2, LENS_Y + sy * CAM_HOLE_PITCH / 2) for sx in (-1, 1) for sy in (-1, 1)]
horn_holes = [(sy * HORN_HOLE, sz * HORN_HOLE) for sy in (-1, 1) for sz in (-1, 1)]   # (y, z)
CRASH_N = STALL_NM * 1000 / z_far                  # the wrist-tilt servo at stall with the front of the head against something
assert PUSH_N >= STALL_NM * 1000 / y_top, "the wrist-tilt servo alone can press the far end harder than PUSH_N"


def to_ref(shape):
    """This script's frame -> the frame of the reference STEP (and of the MuJoCo mesh of that part)."""
    return Pos(0, 0, REF_AXIS_Z) * Rot(180, 0, 0) * shape


def _ear_outline():
    """Side view of one ear in (y, z): round tip, neck, wide part. On the bed side a 45 degree flat cuts the tip from the
    bed up to the round, so the tip prints without support and nothing of it lies outside NECK_R."""
    face = Polygon((y_bed, 0), (NECK_TOP, 0), (NECK_TOP, KEEP_OUT), (y_top, KEEP_OUT), (y_top, z_plate_out), (y_bed, z_plate_out), align=None)
    face += Circle(NECK_R)
    face -= Pos(y_bed - NECK_R, 0) * Rectangle(2 * NECK_R, 4 * NECK_R)      # the bed plane cuts the round tip
    face -= Polygon((y_bed, -tip_c), (-tip_c, y_bed), (y_bed - 1, y_bed - 1), align=None)   # and the flat cuts the corner that leaves
    r = NECK_FILLET
    face += Polygon((NECK_TOP - 1, KEEP_OUT - r), (NECK_TOP + r, KEEP_OUT - r), (NECK_TOP + r, KEEP_OUT + 1), (NECK_TOP - 1, KEEP_OUT + 1), align=None) \
        - Pos(NECK_TOP + r, KEEP_OUT - r) * Circle(r)
    assert len(face.faces()) == 1, "the ear outline did not join into one face"
    return face


def body():
    """The head before any hole is cut. check() measures the overhangs on this."""
    ear = _ear_outline()
    part = extrude(Plane.YZ.offset(x_in) * ear, EAR_T, dir=ALONG_X) + extrude(Plane.YZ.offset(-x_out) * ear, EAR_T, dir=ALONG_X)
    # front plate: camera behind it, ring light in front
    part += Pos(-x_plate, y_bed, z_plate_in) * Box(2 * x_plate, y_top - y_bed, FRONT_T, align=LO)
    for s in (-1, 1):
        # ring rail: a wall beside the ring and a lip over its edge, both running the whole height so they print without support
        part += Pos(s * (seat_d / 2 + x_plate) / 2, y_bed, z_plate_out) * Box(x_plate - seat_d / 2, y_top - y_bed, z_far - z_plate_out, align=(C, LO, LO))
        part += Pos(s * (seat_d - RING_LIP) / 2, y_bed, z_ring_top) * Box(RING_LIP, y_top - y_bed, z_far - z_ring_top, align=(C, LO, LO))
    # cradle under the ring: fills the two lower corners between the rails, so the ring's round rim rests in a round seat
    cradle = Pos(0, y_bed, z_plate_out) * Box(seat_d, LENS_Y + printer.SLIDE_FIT - y_bed, z_far - z_plate_out, align=(C, LO, LO))
    part += cradle - Pos(0, LENS_Y + printer.SLIDE_FIT, z_plate_out - 1) * Cylinder(seat_d / 2, z_far - z_plate_out + 2, align=(C, C, LO))
    # four camera bosses in the corners between plate and ears; a 45 degree underside so they print without support
    for x0 in (CAM_HOLE_PITCH / 2 - boss_d / 2, -x_in):
        for _, y in cam_holes[:2]:
            boss = Polygon((y - boss_d / 2 - CAM_STANDOFF, z_plate_in), (y - boss_d / 2, z_board_front),
                           (y + boss_d / 2, z_board_front), (y + boss_d / 2, z_plate_in), align=None)
            part += extrude(Plane.YZ.offset(x0) * boss, x_in - CAM_HOLE_PITCH / 2 + boss_d / 2, dir=ALONG_X)
    return part


def build():
    part = body()
    # lens bore and the M2 pilots (blind: the plate stays closed under the ring)
    part -= Pos(0, LENS_Y, z_board_front) * Cylinder(lens_hole / 2, z_far - z_board_front + 1, align=(C, C, LO))
    for x, y in cam_holes:
        part -= Pos(x, y, z_board_front) * Cylinder(M2_PILOT / 2, M2_PILOT_DEPTH, align=(C, C, LO))
    # pilot for the screw that closes the open end of the ring's rails
    part -= Pos(post_x, post_y, z_plate_in - 0.5) * Cylinder(M2_PILOT / 2, FRONT_T + 1, align=(C, C, LO))
    for s in (-1, 1):
        for y, z in horn_holes:
            part -= Pos(s * (x_in + EAR_T / 2), y, z) * Rot(0, 90, 0) * Cylinder(m3_hole / 2, EAR_T + 1)
            part -= Pos(s * (x_out - (EAR_T - HORN_WALL) / 2), y, z) * Rot(0, 90, 0) * Cylinder(cbore_d / 2, EAR_T - HORN_WALL)
        # relief for the horn's centre screw, and the channel it slides in along; the channel's upper side slopes so it prints
        part -= Pos(s * (x_in + HUB_DEPTH / 2), 0, 0) * Rot(0, 90, 0) * Cylinder(HUB_D / 2, HUB_DEPTH)
        slot = Polygon((s * x_in, -HUB_SLOT / 2), (s * (x_in + HUB_DEPTH), -HUB_SLOT / 2), (s * (x_in + HUB_DEPTH), HUB_SLOT / 2),
                       (s * x_in, HUB_SLOT / 2 + HUB_DEPTH), align=None)
        part -= extrude(Plane.XY.offset(-NECK_R - 1) * slot, NECK_R + 1, dir=(0, 0, 1))
        # cable tie slots: one by the open end, two near the hinge
        for y, z in ((tie_y, tie_z), (TIE_HINGE_Y, tie_hinge_z), (-TIE_HINGE_Y, tie_hinge_z)):
            part -= Pos(s * (x_in + EAR_T / 2), y, z) * Box(EAR_T + 1, TIE_SLOT[1], TIE_SLOT[0])
    return part


def overhang(shape, tol=0.05):
    """Area (mm2) of surface that faces the bed at more than 45 degrees from vertical and is not on the bed."""
    verts, tris = shape.tessellate(tol, 0.2)
    area = 0.0
    for a, b, c in tris:
        p, q, r = verts[a], verts[b], verts[c]
        n = (q - p).cross(r - p)
        if n.length > 1e-9 and n.Y / n.length < -0.7072 and min(p.Y, q.Y, r.Y) > y_bed + 0.01:
            area += n.length / 2
    return area


def _strips(strips):
    """Area, centroid and second moment of a section made of rectangles (width, from, to) along the bending depth.
    A negative width is a hole."""
    area = sum(w * (b - a) for w, a, b in strips)
    c = sum(w * (b - a) * (a + b) / 2 for w, a, b in strips) / area
    return area, c, sum(w * (b - a) ** 3 / 12 + w * (b - a) * ((a + b) / 2 - c) ** 2 for w, a, b in strips)


def under_heads(y, z):
    """mm of plastic under the horn screw heads at (y, z) on an ear: 0 off the ear or in a hole, less in the relief and channel."""
    on = (0 <= z <= KEEP_OUT and y_bed <= y <= NECK_TOP) or (hypot(y, z) <= NECK_R and y >= y_bed and y + z >= -NECK_BED - tip_c)
    if not on or any(hypot(y - hy, z - hz) < m3_hole / 2 for hy, hz in horn_holes):
        return 0.0
    if any(abs(y - sy) < TIE_SLOT[1] / 2 and abs(z - tie_hinge_z) < TIE_SLOT[0] / 2 for sy in (-TIE_HINGE_Y, TIE_HINGE_Y)):
        return 0.0
    if hypot(y, z) < HUB_D / 2 or (z < 0 and abs(y) < HUB_SLOT / 2 + printer.MIN_FEATURE):   # a skin thinner than that beside the channel does not print
        return HORN_WALL - HUB_DEPTH
    if z < 0 and HUB_SLOT / 2 <= y < HUB_SLOT / 2 + HUB_DEPTH:      # the channel's sloped side
        return HORN_WALL - (HUB_SLOT / 2 + HUB_DEPTH - y)
    return HORN_WALL


def horn_joint(torque, plastic, layers, hole=None):
    """Four M3 screws on the horn's 9.9 mm square carrying a torque (N*mm), with no help from friction.

    shortcut: assumes all four screws seat and share by stiffness. The holes have 0.2 mm of play, so two opposite screws
    may carry everything at first (on the head: bearing safety 1.7, tear-out 1.2, by an independent check), until the
    plastic gives and the others seat. Upgrade when the joint must hold 2 with loose screws: bound the two-screw case.

    plastic(y, z) gives the mm of plastic under the screw heads at a point (0 off the part). Each screw is as stiff as
    the plastic in the first millimetre behind its hole wall, and the four share the torque like springs: they turn
    about the group's stiffness centre, so a screw that pushes towards a channel carries less and its neighbours more.
    Returns the worst (bearing MPa, tear-out MPa, tear-out strength MPa) over both directions of torque.
    Tear-out is shear on the two planes from the hole to the edge, counted from the hole's front edge on. Those planes
    cross the layers at an angle, so the strength is the mix of pulling the layers apart and shearing them
    (layers: the directions the layers may be stacked in, as (y, z) unit vectors; the weakest counts).
    """
    r, step = (hole or m3_hole) / 2, 0.05
    bearing, tear = 0.0, (0.0, 1.0)
    for sense in (1, -1):
        push = [(-sense * z, sense * y) for y, z in horn_holes]
        for _ in range(4):                    # stiffness depends on the direction and the direction on the stiffness
            push = [(fy / hypot(fy, fz), fz / hypot(fy, fz)) for fy, fz in push]
            stiff = [min(plastic(y + (r + s) * fy, z + (r + s) * fz) for s in (0.2, 0.4, 0.6, 0.8, 1.0))
                     for (y, z), (fy, fz) in zip(horn_holes, push)]
            assert min(stiff) > 0, "a horn screw pushes on nothing"
            cy = sum(k * y for k, (y, _) in zip(stiff, horn_holes)) / sum(stiff)
            cz = sum(k * z for k, (_, z) in zip(stiff, horn_holes)) / sum(stiff)
            arm = [(y - cy, z - cz) for y, z in horn_holes]
            push = [(-sense * az, sense * ay) for ay, az in arm]
        spring = sum(k * (ay * ay + az * az) for k, (ay, az) in zip(stiff, arm))
        for (y, z), (ay, az), k in zip(horn_holes, arm, stiff):
            fy, fz = -sense * az / hypot(ay, az), sense * ay / hypot(ay, az)
            force = torque * k * hypot(ay, az) / spring
            bearing = max(bearing, force / (M3_SHANK * k))
            area = 0.0
            for side in (-1, 1):
                py, pz, s = y - side * (r + 0.01) * fz, z + side * (r + 0.01) * fy, r
                while s < 40 and plastic(py + s * fy, pz + s * fz) > 0:
                    area += min(plastic(py + s * fy, pz + s * fz), k) * step
                    s += step
            strength = min(1 / hypot(2 * c * sqrt(1 - c * c) / printer.Z_TENSILE, (2 * c * c - 1) / printer.Z_SHEAR)
                           for c in (min(1.0, abs(fy * ly + fz * lz)) for ly, lz in layers))
            if force / area / strength > tear[0] / tear[1]:
                tear = (force / area, strength)
    return bearing, tear[0], tear[1]


def strength():
    """Load cases, each as (stress in MPa, the strength it is held to, what it is). Beam theory, every wall counted solid.

    A servo cannot push harder than its stall torque, so each force is that torque over the lever the push has:
    CRASH_N across the lens at the front of the head (wrist-tilt servo, lever z_far) or sideways (pan servo, with the
    contact that far or further from the pan axis), and PUSH_N along the lens (the arm pressing the head on the desk).
    This covers what the arm does to itself. A hand twisting the head while it is powered is not bounded by it.
    The layers lie in the X-Z plane, so stress along X or Z is carried along the layers and stress along Y pulls them apart.
    """
    xy, zz = printer.XY_TENSILE, printer.Z_TENSILE
    torque = STALL_NM * 1000
    out = {}
    # 1. The whole stall torque through one neck: only the driven horn carries torque. Weakest section: across two
    #    screw holes, where each hole and its counterbore take a strip out of the ear, or across the two tie slots.
    holes = [(-t, y - d / 2, y + d / 2) for y in (-HORN_HOLE, HORN_HOLE) for t, d in ((HORN_WALL, m3_hole), (EAR_T - HORN_WALL, cbore_d))]
    slots = [(-EAR_T, y - TIE_SLOT[1] / 2, y + TIE_SLOT[1] / 2) for y in (-TIE_HINGE_Y, TIE_HINGE_Y)]
    neck = 0.0
    for cuts in (holes, slots):
        _, c, inertia = _strips([(EAR_T, y_bed, NECK_TOP)] + cuts)
        neck = max(neck, torque * max(NECK_TOP - c, c - y_bed) / inertia)
    out["neck: servo stall torque through one ear"] = (neck, xy, "along the layers")
    # 2. A push on the ring, which passes it to the plate: a beam between the ears, simply supported, the bore taken out.
    #    The cradle's thinnest part stands on its front, so the section is not symmetric.
    _, c, inertia = _strips([(y_top - y_bed - lens_hole, z_plate_in, z_plate_out), (y_stop - y_bed, z_plate_out, z_far)])
    moment = PUSH_N * 2 * x_in / 4
    out["front plate: push on the ring, back face"] = (moment * (c - z_plate_in) / inertia, xy, "along the layers")
    out["front plate: the same push, front of the cradle"] = (moment * (z_far - c) / inertia, printer.BEARING, "compression")
    # 3. A push along the axis on the front plate: both ears bend sideways, held straight at both ends.
    #    Section: across two screw holes and their counterbores.
    cuts = [(-d, a, b) for d, a, b in ((m3_hole, 0, HORN_WALL), (cbore_d, HORN_WALL, EAR_T)) for _ in (0, 1)]
    _, c, inertia = _strips([(NECK_BED + NECK_TOP, 0, EAR_T)] + cuts)
    free = z_plate_in - HORN_HOLE
    out["ears: push along the axis"] = ((CRASH_N / 2 * free / 2) * max(c, EAR_T - c) / inertia, xy, "along the layers")
    # 4. A push along the lens on the far end of the wide part: it bends on the two necks, across the layers.
    #    Section at y = NECK_TOP: two ear strips and the plate between them, the bore's chord taken out.
    chord = 2 * sqrt(max(0.0, (lens_hole / 2) ** 2 - (NECK_TOP - LENS_Y) ** 2))
    _, c, inertia = _strips([(2 * EAR_T, KEEP_OUT, z_plate_out), (2 * x_in - chord, z_plate_in, z_plate_out)])
    out["wide part on the necks: push on its far end"] = (PUSH_N * (y_top - NECK_TOP) * max(z_plate_out - c, c - KEEP_OUT) / inertia, zz, "across the layers")
    # 5. The four screws of the driven horn at stall. The two holes by the tip open into the channel for the horn's centre
    #    screw, so whichever of them pushes towards it has little behind it: horn_joint() shares the torque accordingly.
    bearing, tear, tear_strength = horn_joint(torque, under_heads, [(1.0, 0.0)])
    out["horn screws: bearing on the hole wall"] = (bearing, printer.BEARING, "compression")
    out["horn screws: tearing out to the edge"] = (tear, tear_strength, "shear at an angle to the layers")
    # 6. Something catches the ring's upper rim and pushes it down into its cradle: a round rim in a slightly larger
    #    round seat touches over a strip (Hertz, line contact). The cradle then has to shear off the plate there:
    #    its foot on the plate and the two cuts beside the strip.
    r1, r2 = RING_OD / 2, seat_d / 2
    half = sqrt(4 * CRASH_N * r1 * r2 / (r2 - r1) / (pi * RING_EDGE * printer.E_STIFF / (1 - 0.35 ** 2)))
    out["ring in its cradle: pressure where they touch"] = (2 * CRASH_N / (pi * half * RING_EDGE), printer.BEARING, "compression")
    block = (2 * half + 2 * (z_far - z_plate_out)) * (y_stop - y_bed)
    out["ring in its cradle: the cradle shearing off"] = (CRASH_N / block, printer.Z_SHEAR, "shear between layers")
    # 7. Something drags across the ring's face towards the open end: friction is all that can push the ring that way,
    #    and the small screw's pilot hole has to hold it.
    edge = y_top - post_y - M2_PILOT / 2
    out["ring screw: ring dragged to the open end"] = (RING_MU * PUSH_N / (2 * edge * FRONT_T), printer.Z_SHEAR, "shear between layers")
    return out


def fit(bend):
    """MPa an ear carries for good when the horn screws bend it sideways by bend mm: a beam held flat at the screw row and
    built in at the plate, with the stress taken where it is thinnest, through the two screw holes and their counterbores."""
    width, span = NECK_TOP - y_bed, z_plate_in - HORN_HOLE
    moment = 6 * printer.E_STIFF * (width * EAR_T ** 3 / 12) * bend / span ** 2
    _, c, inertia = _strips([(width, 0, EAR_T), (-2 * m3_hole, 0, HORN_WALL), (-2 * cbore_d, HORN_WALL, EAR_T)])
    return moment * max(c, EAR_T - c) / inertia


def measure_interface(ref):
    """Re-measure the horn interface on the reference so a changed STEP fails loudly."""
    holes, hub = [], []
    for f in ref.faces():
        if f.geom_type.name != "CYLINDER" or abs(f.axis_of_rotation.direction.X) < 0.99:
            continue
        c, bb = f.center(CenterOf.BOUNDING_BOX), f.bounding_box()
        if abs(f.radius - 1.6) < 0.05:
            holes.append((round(c.Y, 2), round(c.Z - REF_AXIS_Z, 2), round(min(abs(bb.min.X), abs(bb.max.X)), 2), round(bb.size.X, 2)))
        if abs(f.radius - HUB_D / 2) < 0.05:
            hub.append(round(bb.size.X, 2))
    return sorted(holes), sorted(hub)


def check(part):
    ref = import_step(str(REF_STEP))
    holes, hub = measure_interface(ref)
    want = sorted((y, z, HORN_FACE, HORN_WALL) for y, z in horn_holes for _ in (0, 1))
    assert holes == want, holes
    assert hub == [HUB_DEPTH, HUB_DEPTH], hub
    # our holes land on the reference holes once the part is in the reference frame
    ours = sorted((round(c.Y, 2), round(c.Z - REF_AXIS_Z, 2)) for f in to_ref(part).faces()
                  if f.geom_type.name == "CYLINDER" and abs(f.radius - m3_hole / 2) < 0.01
                  for c in [f.center(CenterOf.BOUNDING_BOX)])
    assert sorted(set(ours)) == sorted(set((y, z) for y, z, *_ in want)), ours
    # walls, all derived from the parameters
    walls = {
        "plastic under the M3 heads": HORN_WALL,
        "front plate": FRONT_T,
        "ring rail": x_plate - seat_d / 2,
        "ring lip": RING_LIP,
        "lens hole to ring's inner edge": (RING_ID - lens_hole) / 2,       # the ring must not cover the lens
        "boss wall": (boss_d - M2_PILOT) / 2,
        "M2 pilot to the plate front": FRONT_T + CAM_STANDOFF - M2_PILOT_DEPTH,
        "counterbore to the round tip": NECK_R - HORN_HOLE * 2 ** 0.5 - cbore_d / 2,
        "counterbore to the tip's flat": (NECK_BED + tip_c) / 2 ** 0.5 - HORN_HOLE * 2 ** 0.5 - cbore_d / 2,
        "counterbore to the neck side": NECK_BED - HORN_HOLE - cbore_d / 2,
        "tie slot to the ear edge": TIE_EDGE,
        "hinge tie slots to the screw heads": tie_hinge_z - TIE_SLOT[0] / 2 - HORN_HOLE - cbore_d / 2,
        "ring screw to the plate edge": y_top - post_y - M2_PILOT / 2,
        "tie slot clear of the camera boss, along the lens": z_board_front - (tie_z + TIE_SLOT[0] / 2),
        "hub relief to the M3 holes": HORN_HOLE * 2 ** 0.5 - HUB_D / 2 - m3_hole / 2,
        "lens hole to boss": CAM_HOLE_PITCH / 2 * 2 ** 0.5 - boss_d / 2 - lens_hole / 2,
        "cradle under the ring": y_stop - y_bed,
        "board to ear": x_in - board_env / 2,
    }
    # (the two M3 holes by the tip come within HORN_HOLE - HUB_SLOT / 2 - m3_hole / 2 = 0.15 mm of the channel, as on the
    #  official part: that skin does not print, the holes open into the channel, and horn_joint() counts it as open)
    floor = {"ring lip": printer.MIN_FEATURE, "hub relief to the M3 holes": printer.MIN_FEATURE, "board to ear": 0.5,
             "tie slot clear of the camera boss, along the lens": 0.5}
    bad = {k: round(v, 2) for k, v in walls.items() if v < floor.get(k, printer.MIN_WALL) - 1e-9}
    assert not bad, f"walls too thin: {bad}"
    assert EAR_T - HORN_WALL >= 1.0, "no room for the screw heads"
    assert y_top - LENS_Y >= RING_OD / 2 and LENS_Y - board_env / 2 >= y_bed, "ring or board sticks out of the head"
    # nothing of the head shows in the picture, even with the front of the lens right back at the board
    cone = min(atan2(lens_hole / 2, z_plate_out - z_board_front), atan2(RING_ID / 2, z_plate_out + RING_T - z_board_front),
               atan2(seat_d / 2 - RING_LIP, z_far - z_board_front))
    assert degrees(cone) > CAM_FOV / 2 + 2, f"the head shows in the picture beyond {2 * degrees(cone):.0f} degrees"
    # prints without support: no overhang on the body, and every hole is a short bridge
    over = overhang(body())
    assert over < 1.0, f"{over:.1f} mm2 of overhang in the print orientation"
    assert lens_hole <= printer.MAX_BRIDGE and max(HUB_D, TIE_SLOT[0], cbore_d) <= printer.MAX_BRIDGE
    # strong enough
    loads = strength()
    weak = {k: round(s / v, 2) for k, (v, s, _) in loads.items() if s / v < printer.SAFETY}
    assert not weak, f"safety factor below {printer.SAFETY}: {weak}"
    # camera holes and lens bore are clear, and the board, its rear parts and the ring have their room
    eps = 0.05
    for x, y in cam_holes:
        probe = Pos(x, y, z_board_front) * Cylinder(M2_PILOT / 2 - eps, M2_PILOT_DEPTH - eps, align=(C, C, LO))
        assert (part & probe).volume < 1e-3, f"M2 hole at {x:.1f},{y:.1f} blocked"
        driver = Pos(x, y, -50) * Cylinder(2.0, 50 + z_board_back - eps, align=(C, C, LO))     # screwdriver from behind, before the head goes on
        assert (part & driver).volume < 1e-3, f"no screwdriver path to the M2 screw at {x:.1f},{y:.1f}"
    lens_probe = Pos(0, LENS_Y, z_board_front) * Cylinder(lens_hole / 2 - eps, 100, align=(C, C, LO))
    assert (part & lens_probe).volume < 1e-3, "lens bore blocked"
    board = Pos(0, LENS_Y, KEEP_OUT) * Box(board_env, board_env, z_board_front - KEEP_OUT - eps, align=(C, C, LO))
    assert (part & board).volume < 1e-3, "camera board or its rear parts hit the head"
    ring = Pos(0, LENS_Y, z_plate_out + eps) * Cylinder(RING_OD / 2, RING_T, align=(C, C, LO))
    assert (part & ring).volume < 1e-3, "ring light does not fit its seat"
    slide = Pos(0, LENS_Y, z_plate_out + eps) * Box(RING_OD, 100, RING_T, align=(C, LO, LO))
    assert (part & slide).volume < 1e-3, "ring light cannot slide in from the open end"
    assert 3.0 <= post_x - RING_POST_HEAD / 2 and post_x + RING_POST_HEAD / 2 <= seat_d / 2 - RING_LIP, \
        "the ring's screw is in the way of the wires or of a rail"
    for s in (-1, 1):                                    # straight screwdriver path to every M3 head
        for y, z in horn_holes:
            path = Pos(s * (x_out + 50), y, z) * Rot(0, 90, 0) * Cylinder(cbore_d / 2 - eps, 100)
            assert (part & path).volume < 1e-3, "screwdriver path to an M3 head blocked"
    assert len(part.solids()) == 1, f"{len(part.solids())} solids"
    printer.check_fits(part)
    return walls, loads, over


def render(part, path, size=900):
    """Flat-shaded painter's-algorithm render with numpy + PIL (no GUI needed)."""
    import numpy as np
    from PIL import Image, ImageDraw

    v, t = part.tessellate(0.05, 0.3)
    tris = np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t)]
    views = [("from the lens side", 25.0, 150.0), ("from behind: horn faces, camera bosses", 25.0, -35.0)]   # (name, elevation, azimuth) degrees
    img = Image.new("RGB", (size * 2, size), (245, 246, 248))
    draw = ImageDraw.Draw(img)
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    allv = tris.reshape(-1, 3)
    centre = (allv.min(0) + allv.max(0)) / 2
    scale = 0.95 * size / np.linalg.norm(allv.max(0) - allv.min(0))
    # draw with the lens axis (Z) up the picture: swap axes so the view maths below can treat "up" as Z
    for i, (name, el, az) in enumerate(views):
        e, a = np.radians(el), np.radians(az)
        right = np.array([np.cos(a), np.sin(a), 0.0])
        fwd = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])  # view direction
        up = np.cross(right, fwd)
        n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        shade = 0.35 + 0.65 * np.clip(np.abs(n @ light), 0, 1)
        c = tris - centre
        sx = size * i + size / 2 + (c @ right) * scale
        sy = size / 2 - (c @ up) * scale
        depth = (c @ fwd).mean(1)
        for k in np.argsort(-depth):
            draw.polygon(list(zip(sx[k], sy[k])), fill=tuple(int(236 * shade[k]) for _ in range(3)))
        draw.text((size * i + 20, 20), f"{name}  (+Z = lens axis, X = wrist-tilt axis)", fill=(40, 40, 40))
    img.save(path)


def main():
    part = build()
    walls, loads, over = check(part)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    export_step(to_ref(part), str(out / "camera_mount.step"))
    export_stl(to_ref(part), str(out / "camera_mount.stl"), tolerance=0.02, angular_tolerance=0.1)
    # the same part lying on its print face (Z up in the slicer), so nobody has to pick the face
    export_stl(Pos(0, 0, -y_bed) * Rot(90, 0, 0) * part, str(out / "camera_mount_print.stl"), tolerance=0.02, angular_tolerance=0.1)
    bb = part.bounding_box()
    print(f"bounding box: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm (X along the wrist-tilt axis, Y up on the printer, Z along the lens)")
    print(f"volume: {part.volume / 1000:.1f} cm3  (about {part.volume * 1.24e-3:.0f} g of PLA printed solid)")
    print(f"lens: {LENS_Y:.1f} mm off the axis; board front {z_board_front:.1f}, plate front {z_plate_out:.1f}, farthest point {z_far:.1f} mm from the axis")
    print("min walls:", {k: round(v, 2) for k, v in walls.items()})
    print(f"overhang outside holes and slots, in the print orientation: {over:.2f} mm2")
    print(f"load cases at {CRASH_N:.0f} N (servo stall {STALL_NM} N*m at {z_far:.1f} mm):")
    for k, (v, s, how) in loads.items():
        print(f"  {k:48s} {v:5.1f} MPa {how}, safety factor {s / v:4.1f} on {s:.0f} MPa")
    neck = loads["neck: servo stall torque through one ear"][0]
    print(f"fit (a forced bend, so it relaxes with time; printed, not asserted). Ears {2 * x_in:.2f} mm apart for horns {HORN_SPAN} mm across:")
    for what, bend in ((f"the screws pull each ear in by the {FIT_GAP} mm gap", fit(FIT_GAP)), (f"an ear that has to bend {FIT_TOL} mm", fit(FIT_TOL))):
        print(f"  {what}: {bend:.1f} MPa in the neck for good, {neck + bend:.1f} MPa with the stall torque on top, "
              f"safety factor {printer.XY_TENSILE / (neck + bend):.1f}; with that servo limited to half its torque {printer.XY_TENSILE / (neck / 2 + bend):.1f}")
    render(part, out / "camera_mount.png")
    print("all asserts passed")
    return part


if __name__ == "__main__":
    main()
