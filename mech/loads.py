"""Weights and strength of every part and component of the 4-servo camera arm. Numbers behind docs/strength.md.

Runs on the assembled model from mech/assembly.py (official SO-101 arm, hand removed, our camera head on the
wrist-tilt servo), with every part given its real weight: sliced grams for the printed parts, data-sheet or
estimated grams for the bought ones.

1. Weight of every part, and the torque each servo must hold in any pose.
2. Each servo option against that torque: maker's rated load, stall margin, heat while holding, a move.
3. Every printed part at the stall torque of the servo that loads it, and at the working load for fatigue.
4. Every bought component against its own limit: screws, driver board, servo cable, supply, ring light, clamps.

Asserts cover the 12 V design. The lower-voltage servo options are printed with pass or fail.
Needs the model (python arm_mcp/fetch_model.py) and the official STL files (python mech/so101/fetch.py).

Run: <venv>/bin/python mech/loads.py
"""
import itertools
import pathlib
import sys

import mujoco
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import assembly  # noqa: E402
import camera_mount as cm  # noqa: E402
import printer  # noqa: E402

STL = HERE / "so101" / "stl"
G = 9.81
KGCM = 0.0981                 # 1 kg.cm in N*m

# ---------------------------------------------------------------- weights, grams
# Printed parts: single-part slices of docs/print-list.md (2 walls, supports included) scaled to the 4-wall
# plates of docs/print-day.md. The head: its volume printed solid, which is the most it can weigh.
# Servo: 55 g on the data sheet, plus two aluminium horns and its screws (estimated 9 g).
# Camera, ring light, cable: estimates from similar parts (docs/parts-needed.md). Weigh the real ones.
MASS_G = {
    "base_so101": 100.4, "base_motor_holder": 23.6, "waveshare_mounting_plate": 9.6,
    "rotation_pitch": 49.3, "motor_holder_so101_base": 17.5,
    "upper_arm": 63.7, "under_arm": 51.5, "motor_holder_so101_wrist": 17.6,
    "sts3215": 64.0,
    "camera_head": cm.build().volume * 1.24e-3,
    "camera_board": 20.0, "camera_lens": 0.0, "camera_plug": 0.0, "ring_light": 8.0,
}
CABLE_G_PER_M = 35.0          # USB cable 4 mm thick, two light wires and the sleeve (estimated)
BOARD_G = 16.0                # driver board (Waveshare)

# ---------------------------------------------------------------- servos (Feetech STS3215 data sheets)
# stall and rated torque N*m, torque per amp at the output N*m/A, winding ohm, stall amp, idle amp, no-load rad/s
SERVOS = {
    "C018 at 12 V": dict(stall=30 * KGCM, rated=10 * KGCM, kt=11 * KGCM, ohm=1.0, i_stall=2.7, idle=0.030, speed=4.71),
    "C001 at 7.4 V": dict(stall=19.5 * KGCM, rated=5 * KGCM, kt=7.8 * KGCM, ohm=2.5, i_stall=2.5, idle=0.021, speed=5.45),
    "C001 at 6 V": dict(stall=16.5 * KGCM, rated=4 * KGCM, kt=7.8 * KGCM, ohm=2.5, i_stall=2.0, idle=0.021, speed=4.40),
}
DESIGN = "C018 at 12 V"
ROOM_C, SERVO_MAX_C = 25.0, 60.0     # room; the data sheet's top operating temperature (torque is cut at 70)
STANDBY_RISE = 7.0            # K above the room, powered and unloaded (measured on 12 V units by a third party)
RTH = 16.0                    # K per watt of winding heat, case to room (the same third party's fit, 12.7 to 23.1)
SPIN_UP = 0.25                # s to reach no-load speed in a move (assumed)

# ---------------------------------------------------------------- joints between printed parts and servo horns
HORN_R = 7.0                  # four M3 screws on this radius (14 mm pitch circle, Feetech drawing)
LUG_R = 12.0                  # round end of every part that bolts to a horn (measured on the official STEP files)
# part bolted to the horns of each joint's servo: (plastic under the screw head mm, what is left of it where the slot for the
# horn's centre screw runs mm, hole diameter mm), measured on the official STEP and STL files
HORN_JOINTS = {
    "shoulder_pan": ("Rotation_Pitch", 3.5, 1.5, 3.2), "shoulder_lift": ("Upper_arm", 3.5, 2.0, 3.0),
    "elbow_flex": ("Under_arm", 3.5, 2.0, 3.0),
}
ANY_LAYERS = [(1.0, 0.0), (0.0, 1.0), (0.7071, 0.7071), (0.7071, -0.7071)]   # the official parts' layers may cross their lugs any of these ways
WALLS_MM = (0.8, 1.6)         # 2 and 4 perimeters of 0.4 mm
FATIGUE = 0.10                # share of static strength that lasts 2 million cycles (Ezeh and Susmel, flat-printed PLA)

