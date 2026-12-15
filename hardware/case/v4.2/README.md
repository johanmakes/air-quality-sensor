# Air Quality Sensor case v4.2 (DRAFT) for board v3.0-rc8

**Draft, not printed.** Board rc8 is not electrically validated. Case v4.1 and older are unchanged beside this folder.

**Outside size:** 98.8 × 76.8 × 59.9 mm (v4.1: 57.6 deep). Wall-mounted on two keyholes. The XIAO edge of the board is UP, and the USB-C cable leaves the BOTTOM. The screen is landscape. No buttons.

## What changed from v4.1

| Item | v4.1 | v4.2 | Source |
|---|---|---|---|
| Display model | a 5.0 mm block (guess) | glass+LCD **6.33 mm**, rear PCB **83.44 × 55.16**, total **10.31 mm** incl. standoffs and connectors; active area centred (9.50 mm side margins) | Waveshare size drawing (MFR) |
| Display support | 4 tabs + screw bosses | **4 pads under the glass rim**, left and right of the rear PCB (1 mm clear of it), at y 9–16 and 54–61. The 4 screw bosses now stop 0.5 mm under the display. | CAD |
| Display height | underside 21.0 mm above board | lowest display part **18.0 mm** above board (XIAO USB shield 15.2 + 2.8). Rim underside 21.98 mm: J9, J8 and J10 sit outside the display's rear PCB, so their Dupont wires have 5.5 mm to bend there. | CAD |
| GH1.25 15-pin display cable | not modelled | the plug is on the display's short edge (rear PCB, mid-height). Pads leave y 17–53 free. The cable drops down the left side to J9. | MFR drawing (connector edge), route ASSUME |
| BME68X | plugged on the board (rc1) | **Waveshare BME68X, 27 × 20 mm, upright in the base, front-left**, sensor facing new intake slots in the bottom wall. 2 × M2 self-tapping screws into bosses (7 mm standoff, 16 mm apart) + a groove that holds the socket end. Its cable goes up a **channel in the front wall** (x 41–51) to J10. | rc2 mount proposal, option A |
| Wi-Fi antenna | none | **holder on the inside of the back wall** (top when on the wall), left of the XIAO: 2 rails with grooves, the FPC slides in from the left. It sits 3–20.5 mm above board level, with no vents behind it. | Seeed antenna 318020968: radiator 37.4 × 17.5, cable 65 mm (MFR) |
| Vents | — | new bottom-wall slots in front of the BME68X. Back-wall slots kept only on the right (antenna on the left). | CAD |
| Board model | rc1 | rc1 STEP with rc1's on-board BME removed. rc2–rc8 changed SMD parts, silk and J10 (now a 6-pin male header). C1 moved 0.3 mm (13 mm under the display, not re-modelled). | rc3–rc8 READMEs |

## Screen orientation (firmware: rotation 1)
The case is symmetric for the screen. Fit it with the **GH1.25 connector on the LEFT** as you face the device on the wall (the J9 side). If the picture comes out upside down with rotation 1, use **rotation 3** in firmware. No case change is needed either way.

## Fit check (script output)
`python aqs_case_v42.py` → **297 parts, 0 clashes**: 279 board solids from the board STEP, plus display glass and rear PCB, GH plug and cable drop, J9/J8/J10 Dupont housings and wire-bend zones, PMS5003 and its cable, BME68X board, sensor side and socket, BME cable in the channel, Wi-Fi antenna, and USB-C plug overmold. These are simple shapes, not maker 3D models, so this is **not proof of fit**.

## Still guesses (measure first)
| Value | Used | Status |
|---|---|---|
| Display rear PCB centred on the glass | ±1 mm margin to the pads | EST (drawing suggests it may sit ~1 mm off-centre) |
| GH1.25 plug position and size | y 22–48, 3 mm past the PCB edge | ASSUME |
| BME68X hole position (2 mm in from the edges), socket height ~6 mm, board 1.6 mm | | EST/ASSUME |
| BME68X M2 screw | M2 × 6 self-tapping, 1.6 mm pilot | ASSUME |
| Antenna FPC thickness (with adhesive) ≤ 0.5 mm | groove 0.6 | ASSUME |
| Where the U.FL is on the XIAO; 65 mm cable reaches x 9–46 on the back wall | | ASSUME (distance ~35–55 mm) |
| Wi-Fi range with the antenna 2.5 mm above board level and ~5 mm from the display | | UNKNOWN: test RSSI |
| Dupont heights, J1 mouth height, USB-C overmold size | as v4.1 | ASSUME |
| Airflow to the sensors | | UNKNOWN (no test) |

## Test prints first
1. Lid top ~12 mm only: check the screen seats on the 4 pads and the GH plug clears.
2. Base front-left corner: BME68X screws, groove, cable channel, and the USB-C pocket.

## Files
| File | Use |
|---|---|
| `out/aqs-case-v4.2-base.step`, `out/aqs-case-v4.2-lid.step` | **Onshape: Insert > Import** |
| `out/aqs-case-v4.2-assembly.step` | case + board + display + PMS5003 + BME68X + antenna |
| `out/aqs-case-v4.2-base.stl`, `out/aqs-case-v4.2-lid-print-orientation.stl` | slicer (lid already face-down) |
| `aqs_case_v42.py` | CadQuery source; re-runs the fit check |
| `renders/` | 1 front on wall … 7 BME68X mount, 8 antenna holder, 9–11 sections, 12 see-through |
| `tools/` | render scripts |

Parts for the case: 4 × M3 × 25 (back screws), 2 × M2 × 6 self-tapping (BME68X), 4 small rubber feet.
