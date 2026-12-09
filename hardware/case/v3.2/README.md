# Air Quality Sensor case v3.2 (wall-mounted, 2.42 in screen, slim)

This is a 3D-printed case for the carrier board: a base, a lid and a small button cap. It hangs on a wall (or sits on a desk) and holds the 2.42 in OLED in the lid. The outside is 98 mm wide, 78 mm tall and 48 mm deep from the wall.

## Changes from v3.1

- Power switch hole resized for the **NKK CWT12AAS1** rocker (Digi-Key part CWT12AAS1, cut-out 19.2 x 6.8 mm). The wall around it is thinned to 1.6 mm so the switch snaps in (it needs a 0.75-2.0 mm panel). If it's tight, file the hole a little.

## Changes from v3

- Matches carrier board v1.1. The board no longer has the slide switch SW1, so its side slot is closed. The rocker switch on J3 is the only power switch.
- Checked against the v1.1 board model, including the new parts under the screen: no overlaps.

## Changes from v2

- The screen moved to the front-left (lower-left on the wall), so the case is 7 mm thinner (48 mm deep).
- The button and status LED moved to the right column of the board (PCB update), next to the screen. The label now says MUTE.
- Many more vents: bigger hole patterns on the face, and slots along the top, bottom and both sides.
- **C1 and C2 must be soldered lying flat** (bent over, about 6 mm tall). Standing up they are 11 mm and would hit the screen.

## Changes from v1

- Sleeker shape: 9 mm rounded corners, rounded front edge, a thin groove that hides the seam, round-hole vents.
- The 2.42 in screen (61.5 x 39.5 mm module, 55 x 27.5 mm picture) sits in a frame inside the lid. It connects to J9 with 7 jumper wires.
- Wall hanging: two keyhole slots on the back, 60 mm apart, and vents laid out so air comes in at the bottom and leaves at the top.
- Screws are now M3 x 25 mm.

## Files

| File | What it is |
|---|---|
| `aqs-case-base.step`, `aqs-case-lid.step`, `aqs-case-button.step` | The three parts as solid models. Import these into Onshape to edit them |
| `aqs-case-assembly.step` | Case + board + screen + modules + PMS5003 + battery, all in place |
| `aqs-case-base.stl`, `aqs-case-lid.stl`, `aqs-case-button.stl` | For the slicer, already turned to print orientation |
| `aqs_case.py` | CadQuery source. Every size is a named number at the top |
| `renders/` | Pictures of the case |

## Opening it in Onshape

1. Create a new Document.
2. Click **Insert** (the + menu at the bottom left) > **Import**, and pick the three part STEP files (or the assembly STEP).
3. Imported STEP parts have no feature history. To change a hole or a vent, sketch on a face and use **Extrude > Remove**, or use **Move face** to shift a wall. For a big change, change the number in `aqs_case.py` and re-export.
4. To print from Onshape: right-click a part > **Export** > STL.

## Hanging it on the wall

- The XIAO's USB-C points **up**. The screen is at the lower-left. The status LED, buzzer and MUTE button are to its right.
- Put two screws in the wall, level and **60 mm apart**. Leave the heads about 3 mm out from the wall. Use pan-head screws (head 8 mm or smaller, shank 4 mm or thinner) with wall anchors.
- Line the big round holes on the back up with the screw heads, push the case flat against the wall and slide it down.
- Mount it at least 20 cm above the floor (the PMS5003 datasheet asks for this to avoid dust) and away from heaters, kitchens and bathroom steam, or the readings will be off.
- The charging USB-C and the rocker power switch are on the left side.

## Layout

