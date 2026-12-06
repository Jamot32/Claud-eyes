"""Wrist camera mount for the Claud-eyes SO-ARM101 inspection arm.

Bolts to the -Y face of the SO-ARM101 follower Wrist_Roll part (fixed jaw +
gripper servo housing) using the two M3 hex-nut recesses that TheRobotStudio's
official "Hex-Nut Recess Wrist Camera" also uses. A 32 x 32 mm USB camera
module hangs under a front plate with its lens pointing +Z, parallel to the
tool (straight down when the gripper points down). A rimmed seat on the front
face holds a small LED ring light around the lens.

Frame: the native frame of mech/ref/Wrist_Roll_Follower_SO101.step
(+Z = along the fixed jaw toward the tool tip, z=0 = wrist-pitch horn face).
Exports are in this frame so they overlay the reference in CAD.

Measured wrist interface (from the reference STEP, see measure_interface()):
  flat pad at y = -24.22 (normal -Y), x -10.71..13.17, z 8.95..29.26
  2x M3 clearance holes, dia 3.2, centres (x=-5.0, z=24.35) and (x=3.1, z=24.35)
  -> 8.1 mm pitch along X, 3.5 mm wall, M3 hex-nut recess 5.6 mm A/F x 3.3 mm
     deep on the inside (servo pocket side).

Print: lay the contact face (y = -24.32) on the bed. Then the M3 holes are
vertical, the front plate and gussets are vertical walls, and the lens hole
is a short 15.6 mm horizontal bridge. The four camera standoffs are 4 mm
horizontal stubs in this orientation: enable supports for them (support
blockers elsewhere). 0.12 mm layers (docs/printer.md).
In this orientation a push on the plate pulls the layers apart, so the two
gussets run the whole plate length and check() holds the plate to
printer.Z_TENSILE at CRASH_N (docs/strength.md). Print with 4 walls so the
plate and gussets come out solid, as that check assumes.
Assembly order: bolt the mount to the wrist first, then the camera; the board
covers the M3 screw path. The camera's lens-holder base must fit in the
CAM_STANDOFF gap or through the lens bore. The gussets close both sides under
the plate, so the camera cable leaves towards the far edge.
Hardware: 2x M3x8 socket head + 2x M3 hex nut (in the wrist recesses),
4x M2 self-tapping screws (spare Feetech servo screws) for the camera board.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import printer  # noqa: E402
from build123d import (  # noqa: E402
    Align, Box, CenterOf, Cylinder, Location, Mode, Plane, Polygon, Pos, Rot,
    export_step, export_stl, extrude, import_step,
)

# ---------------------------------------------------------------- parameters
# Camera module (defaults: common 32x32 mm UVC board)
CAM_BOARD = 32.0          # board edge length
CAM_BOARD_T = 1.6         # PCB thickness
CAM_HOLE_PITCH = 28.0     # M2 holes on a square of this spacing
CAM_LENS_D = 15.0         # lens barrel diameter
CAM_STANDOFF = 4.0        # gap between board front and front plate (clears front parts)
M2_PILOT = 1.7            # blind pilot for M2 self-tapping screws (not in printer.py)
M2_PILOT_DEPTH = 5.0      # from standoff tip into standoff + plate

# LED ring light
RING_ID = 20.0
RING_OD = 40.0
RING_T = 1.6              # ring PCB thickness = rim height
RING_RIM = printer.MIN_WALL
RING_WIRE_SLOT = 4.0      # gap in the rim for the ring's wires

# Wrist interface (measured from mech/ref/Wrist_Roll_Follower_SO101.step)
WRIST_STEP = HERE / "ref" / "Wrist_Roll_Follower_SO101.step"
PAD_Y = -24.22                            # outer face of the wrist pad
PAD_X = (-10.71, 13.17)
PAD_Z = (8.95, 29.26)
M3_HOLES_XZ = [(-5.0, 24.35), (3.1, 24.35)]  # 8.1 mm pitch
WRIST_WALL = 3.5                          # pad wall the screw passes through
NUT_T = 2.4                               # M3 hex nut thickness (recess is 3.3 deep)
SCREW_LEN = 8.0                           # M3x8 as in the official mount
M3_HEAD_D = 5.5                           # socket head
MIN_NUT_ENGAGE = 1.5

# Mount body
GAP = printer.PRESS_FIT                   # nominal gap to wrist pad (screws pull it tight)
BACK_T = 4.8                              # back plate thickness (along -Y)
CLAMP_T = printer.STRUCT_WALL             # material left under the screw heads
FRONT_T = 3.0                             # front plate thickness (along Z)
Z_TOP = 32.5                              # front face of the front plate (ring sits here)
GUSSET_T = printer.STRUCT_WALL
GUSSET_TIP = 2.0                          # gusset depth left at the far plate edge
CRASH_N = 50.0                            # a wrist servo stalling (2.94 N*m) with the far plate edge, 68 mm out, against the desk: 43 N
CAM_X = sum(x for x, _ in M3_HOLES_XZ) / 2  # camera centred on the screw pair

# ---------------------------------------------------------------- derived
m3_hole = printer.SCREW_CLEARANCE["M3"] + printer.VERTICAL_HOLE_COMP   # vertical in print
cbore_d = M3_HEAD_D + 2 * printer.SLIDE_FIT + printer.VERTICAL_HOLE_COMP
lens_hole = CAM_LENS_D + 2 * printer.SLIDE_FIT     # horizontal in print, no comp
seat_d = RING_OD + 2 * printer.SLIDE_FIT
rim_od = seat_d + 2 * RING_RIM
board_env = CAM_BOARD + 2 * printer.SLIDE_FIT
standoff_d = M2_PILOT + 2 * printer.STRUCT_WALL
plate_w = max(rim_od, board_env + 2 * (GUSSET_T + 0.5))
y_contact = PAD_Y - GAP
y_back_out = y_contact - BACK_T
y_plate_far = y_contact - plate_w
CAM_Y = (y_contact + y_plate_far) / 2
z_plate_bot = Z_TOP - FRONT_T
z_board_front = z_plate_bot - CAM_STANDOFF
back_x = (CAM_X - plate_w / 2, CAM_X + plate_w / 2)  # full width so the gussets land on it; all at y < pad, clear of the wrist
back_z = (PAD_Z[0] + 0.2, Z_TOP)
cam_holes = [(CAM_X + sx * CAM_HOLE_PITCH / 2, CAM_Y + sy * CAM_HOLE_PITCH / 2)
             for sx in (-1, 1) for sy in (-1, 1)]


def build():
    # back plate against the wrist pad (XZ plane)
    back = Box(back_x[1] - back_x[0], BACK_T, back_z[1] - back_z[0],
               align=(Align.MIN, Align.MAX, Align.MIN)).moved(
        Location((back_x[0], y_contact, back_z[0])))
    # front plate (XY plane), carries camera below and ring light on top
    front = Box(plate_w, plate_w, FRONT_T, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(
        Location((CAM_X, CAM_Y, z_plate_bot)))
    part = back + front
    # ring light rim, with a wire slot toward the wrist
    rim = Pos(CAM_X, CAM_Y, Z_TOP) * (Cylinder(rim_od / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
                                     - Cylinder(seat_d / 2, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    rim -= Pos(CAM_X, CAM_Y + rim_od / 2, Z_TOP) * Box(RING_WIRE_SLOT, rim_od, RING_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part += rim
    # camera standoffs hanging below the front plate
    for x, y in cam_holes:
        part += Pos(x, y, z_board_front) * Cylinder(standoff_d / 2, CAM_STANDOFF, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # two gussets outside the board envelope (YZ plane), tapering over the whole plate length:
    # a plate left bare beyond a short gusset bends across the layers and is the first thing to snap
    quad = [(y_back_out, z_plate_bot), (y_back_out, back_z[0]), (y_plate_far, z_plate_bot - GUSSET_TIP), (y_plate_far, z_plate_bot)]
    for sx in (-1, 1):
        x0 = CAM_X + sx * (plate_w / 2 - GUSSET_T / 2)
        part += extrude(Plane.YZ.offset(x0) * Polygon(*quad, align=None), GUSSET_T / 2, both=True)
    # cuts: lens hole, M2 pilots (blind, front face stays solid under the ring), M3 holes + counterbores
    part -= Pos(CAM_X, CAM_Y, 0) * Cylinder(lens_hole / 2, 200)
    for x, y in cam_holes:
        part -= Pos(x, y, z_board_front) * Cylinder(M2_PILOT / 2, M2_PILOT_DEPTH, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, z in M3_HOLES_XZ:
        part -= Pos(x, y_contact, z) * Rot(90, 0, 0) * Cylinder(m3_hole / 2, BACK_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
        part -= Pos(x, y_back_out + (BACK_T - CLAMP_T), z) * Rot(90, 0, 0) * Cylinder(cbore_d / 2, BACK_T - CLAMP_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return part


def plate_stress(force):
    """Peak bending stress (MPa) along the front plate for a force on its far edge, either way along Z.

    Beam theory on the plate plus the two gussets, with the lens bore taken out. In the print
    orientation this stress pulls the layers apart, so it is checked against printer.Z_TENSILE.
    """
    length, root_h, peak = plate_w - BACK_T, z_plate_bot - back_z[0], 0.0
    for i in range(int(length / 0.1)):
        s = 0.1 * i                                   # distance from the back plate
        dy = abs(y_back_out - s - CAM_Y)
        w = plate_w - (2 * (lens_hole ** 2 / 4 - dy ** 2) ** 0.5 if dy < lens_hole / 2 else 0.0)
        h = root_h - (root_h - GUSSET_TIP) * s / length
        a1, a2 = w * FRONT_T, 2 * GUSSET_T * h
        zb = (a1 * FRONT_T / 2 + a2 * (FRONT_T + h / 2)) / (a1 + a2)   # neutral axis, from the front face
        inertia = (w * FRONT_T ** 3 / 12 + a1 * (zb - FRONT_T / 2) ** 2
                   + 2 * GUSSET_T * h ** 3 / 12 + a2 * (FRONT_T + h / 2 - zb) ** 2)
        peak = max(peak, force * (length - s) * max(zb, FRONT_T + h - zb) / inertia)
    return peak


def measure_interface(wrist):
    """Re-measure the M3 pattern from the reference so a changed STEP fails loudly."""
    holes = []
    for f in wrist.faces():
        if f.geom_type.name == "CYLINDER" and abs(f.radius - 1.6) < 0.05:
            c = f.center(CenterOf.BOUNDING_BOX)
            if c.Y < -20 and abs(f.axis_of_rotation.direction.Y) > 0.99:
                holes.append((round(c.X, 2), round(c.Z, 2)))
    return sorted(holes)


def check(part, wrist):
    # interface matches the reference
    assert measure_interface(wrist) == sorted(M3_HOLES_XZ), measure_interface(wrist)
    assert abs(wrist.bounding_box().min.Y - PAD_Y) < 0.01
    # walls, all derived from the parameters
    pitch_m3 = abs(M3_HOLES_XZ[1][0] - M3_HOLES_XZ[0][0])
    walls = {
        "clamp under head": CLAMP_T,
        "front plate": FRONT_T,
        "ring rim": (rim_od - seat_d) / 2,
        "lens hole to ring seat edge": (RING_ID - lens_hole) / 2,  # ring must not cover the lens
        "standoff wall": (standoff_d - M2_PILOT) / 2,
        "M2 pilot to front face": FRONT_T + CAM_STANDOFF - M2_PILOT_DEPTH,
        "web between M3 counterbores": pitch_m3 - cbore_d,
        "M3 cbore to front plate": z_plate_bot - (M3_HOLES_XZ[0][1] + cbore_d / 2),
        "M3 cbore to back plate bottom": M3_HOLES_XZ[0][1] - cbore_d / 2 - back_z[0],
        "gusset": GUSSET_T,
        "lens hole to M2 standoff": CAM_HOLE_PITCH / 2 * 2 ** 0.5 - standoff_d / 2 - lens_hole / 2,
        "plate edge outside rim": (plate_w - rim_od) / 2 + RING_RIM,
    }
    bad = {k: round(v, 2) for k, v in walls.items() if v < printer.MIN_WALL - 1e-9}
    assert not bad, f"walls below MIN_WALL {printer.MIN_WALL}: {bad}"
    assert CLAMP_T >= printer.STRUCT_WALL
    # crash load: the plate must not snap across the layers
    stress = plate_stress(CRASH_N)
    assert printer.Z_TENSILE / stress >= printer.SAFETY, f"plate stress {stress:.1f} MPa at {CRASH_N} N"
    # screw reaches the nut
    engage = SCREW_LEN - CLAMP_T - GAP - WRIST_WALL
    assert MIN_NUT_ENGAGE <= engage <= NUT_T + 0.9, engage
    # camera holes and lens bore are clear of material
    eps = 0.05
    for x, y in cam_holes:
        probe = Pos(x, y, z_board_front) * Cylinder(M2_PILOT / 2 - eps, M2_PILOT_DEPTH - eps, align=(Align.CENTER, Align.CENTER, Align.MIN))
        assert (part & probe).volume < 1e-3, f"M2 hole at {x:.1f},{y:.1f} blocked"
    lens_probe = Pos(CAM_X, CAM_Y, z_board_front) * Cylinder(lens_hole / 2 - eps, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
    assert (part & lens_probe).volume < 1e-3, "lens bore blocked"
    # board envelope sits free between the gussets, below the standoffs
    board = Pos(CAM_X, CAM_Y, z_board_front - CAM_BOARD_T - eps) * Box(board_env, board_env, CAM_BOARD_T, align=(Align.CENTER, Align.CENTER, Align.MIN))
    assert (part & board).volume < 1e-3, "camera board envelope hits the mount"
    assert (wrist & board).volume < 1e-3, "camera board envelope hits the wrist"
    # straight screwdriver path along -Y to both M3 heads
    for x, z in M3_HOLES_XZ:
        path = Pos(x, y_back_out + (BACK_T - CLAMP_T), z) * Rot(90, 0, 0) * Cylinder(cbore_d / 2 - eps, 100, align=(Align.CENTER, Align.CENTER, Align.MIN))
        assert (part & path).volume < 1e-3, f"screwdriver path to M3 at x={x} blocked"
    # no clash with the wrist reference body
    clash = (part & wrist).volume
    assert clash < 1e-3, f"mount intersects wrist: {clash:.3f} mm^3"
    # one printable solid, nothing outside the plate footprint in X
    assert len(part.solids()) == 1, f"{len(part.solids())} solids"
    assert abs(part.bounding_box().size.X - plate_w) < 1e-6, part.bounding_box().size.X
    printer.check_fits(part)
    return walls, engage, stress


def render(part, wrist, path, size=900):
    """Flat-shaded painter's-algorithm render with numpy + PIL (no GUI needed)."""
    import numpy as np
    from PIL import Image, ImageDraw

    def mesh(shape, tol):
        v, t = shape.tessellate(tol, 0.3)
        v = np.array([(p.X, p.Y, p.Z) for p in v])
        return v[np.array(t)]

    views = [("iso from -X -Y", 30.0, -35.0), ("from -Y (camera side)", 0.0, 0.0)]  # (name, elevation, azimuth) degrees
    img = Image.new("RGB", (size * 2, size), (245, 246, 248))
    draw = ImageDraw.Draw(img)
    light = np.array([0.4, -0.6, 0.7]); light /= np.linalg.norm(light)
    groups = [(mesh(wrist, 0.3), (150, 155, 165)), (mesh(part, 0.05), (236, 236, 232))]
    allv = np.concatenate([g[0].reshape(-1, 3) for g in groups])
    centre = (allv.min(0) + allv.max(0)) / 2
    scale = 1.1 * size / np.linalg.norm(allv.max(0) - allv.min(0))
    for i, (name, el, az) in enumerate(views):
        e, a = np.radians(el), np.radians(az)
        right = np.array([np.cos(a), np.sin(a), 0.0])
        fwd = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])  # view direction
        up = np.cross(right, fwd)
        polys = []
        for tris, col in groups:
            n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
            n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            shade = 0.35 + 0.65 * np.clip(np.abs(n @ light), 0, 1)
            c = tris - centre
            sx = size * i + size / 2 + (c @ right) * scale
            sy = size / 2 - (c @ up) * scale
            depth = (c @ fwd).mean(1)
            for k in range(len(tris)):
                polys.append((depth[k], list(zip(sx[k], sy[k])), tuple(int(v * shade[k]) for v in col)))
        for _, pts, col in sorted(polys, key=lambda p: -p[0]):
            draw.polygon(pts, fill=col)
        draw.text((size * i + 20, 20), f"{name}  (+Z = lens axis, toward tool tip)", fill=(40, 40, 40))
    img.save(path)


