"""Temporary design aid: a phone-sized box as the head, before the real holder exists. Delete once mech/assembly.py
carries the real phone holder (its own sweeps are the real check).

Prints one JSON line: forearm / upper arm / base clearances, saved poses, servo holding torques.
Run from the repo root:  python mech/whatif_phone.py <layout name>
                    or:  python mech/whatif_phone.py x0,x1,y0,y1,z0,z1 [phone_g] [holder_g]
Box = envelope of phone-in-case plus holder in the head frame (mm): X along the wrist-tilt axis, +Z outward (where the
lens looks), nothing but the two necks inside 23 mm of the axis. The necks are added automatically. Takes about 5 minutes.
"""
import itertools, json, sys
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np, mujoco
from scipy.spatial import cKDTree
from build123d import Align, Box, Cylinder, Pos, Rot
import assembly, loads, printer
import camera_mount as cm

LO = Align.MIN
PHONE_G, HOLDER_G = 246.0, 50.0   # iPhone 14 Plus 203 g + a 43 g case (heaviest thin case found); holder: a guess
LAYOUTS = {
    "B2_land_plusY_tight": (-85, 85, -6, 82, 23, 39),
    "B3_land_plusY_far": (-85, 85, 0, 88, 23, 39),  # envelope of phone-in-case plus holder, head frame mm: (x0, x1, y0, y1, z0, z1)
    "A_land_centre": (-85, 85, -44, 44, 23, 39),
    "B_land_plusY": (-85, 85, -10, 78, 23, 39),
    "Bm_land_minusY": (-85, 85, -78, 10, 23, 39),
    "A2_land_mid": (-85, 85, -25, 63, 23, 39),
    "C_port_plusY": (-44, 44, -10, 160, 23, 39),
    "Cm_port_minusY": (-44, 44, -160, 10, 23, 39),
    "D_paddle": (-44, 44, -8, 8, 23, 193),
}
name = sys.argv[1]
if "," in name:   # custom: whatif.py x0,x1,y0,y1,z0,z1 [phone_g] [holder_g]
    LAYOUTS[name] = tuple(float(v) for v in name.split(","))
    if len(sys.argv) > 2: PHONE_G = float(sys.argv[2])
    if len(sys.argv) > 3: HOLDER_G = float(sys.argv[3])
x0, x1, y0, y1, z0, z1 = LAYOUTS[name]
phone = Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=LO)
necks = None
for s in (-1, 1):
    n = Pos(s * (cm.x_in + cm.EAR_T / 2), 0.5, 11.5) * Box(cm.EAR_T, 21, 23) + Pos(s * (cm.x_in + cm.EAR_T / 2), 0, 0) * Rot(0, 90, 0) * Cylinder(10, cm.EAR_T)
    necks = n if necks is None else necks + n
orig = assembly.build
def build(cable_world=None, target=None):
    spec, site = orig(cable_world, target)
    head = spec.body("head")
    for g in list(head.geoms):
        spec.delete(g)
    assembly.add_shape(spec, head, "whatif_holder", necks, assembly.GREY)
    assembly.add_shape(spec, head, "whatif_phone", phone, assembly.BLACK)
    return spec, site
assembly.build = build
loads.MASS_G.update(whatif_holder=HOLDER_G, whatif_phone=PHONE_G)

spec, site = build()
m = spec.compile(); d = mujoco.MjData(m)
S = assembly
head_pts = S.surface_points(m, "head", 1.0 / 1000)
tree = cKDTree(head_pts * 1000)
lo, hi = head_pts.min(0) * 1000 - S.FAR, head_pts.max(0) * 1000 + S.FAR
ERR = (1.0 + S.ARM_GRID) / 3 ** 0.5
def to_head(points):
    points = points[np.all((points > lo) & (points < hi), axis=1)]
    return min(S.FAR, float(tree.query(points, distance_upper_bound=S.FAR)[0].min())) if len(points) else S.FAR
