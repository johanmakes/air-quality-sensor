# BME68X case mount proposal (v3.0-rc2, case v4.1) - PROPOSAL ONLY, no case CAD changed

**NOT VALIDATED.** Labels: MFR = maker drawing/page, CAD = our files, EST = scaled from a maker photo, ASSUME = guess.

## Module facts
| Item | Value | Source |
|---|---|---|
| Board size | 27.0 x 20.0 mm | MFR (Waveshare size drawing, BME688-Environmental-Sensor-details-size.jpg) |
| Mount holes | 2, both on the 4-hole (H2) edge, 16.0 mm centre to centre | MFR |
| Hole size | Ø2.0 (the drawing's "R=1.00" points at a hole) | MFR reading, ASSUME it is the hole radius, not a corner radius |
| Hole position | ~2.0 mm from the H2 edge and ~2.0 mm from the long edges | EST (drawing photo, 17.9 px/mm) |
| Opposite edge | PH2.0 6-pin socket, about 4 mm overhang beyond 27 mm, ~6 mm tall | EST / ASSUME |
| PCB thickness | 1.6 mm | ASSUME |
| Tallest top part | sensor/socket ~6 mm | ASSUME |
| Cable | PH2.0 6-pin to 6 female Dupont, ~20 cm | MFR (package list) |

## Case facts (case v4.1 script, CAD)
- Base interior height (floor to board underside): 23.2 mm (`LOW`). Board top to display underside: 21.0 mm.
- PMS5003 sits in the base at board y 9-59 mm from the front edge line; between the front wall and PMS there is ~11 mm (CAD, from `PMS_Y` and `GAP_FRONT`).
- Base front wall already has intake slots x 34-86 mm, z FLOOR+3 to seam-3 (CAD).
- Gap between board edge and lid/base wall: 1.0 mm at the front (CAD).

## Option A (recommended): upright on the base front wall, behind the existing intake slots
- Module stands vertically, 27 mm along the wall, 20 mm tall, sensor side facing the slots, at board x ~34-61 mm (left of the PMS outline x 52 would clash only if the module sits deeper than 11 mm; it needs ~1.6 + 6 + 3 standoff = ~10.6 mm, ASSUME).
- Two printed bosses on the inside of the front wall, Ø5 x 3 mm long, 16.0 mm apart vertically, holes for M2 self-tapping screws (Ø1.6 pilot) (ASSUME screw choice).
- Why: fresh air straight from the intake slots, below the board, away from the XIAO and display heat.
- Unresolved: (1) cable path from the base up to J10 on the board top: the front gap is 1.0 mm and the 6-wire cable is ~1.2-1.5 mm thick (ASSUME) -> needs a 2 x 9 mm notch in the board-edge gap or a route around the right side; (2) exact depth clearance to the PMS5003 (needs the real module height measured); (3) heat from the PMS fan motor (UNKNOWN).

## Option B: flat on the board top, front-right corner (under the display)
- 21 mm headroom is enough, but the corner holds J10 (male header + 14 mm Dupont housings, ASSUME), R15/R16, JP3/JP4 and the H4 boss. The module would cover J10, so the cable could not plug in. Not recommended.

## What must be measured or decided before case CAD
1. Real hole diameter and edge distances (calipers on the module when it arrives).
2. Module total thickness incl. PH2.0 socket.
3. Cable thickness and the route to J10.
4. Screw choice (M2 x 6 self-tapping, ASSUME).