# ---------------------------------------------------------------- bought components
M3_CORE_AREA, M3_PITCH_D = 4.48, 2.675        # mm2 at the thread root (the screws are threaded all the way, so they shear there), mm
SCREW_SHEAR_MPA = 0.6 * 400                   # steel class 4.8 (the weakest common grade): 0.6 x tensile strength
HORN_THREAD = 2.1                             # mm of thread in the thinner (idle) horn, 6061-T6
ALU_SHEAR_MPA = 0.6 * 290                     # 6061-T6: 0.6 x tensile strength
TIGHTEN_NM = 0.14                             # how hard to tighten an M3 on plastic (our rule): fingertips on a thin precision screwdriver, about 30 N on a 9 mm handle
JOINT_MU = 0.2                                # friction of PLA on an aluminium horn (low end of 0.2 to 0.4)
BOSSARD_X = 0.051                             # N*cm of torque per N of preload, M3 at friction 0.12 (Bossard, VDI 2230)
M3_HEAD_D = 5.5                               # pan head (assumed; the maker gives none)
BOARD_MAX_A, HEADER_MAX_A = 5.0, 3.0          # Waveshare FAQ; servo header contact (seller listing of the part)
CABLE_MAX_A = 2.0                             # servo cable if its wire is the thinnest the plug takes that is rated (26 AWG, Molex)
WIRE_26AWG = (0.129, 0.134)                   # copper area mm2 and ohm per metre of that wire
LUMEN_PER_W = 80.0                            # light from a cheap white COB ring per watt (assumed)
LIGHT_V, LIGHT_MAX_W = 12.0, 4.8              # 40 mm COB ring: 12 V, 400 mA at most
LIGHT_SHARE = 0.3                             # share of an LED's power that leaves as light (assumed)
LED_STRING_V = (9.0, 10.0, 11.0)              # what the LED strings of a "12 V" ring drop before its own resistor (typical, not measured)
RESISTOR_W = 5.0                              # rating of the series resistor we ask for
K_PLA = 0.13                                  # W/m/K, heat conduction of PLA
AIR_H = 10.0                                  # W/m2/K, still air plus radiation from a small warm part (textbook range 8 to 12)
PLA_MAX_C = 50.0                              # keep parts that touch PLA below this: PLA softens from about 55 C
E12 = (10, 12, 15, 18, 22, 27, 33, 39, 47, 56, 68, 82)
LOOK_M = 0.19                                 # lens to desk in the look-down pose (mech/assembly.py prints 189 mm)
LOGIC_A = 0.05                                # driver board's own draw from the supply (assumed)
MU = 0.3                                      # friction of PLA or a clamp pad on a desk (PLA on steel 0.30, wood on smooth 0.3 to 0.5)
CLAMP_TABLE_N = {"40 lb mini trigger clamp": 178, "100 lb 6 in trigger clamp": 445}   # Bessey EHKMICRO and EHKM06, maker figures
CLAMP_SPEC_N = 445.0                          # what docs/parts-needed.md asks of each clamp
EAR_TOP_MM2, EAR_RIB_MM2 = 164.0, 92.6        # plastic of a base ear under an 18 mm pad: at its top, and in the ribs that stand on the desk (cut from the mesh)


def weigh(m):
    """(body id, point in the body frame m, kg, name) for every visual mesh in the model. Every mesh must have a weight."""
    d = mujoco.MjData(m)
    mujoco.mj_kinematics(m, d)
    out = []
    for g in range(m.ngeom):
        if m.geom_group[g] != 2 or m.geom_type[g] != assembly.MESH:
            continue
        name = m.mesh(m.geom_dataid[g]).name
        key = [k for k in MASS_G if name.startswith(k)]
        assert len(key) == 1, f"no weight for {name}"
        out.append((m.geom_bodyid[g], m.geom_pos[g].copy(), MASS_G[key[0]] / 1000, name))   # MuJoCo puts a mesh geom at its (legacy) mesh centre, within 5 mm of the volume's centre of mass
    return out


def cable_weights(m, site):
    """The cable as point weights on the bodies it is tied to: half of each span to each end. From the home pose."""
    d = mujoco.MjData(m)
    mujoco.mj_forward(m, d)
    pts, _, bodies = assembly.cable_points(m, d, site)
    out = []
    for i, (p, body) in enumerate(zip(pts, bodies)):
        spans = [np.linalg.norm(pts[j + 1] - pts[j]) for j in (i - 1, i) if 0 <= j < len(pts) - 1]
        b = m.body(body).id
        out.append((b, d.xmat[b].reshape(3, 3).T @ (p - d.xpos[b]), sum(spans) / 2 * CABLE_G_PER_M / 1000, "cable"))
    return out


