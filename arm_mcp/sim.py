"""MuJoCo stand-in for the real arm. The real backend will offer the same methods.

The arm is the one mech/assembly.py builds: the official SO-101 with its hand taken off and our camera head on
the wrist-tilt servo, so four joints. Every part weighs what mech/loads.py says.
"""
import pathlib
import sys

import mujoco
import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "mech"))
try:
    import assembly  # noqa: E402
    import loads  # noqa: E402
except ModuleNotFoundError as e:
    raise ModuleNotFoundError(f"{e}. The server needs the mech/ folder next to arm_mcp/, and: pip install mcp build123d scipy") from e

SPEED_DEG_S = 30.0  # fixed speed cap for every move
ARRIVE_TOL_DEG = 0.5  # a free move ends within 0.02 degrees; more than this means something stopped it


def solid(spec):
    """Make the head and the desk collide. assembly.py draws them for looks only.

    The head collides as the convex hull of its parts, so the hull also fills the U between its ears. The
    wrist-tilt servo turns inside that U, so the head and the forearm are kept from colliding at all;
    mech/assembly.py checks they clear each other at every wrist angle.
    """
    for g in spec.body("head").geoms:
        g.contype = g.conaffinity = 1
    spec.geom("desk").contype = spec.geom("desk").conaffinity = 1
    spec.add_exclude(bodyname1="lower_arm", bodyname2="head")


class SimArm:
    def __init__(self, start: dict[str, float] | None = None):
        if not assembly.MODEL.exists():
            raise FileNotFoundError(f"{assembly.MODEL} missing. Run: python arm_mcp/fetch_model.py")
        # Find where the lens looks in the look-down pose, then build again with the stand-in circuit board there.
        spec, site = assembly.build()
        m = spec.compile()
        d = mujoco.MjData(m)
        assembly.set_pose(m, d, assembly.POSES["look-down"])
        mujoco.mj_forward(m, d)
        spec, site = assembly.build(target=assembly.lens_view(m, d, site)["target"])
        solid(spec)
        self.m = spec.compile()
        self.d = mujoco.MjData(self.m)

        # The real weights, so load_nm is what the real servos would hold.
        parts = loads.weigh(self.m) + loads.cable_weights(self.m, site)
        for b in range(1, self.m.nbody):
            kg = sum(w for body, _, w, _ in parts if body == b)
            centre = sum(w * p for body, p, w, _ in parts if body == b)
            # shortcut: upstream's spin inertia scaled to the new weight; only matters for fast moves, work it out from the parts then
            self.m.body_inertia[b] *= kg / self.m.body_mass[b]
            self.m.body_ipos[b] = centre / kg if kg else 0
            self.m.body_mass[b] = kg
        mujoco.mj_setConst(self.m, self.d)

        self.joints = [self.m.joint(i).name for i in range(self.m.njnt)]
        self.limits = {n: tuple(np.degrees(self.m.jnt_range[i]).round(1)) for i, n in enumerate(self.joints)}
        self._gain = (self.m.actuator_gainprm.copy(), self.m.actuator_biasprm.copy())
        self._renderer = mujoco.Renderer(self.m, 768, 1024)
        self.torque_on = True
        self.on_step = None  # called after every physics step; the live demo hooks a viewer in here
        if start:
            self.d.qpos[:] = np.radians([start[n] for n in self.joints])
        self.d.ctrl[:] = self.d.qpos
        mujoco.mj_forward(self.m, self.d)

    def _step(self):
        mujoco.mj_step(self.m, self.d)
        if self.on_step:
            self.on_step()

    def _settle(self, seconds: float):
        for _ in range(int(seconds / self.m.opt.timestep)):
            self._step()

    def read(self) -> dict:
        """Joint angles in degrees and motor load in N*m."""
        return {
            "torque_on": self.torque_on,
            "angles_deg": dict(zip(self.joints, np.degrees(self.d.qpos).round(1).tolist())),
            "load_nm": dict(zip(self.joints, self.d.actuator_force.round(2).tolist())),
        }

    def _touching(self) -> dict:
        """Pairs of bodies in contact now, with how deep they overlap (metres, below 0)."""
        deep = {}
        for c in self.d.contact[:self.d.ncon]:
            pair = tuple(sorted(self.m.geom_bodyid[[c.geom1, c.geom2]]))
            deep[pair] = min(c.dist, deep.get(pair, 0.0))
        return deep

    def move(self, targets: dict[str, float]) -> dict[str, float]:
        """Ramp the named joints to targets (degrees) at SPEED_DEG_S. Returns joints that did not arrive.

        Stops where the arm touches something new, or presses deeper (by more than 0.1 mm) into something it
        was already touching. So a limp arm resting on itself can still leave, but cannot grind in further.
        # shortcut: it can still slide along a starting contact at the same depth; the real arm needs current sensing for that.
        """
        goal = self.d.ctrl.copy()
        for name, deg in targets.items():
            goal[self.joints.index(name)] = np.radians(deg)
        step = np.radians(SPEED_DEG_S) * self.m.opt.timestep
        before = self._touching()
        while not np.allclose(self.d.ctrl, goal) and all(
                dist > before.get(pair, 0.0) - 1e-4 for pair, dist in self._touching().items()):
            self.d.ctrl[:] += np.clip(goal - self.d.ctrl, -step, step)
            self._step()
        self._settle(1.0)
        err = np.degrees(self.d.qpos - goal)
        if np.abs(err).max() > ARRIVE_TOL_DEG:
            self.d.ctrl[:] = self.d.qpos  # blocked: stop pushing, hold here
            self._settle(0.5)
        return {n: round(float(e), 1) for n, e in zip(self.joints, err) if abs(e) > ARRIVE_TOL_DEG}

    def set_torque(self, on: bool):
        if on:
            self.d.ctrl[:] = self.d.qpos  # hold where the arm is now, no jump
            self.m.actuator_gainprm[:], self.m.actuator_biasprm[:] = self._gain
        else:
            self.m.actuator_gainprm[:] = 0
            self.m.actuator_biasprm[:] = 0
        self.torque_on = on
        self._settle(2.0)

    def render(self) -> np.ndarray:
        """RGB image from the camera on the head.

        The head has four lens cameras because the real lens depth and which way round the camera board sits are not
        known yet (see mech/assembly.py). This uses "lens": the front of the plate, the board as drawn.
        """
        mujoco.mj_forward(self.m, self.d)
        self._renderer.update_scene(self.d, camera="lens")
        return self._renderer.render()
