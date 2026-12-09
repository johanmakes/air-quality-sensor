# PROPOSAL: Adafruit #938 1.3" OLED in place of the 2.42 in module (J9 + case change set)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

**Status: APPLIED in part.** Applied: the J9 silkscreen and notes (CH-16) and case v3.3 (`/mnt/project-files/case/v3.3/`). Not applied: copper, BOM, firmware, v1.4. Original status line:

**Status: PROPOSAL ONLY.** The PCB, BOM, firmware and case files are **not** modified. The review agreed the module choice (Adafruit #938 over the Waveshare 1.3 (B)) and asked for this change set. It is applied only after a second review of this document.

Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. Nothing here is TEST.

## 1. Part identity

| Item | Value | Label / source |
|---|---|---|
| Part | **Adafruit product ID 938**, "Monochrome 1.3" 128x64 OLED graphic display – STEMMA QT / Qwiic" | MFR, adafruit.com/product/938 |
| Revision | Nov 2019 redesign (auto-reset, I²C default, 2 × STEMMA QT); Feb 2024 silkscreen-only update | MFR revision notes |
| Design files read | `Adafruit 1.3in 128x64 OLED STEMMA QT.sch/.brd`, github.com/adafruit/Adafruit-1.3inch-128x64-Mono-OLED-PCB (CC BY-SA) | CAD (Adafruit Eagle) |
| Panel | UG-2864HSWEG01 (wrap-around FPC), SSD1306 controller | CAD (schematic value) |
| Regulator | AP2112K-3.3 (SOT-23-5), IN = EN = VIN; feeds panel VDD and VBAT | CAD |
| Reset | APX803 supervisor drives /RES (auto-reset); RST pin optional | CAD + MFR |
| Level shifting | SDA/SCL: dual BSS138 with 10 k pull-ups on **both** sides (VIN side and 3.3 V side). RST, CS and DC: 1N4148 diodes (they can only pull low) with 10 k pull-ups to 3.3 V | CAD |
| Mode straps | BS0, BS2 = GND; BS1 = 3.3 V through SJ2 (closed) → I²C; SJ1 (closed) joins D1/D2 for SDA | CAD |
| I²C address | DC/SA0 pulled **up** to 3.3 V (10 k) → **0x3D** by default (SSD1306 SA0 = 1, ASSUME the standard mapping). Closing SJ3 ties SA0 to GND → 0x3C | CAD; MFR says "0x3C or 0x3D" |
| Power LED | Green LED + 10 k from 3.3 V: about 0.1–0.13 mA | CALC |

## 2. Pinout and the current J9

Module 8-pin header JP2 (CAD pin numbers; names as on the schematic):

| JP2 pin | Net | Note |
|---|---|---|
| 1 | SDA (DATA) | bus side, 10 k to VIN |
| 2 | SCL (CLK) | bus side, 10 k to VIN |
| 3 | DC/SA0 | through a diode; pulling low → 0x3C |
| 4 | RST | through a diode; optional (auto-reset) |
| 5 | CS | not used in I²C |
| 6 | **3.3 V regulator OUTPUT** | **do not feed** |
| 7 | **VIN** | regulator input |
| 8 | GND | |

The STEMMA QT connectors (JST SH 4-pin) carry GND, V+ = VIN, SDA and SCL (CAD).

Current J9 (CAD, `scripts/design.py`): 1 GND, 2 3V3, 3 SCL, 4 SDA, 5 OLED_RES, 6 GND, 7 GND. Pins 6 and 7 were meant for DC and CS on the 2.42 in module.

**Proposed wiring by name. The J9 copper stays the same; only the silkscreen label and notes change.**

| J9 | Net | → #938 | Reason |
|---|---|---|---|
| 1 | GND | 8 GND (or STEMMA GND) | |
| 2 | 3V3 | **7 VIN** (or STEMMA V+) | VIN **must** be 3V3, not 5 V. The module's bus-side 10 k pull-ups go to VIN, so 5 V would pull the ESP32's SDA/SCL to 5 V. |
| 3 | SCL | 2 CLK | |
| 4 | SDA | 1 DATA | |
| 5 | OLED_RES | **leave open** | Auto-reset on the module. A diode-coupled low (about 0.5–0.7 V) against the SSD1306 VIL is not proven. |
| 6, 7 | GND | **leave open** | DC/SA0 low through a diode has the same VIL doubt. Use firmware address **0x3D**, or close SJ3 for 0x3C. CS is unused in I²C. |

- **Four wires only.** A STEMMA QT cable can be used at the module end.
- **Pull-ups.** Our R13/R14 (4.7 k to 3V3) in parallel with the module's 10 k to VIN (= 3V3) give about 3.2 k. That is about 1 mA sink at 3.3 V, within the usual I²C limits (CALC). The BME680 shares the bus.
- **R17/C7 (OLED reset R-C)** become unused. They stay fitted until a CAD change removes them.
- **Connector orientation.** The STEMMA QT connectors are on the back (component side), at the left and right edges, 16.5 mm from the bottom edge. Cables exit sideways. The 8-pin header lies along the top edge (drawing). **Never fit header pins pointing down:** the lid gap does not allow it (case v3.2 README).

## 3. Supply behaviour and budget

- **Regulator from 3V3.** The AP2112K-3.3 runs in dropout, so the panel sees about 3V3 minus a small drop.
  - AP2112 dropout and the minimum input were not read (UNKNOWN). ASSUME tens of mV at ≤ 60 mA.
  - SSD1306 VBAT range for its charge pump was not read in this pass (UNKNOWN).
  - So it is **not proven** that the panel runs to spec at about 3.25 V. Adafruit states the board works on 3 V systems (MFR, not a spec).
  - Register M-22.
- **Current (MFR):** "on average about 40 mA from 3.3 V" and "~25 mA in practice". **Maximum current: UNKNOWN** (no full-on figure, no guaranteed maximum). Panel and AP2112 quiescent current were not read.

| Case | OLED current at 3V3 | 3V3 peak | 5V peak (M2) | Covered by the existing M2 analysis? |
|---|---|---|---|---|
| MFR average | 40 mA (ASSUME as peak) | 420 mA | 725 mA | Yes |
| Bound already in M2 | 60 mA (ASSUME) | 440 mA | 745 mA | Yes, this **is** M2 |
| Real full-on > 60 mA | UNKNOWN | > 440 mA | > 745 mA | **No**. The D8 OLED ≤ 30 % rule stays until the full-on current is known. |

**M2b is NOT claimed to be gone.** It goes away only if the module's measured or documented full-on current is ≤ 60 mA. Until then the OLED ≤ 30 % lit rule and the 3.6 V gate both stay.

## 4. Case change set (case v3.2 → proposed v3.3; files unchanged)

Drawing: `OLED-938-cutout-drawing.svg` / `.png` (dimensions from Adafruit Eagle CAD).

| Item | v3.2 (2.42 in) | Proposed for #938 | Label |
|---|---|---|---|
| Module outline (`SCREEN`) | 61.5 × 39.5 mm | **35.56 × 33.02 mm** | CAD |
| Locating frame | module + 0.4 mm | 36.36 × 33.82 mm inner | CALC |
| Lid window (`OLED_WINDOW`) | 56 × 28.5, centred on the module (GUESS) | **30.4 × 15.7 mm** (active 29.4 × 14.7 + 0.5/side). Centred 2.1 mm toward the header edge from the module centre. Keep the outside chamfer. | CAD/CALC |
| Fixing | foam tape in the frame | 4 × M2.5 holes at 2.54 mm from each edge (30.48 × 27.94 pitch): printed pins or M2.5 screws into bosses, plus foam tape on the bezel | CAD |
| Module thickness (`SCREEN_T`) | 6.8 (GUESS) | 6.2 mm (MFR, board + panel; header not fitted) | MFR |
| Space under the module (`SCREEN_BOTTOM`) | 10.2 mm | unchanged; 0.6 mm more clearance from the thinner module | CALC |
| Side clearance for a STEMMA QT plug | — | ≥ 6 mm beside the chosen edge connector (plug + cable bend) | ASSUME |
| Window position on the lid | lower-left | Keep the window centre at the v3.2 window centre. The freed lid area could take a label or more vent holes. | proposal |

- **Mirror check.** The drawing is the display-face view, made by mirroring the Eagle top view (the panel is on the Eagle bottom layer). **Check it against the real module or a photo** before printing (M-22).
- **Readability.** The active area is 29.4 mm wide (the 2.42 in is 55 mm). Whether it is readable at wall distance is a user decision.

## 5. Firmware change set (not written; no firmware exists yet)

- Driver: SSD1306 128×64, I²C, address 0x3D (or 0x3C with SJ3 closed).
- No reset GPIO is needed.
- Keep the D8 load rules until the full-on current is known.

## 6. What this does not change

- PCB copper, BOM, firmware and case files: unchanged.
- P1b (FB-open over-voltage): open.
- ILIM below 3.6 V: UNPROVEN.
- F1: NOT COORDINATED.
- M-20 (open R2): accepted as a documented residual risk for the prototype; it stays open.

## 7. Open items (register)

- **M-21:** OLED change (module chosen: #938).
- **M-22:** #938 full-on and maximum current; AP2112 dropout and minimum VIN; SSD1306 VBAT range; mirror check of the drawing; STEMMA QT cable part.

## 8. Follow-ups (docs only)

1. **The J9 "nc" pins are NOT unconnected nets (CAD).**
   - J9.5 = OLED_RES (R17 100 k to 3V3, C7 to GND).
   - J9.6 and J9.7 = GND.
   - "nc" on the silk means "no wire to the #938". The pins are live. Do not land any #938 wire, especially Vin, on them.
   - A clearer silk text ("--" or "x") could be a later CAD change; it is not made now.
   - **Physical orientation:** pin 1 is the square pad at the left end (board x 119.65 mm), pins 2–7 run to the right at 2.54 mm pitch, and the labels are printed above the pins (top view).
2. **Case v3.3 fit check: PRELIMINARY GEOMETRY ONLY.** It was run against simple placeholder blocks. The KiCad board STEP and a real OLED module were not used. It is not evidence of fit.
3. **ERC-lite does not replace KiCad 8/9 ERC or the JLC DFM check.** Both are still required and not run (M-11, M-12).

## 9. Proposal (NOT applied): J9.5–J9.7 silk "nc" → "--"

| Item | Now | Proposed |
|---|---|---|
| J9.5 label (board 129.81, 105.3 mm, F.Silkscreen, rot 90°, same font) | `nc` | `--` |
| J9.6 label (132.35, 105.3) | `nc` | `--` |
| J9.7 label (134.89, 105.3) | `nc` | `--` |
| Board note line 1 | `OLED #938: 4 wires only,` | unchanged |
| Board note line 2 | `GND VIN SCL SDA by name` | unchanged |
| `scripts/gen_pcb.py` pinlabels J9 | `"5": "nc", "6": "nc", "7": "nc"` | `"5": "--", "6": "--", "7": "--"` |

- **Why:** "nc" can be read as "not connected", but these pins are live (OLED_RES, GND, GND). "--" only says "no wire here".
- **No copper or electrical change:** only three F.Silkscreen text strings. Nets, pads, tracks and zones would be untouched. After the change: copper hash check, KiCad 7 DRC and ERC-lite (unchanged netlist).
- Apply only after review agreement.
