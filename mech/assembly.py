"""The whole inspection arm, assembled: printed parts, servos and the bought parts that sit on it.

Built on the official SO-101 MuJoCo model (arm_mcp/model), so every printed part and servo sits where the
joints put it. The whole hand comes off: Wrist_Roll_Pitch, the wrist-roll servo, the gripper with its servo
and jaw, and the upstream camera. Our camera head (mech/camera_mount.py) goes on the two horns of the
wrist-tilt servo instead, with the camera board and the ring light as envelope models. Four joints are left:
shoulder_pan, shoulder_lift, elbow_flex, wrist_flex. The adapter board, the two table clamps and the cable
run are placed from measurements of the meshes. Callout numbers match docs/parts-needed.md.

What it checks:
  - the head's ears sit on the two horns with the designed fit
  - the forearm, its motor holder and the wrist-tilt servo clear the head, the camera and the cable on the
    head at every wrist angle (asserted)
  - where the upper arm stops the head (reported as joint limits)
  - the table clamps clear the shoulder block at every pan angle (asserted)
  - in each saved pose: the head clears the rest of the arm and the desk, and the whole arm clears the clamps
    at every pan angle (asserted)
  - what the lens sees in the look-down pose, and how much of the picture the arm takes
  - how long the cable from the adapter board to the camera has to be, and where cable ties can hold it

Clearances to the head are measured between points sampled on the surfaces, so each is given as "at least":
the sampled distance less the most the sampling can hide (GRID_ERR, FINE_ERR).
Sizes marked "assumed" are not on the sellers' pages: measure the real part and rerun.
Weights are not in this model (the body masses are upstream's): mech/loads.py does those.

Run: <venv>/bin/python mech/assembly.py [pose]    -> mech/out/assembly.png, mech/out/assembly_lens.png
     <venv>/bin/python mech/assembly.py view      -> also opens a 3D window (drag the joint sliders)
"""
import itertools
import json
import sys
from pathlib import Path

import mujoco
import mujoco.viewer
import numpy as np
from build123d import Align, Box, Cylinder, Pos
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import camera_mount as cm  # noqa: E402
import printer  # noqa: E402

MODEL = HERE.parent / "arm_mcp" / "model" / "so101_new_calib_camera.xml"
JOINTS = ("shoulder_pan", "shoulder_lift", "elbow_flex", "wrist_flex")      # what is left of the six
POSES = {name: {j: deg for j, deg in pose.items() if j in JOINTS}
         for name, pose in json.loads((HERE.parent / "arm_mcp" / "poses.json").read_text()).items()}
OUT = HERE / "out"
C, LO, HI = Align.CENTER, Align.MIN, Align.MAX
MESH = mujoco.mjtGeom.mjGEOM_MESH

# ---------------------------------------------------------------- bought parts, as envelopes (mm)
CAM_LENS_H = cm.z_plate_out - cm.z_board_front   # lens front flush with the plate front (assumed)
CAM_PLUG = (10.0, 6.0, 4.0)    # cable socket on the back of the camera board, at the edge by the head's open end (assumed)
CAM_FOVY = 52.0                # 77.8 deg diagonal at 4:3, as in arm_mcp/sim.py
BOARD = (42.0, 33.0, 1.6)      # Waveshare Bus Servo Adapter (A): holes on 37 x 28, the pattern in the printed plate
BOARD_GAP = 3.0                # spacer between the plate and the board (assumed)
DESK_T = 25.0                  # desk thickness (assumed)
CLAMP_PAD = 18.0               # clamp jaw footprint on the base ear (assumed)
CLAMP_JAW_H = 30.0             # clamp jaw height above the ear (assumed)
CLAMP_XY = (-11.0, 37.0)       # jaw centre on each ear: x, and +/- y. Only the rear 18 mm of an ear is free:
                               # further forward the shoulder yoke sweeps 1 mm above it
SLEEVE_D = 6.0                 # braided sleeve over the camera cable and the two ring-light wires
SLACK = 1.10                   # cable cut length / longest run
HORN_R, HORN_T = 10.5, 3.5     # the servo horns, which turn with the head: radius and thickness, generous

HEAD_GRID, ARM_GRID, FINE_GRID = 0.5, 1.5, 0.5     # spacing of the surface points, mm; fine for the forearm end beside the head
GRID_ERR = (HEAD_GRID + ARM_GRID) / 3 ** 0.5       # the most two sampled surfaces can be closer than their points
FINE_ERR = (HEAD_GRID + FINE_GRID) / 3 ** 0.5
FAR = 5.0                                          # clearances to the head are not measured beyond this

WHITE, GREY, BLACK = [0.93, 0.93, 0.91, 1], [0.62, 0.64, 0.67, 1], [0.08, 0.08, 0.08, 1]

