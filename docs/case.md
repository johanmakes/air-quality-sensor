# 3D-printed case

> **Current version: v4.2** for board v3.0-rc8. Files and guide: [`hardware/case/v4.2/`](../hardware/case/v4.2/README.md). 98.8 × 76.8 × 59.9 mm, wall-mounted, 3.5 in touchscreen on the face, USB-C cable out of the bottom, no buttons. Not printed yet. The rest of this page describes the older v3.x case for the battery board.

![Case v4.2 on the wall (render)](../images/case-v4.2-on-wall.png)

Older version described below: **v3.2**. Files: [`hardware/case/v3.2/`](../hardware/case/v3.2/) (full assembly and printing guide in its [README](../hardware/case/v3.2/README.md)).

![Front](../images/case-front.png)

- **Size:** 98 × 78 × 48 mm (deep from the wall), 9 mm rounded corners, seam hidden in a groove.
- **Parts:** base, lid, MUTE button cap. Held together by 4 × M3 × 25 mm screws from the back.
- **Wall mount:** two keyhole slots 60 mm apart. XIAO USB-C points up; screen at lower left.
- **Airflow:** round-hole vents on the face plus slots on every side. Air enters at the bottom and leaves at the top. The BME680 corner has its own vents and inside walls so it samples cool room air.
- **Lid:** 2.42 in OLED window, MUTE button, LED window (thin skin glows through light filament), buzzer holes.
- **Base:** PMS5003 on the right behind a grille, battery bay on the left, charger on a shelf with its USB-C in the left wall, rocker switch in the left wall.

| File | Use |
|---|---|
| `aqs-case-*.step` | Import into Onshape (Insert > Import) or any CAD tool |
| `aqs-case-*.stl` | Slice and print (already in print orientation) |
| `aqs-case-assembly.step` | Case + board + modules, to check fit |
| `aqs_case.py` | CadQuery source; every size is a named number at the top |
| `renders/` | 10 pictures (closed, exploded, inside, section, on the wall) |

**Printing:** PLA or PETG, 0.2 mm layers, 3 walls, 15–20 % infill, no supports needed.

## Known gaps

- **v3.2 was drawn for the older power modules** (TP4056 charger and MT3608 boost). PCB v1.4 uses the Adafruit #4755 charger, the on-board TPS61023 boost and the smaller #2011 battery (60 × 36 × 7 mm). The charger bay and its USB-C opening need updating in the next case version.
- Not printed yet. Several sizes are guesses to measure first: screen thickness and picture position, part heights under the screen, rocker switch depth, button height. See the "Guesses" list in the case README.

## Version summary

| Version | Main change |
|---|---|
| v1 | First box: base + lid, screen in lid, round vents |
| v2 | Sleeker shape, keyhole wall mount, M3 × 25 screws, vent airflow bottom → top |
| v3 | Screen moved front-left (7 mm thinner, 48 mm deep), many more vents, MUTE label |
| v3.1 | Matches PCB v1.1: slide switch slot closed, rocker switch is the only power switch |
| v3.2 | Hole sized for the NKK CWT12AAS1 rocker (19.4 × 7.0 mm), wall thinned to 1.6 mm for snap-in |
| v3.3 | Smaller 1.3 in screen window |
| v4.0 | New case for the USB-C board and 3.5 in touchscreen; no buttons, LED, switch or battery |
| v4.1 | Fit-checked against the board's 3D model; full-depth USB-C plug pocket; vents above and below the screen |
| v4.2 | Real display sizes from Waveshare's drawing, screen on 4 pads, BME688 mounted at a front intake, Wi-Fi antenna holder (only v4.2 is in this repo besides v3.2/v3.3) |