class Arm:
    """The weighted arm: where every weight is in a pose, and what follows from that."""

    def __init__(self):
        spec, self.site = assembly.build()
        self.m = m = spec.compile()
        self.d = mujoco.MjData(m)
        self.joints = [m.joint(j).name for j in range(m.njnt)]
        self.parts = weigh(m) + cable_weights(m, self.site)
        self.body = np.array([p[0] for p in self.parts])
        self.local = np.array([p[1] for p in self.parts])
        self.kg = np.array([p[2] for p in self.parts])
        # carried[j, i]: weight i hangs on joint j (its body is the joint's body or further out)
        self.carried = np.zeros((m.njnt, len(self.parts)), bool)
        for i, b in enumerate(self.body):
            while b > 0:
                self.carried[[j for j in range(m.njnt) if m.jnt_bodyid[j] == b], i] = True
                b = m.body_parentid[b]

    def place(self, pose):
        """World position (m) of every weight in a pose ({joint: degrees})."""
        self.d.qpos[:] = 0
        assembly.set_pose(self.m, self.d, pose)
        rot = self.d.xmat.reshape(-1, 3, 3)[self.body]
        return np.einsum("nij,nj->ni", rot, self.local) + self.d.xpos[self.body]

    def hold(self, pose):
        """Torque (N*m) each servo must hold against gravity in a pose, and each joint's inertia (kg m2) for a move."""
        p = self.place(pose)
        torque, inertia = np.zeros(self.m.njnt), np.zeros(self.m.njnt)
        for j in range(self.m.njnt):
            arm = p[self.carried[j]] - self.d.xanchor[j]
            axis = self.d.xaxis[j]
            torque[j] = axis @ np.cross(arm, [0, 0, -G]).T @ self.kg[self.carried[j]]
            inertia[j] = ((arm ** 2).sum(1) - (arm @ axis) ** 2) @ self.kg[self.carried[j]]
        return torque, inertia

    def energy(self, pose):
        return G * self.place(pose)[:, 2] @ self.kg


def read_stl(path) -> np.ndarray:
    """Triangles of a binary STL as an (n, 3, 3) array."""
    raw = pathlib.Path(path).read_bytes()
    n = int(np.frombuffer(raw, "<u4", 1, 80)[0])
    rec = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])
    return np.frombuffer(raw, rec, n, 84)["v"].astype(float)


def section(tris: np.ndarray, axis: int, x0: float):
    """Cut the mesh at x0 along axis. Returns, for each of the two other axes u: the solid second
    moment (integral of u^2 dA about the centroid), the same for a 1 mm thick skin on the outline,
    and the farthest fibre distance. Green's theorem over the cut segments, which the triangle
    normals orient, so the segments need no sorting."""
    o = [a for a in range(3) if a != axis]
    s = tris[:, :, axis] - x0
    cut = tris[(s.min(1) < 0) & (s.max(1) > 0)]
    e = np.zeros(3)
    e[axis] = 1.0
    P, Q = [], []
    for t in cut:
        pts = []
        for a, b in ((0, 1), (1, 2), (2, 0)):
            sa, sb = t[a, axis] - x0, t[b, axis] - x0
            if (sa < 0) != (sb < 0):
                pts.append(t[a] + (t[b] - t[a]) * sa / (sa - sb))
        p, q = pts[0][o], pts[1][o]
        if np.dot(q - p, np.cross(np.cross(t[1] - t[0], t[2] - t[0]), e)[o]) < 0:
            p, q = q, p
        P.append(p)
        Q.append(q)
    P, Q = np.array(P), np.array(Q)
    cr = P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]
    area = cr.sum() / 2
    c = ((P + Q) * cr[:, None]).sum(0) / (6 * area)
    length = np.linalg.norm(Q - P, axis=1)
    out = []
    for u in (0, 1):
        solid = abs(((P[:, u] ** 2 + P[:, u] * Q[:, u] + Q[:, u] ** 2) * cr).sum() / 12 - area * c[u] ** 2)
        a, b = P[:, u] - c[u], Q[:, u] - c[u]
        skin = (length * (a * a + a * b + b * b) / 3).sum()
        far = np.abs(np.concatenate([P[:, u], Q[:, u]]) - c[u]).max()
        out.append((solid, skin, far))
    return out


def _box(b, h, length):
    """12 outward-facing triangles of a b x h x length box along x, for the self-check."""
    v = np.array([[x, y, z] for x in (0, length) for y in (0, b) for z in (0, h)], float)
    quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return np.array([v[[q[i] for i in idx]] for q in quads for idx in ((0, 1, 2), (0, 2, 3))])


def lug(wall, thin, hole):
    """Plastic under the screw heads of a round horn lug on an official part, for cm.horn_joint: a disc of LUG_R with the
    four holes, thinner in the relief round the axis and in the slot that runs from there to the rim between two holes."""
    def plastic(y, z):
        r = np.hypot(y, z)
        if r > LUG_R or any(np.hypot(y - hy, z - hz) < hole / 2 for hy, hz in cm.horn_holes):
            return 0.0
        # a skin thinner than MIN_FEATURE between a hole and the slot does not print, so the slot counts that much wider
        return thin if r < cm.HUB_D / 2 or (z < 0 and abs(y) < cm.HUB_SLOT / 2 + printer.MIN_FEATURE) else wall
    return plastic


