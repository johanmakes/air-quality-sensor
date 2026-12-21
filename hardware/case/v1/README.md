# Air Quality Sensor case v1


## Files

| File | What it is |
|---|---|
| `aqs-case-base.step`, `aqs-case-lid.step`, `aqs-case-button.step` | The three parts as solid models. Import these into Onshape to edit them |
| `aqs-case-assembly.step` | Case + board + modules + PMS5003 + battery, all in place. Use it to look at the fit in Onshape |
| `aqs-case-base.stl`, `aqs-case-lid.stl`, `aqs-case-button.stl` | For the slicer, already turned to print orientation |
| `aqs_case.py` | CadQuery source. Every size is a named number at the top |
| `renders/` | Pictures of the case |

## Opening it in Onshape

1. Create a new Document.
2. Click **Insert** (the + menu at the bottom left) > **Import**, and pick the three part STEP files (or the assembly STEP).
3. Onshape makes a Part Studio for each file. Turn on **Flatten assembly** only for the assembly file if you want it all in one Part Studio.
4. Imported STEP parts have no feature history. To change a hole or a vent, sketch on a face and use **Extrude > Remove**, or use **Move face** to shift a wall. For a big change (a different battery, taller modules), change the number in `aqs_case.py` and re-export, or ask me to.
5. To print from Onshape: right-click a part > **Export** > STL.

## Layout

- **Top (lid):** OLED window top-left, MUTE / QR button, status LED window (thin 0.6 mm skin that glows through light-coloured filament), buzzer holes, vents over the MiCS5524 gas sensor and over the XIAO.
- **BME680 corner (front-right):** the lid has two inside walls that line up with the milled slots on the board, so warm air from the rest of the board stays out. The corner has its own vents on the top, the right side and the front.
- **Back:** opening for the XIAO USB-C (programming).
- **Left:** power switch slot (with a finger notch) and the charging USB-C (TP4056).
- **Base (under the board):** PMS5003 on the right with a grille in the right wall, battery bay on the left, TP4056 on a shelf at the left wall, MT3608 lying on top of the battery.
- **Front:** vents for the charger and boost converter heat.

## Printing

- PLA or PETG, 0.2 mm layers, 3 walls, 15-20 % infill. No supports for the base or the button.
- **Base:** prints as it sits, floor on the bed.
- **Lid:** the STL is already upside down (top on the bed). This gives a clean top and the engraved text. Turn on supports **touching the build plate only** if your slicer warns about the USB-C opening. It is a short bridge and usually prints fine without them.
- **Button:** prints with its round top on the bed.
- Use a light-coloured filament for the lid if you want the LED to glow through the 0.6 mm skin. With dark filament, drill the LED window through with a 5 mm bit.

## Hardware

- 4 x M3 x 30 mm screws (pan or socket head). They go up from underneath, through the base posts and the board, and into the lid bosses, so they hold everything together. They cut their own thread in the plastic. Don't over-tighten.
- 4 x 10 mm round stick-on rubber feet (optional; there are shallow recesses for them).
- Double-sided foam tape for the battery, TP4056 and MT3608.

## Assembly

1. Stick the battery in the bay (left), the PMS5003 in its cradle (right) and the MT3608 on top of the battery. Set the TP4056 on its shelf with its USB-C pushed into the left wall opening, and tape it down.
2. Turn the PMS5003 so the side with the fan opening and the air inlet faces the right-wall grille. The datasheet says to keep that face close to the case wall.
3. Run the wires up past the board edge. There is a 2.5 mm gap on the right side (PMS5003 cable to J8) and on the front (battery to J1, TP4056 to J2, MT3608 to J4).
4. Put the board on the four posts.
5. Drop the button cap into the lid's button hole from the inside (flange down), and put the lid on.
6. Turn it over and drive the 4 screws in from the bottom.

## Guesses to check before you print

The fit check found no overlap between the case and the board's 3D model. These parts were not in the KiCad files, so their sizes are guesses. Measure yours and change the number in `aqs_case.py` (name in brackets):

- **Module height on sockets** (`MOD_BOTTOM` = 11 mm): 8.5 mm female socket + 2.5 mm male header plastic. The lid ceiling is 17 mm above the board (`HEADROOM`). The OLED glass top is about 14.5 mm, so the screen sits about 2.5 mm under the window.
- **OLED visible area** (`OLED_WINDOW`): 31 x 17 mm, centred on the module's glass. 1.3 in modules differ a little. Hold yours up to the board and check that the window lines up.
- **XIAO USB-C height** (`XIAO_USB`): about 13.6 mm above the board. The opening is 12.5 x 7 mm, so it has room either way.
- **Battery**: the bay is 44 x 73 mm and at most 11.5 mm thick (`BAT_MAX_T`). A 3000 mAh 103665 or 104060 pouch fits. A 105060 (50 mm wide) does not.
- **TP4056 USB-C position** (`TP_USB_Y`) and **MT3608 size**: generic modules vary by a few mm.
- **Button height** (`BTN_TOP` = 4.35 mm): if the cap is too long or short, sand it or change the number.
- **H2 screw boss** (top-right) is close to the MiCS5524 module. If the module touches it, trim the boss a little with a knife.
- **PMS5003 cable**: if you use jumper wires on J8, their plastic housings reach about 16.5 mm, just under the 17 mm ceiling. Soldering the wires straight into J8 is safer.
