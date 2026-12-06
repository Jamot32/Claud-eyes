"""Snap-on cable clip for the Claud-eyes arm (orange accent part, docs/decisions.md).

A U-clamp slides over the edge of a flat printed arm link (LINK_T thick, 3 to 5 mm) and a
C-ring on its outer face snaps around the braided servo cable bundle (CABLE_D), holding it
flat against the link. The part is a 2D profile extruded by WIDTH and prints lying on that
profile: every face is vertical or on the bed, so no supports, no overhangs, no bridges.

Run: <venv>/bin/python mech/cable_clip.py [cable_d] [link_t]  -> mech/out/cable_clip.{step,stl,png}
"""
import sys
from pathlib import Path

from build123d import Circle, Plane, Polygon, Pos, Rectangle, export_step, export_stl, extrude

sys.path.insert(0, str(Path(__file__).parent))
import printer  # noqa: E402
from clearance_coupon import OUT, render_png  # noqa: E402

CABLE_D = 6.0        # braided servo cable bundle
LINK_T = 4.0         # flat arm link thickness, 3 to 5 mm
WIDTH = 8.0          # extrusion = print height
ARM = printer.STRUCT_WALL   # clamp arms and back carry the grip load
ARM_L = 10.0         # grip depth on the link
RING_W = 2.0         # C-ring wall, thin enough to flex open
SNAP_OPEN = 0.8      # ring mouth as a fraction of CABLE_D (cable pushes it open)
LEAD_IN = 0.6        # chamfer at the clamp mouth


def build(cable_d: float = CABLE_D, link_t: float = LINK_T):
    gap = link_t - 2 * printer.PRESS_FIT   # light interference so the clip grips by friction
    r_in = cable_d / 2 + printer.PRESS_FIT
    r_out = r_in + RING_W
    half = gap / 2
    total_l = ARM_L + ARM
    # clamp: U open towards -Y, link slides in from y = 0
    prof = Pos(0, total_l / 2) * Rectangle(gap + 2 * ARM, total_l)
    prof -= Pos(0, ARM_L / 2) * Rectangle(gap, ARM_L)
    for s in (-1, 1):
        prof -= Polygon((s * half, -0.01), (s * (half + LEAD_IN), -0.01), (s * half, 2 * LEAD_IN), align=None)
    # C-ring on the +X arm, inner circle tangent to the arm face so the cable sits on the clamp
    cx, cy = half + ARM + r_in, ARM_L / 2
    mouth = SNAP_OPEN * cable_d
    prof += Pos(cx, cy) * Circle(r_out)
    prof -= Pos(cx, cy) * Circle(r_in)
    prof -= Pos(cx + r_out / 2 + 0.5, cy) * Rectangle(r_out + 1, mouth)
    clip = extrude(Plane.XY * prof, WIDTH)

    # --- self-checks ---
    horn = r_out - (r_in ** 2 - (mouth / 2) ** 2) ** 0.5   # tip of each ring jaw, radial
    walls = {"arm": ARM, "back": ARM, "ring": RING_W, "width": WIDTH,
             "arm at lead-in": ARM - LEAD_IN, "ring jaw tip": min(RING_W, horn)}
    for name, w in walls.items():
        assert w >= printer.MIN_WALL, f"{name} wall {w:.2f} < {printer.MIN_WALL}"
    assert ARM >= printer.STRUCT_WALL, "clamp arms are load-bearing"
    assert mouth < 2 * r_in, "ring mouth must be narrower than the cable to snap"
    assert mouth >= printer.MIN_FEATURE
    assert gap > 0 and LEAD_IN >= printer.LAYER
    assert r_out <= cy + ARM_L / 2 + ARM, "ring taller than clamp"
    assert len(clip.solids()) == 1, "clip must be one solid"
    printer.check_fits(clip)
    return clip, walls


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:3]]
    for t in (3.0, 4.0, 5.0):          # whole link range must build and pass the asserts
        build(CABLE_D, t)
    part, walls = build(*args)
    OUT.mkdir(exist_ok=True)
    export_step(part, str(OUT / "cable_clip.step"))
    export_stl(part, str(OUT / "cable_clip.stl"))
    render_png(part, OUT / "cable_clip.png", color=(245, 120, 35), view=(-30, 35))
    bb = part.bounding_box()
    print(f"cable_clip bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")
    print("walls (mm):", {k: round(v, 2) for k, v in walls.items()})
    print("asserts passed (link 3, 4, 5 mm)")
