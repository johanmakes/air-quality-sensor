# AQS carrier PCB v3.0 — USB-C input exploration (option b')

**EXPLORATION, NOT FOR MANUFACTURE. NOT APPROVED. DO NOT ORDER, BUILD OR POWER.**

**Frozen as v3.0-rc1 (9 Dec 2026), the only active candidate.** Release-gate status and the final risk register: `RELEASE-GATES-R36.md`. The order decision belongs to the owner.

This is a separate CAD branch for exploring a USB-C powered board. It is not a release.
- v1.4 and the v2.1 candidate are frozen and unchanged (v2.1 SHA256SUMS 35/35 OK).
- No Gerbers, CPL or order BOM exist, on purpose.
- `EXPLORATION-BOM.csv` is a parts list for review only.
- Nothing has been built, powered or measured. Every number is DS / MFR / CAD / CALC / ASSUME / UNKNOWN, never TEST.

## What "CAD unblocked" permits (and does not)

| Permitted in this branch | Not permitted |
|---|---|
| Editing the schematic, footprints, placement and routing to explore b' | Calling it approved, validated, safe or ready |
| DRC, ERC-lite, renders, CAD-derived calculations | Gerbers, drill, CPL or an order BOM; ordering; buying-oriented price or stock checks |
| Footprint *placeholders* for unchosen parts, marked NOT SELECTED | Inventing part numbers, ratings or values for them |
| Recording findings that feed the blockers; trying alternatives | Powering or testing anything built from this; changing or merging v1.4/v2.1 |

## Power path (option b', agreed in review round 30)

The owner's branded USB-C wall charger plugs into **J1**, a power-only USB-C on **this** board (GCT USB4135-GF-A; 3 A per the distributor attribute, GCT spec not read).

From J1 the path is:
1. **Input:** CC1/CC2 each have Rd 5.1 k to GND (R19/R20). D4 is a CC ESD placeholder (NOT SELECTED). VBUS_IN has D3, a clamp placeholder (**NOT SELECTED**, X6), and C15 1 µF.
2. **Snubber (round 34):** R26 1 Ω + C19 4.7 µF from VBUS_IN to GND, to damp the plug-in ring (CALC only).
3. **Fuse position:** F1 is a **DNP footprint**; JP5 (bridged solder jumper) carries the current. Independent backup protection is **OPEN** (X11).
4. **eFuse (round 34):** U5 = TI **TPS259470A** (RPW0010A, footprint checked pad by pad against the DS drawing). UVLO divider R18 390k / R22 150k, OVLO divider R23 374k / R24 100k (OVLO 5.52–5.89 V CALC), ILIM R25 1.65 k (1.80–2.20 A DS), C16 3.3 nF dVdt. Replaces the TPS22918.
5. **5V rail:** C17 10 µF and C1 100 µF, then the 5 V loads.
6. **XIAO feed:** from 5V through **U6, a TI LM66100 ideal diode** (CE tied to VOUT, round 32; replaced D1 1N5817) and **JP1 "JP_XIAO"**, a removable 2-pin shunt, to XIAO pin 14.
7. **5V copper:** power class widened to 1.0 mm (round 32).

**Back-feed risk (X1 OPEN).** XIAO pin 14 is the XIAO's own USB-C VBUS (MFR schematic v1.4). If someone plugs a PC into the XIAO's USB-C while JP1 is fitted, this board drives the PC's VBUS through U6, and the PC can push up to ≈ 0.5–1 A back into our 5V rail before the LM66100's reverse blocking trips (IRCB, DS SLVSEZ8A). Proposed mitigations: remove JP1 first, a case that covers the XIAO's USB-C, and OTA firmware updates. None of these is a hardware guarantee, so X1 stays OPEN.

## Changes (see `CHANGELOG.md`)

Removed in this branch only:
- J2, J3, U4, L1, C9, C10–C14 and C2 (battery, charger and boost);
- R1/R2/C3 (VBAT sense; GPIO2 is now free);
- **SW2 MUTE button and R8** (owner, 9 Dec: all controls go to the screen and the app; GPIO3 is now free).

Also removed (round 32): D1, and the status LED (LED1, C6, R7, J6).

Added: J1, R19, R20, D4, D3, C15, F1, U5, R18, C16, C17, JP1, **U6 LM66100**, R21/C18 (touch reset RC). TP1 is now VBUS. J9 is now an 11-pin display header. PMS SET is tied high through R12.

Silkscreen: "v3.0", "EXPLORATION ONLY". The back silk reads "v3.0 EXPLORATION / NOT FOR MANUFACTURE / NOT APPROVED, DO NOT POWER", "Power: USB-C J1 only" and "Remove JP1 before using the XIAO USB". References of tiny SMD parts are hidden on silk; they are named on F.Fab and in this README.

**Display (round 31, conditionally agreed):** J9 is an 11-pin header for the Waveshare 3.5" capacitive touch LCD, wired by name: 1 VCC (3V3), 2 GND, 3 SCLK, 4 MOSI, 5 LCD_CS, 6 LCD_DC, 7 LCD_RST (RC), 8 LCD_BL (3V3, always on), 9 TP_SDA, 10 TP_SCL, 11 TP_RST (RC). Details and open points in `DISPLAY-PROPOSAL.md`. The case has not been updated yet.

## Checks (CAD only — not proof of electrical correctness)

| Check | Result |
|---|---|
| KiCad 7 DRC (with library env vars) | **0 violations, 0 unconnected** (`checks/DRC-kicad7.txt`) |
| ERC-lite (reduced, not KiCad ERC) | **0 errors**: 41 nets, 149 pins; schematic = PCB for 45 symbols/footprints (`checks/ERC-lite.txt`) |
| KiCad 8/9 ERC, DFM / fab preview | **NOT RUN** |
| CAD trace resistance (1 oz ASSUME) | J1 → F1 5–7 mΩ; F1 → U5 4 mΩ; U5 → loads 25–54 mΩ; U5 → U6 ≈ 30 mΩ (hand); U6 → JP1 3 mΩ; JP1 → pin 14 14 mΩ (`calc/trace_resistance.py`) |

Source: `source/aqs-pcb-v3.0-exploration-source.zip`. To build: `cd kicad && bash ../scripts/build.sh 200`. Routing is random per run, so DRC must be re-checked after every build.

## Verdict (three lines)

- **Exploration:** permitted and in progress. The b' schematic and layout exist, with DRC 0 and ERC-lite 0.
- **Design approval:** **NOT APPROVED.** Blocking items:
  - X3: the 5V loads fail at a 4.75 V source (26 of 36 cases), 4.9 V is marginal (+1 mV), 5.0 V passes. XIAO headroom now passes (LM66100).
  - X6: plug-in ring 8.6–9.9 V at U5 VIN (abs 6 V); no clamp below 6 V found.
  - X1: back-feed both ways (now incl. up to 1 A PC → board through U6) is prevented only by procedure.
  - X11: the fuse is not chosen.
  - Display backlight PWM/active level and board revision unconfirmed; case not updated.
- **Manufacturing:** **NOT PERMITTED.** There are no fab files, no approval, no KiCad 8/9 ERC, no DFM and no qualified review.

Round 33 (no CAD change): `EFUSE-INPUT-PROPOSAL-R33.md` proposes a TI TPS259470A eFuse in place of U5 (survives the ring, current limit, lower RON). The case draft for the 3.5" screen is in `/mnt/project-files/case/v4.0/`.

Details are in `ENGINEERING-STATUS.md`. The owner-facing charger checklist is `USB-C-CHARGER-CHECKLIST.md`.
