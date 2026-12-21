# E. Manufacturing package: AQS carrier PCB v1.3

**Nothing has been ordered or built. These files pass the CAD checks listed in F; that does not show the board is safe or works.**

## Files in this folder

| File | What it is | Use |
|---|---|---|
| `aqs-v1.3-gerbers-jlcpcb.zip` | Gerbers (F/B copper, mask, paste, silk, Edge.Cuts) + Excellon drills (PTH, NPTH) + job file, exported by KiCad 7.0.11 | Upload as-is for the bare PCB |
| `jlc-assembly-bom-v1.3.csv` | JLC assembly BOM: 7 SMD lines (Q2, Q3, Q5, Q6, R24, R25, LED1) | Only if you order JLC SMT assembly |
| `jlc-assembly-cpl-v1.3.csv` | JLC placement file for the same 7 parts | Same |
| `../C-BOM-v1.3.csv` | Full BOM including hand-soldered parts and modules | Buying |

The JLC BOM and CPL content is identical to v1.2: no SMD part, value, position or rotation changed (positions re-checked against the v1.3 board by script, all 7 match to 0.001 mm).

## Board order settings (bare PCB)

- 90 × 70 mm, 2 layers, 1.6 mm FR-4, 1 oz copper, any colour, HASL or ENIG.
- Minimums used: track 0.3 mm signal / 0.6 mm power, clearance 0.2 mm, via 0.8/0.4 mm, smallest hole 0.4 mm (vias), text 1.0 mm. Two milled slots (1.6 mm wide) isolate the BME680 corner: they are in Edge.Cuts.
- JLC's own DFM check and Gerber viewer **have not been run**. Check that the two slots appear in their viewer.

## JLC SMT assembly (optional)

- 7 parts, top side. Q3 (C146287), Q6 (C82045) and LED1 (C114586) are Extended parts (a fee per Extended part type); stock was **not** checked for this revision.
- **CPL rotations are NOT VERIFIED.** Before paying, open JLC's placement preview and check for each part:
  - Q2, Q3, Q5, Q6 (SOT-23): pin 1 (gate) on the pad the silk triangle points to; the single pin (drain) on the other side.
  - LED1: the notched/marked corner on pad 3 (GND), the corner with the silk mark.
  - R24, R25: centred on their pads.
- If the preview is wrong, correct the rotation in JLC's tool, not in the CPL file, and note the correction.

## Hand-soldered parts (all THT)

Solder lowest first. Parts under the screen area must stay below **10 mm** (the screen underside is about 10.2 mm above the board in the case design).

| Ref | Part | Orientation | Note |
|---|---|---|---|
| **F1 (new)** | Littelfuse 0251002.MXL, 2 A very fast fuse | Not polarised | Lay flat on the board. Bend leads to 10.16 mm; holes are 0.8 mm. Lead diameter not verified: if the leads don't fit, stop and ask, do not drill |
| **D3 (new)** | Littelfuse P6KE7.5A TVS, DO-15 | **Band (cathode) toward the square pad marked K** | Lay flat. Must be P6KE7.5**A**, not 7.5CA |
| D1 | 1N5817 Schottky | Band toward the XIAO 5V pin (square pad, K) | |
| D2 | 1N4148 | Band toward 5V | |
| U3 | TL431BCLP | Flat face as drawn on silk (pin 1 REF) | B grade only |
| Q1, Q4 | PN2222A, 2N3906 | Flat face as drawn; E-B-C | Check the maker's pinout |
| C1, C2 | 100 µF 16 V | Long lead (+) in the square pad; lay flat | |
| U2 | SN74AHCT125N | Notch as drawn | Socket optional |
| R*, C3–C8 | as BOM | — | R20 is the 0.6 W MBB0207 |
| Headers, sockets | as BOM | — | J5/J10 female, J8/J9/J6 male |

## After assembly, before any power (no battery, no USB, no modules)

1. Visual inspection under magnification for bridges, especially the SOT-23 parts and LED1.
2. Meter checks in `../D-CONNECTOR-PINOUTS-v1.3.md` ("Wiring checks before any power").
3. Powered testing only as described in the supervised plan in the engineering report (A, §9). **Do not connect a LiPo for the first power-up.**
