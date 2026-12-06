"""Clearance calibration coupon for the QIDI X-Max (docs/printer.md, "Calibration").

Print flat, no supports, 0.2 mm layers. Contents:
- 11 vertical through holes, 2.0 to 4.0 mm in 0.2 mm steps, modeled at nominal size
  (no VERTICAL_HOLE_COMP: the point is to measure how small holes print).
- 5 square slots for a 5.0 mm peg with 0.1 to 0.5 mm clearance per side, plus 5 loose
  5.0 mm pegs printed standing beside the plate. Press a peg into each slot; the loosest
  slot that still holds is the press fit, the first that slides freely is the slide fit.
Every hole and slot carries an embossed label (6 mm cap height, 0.6 mm tall).
Write results in docs/measurements.md, then update mech/printer.py.

Run: <venv>/bin/python mech/clearance_coupon.py  -> mech/out/clearance_coupon.{step,stl,png}
"""
import sys
from pathlib import Path

from build123d import (Align, Box, Compound, Cylinder, FontStyle, Pos, Text, export_step, export_stl, extrude)
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
import printer  # noqa: E402

OUT = Path(__file__).parent / "out"

PLATE_X, PLATE_Y, PLATE_T = 78.0, 33.5, 3.0
TEXT_H = 6.0                      # cap height, printer.md minimum
TEXT_DEPTH = 0.6
HOLES = [round(2.0 + 0.2 * i, 1) for i in range(11)]
HOLE_PITCH, HOLE_Y = 6.6, 24.0
CLEARANCES = [0.1, 0.2, 0.3, 0.4, 0.5]   # per side, same convention as printer.py
PEG = 5.0
PEG_H = 8.0
SLOT_PITCH, SLOT_Y = 15.6, 10.5
PEG_Y = PLATE_Y + 1.0 + PEG / 2   # loose pegs, 1 mm gap from the plate

BOTTOM = (Align.CENTER, Align.CENTER, Align.MIN)


def build():
    plate = Pos(PLATE_X / 2, PLATE_Y / 2, 0) * Box(PLATE_X, PLATE_Y, PLATE_T, align=BOTTOM)
    x0 = PLATE_X / 2 - HOLE_PITCH * (len(HOLES) - 1) / 2
    hole_x = [x0 + i * HOLE_PITCH for i in range(len(HOLES))]
    for x, d in zip(hole_x, HOLES):
        plate -= Pos(x, HOLE_Y, 0) * Cylinder(d / 2, PLATE_T, align=BOTTOM)
    xs0 = PLATE_X / 2 - SLOT_PITCH * (len(CLEARANCES) - 1) / 2
    slot_x = [xs0 + i * SLOT_PITCH for i in range(len(CLEARANCES))]
    for x, c in zip(slot_x, CLEARANCES):
        s = PEG + 2 * c
        plate -= Pos(x, SLOT_Y, 0) * Box(s, s, PLATE_T, align=BOTTOM)

    def text(s, x, y):
        t = Text(s, font_size=10, font="Arial", font_style=FontStyle.BOLD, align=(Align.CENTER, Align.CENTER))
        k = TEXT_H / t.bounding_box().size.Y  # tallest glyph exactly TEXT_H
        return Pos(x, y, PLATE_T) * extrude(t.scale(k), TEXT_DEPTH)

    labels = []
    for i, (x, d) in enumerate(zip(hole_x, HOLES)):
        # alternate below / above so 3-character labels fit the 6.6 mm hole pitch
        y = HOLE_Y - 6.0 if i % 2 == 0 else HOLE_Y + 6.0
        labels.append(text(f"{d:.1f}", x, y))
    for x, c in zip(slot_x, CLEARANCES):
        labels.append(text(f".{int(round(c * 10))}", x, SLOT_Y - 6.9))
    for lb in labels:
        plate += lb
    pegs = [Pos(x, PEG_Y, 0) * Box(PEG, PEG, PEG_H, align=BOTTOM) for x in slot_x]
    coupon = Compound(label="clearance_coupon", children=[plate, *pegs])

    # --- self-checks ---
    for lb in labels:
        bb = lb.bounding_box()
        assert bb.size.Y >= TEXT_H - 0.05, f"label {bb.size.Y:.2f} mm < {TEXT_H}"
        assert abs(bb.size.Z - TEXT_DEPTH) < 1e-6
        assert bb.min.X >= 0.3 and bb.max.X <= PLATE_X - 0.3 and bb.min.Y >= 0.3 and bb.max.Y <= PLATE_Y - 0.3, "label off plate"
    hole_wall = HOLE_PITCH - HOLES[-1] / 2 - HOLES[-2] / 2
    edge_wall = min(hole_x[0] - HOLES[0] / 2, PLATE_X - hole_x[-1] - HOLES[-1] / 2)
    s_max = PEG + 2 * CLEARANCES[-1]
    slot_wall = SLOT_PITCH - s_max
    slot_edge = min(slot_x[0] - (PEG + 2 * CLEARANCES[0]) / 2, SLOT_Y - s_max / 2)
    walls = {"hole-hole": hole_wall, "hole-edge": edge_wall, "slot-slot": slot_wall,
             "slot-edge": slot_edge, "plate": PLATE_T, "peg-plate gap": PEG_Y - PEG / 2 - PLATE_Y}
    for name, w in walls.items():
        assert w >= printer.MIN_WALL or name == "peg-plate gap", f"{name} wall {w:.2f} < {printer.MIN_WALL}"
    assert walls["peg-plate gap"] >= printer.MIN_FEATURE
    # holes must not run into their labels (label cap 6 mm centered 6 mm off the hole row)
    assert 6.0 - TEXT_H / 2 - HOLES[-1] / 2 >= 0.5
    bb = coupon.bounding_box()
    assert bb.size.X < 80 and bb.size.Y < 40 and bb.size.Z < 10, f"coupon {bb.size} too big"
    printer.check_fits(coupon)
    return coupon, walls


