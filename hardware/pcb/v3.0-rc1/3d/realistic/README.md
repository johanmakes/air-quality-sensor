# AQS v3.0-rc1: realistic renders as a JLCPCB white board (9 Dec 2026)

What the board would look like if ordered from JLCPCB with **white solder mask, black silkscreen**, 1.6 mm FR-4.

| File | What it shows |
|---|---|
| `aqs-v3.0-rc1-white-HASL-bare-top.png` | Bare board, top, straight down. HASL lead-free pads (JLC's default finish, silver). |
| `aqs-v3.0-rc1-white-HASL-bare-angle.png` | Bare board, 3/4 view. |
| `aqs-v3.0-rc1-white-ENIG-bare-angle.png` | Same with ENIG (gold pads, paid option). |
| `aqs-v3.0-rc1-white-HASL-bare-bottom.png` | Bare board, bottom side. |
| `aqs-v3.0-rc1-white-JLC-assembled-angle.png` | Board with every part JLC would solder (DNP D3, D4, F1 left empty), on nylon spacers. |
| `aqs-v3.0-rc1-white-JLC-assembled-usbc-closeup.png` | Close-up of USB-C / power area. |
| `aqs-v3.0-rc1-white-with-modules-angle.png` | Same plus XIAO ESP32S3, MiCS5524 and BME680 boards plugged in. Display and PMS5003 left off so the board is visible. |

## What is real and what is assumed
- **From the KiCad board (CAD):** outline, slots, every hole and via, copper, solder-mask openings and silkscreen artwork (plotted from F/B.Cu, F/B.Mask, F/B.Silkscreen at 40 px/mm), part positions and rotations.
- **Part bodies:** KiCad library 3D models (kicad-packages3d 7.0.11) named by each footprint. Render-only stand-ins: XIAO footprint shown as two 1x7 sockets; U5 (TPS259470A, no library model) shown with TI RUN0010A 2x2 mm WQFN model.
- **Assumed:** mask/silk colours and gloss, copper showing faintly through the white mask, edge colour, solder fillet shapes, lighting. Module boards (XIAO, MiCS5524, BME680) are simple coloured blocks, not maker models; sizes as in the earlier 3D model README. JLC order-number text not shown.
- Board design was NOT changed. These are pictures only. Board status unchanged: EXPLORATION, NOT APPROVED, DO NOT POWER.

## How it was made
`scripts/dump.py` (board data, KiCad python) -> `scripts/tex.py` (PBR texture maps) -> `scripts/scene.py` (Blender 4.0: board mesh + KiCad VRML models, saves .blend) -> `scripts/render.py` (Blender 5.3 bpy, Cycles 64 samples + OpenImageDenoise). `finals.sh` runs all seven.
