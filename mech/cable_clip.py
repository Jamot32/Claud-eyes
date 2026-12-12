"""Snap-on cable clip for the Claud-eyes arm (orange accent part, docs/decisions.md).

A U-clamp slides over the edge of a flat printed arm link (LINK_T thick, 3 to 5 mm) and a
C-ring on its outer face snaps around the braided servo cable bundle (CABLE_D), holding it
against the link. The part is a 2D profile extruded by WIDTH and prints lying on that
profile: every face is vertical or on the bed, so no supports, no overhangs, no bridges,
and the layers run along the parts that flex.

The ring stands on a short stem so that its whole arc flexes when the cable goes in. Fused
to the clamp arm, only the two jaw tips could flex, and a 6 mm cable strained them about 6 %,
which snaps PLA. The inside corners of the clamp and the stem are rounded for the same reason;
the link therefore stops FILLET short of the clamp's back wall.

Not usable on the SO-101 links as they are: those are solid bars 24 mm thick with no 3 to 5 mm edge
(found by mech/assembly.py, see docs/parts-needed.md). The clamp needs a new shape before this is printed.

Run: <venv>/bin/python mech/cable_clip.py [cable_d] [link_t]  -> mech/out/cable_clip.{step,stl,png}
"""
import math
import sys
from pathlib import Path

from build123d import Circle, Plane, Polygon, Pos, Rectangle, export_step, export_stl, extrude, fillet

sys.path.insert(0, str(Path(__file__).parent))
import printer  # noqa: E402
from clearance_coupon import OUT, render_png  # noqa: E402

CABLE_D = 6.0        # braided servo cable bundle
LINK_T = 4.0         # flat arm link thickness, 3 to 5 mm
WIDTH = 8.0          # extrusion = print height
ARM = printer.STRUCT_WALL   # clamp arms and back carry the grip load
ARM_L = 10.0         # grip depth on the link
RING_W = printer.MIN_WALL   # C-ring wall: snap strain grows with wall thickness, so the minimum
SNAP_OPEN = 0.9      # ring mouth as a fraction of CABLE_D (cable pushes it open)
STEM_W = 2 * printer.MIN_WALL  # stem between clamp arm and ring
STEM_L = 1.2         # gap between clamp arm and ring
FILLET = 0.8         # inside corners of the clamp and the stem: half the ring wall, as snap-fit guides ask
LEAD_IN = 0.6        # chamfer at the clamp mouth


def snap_strain(cable_d, r_in, r_out, mouth):
    """Peak bending strain in the ring while a rigid cable of cable_d passes the mouth.

    Each half of the ring is a curved beam fixed at the stem and pushed open at its tip by
    (cable_d - mouth) / 2 (Castigliano), times the curved-beam factor for the inner fibre.
    A braided bundle squashes, so the real strain is lower.
    """
    r, c = (r_in + r_out) / 2, (r_out - r_in) / 2
    t0 = math.asin(mouth / 2 / r_in)                              # jaw tip, angle from the mouth centre
    t1 = math.pi - math.asin((STEM_W / 2 + FILLET) / r_out)       # where the ring leaves the stem
    a = math.cos(t0)

    def area(t):   # integral of (a - cos t)^2
        return a * a * t - 2 * a * math.sin(t) + t / 2 + math.sin(2 * t) / 4

    return (cable_d - mouth) / 2 * c * (a - math.cos(t1)) / (r * r * (area(t1) - area(t0))) * (1 + c / r)