- **Lid front:** big screen window (lower-left), MUTE button (hold 10 s to show the login QR code again), status LED window (0.6 mm skin that glows through light-coloured filament), buzzer holes, and vent holes top-left, top-right and bottom-right.
- **BME680 corner (bottom-right on the wall):** inside walls in the lid line up with the board's slots, and the corner has its own vents on the front, the right side and the bottom. Cool room air comes in here before the electronics warm it.
- **Top (on the wall):** XIAO USB-C opening for programming, and exhaust vents for the gas sensor and the charger.
- **Base:** PMS5003 on the right with a grille in the right wall, battery bay on the left, TP4056 charger on a shelf at the left wall, MT3608 lying on top of the battery.

## Printing

- PLA or PETG, 0.2 mm layers, 3 walls, 15-20 % infill.
- **Base:** prints as it sits, back on the bed. The keyhole pockets bridge over 8.6 mm, which prints fine.
- **Lid:** the STL is already face down. Supports are not needed. If your slicer warns about the USB-C opening, turn on supports **touching the build plate only**.
- **Button:** prints with its round top on the bed.
- A white or light grey lid looks clean on a wall and lets the LED glow through. With dark filament, drill the LED window through with a 5 mm bit.

## Hardware

- 4 x M3 x 25 mm screws. They go in from the back, through the base posts and the board, and into the lid bosses, so they hold everything together. They cut their own thread in the plastic. Don't over-tighten.
- 2 wall screws and anchors (see above).
- 7 female-female jumper wires, about 10 cm, for the screen.
- Double-sided foam tape for the screen, battery, TP4056 and MT3608.

## Assembly

1. Tape the battery in the bay (left), the PMS5003 in its cradle (right) and the MT3608 on top of the battery. Set the TP4056 on its shelf with its USB-C pushed into the left wall opening, and tape it down.
2. Turn the PMS5003 so the side with the fan opening and the air inlet faces the right-wall grille.
3. Run the wires up past the board edge. There is a 2.5 mm gap on the right side (PMS5003 cable to J8) and on the bottom edge (battery to J1, TP4056 to J2, MT3608 to J4).
4. Put the board on the four posts.
5. **Screen:** put foam tape on the screen's front edges (not on the glass) and press it into the frame in the lid, glass toward the window. Its pin header must point **sideways or be soldered to wires**, not straight down. There are only about 1.5 mm between the back of the screen and the tallest parts under it. Plug the 7 wires into J9 in the order printed on the board (GND VCC SCL SDA RES DC CS) and fold the extra wire into the space beside the screen.
6. Drop the button cap into the button hole from the inside (flange inside), and put the lid on.
7. Drive the 4 screws in from the back.

## Guesses to check before you print

The fit check found no overlap between the case and the board's 3D model. These sizes were not in the board files, so they are guesses. Measure your parts and change the number in `aqs_case.py` (name in brackets):

- **Screen module thickness** (`SCREEN_T` = 6.8 mm, from Adafruit's listing) and **where the picture sits on it** (`OLED_WINDOW`, centred on the module). Generic 2.42 in modules differ. Hold yours up to the lid before you print it, or print only the top 3 mm of the lid as a test.
- **Heights under the screen** (`SCREEN_BOTTOM` = 10.2 mm): the tallest parts under it are the J2/J3/J4/J6 headers at about 8.6 mm. Solder wires straight into J2, J3 and J4 (no Dupont plugs there), lay C1/C2 flat, and leave J6 empty unless you need it.
- **Module height on sockets** (`MOD_BOTTOM` = 11 mm): 8.5 mm socket + 2.5 mm header plastic.
- **Battery**: the bay is 44 x 73 mm and at most 11.5 mm thick. A 3000 mAh 103665 or 104060 pouch fits. A 105060 (50 mm wide) does not.
- **Rocker switch depth**: I assumed the NKK switch reaches about 18 mm into the case. Its body sits in the back-left corner, clear of the board parts.
- **TP4056 USB-C position** (`TP_USB_Y`), **MT3608 size** and **button height** (`BTN_TOP` = 4.35 mm).
- **H2 screw boss** (top-right) is close to the MiCS5524 module. If they touch, trim the boss a little with a knife.
