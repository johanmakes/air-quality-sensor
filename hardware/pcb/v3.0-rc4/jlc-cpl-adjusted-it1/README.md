# JLC-adjusted CPL/BOM candidate, iteration 1 (round 49) - REVIEW ONLY, NOT FOR ORDER
rc4 PCB, schematic, original CPL (../review-jlc/) and BOM are UNCHANGED. These files exist only to make JLC's assembly preview place parts correctly.
- CPL: THT parts moved from KiCad origin (pin 1) to pad-bounding-box centre [CAD]; that is ASSUMED to equal JLC's body-centre reference (verify in preview).
- Rotation +90 on U6, U2, J5, J8, J9, J10, JP1 because the rc4 preview showed them turned 90 deg [TEST: preview]; direction (+90 vs -90/180) is a GUESS, to be verified per part in the preview; pin 1 must land on the square pad.
- U1 split into U1A/U1B (one 1x7 socket per row, centre of each row, rotation guess 90). U1A/U1B are JLC-only names; the board has one U1 footprint with 14 pads. BOM line changed to "U1A,U1B", same LCSC C54876729.
- J1 unchanged in the files; the qty-0 issue must be fixed by ticking it in the JLC BOM step (cause UNKNOWN).
- Every change with original vs corrected values: cpl-adj-it1-changes.csv. Script: jlc.py.