def build(cable_d: float = CABLE_D, link_t: float = LINK_T):
    gap = link_t - 2 * printer.PRESS_FIT   # light interference so the clip grips by friction
    r_in = cable_d / 2 + printer.SLIDE_FIT     # loose bore: nothing stays strained once the cable is in
    r_out = r_in + RING_W
    half = gap / 2
    total_l = ARM_L + ARM
    # clamp: U open towards -Y, link slides in from y = 0
    prof = Pos(0, total_l / 2) * Rectangle(gap + 2 * ARM, total_l)
    prof -= Pos(0, ARM_L / 2) * Rectangle(gap, ARM_L)
    for s in (-1, 1):
        prof -= Polygon((s * half, -0.01), (s * (half + LEAD_IN), -0.01), (s * half, 2 * LEAD_IN), align=None)
    # C-ring on a stem off the +X arm, mouth facing away from the link
    xa = half + ARM
    cx, cy = xa + STEM_L + r_out, ARM_L / 2
    mouth = SNAP_OPEN * cable_d
    ring = Pos(cx, cy) * (Circle(r_out) - Circle(r_in))
    ring -= Pos(cx + r_out / 2 + 0.5, cy) * Rectangle(r_out + 1, mouth)
    stem_x = (xa - 0.1, cx - r_in - RING_W / 2)                   # from inside the arm to mid ring wall
    prof += ring + Pos(sum(stem_x) / 2, cy) * Rectangle(stem_x[1] - stem_x[0], STEM_W)
    x_ring = cx - (r_out ** 2 - (STEM_W / 2) ** 2) ** 0.5         # where the stem sides meet the ring
    corners = [(s * half, ARM_L) for s in (-1, 1)] + [(x, cy + s * STEM_W / 2) for x in (xa, x_ring) for s in (-1, 1)]
    inside = [v for v in prof.vertices() if any(abs(v.X - x) < 1e-3 and abs(v.Y - y) < 1e-3 for x, y in corners)]
    assert len(inside) == len(corners), f"found {len(inside)} of {len(corners)} inside corners"
    prof = fillet(inside, FILLET)
    clip = extrude(Plane.XY * prof, WIDTH)

    # --- self-checks ---
    horn = r_out - (r_in ** 2 - (mouth / 2) ** 2) ** 0.5   # tip of each ring jaw, radial
    walls = {"arm": ARM, "back": ARM, "ring": RING_W, "stem": STEM_W, "width": WIDTH,
             "arm at lead-in": ARM - LEAD_IN, "ring jaw tip": min(RING_W, horn)}
    for name, w in walls.items():
        assert w >= printer.MIN_WALL, f"{name} wall {w:.2f} < {printer.MIN_WALL}"
    assert ARM >= printer.STRUCT_WALL, "clamp arms are load-bearing"
    assert mouth < 2 * r_in, "ring mouth must be narrower than the cable to snap"
    assert mouth >= printer.MIN_FEATURE
    assert gap > 0 and LEAD_IN >= printer.LAYER
    assert r_out <= cy + ARM_L / 2 + ARM, "ring taller than clamp"
    assert STEM_L >= printer.MIN_FEATURE, "gap between ring and arm too narrow to print"
    strain = snap_strain(cable_d, r_in, r_out, mouth)
    assert strain <= printer.SNAP_STRAIN, f"ring strain {strain:.1%} > {printer.SNAP_STRAIN:.1%}: raise SNAP_OPEN for this cable"
    assert len(clip.solids()) == 1, "clip must be one solid"
    printer.check_fits(clip)
    return clip, walls, strain


if __name__ == "__main__":
    args = [float(a) for a in sys.argv[1:3]]
    for t in (3.0, 4.0, 5.0):          # whole link range must build and pass the asserts
        build(CABLE_D, t)
    part, walls, strain = build(*args)
    OUT.mkdir(exist_ok=True)
    export_step(part, str(OUT / "cable_clip.step"))
    export_stl(part, str(OUT / "cable_clip.stl"))
    render_png(part, OUT / "cable_clip.png", color=(245, 120, 35), view=(-30, 35))
    bb = part.bounding_box()
    print(f"cable_clip bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")
    print("walls (mm):", {k: round(v, 2) for k, v in walls.items()})
    grip = 3 * printer.PRESS_FIT * ARM / (2 * ARM_L ** 2)   # arm as a cantilever bent by the press fit at its tip
    print(f"ring strain while a rigid cable snaps in: {strain:.1%} (limit {printer.SNAP_STRAIN:.1%}); "
          f"clamp arm strain held by the press fit: {grip:.2%}")
    print("asserts passed (link 3, 4, 5 mm)")
