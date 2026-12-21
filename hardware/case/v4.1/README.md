# Air Quality Sensor case v4.1 (DRAFT) for board v3.0-rc1

**Draft, not tested.** Board v3.0-rc1 is an exploration board (NOT APPROVED). Nothing here has been printed. Older case versions (v1 to v4.0) are unchanged beside this folder.

**Outside size:** 98.8 × 76.8 × 57.6 mm (v4.0: 98.8 × 78.3 × 54.1). Wall-mounted on two keyholes, screen on the face, USB-C cable out of the bottom.

## What changed from v4.0

| Item | v4.0 | v4.1 | Why |
|---|---|---|---|
| Fit check | hand-placed blocks | **real board model** `pcb/v3.0-usb-candidate/3d/aqs-v3.0-rc1-assembled.step` (281 board solids) + stand-ins for display, PMS5003, cable plugs, USB-C plug | v4.0 never checked against the board |
| Display height | 17.5 mm above board | **21.0 mm** | J9 is a row of 11 pins along the back edge (x 8.7–34.7, y 7.5), not where v4.0 assumed. Dupont housings on it reach ~16.5 mm, and the 15 wires need ~4.5 mm to bend under the screen. At 17.5 mm there was 1 mm. |
| USB-C J1 | 9.6 × 3.9 hole + 1.2 mm recess | **13.0 × 7.2 mm pocket through the whole wall**, front gap 2.5 → 1.0 mm | In v4.0 the receptacle face was 4.6 mm inside the outer wall and the recess was 1.2 mm, so a normal USB-C plug could not reach it fully. Now the plug overmold (USB-C max 12.35 × 6.5) goes in until it is 0.2 mm from the receptacle face, and the pocket walls take sideways pulls. |
| Face vents | none (screen covers the face) | **slot row above and below the screen** (beside the display module, not over it) | When it hangs on the wall, air comes in at the bottom and leaves at the top (chimney). |
| Display supports | 2 full-length ledges | **4 short tabs + the 4 screw bosses** | Ledges would have blocked the air path beside the display. Back tabs kept clear of the J9 cable. |
| Wall vents | sides + back + front | same, plus a **bottom-intake row in the base front wall** | more airflow (owner style: lots of vents) |
| Right screw bosses | 6.0 / 6.5 mm | 5.8 mm | the board model puts the MiCS5524 and BME680 boards closer to H2/H4 than v4.0 assumed |
| Label | back margin | under the screen ("AIR QUALITY", 0.6 mm engraved, reads correctly on the wall) | back margin now has vents |

Unchanged: no buttons, no LED, no power switch, no battery. XIAO USB-C stays covered (reach it only with the lid off; remove JP1 first). PMS5003 bay, grille and locating ribs, 4 × M3 × 25 from the back, keyholes 60 mm apart, rubber-foot recesses, seam reveal.

## Fit check result (script output)

- `python aqs_case_v41.py` → **288 parts checked, 0 clashes.** This is a check of simple shapes, not proof of fit: the board model's part bodies are stand-ins (boxes/cylinders sized from footprints), not maker 3D models.
- Tallest board parts: XIAO USB-C shield 15.2 mm, XIAO shield 14.2, MiCS5524 14.0, BME680 13.5 (above board top) → 5.8 mm or more under the display.
- Display: 0.78 mm side clearance in x; 5.5 mm air gap beside it front and back.
- M3 × 25 from the back: 8.2 mm into the lid boss.

## What is still a guess (measure before printing)

| Value | Used | Status |
|---|---|---|
| Board outline, holes, part positions | KiCad / board STEP | VERIFIED (CAD) |
| Display module 92.44 × 61.00, active area 73.44 × 48.96 | Waveshare wiki | VERIFIED (maker) |
| Active area centred on the module | window centred | **GUESS** (2D drawing not read) |
| Display thickness incl. touch glass | 5.0 mm | **GUESS** |
| Where the display's own 15-pin cable connector sits | not modelled | **UNKNOWN**, decides the cable route |
| Dupont housing height on J9 / J8 | 14 mm on 2.5 mm header plastic | **GUESS** |
| Wire bend room | 4.5 mm | **GUESS** |
| XIAO / MiCS / BME680 heights | from board model (8.5 mm sockets + 2.5 mm header plastic) | sockets VERIFIED (BOM part, 8.5 mm); header plastic and module outlines **GUESS** |
| J1 mouth height above board, face 0.3 mm past board edge | 1.63 mm / 0.3 mm | **GUESS** (GCT drawing figures not re-measured) |
| USB-C plug overmold max 12.35 × 6.5 | from memory of the USB Type-C spec | **GUESS** (spec not re-read); some chunky cables are bigger |
| PMS5003 50 × 38 × 21 | Plantower DS | VERIFIED; its cable route round the right board edge (2 mm gap) is a **GUESS** |
| Airflow to MiCS5524 / BME680 enough | side + face slots | **UNKNOWN** (no test) |
| Print tolerances (lid/base lip 0.25 mm, display 0.78 mm) | | **GUESS** until a test print |

## Suggested first test prints

1. The lid's top 6 mm only (window + face vents): check the real screen sits in it.
2. The front-left corner of lid + base around J1: plug in your actual USB-C cables (the chunkiest one too).

## Files

| File | Use |
|---|---|
| `out/aqs-case-v4.1-base.step`, `out/aqs-case-v4.1-lid.step` | **Onshape: Insert > Import** (parts have no history; edit in Onshape or change `aqs_case_v41.py` and re-run) |
| `out/aqs-case-v4.1-assembly.step` | case + board v3.0-rc1 model + display + PMS5003 (for checking in Onshape) |
| `out/aqs-case-v4.1-base.stl` | slicer, prints as is (floor down) |
| `out/aqs-case-v4.1-lid-print-orientation.stl` | slicer, already flipped (face down) |
| `aqs_case_v41.py` | CadQuery source; `python aqs_case_v41.py [board.step]` re-builds and re-runs the fit check |
| `renders/` | 1 front on wall, 2/3 iso, 4 back with keyholes, 5 exploded, 6 board in base, 7 lid underside, 8 section at USB-C, 9 section at sensors, 10 USB-C close-up, 11 see-through |
| `tools/prep.py`, `tools/rend.py` | how the renders were made (VTK) |
| `aqs-case-v4.1.zip` | everything above |
