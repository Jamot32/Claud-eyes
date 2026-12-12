"""Shared print rules for the QIDI X-Max (see docs/printer.md).

Every part script imports from here so all parts use the same numbers.
Starting values; update after the clearance test print (docs/measurements.md).
"""

# Build volume limits in mm (full volume 300 x 250 x 300, minus 10 mm margin per side)
MAX_X, MAX_Y, MAX_Z = 280.0, 230.0, 280.0

NOZZLE = 0.4
LAYER = 0.2
MIN_WALL = 1.6          # 4 lines
STRUCT_WALL = 2.4       # load-bearing parts
MIN_FEATURE = 0.8

SLIDE_FIT = 0.3         # per side, sliding/rotating fit
PRESS_FIT = 0.1         # per side
VERTICAL_HOLE_COMP = 0.2  # added to diameter of vertically printed holes

SCREW_CLEARANCE = {"M2": 2.4, "M2.5": 2.9, "M3": 3.4}
HEAT_SET_M3 = {"hole": 4.0, "depth": 5.5}

MAX_OVERHANG_DEG = 45.0
MAX_BRIDGE = 20.0

# Strength design values for the part load checks (sources and reasoning: docs/strength.md).
# From data sheets, for matte PLA, the weakest filament we plan to use. Nothing is measured on our printers yet.
Z_TENSILE = 12.0        # MPa across layers: lowest matte PLA sheet (Polymaker Panchroma Matte 12.2; Bambu PLA Matte 22 +/- 4)
XY_TENSILE = 23.0       # MPa along layers: the same sheet (23.2)
Z_SHEAR = 6.9           # MPa shear between layers: Z_TENSILE / sqrt(3); no sheet gives it
BEARING = 40.0          # MPa of pressure under a screw shank, head or pad: PLA under washers held 40.9 for 7 days (ultimate pin bearing: 107)
E_STIFF = 2932.0        # MPa bending modulus of the stiffest PLA we plan to use (PolyLite PLA Pro sheet): a part forced to bend a set distance is stressed in proportion
SNAP_STRAIN = 0.02      # bending strain in a part that flexes once to snap on: 70 % of PLA's 2.9 % yield strain
SAFETY = 2.0            # minimum strength / stress


def check_fits(part) -> None:
    """Assert a build123d part fits the printer in some axis-aligned orientation."""
    bb = part.bounding_box()
    dims = sorted([bb.size.X, bb.size.Y, bb.size.Z])
    limits = sorted([MAX_X, MAX_Y, MAX_Z])
    assert all(d <= l for d, l in zip(dims, limits)), f"part {dims} exceeds printer limits {limits}"
