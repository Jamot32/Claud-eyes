"""Load numbers behind docs/strength.md.

1. Gravity (holding) torque per joint over the joint ranges, from the official SO-101 MuJoCo
   model (get it with: python arm_mcp/fetch_model.py).
2. Bending stress in the two long links when a servo stalls against them, from cross-sections
   of the official STL files (get them with: python mech/so101/fetch.py).

Run: <venv>/bin/python mech/loads.py
"""
import json
import pathlib

import mujoco
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = ROOT / "arm_mcp" / "model" / "so101_new_calib_camera.xml"
STL = ROOT / "mech" / "so101" / "stl"
# Feetech STS3215 data sheets, N*m (1 kg.cm = 0.0981 N*m): (stall, rated)
SERVOS = {"C018 12 V": (2.94, 0.98), "C001 7.4 V": (1.91, 0.49)}
EXTRA_WRIST_KG = 0.05   # ring light, cables and a camera heavier than the model's 15 g; not weighed yet
WALLS_MM = (0.8, 1.6)   # 2 and 4 perimeters of 0.4 mm


def joint_torques(extra_kg: float):
    """Largest gravity torque per joint on a 10 degree grid, and the torque in each saved pose."""
    m = mujoco.MjModel.from_xml_path(str(MODEL))
    d = mujoco.MjData(m)
    m.body_mass[m.body("wrist_camera").id] += extra_kg
    names = [m.joint(i).name for i in range(m.njnt)]

    def hold(q_deg):
        d.qpos[:] = np.radians(q_deg)
        mujoco.mj_forward(m, d)          # velocity is zero, so qfrc_bias is gravity alone
        return np.abs(d.qfrc_bias)

    lo, hi = np.degrees(m.jnt_range).T
    grid = [np.arange(np.ceil(a / 10) * 10, b + 0.1, 10) for a, b in zip(lo, hi)]
    worst = np.zeros(m.nv)
    for lift in grid[1]:
        for elbow in grid[2]:
            for flex in grid[3]:
                for roll in (-90, 0, 90):
                    worst = np.maximum(worst, hold([0, lift, elbow, flex, roll, 0]))
    poses = json.loads((ROOT / "arm_mcp" / "poses.json").read_text())
    return names, worst, {p: hold([q[n] for n in names]) for p, q in poses.items()}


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


def main():
    (iy, sy, fy), (iz, sz, fz) = section(_box(4.0, 10.0, 30.0), 0, 12.3)
    assert abs(iz - 4 * 10 ** 3 / 12) < 1e-6 and abs(iy - 10 * 4 ** 3 / 12) < 1e-6, (iy, iz)
    assert abs(sz - (2 * 10 ** 3 / 12 + 2 * 4 * 25)) < 1e-6 and (fy, fz) == (2.0, 5.0), (sz, fy, fz)

    for extra in (0.0, EXTRA_WRIST_KG):
        names, worst, poses = joint_torques(extra)
        print(f"\nGravity torque per joint, N*m (wrist payload +{extra * 1000:.0f} g on the model's 35 g camera and mount)")
        print(f"  {'joint':14s} {'worst':>6s} " + " ".join(f"{p:>9s}" for p in poses)
              + "  worst as % of " + ", ".join(f"{k} rated/stall" for k in SERVOS))
        for i, n in enumerate(names):
            pct = "   ".join(f"{100 * worst[i] / rated:4.0f} /{100 * worst[i] / stall:3.0f}" for stall, rated in SERVOS.values())
            print(f"  {n:14s} {worst[i]:6.2f} " + " ".join(f"{poses[p][i]:9.2f}" for p in poses) + "      " + pct)

    stall = SERVOS["C018 12 V"][0] * 1000   # N*mm
    print(f"\nLink bending stress at 12 V stall torque ({stall / 1000:.2f} N*m), weakest cut between 10 and 90 % of the length")
    print("  'joint torque' bends the link about its joint axis, which runs across the wide side; 'sideways' is a push along that axis")
    m = mujoco.MjModel.from_xml_path(str(MODEL))
    for part, joint in (("Upper_arm_SO101", "shoulder_lift"), ("Under_arm_SO101", "elbow_flex")):
        tris = read_stl(STL / f"{part}.stl")
        lo, hi = tris.reshape(-1, 3).min(0), tris.reshape(-1, 3).max(0)
        axis = int(np.argmax(hi - lo))
        # the labels below assume the joint axis spans the wide side of the link: check it on the model's mesh
        g = next(i for i in range(m.ngeom) if m.geom_dataid[i] >= 0 and m.mesh(m.geom_dataid[i]).name.startswith(part.lower()))
        rot = np.zeros(9)
        mujoco.mju_quat2Mat(rot, m.geom_quat[g])
        mesh = m.mesh(m.geom_dataid[g])
        along = m.mesh_vert[mesh.vertadr[0]:mesh.vertadr[0] + mesh.vertnum[0]] @ rot.reshape(3, 3).T @ m.jnt_axis[m.joint(joint).id] * 1000
        assert abs(np.ptp(along) - np.sort(hi - lo)[1]) < 1.0, f"{part}: joint axis spans {np.ptp(along):.1f} mm, not the wide side"
        cuts = [section(tris, axis, lo[axis] + f * (hi - lo)[axis] + 1e-4) for f in np.arange(0.1, 0.91, 0.05)]
        order = np.argsort([(hi - lo)[a] for a in range(3) if a != axis])   # narrow transverse axis first
        for label, u in (("joint torque", order[0]), ("sideways", order[1])):
            solid = max(stall * far / i_solid for i_solid, _, far in (c[u] for c in cuts))
            skins = [max(stall * far / (w * i_skin) for _, i_skin, far in (c[u] for c in cuts)) for w in WALLS_MM]
            print(f"  {part:16s} {label:12s}: solid {solid:4.1f} MPa; shell only "
                  + ", ".join(f"{w} mm walls {s:4.1f} MPa" for w, s in zip(WALLS_MM, skins)))


if __name__ == "__main__":
    main()
