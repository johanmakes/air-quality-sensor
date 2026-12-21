# Air Quality Sensor case v4.0 — DRAFT for the v3.0 USB-C exploration board

**DRAFT. The v3.0 board is NOT APPROVED and NOT FOR MANUFACTURE.** Do not print this as a final part. A test print of the lid's top 3 mm (window + display seat) is the only print that makes sense before the display's 2D drawing is read and the real module is in hand. Case v3.3 is unchanged beside this folder.

## What changed from v3.3

| Item | v3.3 | v4.0 |
|---|---|---|
| Screen | Adafruit #938 1.3" OLED, window 30.4 × 15.7 mm | **Waveshare 3.5" capacitive touch LCD**, window **74.44 × 49.96 mm** (active 73.44 × 48.96 + 0.5 mm per side) |
| Display seat | small frame | the module nearly fills the cavity (0.78 mm per side in x); it rests on the four screw bosses and two ledges, foam tape between it and the ceiling (0.3 mm allowed) |
| Outside size | 98.1 × 78.3 × 48.3 mm | **98.8 × 78.3 × 54.1 mm** (side gaps grown 0.7 mm; lid taller by the display) |
| Buttons / LED | MUTE plunger, LED light pipe | **removed** (owner: no buttons; status on the screen) |
| Battery, TP4056, MT3608, rocker switch | bays, shelf, cut-outs | **removed** (USB-C board) |
| Power input | TP4056 USB-C hole in the left wall | **J1 opening in the front wall** + recess for the plug overmold + a rib that stops 0.3 mm above J1 (X12: plug forces go into the case) |
| XIAO USB-C | opening in the back wall | **closed** (X1 mitigation: reach it only with the lid off; remove JP1 first) |
| Vents | many holes in the face | the face is the screen, so vents are **wall slots**: right (MiCS, buzzer), front-right + right (BME680 corner), back (MiCS exhaust, XIAO), left (cross flow); PMS5003 grille unchanged |
| Buzzer | holes in the face | sound leaves through the right-wall slots (loudness change UNKNOWN) |

## Verified vs assumed

| Value | Number | Status |
|---|---|---|
| Board outline, holes, J1 x, BZ1 position | KiCad v3.0 | **VERIFIED (CAD)** |
| Display module 92.44 × 61.00 mm, active 73.44 × 48.96 mm | Waveshare wiki | **VERIFIED (MFR)** |
| Active area centred on the module | — | **ASSUME** (the 2D/3D zip was not read) |
| Module thickness 5.0 mm incl. touch glass | — | **ASSUME** |
| Display underside 17.5 mm above the board | tallest part (J9 plug ≈ 16.5, XIAO on sockets) + 1 mm | **ASSUME** |
| Display cable to J9 (15-pin GH1.25 on the module, J9 = 1 × 11 2.54 mm) | cable length and plug height | **UNKNOWN**: an adapter cable is needed (GH1.25 to Dupont); route along the left wall |
| J1 receptacle size, mouth height | 8.94 × 7.3 × 3.26 mm, centre 1.63 mm above the board | **ASSUME** (GCT drawing not read) |
| Plug overmold | 12.6 × 7.0 mm recess, 1.2 mm deep | **ASSUME** |
| Module heights (XIAO, MiCS, BME680) | as v3.3 | **ASSUME** |
| PMS5003 size | 50 × 38 × 21 mm | VERIFIED (Plantower DS) |

## Fit check

- `aqs_case_v4.py` against its placeholder blocks: **0 clashes** (script output). It did **not** use the KiCad board STEP. This is a geometry check of simple blocks, **not proof of fit**.
- Airflow to the MiCS5524 and BME680 is now through side slots only, under the display. Whether this is enough for the sensors is **UNKNOWN** (no test).
- The display covers the whole board. Reaching JP1 or the XIAO needs the lid off.

## Open items before any print

1. Read the Waveshare 2D drawing: active-area offset, thickness, FPC/connector position (window and cable route depend on it).
2. Measure the real module and the J9 cable plug height.
3. Decide how the display cable reaches J9 (adapter cable).
4. Re-run the fit check with the board STEP.

## Files

| File | Use |
|---|---|
| `aqs_case_v4.py` | CadQuery source |
| `out/aqs-case-v4-base/lid.step` | Onshape / Fusion |
| `out/aqs-case-v4-base/lid.stl` | slicer (lid flipped for printing) |
| `out/aqs-case-v4-assembly.step` | case + placeholder blocks |
| `renders/lid-v4-*.png/svg` | line drawings |