def link_bending(m, stall_nmm):
    """Worst bending stress (MPa) in the two long links from the stall torque of the servo that drives them,
    counting only a 1.6 mm shell (4 walls): {part: (about the joint axis, sideways)}.
    shortcut: the shell is a line on the outline times 1.6 mm, which reads about 30 % low where walls are thin and takes
    both fork prongs as sharing the torque (docs/strength.md 1.2 gives the checked figures); swap in a rastered offset
    shell if a link ever comes near the limit."""
    out = {}
    for part, joint in (("Upper_arm_SO101", "shoulder_lift"), ("Under_arm_SO101", "elbow_flex")):
        tris = read_stl(STL / f"{part}.stl")
        lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
        axis = int(np.argmax(hi - lo))
        # the labels assume the joint axis spans the wide side of the link: check it on the model's mesh
        g = next(i for i in range(m.ngeom) if m.geom_dataid[i] >= 0 and m.mesh(m.geom_dataid[i]).name.startswith(part.lower()))
        rot = np.zeros(9)
        mujoco.mju_quat2Mat(rot, m.geom_quat[g])
        mesh = m.mesh(m.geom_dataid[g])
        along = m.mesh_vert[mesh.vertadr[0]:mesh.vertadr[0] + mesh.vertnum[0]] @ rot.reshape(3, 3).T @ m.jnt_axis[m.joint(joint).id] * 1000
        assert abs(np.ptp(along) - np.sort(hi - lo)[1]) < 1.0, f"{part}: joint axis spans {np.ptp(along):.1f} mm, not the wide side"
        cuts = [section(tris, axis, lo[axis] + f * (hi - lo)[axis] + 1e-4) for f in np.arange(0.1, 0.91, 0.05)]
        order = np.argsort([(hi - lo)[a] for a in range(3) if a != axis])   # narrow transverse axis first
        out[part] = tuple(max(stall_nmm * far / (WALLS_MM[1] * i_skin) for _, i_skin, far in (c[u] for c in cuts)) for u in order)
    return out


