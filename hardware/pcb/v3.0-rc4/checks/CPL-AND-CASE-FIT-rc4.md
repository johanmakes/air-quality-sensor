# rc4 CPL update + C1 case fit (2026-12-14) - REVIEW ONLY

## CPL [CAD]
File: review-jlc/aqs-v3.0-rc4-JLC-CPL-REVIEW-ONLY.csv, generated from the rc4 board (checks/cpl_gen_rc4.py), same convention as rc2 (KiCad X, Y negated, KiCad rotation, same exclusions: H1-H4, TP1-TP3, JP3-JP8, F1, D3, D4).
Diff vs rc2 CPL (44 parts each), only 2 lines changed, both expected from rc3:
- C1: X 140.000 -> 140.300 mm (Y -163.400, rot 0.0)
- R27: (168.500, -116.000, 0.0) -> (167.900, -115.600, 180.0)
Footprint/value check rc2-labels vs rc4 board: 60 footprints, 0 differences -> BOM lines unchanged (BOM-v3.0-rc2.csv still applies; LCSC stock data is from 9 Dec and is stale).
Still OPEN: rotations are KiCad rotations; JLC's library may need offsets. Every polarity part (C1, D2, Q1, BZ1, U2, U5, U6, J-headers, U1, J1) must be checked in JLC's assembly preview before any order. Not done.

## C1 case fit (case v4.1) [CALC, part height MFR/ASSUME]
Method: checks/case_fit_C1_rc4.py; cylinder D5.0 + 0.25 mm per side at the C1 position, 11 and 12 mm tall, min distance to case v4.1 lid and base STEP.
- Old x 140.0: lid 4.85 mm, base 4.85 mm. New x 140.3: lid 4.85 mm, base 4.85 mm (closest case feature is not in the x direction).
- Result: the +0.3 mm move does not reduce clearance in case v4.1. Rubycon 16YXJ100M5X11 can be up to 12.5 mm tall (BOM note); 12 mm checked; nearest feature is 4.85 mm away, so 12.5 also clears (CALC).
- Case v4.1 is still an unprinted draft built for rc1; its other ASSUME values are unchanged.
