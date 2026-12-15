# v3.0-rc8 = rc7 + C20 (eFuse input capacitor)

Why: TI TPS25947 datasheet SLVSFC9C, section 8.4.1, recommends a ceramic capacitor of 0.1 µF or more between IN and GND, placed closest to the IN and GND pins. rc7's only input capacitor, C15, was 18.6 mm away at J1.

## Changes
- **C20**: 100nF 50V X7R 0603, LCSC **C14663** (Yageo CC0603KRX7R9BB104). It is a JLC Basic part; JLC lists 35.6M in stock and the LCSC page confirms it.
  - Schematic: C20 added at (165.1, 93.98), pin 1 → VBUS_F label, pin 2 → GND label.
  - PCB: placed at (131.9, 165.4), rotation -90, top side.
    - Pad 1 sits directly on the existing 0.8 mm VBUS_F track, about 2.4 mm from U5 IN (pin 5).
    - Pad 2 (GND) is in the GND pour. A new 0.4 mm track runs to a new GND via at (129.2, 166.175) into the bottom GND pour, which also reaches U5 GND (pin 8) through its existing via.
  - The via was first placed at (131.9, 167.2). JLC DFM then flagged 6 "silkscreen to hole" Danger items, because the via sat under the back text "Remove JP1 before using the XIAO USB". I moved the via clear of the text, and the result is 0 Danger.
- Revision text rc7 → rc8 (schematic rev and title note, front and back silk). The "REVIEW ONLY - NOT VALIDATED" and "DO NOT POWER" texts are kept.
- No other copper was changed. The zones were refilled.

## Checks
- **ERC:** 1 item, the known U6 ST pin_to_pin. This is unchanged.
- **DRC:** 0 errors, 0 unconnected, 0 parity. There are 2 known lib_footprint_mismatch warnings (U5, axial R), as before.
- **Gerber diff vs rc7:**
  - F.Cu: only the C20 pads, the new track and via pad, and the pour cut-back around C20.
  - B.Cu: only the via pad, which sits inside the existing GND pour.
  - F.Mask and F.Paste: only the C20 pads. B.Mask, B.Paste and Edge.Cuts are identical.
  - Silk: only the rc8 text and the C20 outline.
  - PTH drill: +1 via. NPTH is identical.
- **JLC DFM** (`checks/jlc-dfm/dfm-rows-rc8.txt`): **Danger 0, Warning 165.** These are the same rows and counts as rc7.
- **JLC assembly preview:**
  - C20 matched C14663 (Basic) and sits on its pads (`jlc-preview/C20-placement-zoom.png`).
  - D4 is still correct at 180° (`jlc-preview/D4-placement-zoom.png`).
  - J1 and U1A/U1B were left as "Do not place" for this preview only.
  - Nothing was added to the cart.