# Cable run from the adapter board to the camera, along the fork tine on the camera's side of each link.
# (body, start in that body's frame in mm, direction): the point is where that ray lands on the arm.
# These four are where a tie can go round the tine, through the open fork (checked in main).
# From the adapter board to the first tie the cable hangs free: that loop takes up the shoulder's turn and lift.
RAIL = 40.7                                    # across the link, from the joint frame to the middle of that tine
ELBOW, WRIST = (-112.57, -28.0), (-134.9, 5.2)                 # next joint, in the frame of the link before it
CABLE = [
    ("upper_arm", (0.25 * ELBOW[0], 0.25 * ELBOW[1] + 80, RAIL), (0, -1, 0)),
    ("upper_arm", (0.75 * ELBOW[0], 0.75 * ELBOW[1] + 80, RAIL), (0, -1, 0)),
    ("lower_arm", (0.25 * WRIST[0], 0.25 * WRIST[1] + 80, RAIL), (0, -1, 0)),
    ("lower_arm", (0.60 * WRIST[0], 0.60 * WRIST[1] + 80, RAIL), (0, -1, 0)),
]
# Then on the head, in its own frame: a tie at the two slots near the hinge, on the outside of the ear on that
# side, so the cable crosses the wrist close to its axis and needs little slack. Up the outside of the ear, a
# second tie at the slot by the open end, where the ring light's two wires join, and in to the socket.
HEAD_CABLE = [
    (cm.x_out + SLEEVE_D / 2, 0.0, cm.tie_hinge_z),
    (cm.x_out + SLEEVE_D / 2, cm.tie_y - 8.0, cm.tie_z),
    (cm.x_in + cm.EAR_T / 2, cm.y_top + SLEEVE_D / 2, cm.tie_z),
    (0.0, cm.LENS_Y + cm.CAM_BOARD / 2 - CAM_PLUG[1] / 2, cm.z_board_back - CAM_PLUG[2] / 2),
]
HEAD_TIES = (0, 2)                             # which of those points carry a tie


def tess(shape):
    v, f = shape.tessellate(0.05, 0.3)
    return np.array([(p.X, p.Y, p.Z) for p in v]) / 1000, np.array(f)


def add_shape(spec, body, name, shape, rgba, material=None):
    """Add a build123d shape (mm, in the body's frame) as a visual mesh."""
    v, f = tess(shape)
    spec.add_mesh(name=name, uservert=v.ravel(), userface=f.ravel())
    g = body.add_geom(name=name, type=MESH, meshname=name, rgba=rgba, contype=0, conaffinity=0, group=2)
    if material:
        g.material = material


def box_clearance(points, boxes):
    """Smallest distance from points to a set of axis-aligned boxes; negative where a point is inside one."""
    lo_all = np.min([lo for lo, _ in boxes], axis=0) - 15
    hi_all = np.max([hi for _, hi in boxes], axis=0) + 15
    points = points[np.all((points > lo_all) & (points < hi_all), axis=1)]
    best = 15.0                                              # further than this is reported as 15
    for lo, hi in boxes:
        if not len(points):
            break
        q = np.abs(points - (lo + hi) / 2) - (hi - lo) / 2
        best = min(best, float((np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0)).min()))
    return best