def render_png(shape, path, color=(235, 235, 232), size=900, view=(-30, 50)):
    """Flat-shaded isometric render with Pillow (no VTK in the venv). Painter's algorithm."""
    import math
    az, el = (math.radians(a) for a in view)
    verts, tris = shape.tessellate(0.02, 0.3)
    def rot(v):  # rotate about Z by az, then tilt by el about X
        x, y, z = v.X, v.Y, v.Z
        x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
        y, z = y * math.cos(el) - z * math.sin(el), y * math.sin(el) + z * math.cos(el)
        return x, y, z
    P = [rot(v) for v in verts]
    xs, zs = [p[0] for p in P], [p[2] for p in P]
    k = 0.85 * size / max(max(xs) - min(xs), max(zs) - min(zs))
    cx, cz = (max(xs) + min(xs)) / 2, (max(zs) + min(zs)) / 2
    light = (0.35, -0.55, 0.75)
    img = Image.new("RGB", (size, size), (250, 250, 250))
    d = ImageDraw.Draw(img)
    faces = []
    for a, b, c in tris:
        pa, pb, pc = P[a], P[b], P[c]
        u = [pb[i] - pa[i] for i in range(3)]
        w = [pc[i] - pa[i] for i in range(3)]
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        ln = math.sqrt(sum(x * x for x in n)) or 1
        n = [x / ln for x in n]
        if n[1] > 0:  # back face (camera looks along +y after rotation)
            continue
        shade = 0.45 + 0.55 * abs(sum(n[i] * light[i] for i in range(3)))
        depth = (pa[1] + pb[1] + pc[1]) / 3
        faces.append((depth, [(size / 2 + (p[0] - cx) * k, size / 2 - (p[2] - cz) * k) for p in (pa, pb, pc)], shade))
    for _, pts, s in sorted(faces, key=lambda f: -f[0]):
        col = tuple(int(ch * s) for ch in color)
        d.polygon(pts, fill=col, outline=col)
    img.save(path)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    part, walls = build()
    export_step(part, str(OUT / "clearance_coupon.step"))
    export_stl(part, str(OUT / "clearance_coupon.stl"))
    render_png(part, OUT / "clearance_coupon.png")
    bb = part.bounding_box()
    print(f"clearance_coupon bbox {bb.size.X:.2f} x {bb.size.Y:.2f} x {bb.size.Z:.2f} mm")
    print("walls (mm):", {k: round(v, 2) for k, v in walls.items()})
    print("asserts passed")