def ranges(vals, bad):
    out, run = [], None
    for v, b in zip(vals, bad):
        if b and run is None: run = [v, v]
        elif b: run[1] = v
        elif run is not None: out.append(tuple(run)); run = None
    if run is not None: out.append(tuple(run))
    return [(float(a), float(b)) for a, b in out]
res = {"layout": name, "box": LAYOUTS[name]}
# head axes in the world at look-down
S.set_pose(m, d, S.POSES["look-down"]); h = m.body("head").id
R = d.xmat[h].reshape(3, 3)
res["lookdown_head_axes_world(X,Y,Z cols)"] = np.round(R, 2).tolist()
# forearm vs head over wrist range (horns excluded)
S.set_pose(m, d, {})
pts = S.surface_points(m, "lower_arm", S.ARM_GRID / 1000)
p = S.to_frame(m, d, "lower_arm", "head", pts)
reach = np.hypot(p[:, 1], p[:, 2])
horn = (reach < S.HORN_R) & (np.abs(p[:, 0]) > cm.HORN_FACE - S.HORN_T)
flex = S.joint_range(m, "wrist_flex", 1)
ph = head_pts[head_pts[:, 2] * 1000 >= z0 - 0.01] if name != "D_paddle" else head_pts[np.hypot(head_pts[:, 1], head_pts[:, 2]) * 1000 >= 23]
ptree = cKDTree(ph * 1000); plo, phi = ph.min(0) * 1000 - S.FAR, ph.max(0) * 1000 + S.FAR
def to_phone(points):
    points = points[np.all((points > plo) & (points < phi), axis=1)]
    return min(S.FAR, float(ptree.query(points, distance_upper_bound=S.FAR)[0].min())) if len(points) else S.FAR
sw = S.sweep(m, d, {"lower_arm": pts[~horn]}, {"wrist_flex": flex}, "head", to_phone)
clr = np.array([c for c, _ in sw]) - ERR
res["forearm_blocked_wrist(<1mm)"] = ranges(flex, clr < 1.0)
res["forearm_min_clear"] = float(clr.min()); res["forearm_clear_by_10deg"] = {int(round(a)): round(float(c), 1) for a, c in zip(flex[::10], clr[::10])}
# upper arm vs head: elbow x wrist
upper = {"upper_arm": S.surface_points(m, "upper_arm")}
elbow, flex10 = S.joint_range(m, "elbow_flex", 10), S.joint_range(m, "wrist_flex", 5)
g = np.array([c for c, *_ in S.sweep(m, d, upper, {"elbow_flex": elbow, "wrist_flex": flex10}, "head", to_head)]).reshape(len(elbow), len(flex10)) - ERR
res["upper_arm_blocked(elbow: wrist ranges, <2mm)"] = {float(e): ranges(flex10, row < 2.0) for e, row in zip(elbow, g) if (row < 2.0).any()}
# shoulder + base vs head, and desk: lift x elbow x wrist
rest = {b: S.surface_points(m, b, 3e-3) for b in ("base", "shoulder")}
lift = S.joint_range(m, "shoulder_lift", 10); wr = S.joint_range(m, "wrist_flex", 10)
up3 = S.surface_points(m, "upper_arm", 3e-3); hp3 = head_pts[::4]
rows = []
for L, E, W in itertools.product(lift, elbow, wr):
    d.qpos[:] = 0; S.set_pose(m, d, {"shoulder_lift": L, "elbow_flex": E, "wrist_flex": W})
    near = min(to_head(S.to_frame(m, d, b, "head", q)) for b, q in rest.items())
    up = to_head(S.to_frame(m, d, "upper_arm", "head", up3))
    fo = clr[int(round(W - flex[0]))] if 0 <= int(round(W - flex[0])) < len(clr) else 9
    above = S.to_frame(m, d, "head", "world", hp3)[:, 2].min() - site["desk_z"]
    rows.append((L, E, W, near - ERR, up - ERR, fo, above))
