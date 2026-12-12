# Printer: QIDI Tech X-Max (2020)

Shared printers at a print lab: four identical QIDI X-Max units, used in person. All mechanical parts are designed to fit and print well on them; long jobs are split across the four printers in parallel (see print-day.md).

## Specs

| Item | Value | Source |
|---|---|---|
| Build volume | 300 x 250 x 300 mm (X x Y x Z) | All3DP review (Feb 2020), SimplyPrint |
| Nozzle | 0.4 mm, single head | same |
| Max hotend temp | 300 °C with the all-metal print head; 240 °C with the PTFE-lined head fitted as standard | same; 3DPrintBeginner review |
| Max bed temp | 100 °C | same |
| Enclosure | Fully enclosed | QIDI X-Max design |
| File format | G-code (.gcode) | SimplyPrint |
| Slicer profile | OrcaSlicer ships a "Qidi X-Max" printer profile | OrcaSlicer 2.5.3 bundle |

Specs are from third-party sources for the 2020 model (the later X-Max 3 is a different, larger machine). Confirm on the real printer, see the checklist below.

## Design limits (use these, not the full volume)

| Limit | Value | Why |
|---|---|---|
| Max part size | 280 x 230 x 280 mm | 10 mm margin per side for skirt, brim and bed clips |
| Comfortable part size | under 200 mm in any direction | faster, less warping, easier reprints |

Every SO-ARM101 part is well under 200 mm, so no part needs splitting. If a future part exceeds the limit, split it with alignment pins and screws, never glue-only joints.

## FDM design rules (starting values, tune after the test print)

| Rule | Starting value |
|---|---|
| Minimum wall thickness | 1.6 mm (4 lines at 0.4 mm); 2.4 mm+ for load-bearing parts |
| Sliding / rotating fit clearance | 0.3 mm per side |
| Press fit clearance | 0.1 mm per side |
| Screw clearance holes | M2: 2.4 mm, M2.5: 2.9 mm, M3: 3.4 mm |
| Holes printed vertically | add 0.2 mm to diameter (holes print small) |
| Heat-set inserts (M3) | 4.0 mm hole, 5.5 mm deep |
| Overhangs | max 45° without supports |
| Bridges | under 20 mm |
| Layer height | 0.2 mm default. The camera head also prints at 0.20 mm, with 100 % infill (print-day.md). |
| Minimum feature | 0.8 mm (2 nozzle widths) |
| Text / labels | 0.6 mm deep, 6 mm tall minimum |

These values live as named parameters in a shared build123d file (planned: `mech/printer.py`) so every part uses the same numbers. When the test print changes a value, update it there and here.

## Materials

| Material | Use | Nozzle / bed (start) |
|---|---|---|
| PLA+ or standard PLA (white, light grey) | Load-bearing arm parts | 220 °C / 60 °C, door open and top cover off |
| Matte PLA | Camera mount, cable clips, covers; matches the clean lab style | 220 °C / 60 °C, door open and top cover off |
| PETG | The three parts on the shoulder servo, only if it runs above 45 °C | 235 to 240 °C / 80 °C (240 °C is the limit of the standard print head) |
| ABS / ASA | Only with the all-metal print head and the enclosure closed; not needed so far | 250 °C / 100 °C |

Matte filament preferred near the camera to reduce glare.

How the filaments rank on strength, heat and creep, the slicer settings that matter, and the sources behind this table: [strength.md](strength.md).

## Calibration before the first real part

1. Print a clearance test coupon: holes 2.0 to 4.0 mm and pegs with 0.1 to 0.5 mm gaps.
2. Measure with calipers, write results in `docs/measurements.md`.
3. Update the clearances above and in `mech/printer.py`.

## Checklist to confirm on the real printer

- [ ] Exact model and revision (label on the back)
- [ ] Build plate size (measure)
- [ ] Nozzle size installed (0.4 mm?)
- [ ] Which print head is installed (QIDI shipped two heads: standard and high-temperature)
- [ ] How files get to it: USB stick or Wi-Fi
- [ ] Filament on hand (type, color, diameter 1.75 mm?)
- [ ] Bed surface type
