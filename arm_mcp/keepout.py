"""Where the camera head meets the upper arm: the keep-out corner that server.py refuses to enter.

With the elbow folded far (elbow_flex high) and the wrist tilted far (wrist_flex high), the head swings into the
upper arm. For each elbow angle this finds the lowest wrist angle at which they come closer than 2 mm, measured
the way mech/assembly.py does (its surface points, its sampling error, its 2 mm). Writes keepout.json.

Run again whenever the head's shape changes (mech/camera_mount.py): python arm_mcp/keepout.py
test_server.py fails while keepout.json is out of date.
"""
import json
import pathlib

import mujoco
import numpy as np
from scipy.spatial import cKDTree

from sim import assembly

FILE = pathlib.Path(__file__).resolve().parent / "keepout.json"
CLEAR_MM = 2.0  # the same as mech/assembly.py's "where the upper arm stops the head"


def measure() -> dict:
    """{"elbow_flex": [...], "wrist_flex": [...]}: server.py refuses wrist_flex at or above the line through these points."""
    m = assembly.build()[0].compile()
    d = mujoco.MjData(m)
    head = assembly.surface_points(m, "head", assembly.HEAD_GRID / 1000) * 1000
    tree = cKDTree(head)
    lo, hi = head.min(0) - assembly.FAR, head.max(0) + assembly.FAR

    def to_head(points):  # the same distance as to_head() in mech/assembly.py
        points = points[np.all((points > lo) & (points < hi), axis=1)]
        return min(assembly.FAR, float(tree.query(points, distance_upper_bound=assembly.FAR)[0].min())) if len(points) else assembly.FAR

    upper = {"upper_arm": assembly.surface_points(m, "upper_arm")}

    def hits(elbow, wrist):
        return assembly.sweep(m, d, upper, {"elbow_flex": [elbow], "wrist_flex": [wrist]}, "head", to_head)[0][0] - assembly.GRID_ERR < CLEAR_MM

    # 1 degree steps. The corner is in the top end of both ranges, and in each row the hits run from some
    # wrist angle up to the end stop (checked on the full grid when this was written).
    elbows, wrists = assembly.joint_range(m, "elbow_flex", 1)[::-1], assembly.joint_range(m, "wrist_flex", 1)[::-1]
    limit = []
    for elbow in elbows:
        if not hits(elbow, wrists[0]):
            break
        first = next((w for w in wrists if not hits(elbow, w)), wrists[-1] - 1)
        limit.append(round(float(first) + 1, 1))
    # The head moves several mm per degree, and a straight line between two rows cuts the corner. So each row's
    # wrist limit already applies from the elbow angle one step lower (on the safe side, by that one degree).
    return {"elbow_flex": [round(float(e), 1) for e in elbows[len(limit):0:-1]], "wrist_flex": limit[::-1]}


if __name__ == "__main__":
    FILE.write_text(json.dumps(measure()) + "\n")
    print("wrote", FILE)