def line_clearance(points, line, radius):
    """Smallest distance from points to a run of straight pieces of the given radius (all mm)."""
    best = 15.0
    ends = np.array(line, float)
    points = points[np.all((points > ends.min(0) - 15) & (points < ends.max(0) + 15), axis=1)]
    for a, b in zip(line[:-1], line[1:]):
        if not len(points):
            break
        a, b = np.array(a, float), np.array(b, float)
        t = np.clip((points - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1)
        best = min(best, float(np.linalg.norm(points - a - t[:, None] * (b - a), axis=1).min()) - radius)
    return best


def surface_points(m, body, spacing=ARM_GRID / 1000):     # ARM_GRID is defined above
    """Points on a body's visual meshes, in the body frame (m), no further apart than spacing."""
    out, b = [], m.body(body).id
    for g in range(m.ngeom):
        if m.geom_bodyid[g] != b or m.geom_group[g] != 2 or m.geom_type[g] != MESH:
            continue
        me = m.geom_dataid[g]
        tri = m.mesh_vert[m.mesh_vertadr[me]:m.mesh_vertadr[me] + m.mesh_vertnum[me]][
            m.mesh_face[m.mesh_faceadr[me]:m.mesh_faceadr[me] + m.mesh_facenum[me]]]
        edge = np.max([np.linalg.norm(tri[:, i] - tri[:, (i + 1) % 3], axis=1) for i in range(3)], axis=0)
        steps = np.ceil(edge / spacing).astype(int)
        rot = np.zeros(9)
        mujoco.mju_quat2Mat(rot, m.geom_quat[g])
        for n in np.unique(steps):                           # barycentric lattice fine enough for this edge length
            w = np.array([(i, j, n - i - j) for i in range(n + 1) for j in range(n + 1 - i)]) / n
            p = np.einsum("kc,tcx->tkx", w, tri[steps == n]).reshape(-1, 3)
            out.append(p @ rot.reshape(3, 3).T + m.geom_pos[g])
    return np.unique(np.round(np.concatenate(out), 5), axis=0)      # triangles share corners: drop the repeats


def set_pose(m, d, pose):
    for name, deg in pose.items():
        d.qpos[m.jnt_qposadr[m.joint(name).id]] = np.radians(deg)
    mujoco.mj_kinematics(m, d)


def to_frame(m, d, body, frame, points):
    """Points given in one body's frame (m) -> another body's frame (mm)."""
    a, b = m.body(body).id, m.body(frame).id
    world = points @ d.xmat[a].reshape(3, 3).T + d.xpos[a]
    return (world - d.xpos[b]) @ d.xmat[b].reshape(3, 3) * 1000


def joint_range(m, name, step):
    lo, hi = np.degrees(m.jnt_range[m.joint(name).id])
    return np.linspace(lo, hi, int(np.ceil((hi - lo) / step)) + 1)


def cable_points(m, d, site):
    """World points (m) of the cable run in the current pose, base end first, which mesh each ray landed on,
    and the body each point is fixed to."""
    mask, hit = np.zeros(6, np.uint8), np.zeros(1, np.int32)
    mask[2] = 1
    bx, (by, bz) = site["plate_x"] - BOARD_GAP - BOARD[2], site["plate_yz"]
    pts = [np.array([bx - 10, by, bz]) / 1000, np.array([bx - 10, by + 22, bz + BOARD[1] / 2 + 25]) / 1000]
    landed = []
    for body, start, direction in CABLE:
        b = m.body(body).id
        rot = d.xmat[b].reshape(3, 3)
        p, v = d.xpos[b] + rot @ (np.array(start) / 1000), rot @ np.array(direction, float)
        t = mujoco.mj_ray(m, d, p, v, mask, 1, -1, hit)
        assert hit[0] >= 0, f"cable point on {body} misses the arm"
        landed.append(m.body(m.geom_bodyid[hit[0]]).name)
        pts.append(p + (t - SLEEVE_D / 2000) * v)
    h = m.body("head").id
    pts += [d.xpos[h] + d.xmat[h].reshape(3, 3) @ (np.array(p) / 1000) for p in HEAD_CABLE]
    return np.array(pts), landed, ["base", "base", *(b for b, *_ in CABLE), *["head"] * len(HEAD_CABLE)]


def build(cable_world=None, target=None):
    """MuJoCo spec of the assembled arm. cable_world: world points (m) of the cable run for one pose.
    target: desk point (m) where the lens looks, for a stand-in circuit board."""
    spec = mujoco.MjSpec.from_file(str(MODEL))
    wrist = spec.body("wrist")
    ref = next(g for g in wrist.geoms if g.meshname == "wrist_roll_pitch_so101_v2")
    ref_pos, ref_quat = np.array(ref.pos), np.array(ref.quat)
    spec.delete(spec.body("gripper"))                # the hand: gripper, jaw, their servo and the upstream camera
    for g in list(wrist.geoms):                      # the wrist-roll servo and Wrist_Roll_Pitch
        spec.delete(g)
    for mat in spec.materials:
        mat.rgba = BLACK if "sts3215" in mat.name else WHITE
    spec.add_material(name="glow", rgba=[1, 1, 0.96, 1], emission=1.0)
    spec.add_texture(name="sky", type=mujoco.mjtTexture.mjTEXTURE_SKYBOX, builtin=mujoco.mjtBuiltin.mjBUILTIN_GRADIENT,
                     rgb1=[0.95, 0.96, 0.97], rgb2=[0.82, 0.84, 0.87], width=64, height=384)
    spec.visual.global_.offwidth, spec.visual.global_.offheight = 1600, 1200
    spec.visual.headlight.ambient, spec.visual.headlight.diffuse = [0.35] * 3, [0.3] * 3

    # --- the head, where Wrist_Roll_Pitch was. Body frame = the frame of mech/camera_mount.py:
    #     that part's mesh frame, then cm.to_ref (half a turn about X, REF_AXIS_Z along Z).
    rot, quat = np.zeros(9), np.zeros(4)
    mujoco.mju_quat2Mat(rot, ref_quat)
    mujoco.mju_mulQuat(quat, ref_quat, np.array([0.0, 1, 0, 0]))
    head = wrist.add_body(name="head", pos=ref_pos + rot.reshape(3, 3) @ [0, 0, cm.REF_AXIS_Z / 1000], quat=quat)
    add_shape(spec, head, "camera_head", cm.build(), GREY)
    at_board = Pos(0, cm.LENS_Y, cm.z_board_front)
    add_shape(spec, head, "camera_board", at_board * Box(cm.CAM_BOARD, cm.CAM_BOARD, cm.CAM_BOARD_T, align=(C, C, HI)), [0.05, 0.35, 0.15, 1])
    add_shape(spec, head, "camera_lens", at_board * Cylinder(cm.CAM_LENS_D / 2, CAM_LENS_H, align=(C, C, LO)), BLACK)
    add_shape(spec, head, "camera_plug", Pos(0, cm.LENS_Y + cm.CAM_BOARD / 2, cm.z_board_back) * Box(*CAM_PLUG, align=(C, HI, HI)), WHITE)
    ring = Cylinder(cm.RING_OD / 2, cm.RING_T, align=(C, C, LO)) - Cylinder(cm.RING_ID / 2, cm.RING_T, align=(C, C, LO))
    add_shape(spec, head, "ring_light", Pos(0, cm.LENS_Y, cm.z_plate_out) * ring, [1, 1, 0.96, 1], "glow")
    # MuJoCo cameras look along their -z; the lens looks along the head's +Z. Where along the barrel the real lens
    # sees from is not known, so there is one camera at the front of the plate and one back at the board.
    # The hole pattern is square, so the board also fits a quarter turn round. As drawn, the picture's long side runs
    # along the wrist-tilt axis; "_turned" has it across.
    for name, z in (("lens", cm.z_plate_out + 0.5), ("lens_back", cm.z_board_front)):
        for turn, q in (("", [0, 1, 0, 0]), ("_turned", [0, 0.7071068, -0.7071068, 0])):
            head.add_camera(name=name + turn, pos=[0, cm.LENS_Y / 1000, z / 1000], quat=q, fovy=CAM_FOVY)

    # --- on the desk: measured from the base and its adapter plate
    m0 = mujoco.MjModel.from_xml_path(str(MODEL))
    d0 = mujoco.MjData(m0)
    mujoco.mj_kinematics(m0, d0)
    base = to_frame(m0, d0, "base", "world", surface_points(m0, "base", 5e-3))
    plate_g = next(g for g in range(m0.ngeom) if m0.geom_group[g] == 2 and "waveshare" in m0.mesh(m0.geom_dataid[g]).name)
    me = m0.geom_dataid[plate_g]
    plate = (m0.mesh_vert[m0.mesh_vertadr[me]:m0.mesh_vertadr[me] + m0.mesh_vertnum[me]] @ d0.geom_xmat[plate_g].reshape(3, 3).T
             + d0.geom_xpos[plate_g]) * 1000
    site = {
        "desk_z": base[:, 2].min(),                                   # underside of the base
        "ear_z": base[np.abs(base[:, 1]) > 28][:, 2].max(),           # top of the two clamp ears
        "edge_x": base[:, 0].min(),                                   # desk edge flush with the back of the base
        "plate_x": plate[:, 0].min(),                                 # outer face of the adapter plate
        "plate_yz": (plate[:, 1:].min(0) + plate[:, 1:].max(0)) / 2,
    }
    w = spec.worldbody
    w.add_light(pos=[0.5, 0.6, 1.2], dir=[-0.3, -0.45, -1], diffuse=[0.45] * 3)
    w.add_light(pos=[-0.5, -0.5, 1.0], dir=[0.4, 0.4, -1], diffuse=[0.2] * 3, castshadow=False)

    def box(name, lo, hi, rgba):
        lo, hi = np.array(lo, float) / 1000, np.array(hi, float) / 1000
        w.add_geom(name=name, type=mujoco.mjtGeom.mjGEOM_BOX, pos=(lo + hi) / 2, size=(hi - lo) / 2, rgba=rgba, contype=0, conaffinity=0, group=2)

    box("desk", (site["edge_x"], -450, site["desk_z"] - DESK_T), (750, 450, site["desk_z"]), [0.72, 0.72, 0.7, 1])
    bx = site["plate_x"] - BOARD_GAP
    by, bz = site["plate_yz"]
    box("adapter_board", (bx - BOARD[2], by - BOARD[0] / 2, bz - BOARD[1] / 2), (bx, by + BOARD[0] / 2, bz + BOARD[1] / 2), [0.05, 0.2, 0.45, 1])
    clamp_boxes = []
    for i, sy in enumerate((-1, 1)):
        cx, cy, half = CLAMP_XY[0], sy * CLAMP_XY[1], CLAMP_PAD / 2
        bar_x = site["edge_x"] - 30
        parts = [  # upper jaw on the ear, bar behind the desk edge, lower jaw under the desk
            ((bar_x, cy - half, site["ear_z"]), (cx + half, cy + half, site["ear_z"] + CLAMP_JAW_H)),
            ((bar_x - 6, cy - 9, site["desk_z"] - DESK_T - 110), (bar_x + 6, cy + 9, site["ear_z"] + CLAMP_JAW_H)),
            ((bar_x, cy - half, site["desk_z"] - DESK_T - CLAMP_JAW_H), (cx + half, cy + half, site["desk_z"] - DESK_T)),
        ]
        for k, (lo, hi) in enumerate(parts):
            box(f"clamp{i}_{k}", lo, hi, [0.9, 0.45, 0.1, 1] if k != 1 else GREY)
        clamp_boxes += [(np.array(lo, float), np.array(hi, float)) for lo, hi in parts[:2]]
    site["clamp_boxes"] = clamp_boxes
    if target is not None:      # stand-in for the board under inspection
        tx, ty = target[0] * 1000, target[1] * 1000
        box("pcb", (tx - 25, ty - 18, site["desk_z"]), (tx + 25, ty + 18, site["desk_z"] + 1.6), [0.1, 0.5, 0.2, 1])
        box("chip", (tx - 5, ty - 5, site["desk_z"] + 1.6), (tx + 5, ty + 5, site["desk_z"] + 3), BLACK)
    if cable_world is not None:
        for i, (a, b) in enumerate(zip(cable_world[:-1], cable_world[1:])):
            w.add_geom(name=f"cable{i}", type=mujoco.mjtGeom.mjGEOM_CAPSULE, fromto=[*a, *b], size=[SLEEVE_D / 2000, 0, 0],
                       rgba=BLACK, contype=0, conaffinity=0, group=2)
    return spec, site


def sweep(m, d, points, joints, frame, distance):
    """Closest approach (mm) of surface points ({body: points in its frame, m}) to something fixed in a frame,
    at every combination of the joint angles (deg). distance(points in that frame, mm) measures it."""
    out = []
    for angles in itertools.product(*joints.values()):
        d.qpos[:] = 0
        set_pose(m, d, dict(zip(joints, angles)))
        out.append((min(distance(to_frame(m, d, b, frame, p)) for b, p in points.items()), *angles))
    return out


def lens_view(m, d, site):
    """What the camera sees in the current pose: geometry of the view, and the share of the picture the arm takes."""
    h, cam = m.body("head").id, m.camera("lens").id
    axis = -d.cam_xmat[cam].reshape(3, 3)[:, 2]
    height = d.cam_xpos[cam][2] - site["desk_z"] / 1000
    assert axis[2] < -0.5, "the lens does not look at the desk in this pose"
    reach = height / -axis[2]
    target = d.cam_xpos[cam] + reach * axis
    half_v = np.tan(np.radians(CAM_FOVY / 2))
    r = mujoco.Renderer(m, 768, 1024)
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = [0, 0, 1, 0, 0, 0]
    r.update_scene(d, camera="lens", scene_option=opt)
    image = r.render()
    r.enable_segmentation_rendering()
    # Largest share of the picture that shows the arm (the head's own bore is checked in camera_mount.py),
    # with the lens at either depth: board as drawn, and a quarter turn round.
    arm = [g for g in range(m.ngeom) if m.geom_bodyid[g] not in (0, h)]
    share = {"": 0.0, "_turned": 0.0}
    for turn in share:
        for name in ("lens", "lens_back"):
            r.update_scene(d, camera=name + turn, scene_option=opt)
            share[turn] = max(share[turn], np.isin(r.render()[:, :, 0], arm).mean())
    r.close()
    return {"tilt": np.degrees(np.arccos(-axis[2])), "reach": reach * 1000, "target": target, "image": image,
            "field": (2 * reach * half_v * 4 / 3 * 1000, 2 * reach * half_v * 1000), "arm_share": (share[""], share["_turned"])}


def tie_girths(m, d):
    """For each tie: is there a way round for it, and how long it has to be (box round the part there, plus the sleeve)."""
    mask, hit = np.zeros(6, np.uint8), np.zeros(1, np.int32)
    mask[2] = 1
    out = []
    for body, start, direction in CABLE:                 # round one tine, through the fork beside it
        b = m.body(body).id
        rot = d.xmat[b].reshape(3, 3)
        start, v = np.array(start, float), np.array(direction, float)
        pts = surface_points(m, body, 1e-3) * 1000
        along = np.cross(v, [0, 0, 1.0])
        near = pts[(np.abs(pts @ along - start @ along) < 2) & (pts[:, 2] > RAIL - 15)]
        mid = start * [1, 1, 0] + [0, 0, RAIL - 22.5]
        t_rail = mujoco.mj_ray(m, d, d.xpos[b] + rot @ (start / 1000), rot @ v, mask, 1, -1, hit)
        t_mid = mujoco.mj_ray(m, d, d.xpos[b] + rot @ (mid / 1000), rot @ v, mask, 1, -1, hit)
        open_fork = hit[0] < 0 or m.geom_bodyid[hit[0]] != b or t_mid > t_rail + 0.03
        across = np.ptp(near @ v), np.ptp(near @ np.cross(along, v))
        out.append((body, open_fork, 2 * sum(across) + 2 * SLEEVE_D))
    out.append(("head", True, 2 * (2 * cm.TIE_HINGE_Y + cm.EAR_T) + 2 * SLEEVE_D))    # through the two slots near the hinge
    out.append(("head", True, 2 * (cm.TIE_EDGE + cm.EAR_T) + 2 * SLEEVE_D))             # through the slot by the open end, round the edge
    return out


def cable_report(m, d, site):
    """Cable length from the adapter board to the camera: longest straight run over the saved poses, plus slack per joint.

    A cable that crosses a joint at distance r from its axis has to give or take up about r times the joint's swing.
    """
    runs, slack = {}, {}
    for name, pose in POSES.items():
        d.qpos[:] = 0
        set_pose(m, d, pose)
        mujoco.mj_forward(m, d)
        pts, landed, bodies = cable_points(m, d, site)
        runs[name] = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum() * 1000
        for a, b, parent, body in zip(pts[:-1], pts[1:], bodies[:-1], bodies[1:]):
            crossed, link = [], m.body(body).id                          # the joints between the two ends of this span
            while link != m.body(parent).id:
                crossed += [k for k in range(m.njnt) if m.jnt_bodyid[k] == link]
                link = m.body_parentid[link]
            for k in crossed:
                u, w, seg = d.xaxis[k], a - d.xanchor[k], b - a
                n = np.cross(u, seg)                                      # closest approach of the axis (a line) to the span (a segment)
                t = np.clip(np.dot(np.cross(w, u), n) / np.dot(n, n), 0, 1) if np.dot(n, n) > 1e-12 else 0.0
                p = w + t * seg
                r = np.linalg.norm(p - np.dot(p, u) * u) * 1000
                slack[m.joint(k).name] = max(slack.get(m.joint(k).name, 0), r * np.abs(m.jnt_range[k]).max())
    return runs, slack, landed


def figure(m, d, site, lens, path):
    """Two labelled views of the assembled arm. Numbers match docs/parts-needed.md."""
    font = ImageFont.load_default(size=30)
    small = ImageFont.load_default(size=24)
    w, h = 1600, 1200
    r = mujoco.Renderer(m, h, w)
    opt = mujoco.MjvOption()
    opt.geomgroup[:] = [0, 0, 1, 0, 0, 0]

    def world(body, p_mm):
        b = m.body(body).id
        return d.xpos[b] + d.xmat[b].reshape(3, 3) @ (np.array(p_mm) / 1000)

    servos = [d.geom_xpos[g] for g in range(m.ngeom) if m.geom_group[g] == 2 and m.geom_type[g] == MESH
              and "sts3215" in m.mesh(m.geom_dataid[g]).name]
    cable = cable_points(m, d, site)[0]
    bx, (by, bz) = site["plate_x"] - BOARD_GAP - BOARD[2], site["plate_yz"]
    ear = np.array([CLAMP_XY[0], CLAMP_XY[1], site["ear_z"] + CLAMP_JAW_H]) / 1000
    views = [
        ("Whole arm, look-down pose", dict(lookat=[0.10, 0.0, 0.10], distance=0.60, azimuth=225, elevation=-18), [
            *[(1, p, (-70, 60)) for p in servos],
            (2, np.array([bx, by, bz]) / 1000, (130, -40)),
            (3, ear, (150, 60)), (3, ear * [1, -1, 1], (110, 130)),
            (9, (cable[4] + cable[5]) / 2, (130, -30)),
            *[(10, cable[i + 2], (20, -70)) for i in range(len(CABLE))],
            (6, world("head", (-cm.x_out, cm.y_top - 8, cm.z_plate_in - 4)), (-150, 110)),
        ]),
        ("Head, seen from below", dict(lookat=list(d.cam_xpos[m.camera("lens").id] + [0, 0, 0.015]), distance=0.26, azimuth=205, elevation=22), [
            (4, world("head", (0, cm.LENS_Y, cm.z_plate_out)), (-150, 90)),
            (5, world("head", (0, cm.LENS_Y + (cm.RING_OD + cm.RING_ID) / 4, cm.z_plate_out + cm.RING_T)), (130, 110)),
            (6, world("head", (-cm.x_out, cm.y_top - 10, cm.z_plate_in - 4)), (170, -40)),
            (7, world("head", (-cm.x_out, cm.HORN_HOLE, cm.HORN_HOLE)), (-170, -30)),
            (8, world("head", (cm.cam_holes[0][0], cm.cam_holes[0][1], cm.z_board_back)), (-190, 40)),
            (9, (cable[-4] + cable[-5]) / 2, (120, -130)),
            *[(10, cable[len(CABLE) + 2 + i], (150, 60)) for i in HEAD_TIES],
        ]),
    ]
    sheet = Image.new("RGB", (2 * w, h + 60), "white")
    draw = ImageDraw.Draw(sheet)
    for i, (title, view, marks) in enumerate(views):
        cam = mujoco.MjvCamera()
        cam.lookat[:], cam.distance, cam.azimuth, cam.elevation = view["lookat"], view["distance"], view["azimuth"], view["elevation"]
        r.update_scene(d, camera=cam, scene_option=opt)
        sheet.paste(Image.fromarray(r.render()), (i * w, 0))
        # the same pinhole camera, to put the numbers on the right spots
        az, el = np.radians(view["azimuth"]), np.radians(view["elevation"])
        fwd = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        right = np.cross(fwd, [0, 0, 1.0])
        right /= np.linalg.norm(right)
        up = np.cross(right, fwd)
        eye = np.array(view["lookat"]) - view["distance"] * fwd
        f = h / 2 / np.tan(np.radians(m.vis.global_.fovy) / 2)
        for num, p, (dx, dy) in marks:
            q = np.asarray(p) - eye
            x, y = i * w + w / 2 + f * (q @ right) / (q @ fwd), h / 2 - f * (q @ up) / (q @ fwd)
            if dx or dy:
                draw.line([(x, y), (x + dx, y + dy)], fill=(200, 40, 40), width=3)
                draw.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(200, 40, 40))
            cx, cy = x + dx, y + dy
            draw.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill="white", outline=(200, 40, 40), width=3)
            draw.text((cx, cy), str(num), fill=(20, 20, 20), font=small, anchor="mm")
        draw.text((i * w + 24, 18), title, fill=(20, 20, 20), font=font)
    r.close()
    draw.text((24, h + 14), "1 servo x4   2 servo driver board   3 table clamp x2   4 camera   5 ring light   6 camera head (printed)   "
              "7 M3x6 screw x8   8 small screw x5   9 cable bundle   10 cable tie x6        Parts 11 and up sit on the desk: docs/parts-needed.md",
              fill=(20, 20, 20), font=small)
    sheet.save(path)
    Image.fromarray(lens["image"]).save(path.with_name("assembly_lens.png"))