def main():
    wrist = import_step(str(WRIST_STEP))
    part = build()
    walls, engage, stress = check(part, wrist)
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    export_step(part, str(out / "camera_mount.step"))
    export_stl(part, str(out / "camera_mount.stl"), tolerance=0.02, angular_tolerance=0.1)
    bb = part.bounding_box()
    print(f"bounding box: {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm  "
          f"min {tuple(round(v, 2) for v in bb.min)} max {tuple(round(v, 2) for v in bb.max)}")
    print(f"volume: {part.volume:.0f} mm^3  (~{part.volume * 1.24e-3:.1f} g PLA solid)")
    print(f"wrist interface: M3 holes {M3_HOLES_XZ} (x, z) on pad y={PAD_Y}; pitch "
          f"{abs(M3_HOLES_XZ[1][0] - M3_HOLES_XZ[0][0]):.1f} mm; nut engagement {engage:.1f} mm")
    print(f"camera: lens axis +Z at x={CAM_X:.2f}, y={CAM_Y:.2f}; ring seat dia {seat_d:.1f} at z={Z_TOP}")
    print("min walls:", {k: round(v, 2) for k, v in walls.items()})
    print(f"crash load {CRASH_N:.0f} N on the far plate edge: {stress:.1f} MPa across the layers, "
          f"safety factor {printer.Z_TENSILE / stress:.1f} on {printer.Z_TENSILE:.0f} MPa")
    render(part, wrist, out / "camera_mount.png")
    print("all asserts passed")
    return part, wrist


if __name__ == "__main__":
    main()