def main():
    # --- self-checks of the two calculators
    (iy, sy, fy), (iz, sz, fz) = section(_box(4.0, 10.0, 30.0), 0, 12.3)
    assert abs(iz - 4 * 10 ** 3 / 12) < 1e-6 and abs(iy - 10 * 4 ** 3 / 12) < 1e-6, (iy, iz)
    assert abs(sz - (2 * 10 ** 3 / 12 + 2 * 4 * 25)) < 1e-6 and (fy, fz) == (2.0, 5.0), (sz, fy, fz)
    disc = lug(3.5, 3.5, 3.0)                                  # no slot: four equal screws, torque / (4 x radius) each
    assert abs(cm.horn_joint(1000.0, disc, ANY_LAYERS, 3.0)[0] - 1000.0 / (4 * HORN_R) / (cm.M3_SHANK * 3.5)) < 0.01
    arm = Arm()
    m, joints = arm.m, arm.joints
    probe = {"shoulder_pan": 20, "shoulder_lift": -30, "elbow_flex": 40, "wrist_flex": 50}
    for j, name in enumerate(joints):          # holding torque = slope of the potential energy
        up, down = ({**probe, name: probe[name] + s} for s in (0.5, -0.5))
        slope = (arm.energy(up) - arm.energy(down)) / np.radians(1.0)
        assert abs(arm.hold(probe)[0][j] + slope) < 2e-3, (name, arm.hold(probe)[0][j], slope)

    # --- 1. weights
    by_body = {}
    for b, _, kg, name in arm.parts:
        by_body.setdefault(m.body(b).name, []).append((name, kg * 1000))
    print("Weight of every part, g (printed parts as sliced with 4 walls, servo with its horns and screws)")
    for body, parts in by_body.items():
        merged = {}
        for name, grams in parts:
            merged[name] = merged.get(name, 0) + grams
        print(f"  {body:10s} {sum(merged.values()):6.0f}   " + ", ".join(f"{n} {g:.0f}" for n, g in merged.items() if g >= 0.5))
    moving = sum(kg for b, _, kg, _ in arm.parts if m.body(b).name != "base") * 1000
    total = arm.kg.sum() * 1000 + BOARD_G
    print(f"  moving parts {moving:.0f} g, whole arm {total:.0f} g; head with camera, light and its share of the cable "
          f"{sum(g for n, g in by_body['head']):.0f} g")

    # --- 2. what each servo must hold
    lo, hi = np.degrees(m.jnt_range).T
    grid = [np.unique(np.r_[np.arange(np.ceil(a / 10) * 10, b + 0.1, 10), a, b]) for a, b in zip(lo, hi)]     # every 10 degrees and both end stops
    poses = [dict(zip(joints, (0, *q))) for q in itertools.product(*grid[1:])]
    held = np.array([arm.hold(p) for p in poses])                 # pose, (torque, inertia), joint
    torque, inertia = np.abs(held[:, 0]), held[:, 1] + m.dof_armature      # the links, plus the motor's own rotor seen through the gears (official model)
    worst = torque.max(0)
    saved = {name: np.abs(arm.hold(pose)[0]) for name, pose in assembly.POSES.items()}
    print("\nTorque each servo must hold against gravity, N*m (every 10 degrees over the joint ranges, and the end stops)")
    print(f"  {'joint':14s} {'worst':>6s} " + " ".join(f"{p:>9s}" for p in saved))
    for j, name in enumerate(joints):
        print(f"  {name:14s} {worst[j]:6.2f} " + " ".join(f"{saved[p][j]:9.2f}" for p in saved))

    print("\nServo options (STS3215). Rated = maker's rated load. Heat = winding heat x K per watt + standby, in a 25 C room.")
    bench = ROOM_C + STANDBY_RISE + RTH * (15 * KGCM / SERVOS[DESIGN]["kt"]) ** 2 * SERVOS[DESIGN]["ohm"]
    print(f"  check of the heat estimate: a bench test held 15 kg.cm with a 12 V servo and read 48 C, steady for an hour; this estimate gives {bench:.0f} C, so it errs high")
    verdict = {}
    for label, s in SERVOS.items():
        amp = torque / s["kt"]                                    # per pose and joint
        hot = ROOM_C + STANDBY_RISE + RTH * amp.max(0) ** 2 * s["ohm"]
        move = torque + inertia * s["speed"] / SPIN_UP            # hold, plus getting up to speed
        ok = {
            "rated": worst.max() <= s["rated"],
            "stall": s["stall"] / worst.max() >= printer.SAFETY,
            "heat": hot.max() <= SERVO_MAX_C,
            "move": move.max() <= 0.8 * s["stall"],               # overload protection steps in at 80 % of stall for 2 s
        }
        verdict[label] = ok
        k = int(worst.argmax())
        print(f"  {label}: stall {s['stall']:.2f}, rated {s['rated']:.2f} N*m. Hardest joint {joints[k]}: holds {worst[k]:.2f} N*m = "
              f"{100 * worst[k] / s['rated']:.0f} % of rated, {100 * worst[k] / s['stall']:.0f} % of stall, {amp.max(0)[k]:.2f} A, about {hot[k]:.0f} C; "
              f"a move needs up to {move.max():.2f} N*m ({100 * move.max() / s['stall']:.0f} % of stall)")
        print("      " + ", ".join(f"{name} {'pass' if v else 'FAIL'}" for name, v in ok.items()))
        if not ok["rated"]:
            inside = (torque <= s["rated"]).all(1)
            lift = np.array([p["shoulder_lift"] for p in poses])
            fine = [bool(inside[lift == a].all()) for a in grid[1]]
            zero = int(np.argmin(np.abs(grid[1])))
            first = next((i + 1 for i in range(zero, -1, -1) if not fine[i]), 0)
            last = next((i - 1 for i in range(zero, len(fine)) if not fine[i]), len(fine) - 1)
            print(f"      inside the rated load in {100 * inside.mean():.0f} % of the poses; in every sampled pose with shoulder_lift from "
                  f"{grid[1][first]:.0f} to {grid[1][last]:.0f} deg; "
                  f"saved poses: " + ", ".join(f"{p} {'inside' if (saved[p] <= s['rated']).all() else 'over'}" for p in saved))
    print("  C001 on the official 5 V supply: the maker publishes no torque at 5 V (the official README says 'slightly less' than at 6 V), so it cannot be checked")
    assert all(verdict[DESIGN].values()), verdict[DESIGN]

    # --- 3. printed parts at the stall torque of the servo that loads them
    s = SERVOS[DESIGN]
    stall = s["stall"] * 1000                                     # N*mm
    xy, zz, shear, bearing = printer.XY_TENSILE, printer.Z_TENSILE, printer.Z_SHEAR, printer.BEARING
    rows = []                                                     # (part, load case, stress MPa, strength MPa, which strength)
    for part, (about_axis, sideways) in link_bending(m, stall).items():
        rows.append((part, "bending, servo stall about the joint axis, 4-wall shell only", about_axis, xy, "along layers"))
        rows.append((part, "bending, the same torque as a sideways push", sideways, xy, "along layers"))
    # only the driven horn carries torque; friction is not counted; the screw that pushes towards the centre-screw slot has less
    # behind it. Official parts: their layer direction is not known, so the weakest of four is taken
    for joint, (part, wall, thin, hole) in HORN_JOINTS.items():
        bearing_mpa, tear, tear_strength = cm.horn_joint(stall, lug(wall, thin, hole), ANY_LAYERS, hole)
        rows.append((part, f"4 horn screws at {joint} stall: bearing on the hole wall", bearing_mpa, bearing, "compression"))
        rows.append((part, f"4 horn screws at {joint} stall: tearing out to the edge", tear, tear_strength, "shear at an angle"))
    for case, (stress, strength, how) in cm.strength().items():
        rows.append(("camera head", case, stress, strength, how))
    print(f"\nPrinted parts at servo stall ({s['stall']:.2f} N*m, {DESIGN}). Strengths: mech/printer.py. Safety factor = strength / stress.")
    for part, case, stress, strength, how in rows:
        print(f"  {part:34s} {case:78s} {stress:5.1f} MPa  {how:20s} safety {strength / stress:5.1f}")
        assert strength / stress >= printer.SAFETY, (part, case)
    # fatigue: the same stresses scaled to the largest torque the servo holds in normal use
    k = int(worst.argmax())
    share = worst.max() / s["stall"]
    busiest = max(rows, key=lambda r: r[2] / r[3])
    print(f"  fatigue: in normal use the highest torque is {worst.max():.2f} N*m at {joints[k]}, {100 * share:.0f} % of stall. The most loaded case above "
          f"({busiest[0]}: {busiest[1]}) is then at {100 * share * busiest[2] / busiest[3]:.0f} % of its strength; "
          f"{100 * FATIGUE:.0f} % lasts 2 million cycles")
    assert share * busiest[2] / busiest[3] <= FATIGUE

    # --- 4. bought components
    print("\nBought components")
    force = stall * 20 ** 0.5 / (16 * cm.HORN_HOLE)                # the most one screw takes: its neighbour by the slot carrying nothing
    screw_n = SCREW_SHEAR_MPA * M3_CORE_AREA
    print(f"  M3x6 horn screw: at most {force:.0f} N of shear at stall; a class 4.8 steel M3 takes {screw_n:.0f} N at its thread root "
          f"(safety {screw_n / force:.0f})")
    preload = TIGHTEN_NM * 100 / BOSSARD_X
    strip = np.pi * M3_PITCH_D * HORN_THREAD * 0.5 * ALU_SHEAR_MPA
    crush = preload / (np.pi / 4 * (M3_HEAD_D ** 2 - cm.m3_hole ** 2))
    grip = JOINT_MU * 4 * preload * HORN_R / 1000
    print(f"  tightening an M3 to {TIGHTEN_NM} N*m gives about {preload:.0f} N of clamp: {crush:.0f} MPa under a {M3_HEAD_D} mm head "
          f"(safety {bearing / crush:.1f} on {bearing:.0f} MPa), and the {HORN_THREAD} mm of aluminium thread in the horn strips at about {strip:.0f} N "
          f"(safety {strip / preload:.1f}). Do not tighten harder.")
    print(f"      at that clamp, friction between part and horn alone carries {grip:.1f} N*m, {100 * grip / s['stall']:.0f} % of the stall torque. "
          f"The checks above do not count it: it is spare, for as long as the screws stay tight")
    assert bearing / crush >= printer.SAFETY and strip / preload >= printer.SAFETY and screw_n / force >= printer.SAFETY
    # ring light on the PLA head: heat leaves from its front face to the air, and through the plate to the air behind it
    front = np.pi / 4 * (cm.RING_OD ** 2 - cm.RING_ID ** 2) * 1e-6
    shed_front = AIR_H * front
    shed = shed_front + 1 / (cm.FRONT_T * 1e-3 / (K_PLA * front) + 1 / (AIR_H / 2 * front))
    light_w = (PLA_MAX_C - ROOM_C) * shed / (1 - LIGHT_SHARE)
    full = ROOM_C + LIGHT_MAX_W * (1 - LIGHT_SHARE) / shed
    ohm = next(r * dec for dec in (1, 10, 100) for r in E12 if r * dec >= LIGHT_V ** 2 / (4 * light_w))
    most = LIGHT_V ** 2 / (4 * ohm)                                # a source of V behind R delivers at most V^2/4R, whatever the load
    assert full > 100, "the full-power figure is only printed as 'far over 100 C'"
    print(f"  ring light: at its full {LIGHT_MAX_W} W it would run far over 100 C on the head (it sheds only {1000 * shed:.1f} mW per K: "
          f"{1000 * shed_front:.1f} from its front, the rest through the plate), and PLA softens from about 55 C. To stay under {PLA_MAX_C:.0f} C "
          f"it may take {light_w:.2f} W. A {ohm} ohm resistor in series keeps any ring under {most:.2f} W: "
          f"{ROOM_C + most * (1 - LIGHT_SHARE) / shed:.0f} C at the very most ({ROOM_C + most * (1 - LIGHT_SHARE) / shed_front:.0f} C if no heat left through the plate)")
    real = [(v, (LIGHT_V - v) / ohm) for v in LED_STRING_V]
    lux = [v * a * LUMEN_PER_W / np.pi / LOOK_M ** 2 for v, a in real]       # a flat source: candela = lumen / pi on its axis
    print(f"      a real ring whose LED strings drop {LED_STRING_V[0]:.0f} to {LED_STRING_V[-1]:.0f} V then takes {1000 * real[-1][1]:.0f} to {1000 * real[0][1]:.0f} mA, "
          f"{real[-1][0] * real[-1][1]:.2f} to {real[0][0] * real[0][1]:.2f} W, {ROOM_C + real[0][0] * real[0][1] * (1 - LIGHT_SHARE) / shed_front:.0f} C at most even on the front-only count, "
          f"and puts about {min(lux):.0f} to {max(lux):.0f} lux on a board {1000 * LOOK_M:.0f} mm below (office lighting is 300 to 500)")
    short_w = (1.05 * LIGHT_V) ** 2 / (0.95 * ohm)
    print(f"      the resistor: up to {short_w:.1f} W if the ring or its wires short (supply 5 % high, resistor 5 % low), so a {RESISTOR_W:.0f} W part "
          f"(safety {RESISTOR_W / short_w:.1f}); mount it in free air, clear of the plastic")
    assert RESISTOR_W / short_w >= printer.SAFETY
    light_a = LIGHT_V / ohm                                        # the most the light branch can draw: the ring shorted
    # currents
    amp = torque / s["kt"] + s["idle"]
    hold_a = amp.sum(1).max()
    stall_a = 1.1 * s["i_stall"]                                  # the data sheet gives the stall current +-10 %
    blocked = (amp.sum(1) - amp.max(1)).max() + stall_a           # one servo blocked for the 2 s before its protection, the rest holding
    supply = blocked + light_a + LOGIC_A
    print(f"  current, {DESIGN}: all four holding in the worst pose {hold_a:.2f} A; one blocked and the rest holding {blocked:.2f} A for up to 2 s; "
          f"with light and board {supply:.2f} A. Supply: 12 V, {np.ceil(supply * 1.2 * 2) / 2:.1f} A or more (20 % spare)")
    # Contact and wire ratings are for steady current: they are set by how warm the part gets. So the steady (holding)
    # current is checked against them, and the 2 s peak by how much it warms the thinnest wire.
    area_mm2, ohm_m = WIRE_26AWG
    warm = blocked ** 2 * ohm_m * 2.0 / (area_mm2 * 1e-6 * 8960 * 385)      # no heat lost in 2 s: I^2 R t / (copper mass x heat capacity), per metre
    print(f"  driver board: limit {BOARD_MAX_A:.0f} A against the {supply:.2f} A peak (safety {BOARD_MAX_A / supply:.1f}); its servo socket "
          f"{HEADER_MAX_A:.0f} A per contact against {hold_a:.2f} A holding (safety {HEADER_MAX_A / hold_a:.1f})")
    print(f"  first servo cable (carries all four): {hold_a:.2f} A holding against {CABLE_MAX_A:.1f} A if its wire is the thinnest rated for the plug "
          f"(safety {CABLE_MAX_A / hold_a:.1f}); the 2 s peak of {blocked:.2f} A warms that wire by about {warm:.0f} K")
    two = (amp.sum(1) - np.sort(amp, 1)[:, -2:].sum(1)).max() + 2 * stall_a + light_a + LOGIC_A
    print(f"      two servos blocked at once (the arm driven into the desk) would ask for {two:.1f} A for 2 s, over the board's {BOARD_MAX_A:.0f} A. "
          f"A supply of 4 to {BOARD_MAX_A:.0f} A cannot give much more than that, and the servos' own protection ends it: do not fit a bigger supply")
    assert supply <= BOARD_MAX_A and hold_a * printer.SAFETY <= min(HEADER_MAX_A, CABLE_MAX_A) and warm < 20
    # the base on the desk: two clamps on the rear ears
    d = arm.d
    mujoco.mj_kinematics(m, d)
    foot = assembly.to_frame(m, d, "base", "world", assembly.surface_points(m, "base", 3e-3))
    foot = foot[foot[:, 2] < arm.site["desk_z"] + 1.0][:, :2] / 1000
    (x0, y0), (x1, y1) = foot.min(0), foot.max(0)
    clamps = np.array([[assembly.CLAMP_XY[0], sy * assembly.CLAMP_XY[1]] for sy in (-1, 1)]) / 1000
    edges = {"front": (x1 - clamps[:, 0]).sum(), "back": (clamps[:, 0] - x0).sum(), "left": (y1 - clamps[:, 1]).sum(), "right": (clamps[:, 1] - y0).sum()}
    tip = dict.fromkeys(edges, -np.inf)                           # overturning moment about each edge of the foot, N*m
    fixed = np.array([m.body(b).name == "base" for b in arm.body])
    for pan in np.arange(-110, 111, 10):
        for q in itertools.product(*(g[::2] for g in grid[1:])):
            p = arm.place(dict(zip(joints, (pan, *q))))
            w = arm.kg * G
            for edge, out in (("front", p[:, 0] - x1), ("back", x0 - p[:, 0]), ("left", p[:, 1] - y1), ("right", y0 - p[:, 1])):
                tip[edge] = max(tip[edge], out @ w)
    # free motion: the arm's weight, plus the reaction of one servo driving the arm at its full torque (the base feels that torque)
    need = {f"tipping over the {e} edge, arm weight plus one servo at full torque": (tip[e] + s["stall"]) / edges[e] for e in edges}
    need["turning on the desk when the pan servo stalls (friction under the clamps only, about the point between them)"] = \
        s["stall"] / (MU * np.linalg.norm(clamps[0] - clamps[1]))
    print(f"  table clamps (two, on the rear ears; foot {1000 * (x1 - x0):.0f} x {1000 * (y1 - y0):.0f} mm): force each clamp must give in free motion")
    for case, newton in need.items():
        print(f"      {case}: {max(newton, 0):.0f} N")
    clamp_n = max(need.values()) * printer.SAFETY
    shift = {cx: (tip["back"] + s["stall"]) / (2 * (cx / 1000 - x0)) for cx in (-15.0, assembly.CLAMP_XY[0], -7.0)}
    print(f"      with safety {printer.SAFETY:.0f}: {clamp_n:.0f} N ({clamp_n / 4.448:.0f} lb) each. The clamps sit only {1000 * (clamps[0, 0] - x0):.0f} mm in front of "
          f"the foot's back edge, so the place of the pad matters: " + ", ".join(f"pad centre at x = {cx:.0f} mm needs {n:.0f} N" for cx, n in shift.items()))
    # a crash: the arm drives the head down onto the desk until a servo stalls. The desk pushes up on the head's lowest point
    # with the force that brings the first of the three lift servos to its stall torque, and that force tips the base backwards.
    head_pts = assembly.surface_points(m, "head", 3e-3)
    hid, lifts, up = m.body("head").id, [m.joint(n).id for n in joints[1:]], np.array([0, 0, 1.0])
    push, crash, hits = 0.0, 0.0, 0
    for q in itertools.product(*(np.arange(a, b + 0.1, step) for a, b, step in zip(lo[1:], hi[1:], (3, 4, 8)))):
        pose = dict(zip(joints, (0, *q)))
        p = arm.place(pose)
        hp = head_pts @ d.xmat[hid].reshape(3, 3).T + d.xpos[hid]
        c = hp[hp[:, 2].argmin()]
        if not 0 <= 1000 * c[2] - arm.site["desk_z"] <= 5:
            continue
        hold = arm.hold(pose)[0]
        lever = np.array([d.xaxis[j] @ np.cross(c - d.xanchor[j], up) for j in lifts])
        newton = min((s["stall"] - np.sign(k) * hold[j]) / abs(k) for j, k in zip(lifts, lever) if abs(k) > 1e-6)
        hits += 1
        push = max(push, newton)
        crash = max(crash, ((x0 - p[:, 0]) @ (arm.kg * G) + newton * (c[0] - x0)) / edges["back"])
    assert hits > 100 and push <= cm.PUSH_N, (hits, push)
    print(f"      a crash (the head driven onto the desk until a lift servo stalls, {hits} poses tried, no friction): the desk pushes back with up to "
          f"{push:.0f} N (the head is checked for {cm.PUSH_N:.0f} N), and holding the base flat then takes up to {crash:.0f} N per clamp")
    print(f"      we ask for {CLAMP_SPEC_N:.0f} N ({CLAMP_SPEC_N / 4.448:.0f} lb) per clamp: safety {CLAMP_SPEC_N / max(need.values()):.1f} in free motion, "
          f"{CLAMP_SPEC_N / crash:.1f} in that crash. Past it the front of the base lifts and the arm loses its place; nothing breaks. "
          + "; ".join(f"{name} gives {n} N" for name, n in CLAMP_TABLE_N.items()))
    assert CLAMP_SPEC_N >= clamp_n and CLAMP_SPEC_N >= crash
    print(f"      the ear under a clamp of {CLAMP_SPEC_N:.0f} N: {CLAMP_SPEC_N / EAR_TOP_MM2:.1f} MPa on its top, {CLAMP_SPEC_N / EAR_RIB_MM2:.1f} MPa in the ribs "
          f"that stand on the desk (safety {bearing * EAR_RIB_MM2 / CLAMP_SPEC_N:.0f}); the ribs reach safety {printer.SAFETY:.0f} at "
          f"{bearing / printer.SAFETY * EAR_RIB_MM2:.0f} N, so do not wind a screw clamp far past snug")
    reach = -arm.site["edge_x"] + assembly.CLAMP_XY[0] + assembly.CLAMP_PAD / 2
    print(f"      clamp reach from the desk edge {reach:.0f} mm or more; opening {arm.site['ear_z'] - arm.site['desk_z']:.0f} mm plus the desk's thickness")

    print("\nNot calculated: how each servo case is held in its printed pocket (four small screws and thin walls: the load path cannot be read from "
          "the meshes), stress at the rounded corners and inside the ribs of the official parts, the servo's own gears, shafts and case screws "
          "(the maker gives no side-load limit), and how PLA creeps under the screw heads over months.")


if __name__ == "__main__":
    main()
