"""MuJoCo stand-in for the real arm. The real backend will offer the same methods."""
import pathlib

import mujoco
import numpy as np

MODEL = pathlib.Path(__file__).resolve().parent / "model" / "so101_new_calib_camera.xml"
SPEED_DEG_S = 30.0  # fixed speed cap for every move
ARRIVE_TOL_DEG = 3.0
PCB_XY = [0.23, 0.025]  # under the lens in the "look-down" pose


class SimArm:
    def __init__(self, start: dict[str, float] | None = None):
        if not MODEL.exists():
            raise FileNotFoundError(f"{MODEL} missing. Run: python arm_mcp/fetch_model.py")
        spec = mujoco.MjSpec.from_file(str(MODEL))
        w = spec.worldbody
        w.add_light(pos=[0, 0, 1.5], dir=[0, 0, -1])
        w.add_geom(name="desk", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[1, 1, 0.05], rgba=[0.75, 0.75, 0.73, 1])
        # Stand-in for the board under inspection: green PCB with a black chip.
        w.add_geom(name="pcb", type=mujoco.mjtGeom.mjGEOM_BOX, pos=PCB_XY + [0.001], size=[0.025, 0.018, 0.001],
                   rgba=[0.1, 0.5, 0.2, 1], contype=0, conaffinity=0)
        w.add_geom(name="chip", type=mujoco.mjtGeom.mjGEOM_BOX, pos=PCB_XY + [0.003], size=[0.005, 0.005, 0.001],
                   rgba=[0.05, 0.05, 0.05, 1], contype=0, conaffinity=0)
        # The upstream model has the camera body but no lens. The lens axis is the
        # camera mesh's +z; a MuJoCo camera looks along its own -z, hence the flip.
        # Mesh frames only exist after compiling, so compile, read the frame, add the camera, recompile.
        spec.visual.global_.offwidth, spec.visual.global_.offheight = 1024, 768
        m = spec.compile()
        g = m.body("wrist_camera").geomadr[0]
        flip = np.zeros(4)
        mujoco.mju_mulQuat(flip, m.geom_quat[g], np.array([0.0, 1.0, 0.0, 0.0]))
        lens = np.zeros(3)
        mujoco.mju_rotVecQuat(lens, np.array([0.0, 0.0, 0.016]), m.geom_quat[g])
        spec.body("wrist_camera").add_camera(name="wrist", pos=m.geom_pos[g] + lens, quat=flip, fovy=52)  # 77.8 deg diagonal at 4:3
        self.m = spec.compile()
        self.d = mujoco.MjData(self.m)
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

    def move(self, targets: dict[str, float]) -> dict[str, float]:
        """Ramp the named joints to targets (degrees) at SPEED_DEG_S. Returns joints that did not arrive."""
        goal = self.d.ctrl.copy()
        for name, deg in targets.items():
            goal[self.joints.index(name)] = np.radians(deg)
        step = np.radians(SPEED_DEG_S) * self.m.opt.timestep
        while not np.allclose(self.d.ctrl, goal):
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
        """RGB image from the wrist camera."""
        mujoco.mj_forward(self.m, self.d)
        self._renderer.update_scene(self.d, camera="wrist")
        return self._renderer.render()

