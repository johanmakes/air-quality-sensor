# AQS v3.0-rc1 simple 3D model (9 Dec 2026)
- `aqs-v3.0-rc1-3d-white.png`: board with every part JLC would solder, all white (clay render).
- `aqs-v3.0-rc1-3d-assembled.png`, `-side.png`: same plus the plug-in modules (XIAO, MiCS5524, BME680, display, PMS5003) and simple cables.
- `aqs-v3.0-rc1-board-white.step`, `aqs-v3.0-rc1-assembled.step`: for Onshape (Insert > Import).
- Built by `model3d.py` from the KiCad board (part positions, holes, slots, outline are CAD). Rendered with `render3d.py` (VTK).

Accuracy: board outline, holes, slots and part positions = CAD. Part bodies are simple stand-ins (boxes/cylinders), NOT maker 3D models.
Known sizes used: display 92.44 x 61.00 mm (MFR), PMS5003 50 x 38 x 21 mm (DS), XIAO 21 x 17.8 mm, buzzer D12 x 9.5 (MFR), C1 D5 x 11 (DS), USB-C width 8.94 (MFR).
ASSUME: display 17.5 mm above the board and 5 mm thick; module heights (8.5 mm sockets + 2.5 mm header plastic); MiCS/BME680 board outlines; PMS5003 position under the board (as case v4); the four white posts stand in for the case bosses; cable routes. The green colour in the assembled render is only a colour choice.
Not a manufacturing file. Board status unchanged: EXPLORATION, NOT APPROVED, DO NOT POWER.