rows = np.array(rows)
free = (rows[:, 3] > 2) & (rows[:, 4] > 2) & (rows[:, 5] > 1) & (rows[:, 6] > 3)
res["grid_poses"] = len(rows); res["free_share"] = float(free.mean())
res["blocked_by"] = {"base/shoulder": float((rows[:, 3] <= 2).mean()), "upper_arm": float((rows[:, 4] <= 2).mean()), "forearm": float((rows[:, 5] <= 1).mean()), "desk": float((rows[:, 6] <= 3).mean())}
# saved poses
sp = {}
for pn, pose in S.POSES.items():
    d.qpos[:] = 0; S.set_pose(m, d, pose)
    near = min(to_head(S.to_frame(m, d, b, "head", q)) for b, q in {**rest, **upper}.items()) - ERR
    above = S.to_frame(m, d, "head", "world", head_pts)[:, 2].min() - site["desk_z"]
    sp[pn] = {"head_to_arm": round(near, 1), "above_desk": round(float(above), 0), "forearm": round(float(clr[int(round(pose["wrist_flex"] - flex[0]))]), 1)}
res["saved_poses"] = sp
# loads
arm = loads.Arm(); joints = arm.joints
jl, jh = np.degrees(arm.m.jnt_range).T
grid = [np.unique(np.r_[np.arange(np.ceil(a / 10) * 10, b + 0.1, 10), a, b]) for a, b in zip(jl, jh)]
poses = [dict(zip(joints, (0, *q))) for q in itertools.product(*grid[1:])]
held = np.array([arm.hold(q) for q in poses])
torque, inertia = np.abs(held[:, 0]), held[:, 1] + arm.m.dof_armature
s = loads.SERVOS[loads.DESIGN]
worst = torque.max(0)
res["worst_hold_Nm"] = dict(zip(joints, np.round(worst, 2).tolist()))
res["rated_Nm"] = round(s["rated"], 2); res["pct_rated_lift"] = round(100 * worst[1] / s["rated"])
res["inside_rated_share_all_grid"] = float((torque <= s["rated"]).all(1).mean())
# reachable poses only (free of collisions): match on the 10-degree grid
key = {(round(L), round(E), round(W)): f for (L, E, W, *_), f in zip(rows, free)}
reach_t = np.array([t for q, t in zip(poses, torque) if key.get((round(q["shoulder_lift"]), round(q["elbow_flex"]), round(q["wrist_flex"])), False)])
res["worst_hold_reachable"] = dict(zip(joints, np.round(reach_t.max(0), 2).tolist())) if len(reach_t) else None
res["inside_rated_share_reachable"] = float((reach_t <= s["rated"]).all(1).mean()) if len(reach_t) else None
lifts = np.array([q["shoulder_lift"] for q in poses])
res["lift_angles_fully_inside_rated"] = [float(a) for a in grid[1] if (torque[lifts == a] <= s["rated"]).all()]
move = torque + inertia * s["speed"] / loads.SPIN_UP
res["move_pct_stall"] = round(100 * move.max() / s["stall"]); res["heat_C"] = round(float(loads.ROOM_C + loads.STANDBY_RISE + loads.RTH * (worst.max() / s["kt"]) ** 2 * s["ohm"]))
res["saved_pose_hold"] = {pn: np.round(np.abs(arm.hold(pose)[0]), 2).tolist() for pn, pose in S.POSES.items()}
res["head_g"] = round(sum(kg for b, _, kg, _ in arm.parts if arm.m.body(b).name == "head") * 1000)
# folded rest candidates: free poses with lift <= -80, elbow >= 70
cand = rows[free & (rows[:, 0] <= -80) & (rows[:, 1] >= 70)]
res["rest_candidates(lift,elbow,wrist,base,upper,forearm,desk)"] = np.round(cand[np.argsort(-np.minimum(cand[:, 3], cand[:, 4]))][:8], 1).tolist()
print(json.dumps(res))
