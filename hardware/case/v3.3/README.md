# Air Quality Sensor case v3.3 (screen change only)

**For the v2.1 ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP.** Case v3.2 is unchanged and kept beside this folder.

## What changed from v3.2

The only change is the screen: the **Adafruit #938 1.3 in OLED** (SSD1306) replaces the 2.42 in module. The base, button, wall mount, switch cut-out and all other parts are as in v3.2. The old TP4056/MT3608 bay from v3.2 is still not updated.

| Item | v3.2 | v3.3 | Source |
|---|---|---|---|
| Module outline | 61.5 × 39.5 mm | 35.56 × 33.02 mm, header edge toward the top of the case | Adafruit Eagle CAD |
| Window | 56 × 28.5 mm (guessed centring) | **30.4 × 15.7 mm** (active 29.4 × 14.7 + 0.5 mm per side), same centre as v3.2 (board 30.65, 51.05) | CAD |
| Locating frame | module + 0.4 mm | module + 0.4 mm. The side openings line up with the STEMMA QT connectors on the left and right edges. | CALC |
| Module thickness | 6.8 mm (guess) | 6.2 mm (Adafruit listing, no header fitted). The FPC bend depth is UNKNOWN. | MFR |
| Outside size | 98 × 78 × 48 mm | unchanged: 98.1 × 78.3 × 48.3 mm | script output |

- **Fit check (PRELIMINARY GEOMETRY ONLY):** the script's fit check ran against its placeholder blocks and found 0 clashes. It did not use the KiCad board STEP. This is a geometry check of simple blocks, not proof of fit. **Hold the real module up to a test print** of the top 3 mm of the lid before printing the whole lid.
- **Wiring:** four wires from J9: GND→Gnd, 3V3 (silk "VIN")→Vin, SCL→Clk, SDA→Data. **Never connect Vin to 5 V.** J9 pins 5–7 are not connected. Do not fit the 8-pin header pointing down; use a STEMMA QT cable on a side connector, or wires soldered flat.
- **Unverified:** the SSD1306 charge pump needs VBAT 3.3–4.2 V by its datasheet, and this module gives it about 3.26–3.29 V. Reliable display operation is **NOT VERIFIED (functional risk)**. The full-on current is UNKNOWN.

## Files

| File | Use |
|---|---|
| `aqs_case.py` | CadQuery source (run with CadQuery 2.x) |
| `aqs-case-base/lid/button.step` | For Onshape / Fusion |
| `aqs-case-base/lid/button.stl` | For the slicer (lid is already flipped for printing) |
| `aqs-case-assembly.step` | Case with placeholder blocks |
| `renders/lid-front-v3.3.png`, `renders/lid-underside-v3.3.png` | Line drawings of the lid |
| `SHA256SUMS.txt` | Checksums |