def main():
    args = sys.argv[1:]
    pose = POSES[next((a for a in args if a in POSES), "look-down")]
    spec, site = build()
    m = spec.compile()
    d = mujoco.MjData(m)
    assert tuple(m.joint(i).name for i in range(m.njnt)) == JOINTS, "the model has other joints than the four"
    head_pts = surface_points(m, "head", HEAD_GRID / 1000)
    tree = cKDTree(head_pts * 1000)
    lo, hi = head_pts.min(0) * 1000 - FAR, head_pts.max(0) * 1000 + FAR

    def to_head(points):                                 # FAR means that or more
        points = points[np.all((points > lo) & (points < hi), axis=1)]
        return min(FAR, float(tree.query(points, distance_upper_bound=FAR, workers=-1)[0].min())) if len(points) else FAR

    def to_cable(points):
        return line_clearance(points, HEAD_CABLE, SLEEVE_D / 2)

    # --- the head's ears sit on the two horns of the wrist-tilt servo
    def beside_head(spacing):
        """Points on the forearm that can come near the head, in the forearm's frame (m) and the head's (mm), and which are horn."""
        set_pose(m, d, {})
        pts = surface_points(m, "lower_arm", spacing / 1000)
        p = to_frame(m, d, "lower_arm", "head", pts)
        reach = np.hypot(p[:, 1], p[:, 2])
        keep = reach < np.linalg.norm(np.abs(head_pts[:, 1:]).max(0)) * 1000 + 15
        return pts[keep], p[keep], (reach[keep] < HORN_R) & (np.abs(p[keep][:, 0]) > cm.HORN_FACE - HORN_T)

    fore, p, horn = beside_head(FINE_GRID)
    r = np.hypot(p[:, 1], p[:, 2])
    disc = p[horn & (r > cm.HUB_D / 2)][:, 0]                # the horn faces, without the screw in the middle
    span = disc.max() - disc.min()
    assert abs(span - 2 * cm.HORN_FACE) < 0.25, f"the model's servo is {span:.2f} mm across its horns, the part this head replaces fits {2 * cm.HORN_FACE}"
    screw = p[horn & (r <= cm.HUB_D / 2) & ((p[:, 0] > disc.max() + 0.05) | (p[:, 0] < disc.min() - 0.05))]    # centre screw heads
    proud = max(screw[:, 0].max() - disc.max(), disc.min() - screw[:, 0].min())
    assert proud < cm.HUB_DEPTH and np.hypot(screw[:, 1], screw[:, 2]).max() < cm.HUB_D / 2, "a horn's centre screw does not fit the relief in the ear"
    print(f"head on the two horns of the wrist-tilt servo: horns {span:.2f} mm across in this model, ears {2 * cm.x_in:.2f} mm apart "
          f"({2 * cm.HORN_FACE:.1f} on the official part); centre screw stands {proud:.1f} mm proud, relief {cm.HUB_DEPTH:.1f} mm deep")

    # --- the forearm end turns right beside the head: every wrist angle, the horns left out (they turn with the head).
    #     A coarse pass over every degree finds the tight angles, a fine pass measures those and the two end stops.
    rough, _, rough_horn = beside_head(ARM_GRID)
    flex = {"wrist_flex": joint_range(m, "wrist_flex", 1)}
    first = sweep(m, d, {"lower_arm": rough[~rough_horn]}, flex, "head", to_head)
    tight = sorted({a for _, a in sorted(first)[:8]} | {flex["wrist_flex"][0], flex["wrist_flex"][-1]})
    near = min(sweep(m, d, {"lower_arm": fore[~horn]}, {"wrist_flex": tight}, "head", to_head))
    assert near[0] - FINE_ERR > 0.5, f"forearm within {near[0] - FINE_ERR:.1f} mm of the head at wrist_flex {near[1]:.0f} deg"
    print(f"forearm, its motor holder and the wrist-tilt servo to the head, camera and ring light over the whole wrist_flex range: "
          f"at least {near[0] - FINE_ERR:.1f} mm, sampled {near[0]:.1f} (closest at {near[1]:.0f} deg)")
    wire = min(sweep(m, d, {"lower_arm": rough[~rough_horn]}, flex, "head", to_cable))
    assert wire[0] > 1.0, f"forearm within {wire[0]:.1f} mm of the cable on the head at wrist_flex {wire[1]:.0f} deg"
    print(f"the same to the cable where it is tied to the head: {wire[0]:.1f} mm at its closest (wrist_flex {wire[1]:.0f} deg)")

    # --- where the upper arm stops the head
    upper = {"upper_arm": surface_points(m, "upper_arm")}
    elbow, flex10 = joint_range(m, "elbow_flex", 10), joint_range(m, "wrist_flex", 10)
    grid = np.array([c for c, *_ in sweep(m, d, upper, {"elbow_flex": elbow, "wrist_flex": flex10}, "head", to_head)]).reshape(len(elbow), len(flex10))
    ok = grid - GRID_ERR >= 2.0
    free = elbow[ok.all(1)]
    print(f"upper arm to head: clear at any wrist angle for elbow_flex {free.min():.0f} to {free.max():.0f} deg (joint range {elbow[0]:.0f} to {elbow[-1]:.0f})")
    for e_deg, row in zip(elbow, ok):
        if not row.all():
            print(f"   elbow_flex {e_deg:4.0f}: head meets the upper arm at wrist_flex {flex10[~row].min():.0f} to {flex10[~row].max():.0f}")

    # --- the table clamps clear the shoulder block, which turns just above the base ears
    def to_clamps(points):
        return box_clearance(points, site["clamp_boxes"])

    moving = {b: surface_points(m, b) for b in ("shoulder", "upper_arm", "lower_arm")} | {"head": head_pts}
    pan = {"shoulder_pan": joint_range(m, "shoulder_pan", 5)}
    clamp = min(sweep(m, d, {"shoulder": moving["shoulder"]}, pan, "world", to_clamps))
    assert clamp[0] > 2.0, f"clamp within {clamp[0]:.1f} mm of the shoulder at pan {clamp[1]:.0f} deg"
    print(f"table clamps to the turning shoulder block: {clamp[0]:.1f} mm at its closest (pan {clamp[1]:.0f} deg)")

    # --- the saved poses: the head against the rest of the arm and the desk, the whole arm against the clamps at any pan angle
    pan = {"shoulder_pan": joint_range(m, "shoulder_pan", 10)}
    rest = {b: surface_points(m, b) for b in ("base", "shoulder", "upper_arm")}
    for name, saved in POSES.items():
        fixed = {joint: [deg] for joint, deg in saved.items()}
        near = min(sweep(m, d, rest, fixed, "head", to_head))[0] - GRID_ERR
        clamp = min(sweep(m, d, moving, {**fixed, **pan}, "world", to_clamps))
        d.qpos[:] = 0
        set_pose(m, d, saved)
        above = to_frame(m, d, "head", "world", head_pts)[:, 2].min() - site["desk_z"]
        assert near > 2.0, f"head within {near:.1f} mm of the arm in the {name} pose"
        assert clamp[0] > 2.0, f"arm within {clamp[0]:.1f} mm of a clamp in the {name} pose at pan {clamp[-1]:.0f} deg"
        assert above > 2.0, f"head {above:.1f} mm from the desk in the {name} pose"
        print(f"pose {name}: head to the rest of the arm at least {near:.1f} mm ({FAR - GRID_ERR:.1f} means that or more), head {above:.0f} mm above the desk, "
              f"arm to the clamps {clamp[0]:.1f} mm at any pan angle")

    # --- the lens, the cable
    d.qpos[:] = 0
    set_pose(m, d, pose)
    mujoco.mj_forward(m, d)
    lens = lens_view(m, d, site)
    print(f"lens: {lens['tilt']:.1f} deg off vertical, {lens['reach']:.0f} mm from the desk along its axis, looking at "
          f"x {lens['target'][0] * 1000:.0f}, y {lens['target'][1] * 1000:.0f} mm; picture covers {lens['field'][0]:.0f} x {lens['field'][1]:.0f} mm; "
          f"the arm fills at most {lens['arm_share'][0]:.1%} of it with the picture's long side along the wrist-tilt axis, "
          f"{lens['arm_share'][1]:.1%} with the board a quarter turn round")
    runs, slack, landed = cable_report(m, d, site)
    assert landed == [b for b, *_ in CABLE], f"cable points landed on {landed}"
    longest = max(runs.values())
    need = (longest + sum(slack.values())) * SLACK
    print(f"cable, adapter board to camera: run {longest:.0f} mm (" + ", ".join(f"{k} {v:.0f}" for k, v in runs.items()) + "); slack for "
          + ", ".join(f"{k} {v:.0f}" for k, v in slack.items()) + f" mm; cut {need:.0f} mm")
    d.qpos[:] = 0
    set_pose(m, d, pose)
    mujoco.mj_forward(m, d)
    ties = tie_girths(m, d)
    assert all(open_fork for _, open_fork, _ in ties), f"no way round the tine for a tie: {ties}"
    print("cable ties, shortest that goes round: " + ", ".join(f"{body} {girth:.0f} mm" for body, _, girth in ties))

    # --- pictures
    d.qpos[:] = 0
    set_pose(m, d, pose)
    mujoco.mj_forward(m, d)
    cable = cable_points(m, d, site)[0]
    spec, site = build(None if "view" in args else cable, lens["target"])
    m = spec.compile()
    d = mujoco.MjData(m)
    set_pose(m, d, pose)
    mujoco.mj_forward(m, d)
    OUT.mkdir(exist_ok=True)
    figure(m, d, site, lens_view(m, d, site), OUT / "assembly.png")
    print("wrote", OUT / "assembly.png", "and assembly_lens.png")
    if "view" in args:      # the cable is left out here: it is drawn for one pose only
        d.ctrl[:] = d.qpos
        mujoco.viewer.launch(m, d)


if __name__ == "__main__":
    main()
