# AQS v3.0-rc3 CANDIDATE (DFM fixes from the JLC DFM review) - REVIEW ONLY, NOT FOR MANUFACTURE, NOT VALIDATED
Base: v3.0-rc2 with labels (pcb 3c7105fb..ce85, sch 1839f497..03e0). Script: r3_dfm_moves.py (explicit edits, no autorouter).
## Changes (layout only; schematic and netlist unchanged except rev text)
A) JP6, JP7, JP8 (open solder jumpers by J9) moved down 0.6 mm (y 110.6 -> 111.2); their track ends follow.
B) JP3, JP4 (bridged net-tie jumpers) moved right 0.9 mm (x 182.0 -> 182.9); SCL/SDA verticals moved to x 181.6/184.2, BME_P3 jog and BME_P4 entry adjusted.
C) C1 (THT 5 mm radial cap) moved right 0.3 mm (x 140.0 -> 140.3); 5V track ends follow. Case v4.1 fit not re-run (0.3 mm; CHECK).
D) R27 (0603) moved to (167.9,115.6) and rotated 180 deg; PMS_TX leaves pad 1 to the right (168.725,115.6)->(169.725,115.099)->(172.009,115.099); PMS_TX_MCU leaves pad 2 to the left (167.075,115.6)->(166.362,116.313)->(166.362,116.878).
E) U5/C17 DFM item: the 0.8 mm /5V run at y 160.3 ran 0.05 mm above C17 pad 1 (same net) for ~1.1 mm, leaving no mask web. Now (133.25,160.3)->(135.4,160.3) then diagonal into C17 pad 1 (136.35,161.25).
F) Silk/title: "AQS v3.0-rc3", back "v3.0-rc3 2026-12-10 REVIEW ONLY", sch rev v3.0-rc3.
## Checks (container, KiCad 7.0.11) - CALC/TEST
- DRC (zones refilled): 0 violations, 0 unconnected, 0 footprint errors.
- THT-to-SMD pad gap (KiCad shapes): minimum 2.104 mm (was 1.252); all 16 JLC pairs now >= 2.10 mm (JLC limit 2.03).
- Same-net track near C17/R27 pad edges: none < 0.3 mm.
- Silk text-to-pad overlaps: 0 (rc2 had 2: JP3/JP4 refs on R15/R16 pads).
- ERC-lite 0; netlist unchanged.
- Not fixed (not flagged by JLC): R20 pad 1 /CC2 diagonal 0.048 mm from the pad corner (same net) - same kind of geometry, record only.
## Hashes
aqs.kicad_pcb b8538d6bd84a147a894cf8b949f72720ce97845bd29e02e5b4b050054e56971d
aqs.kicad_sch 0781489fe0d57c4eee896535273ce5d2b3d7e5289088659fccc1bbd5e98ea4c2
Patch rc2labels-to-rc3.gitpatch sha256 a1ad44e4d984ef6106eecd71f93097a524ea3ddb20cc003d2e7f45130b5aacff (includes refilled zone polygons).
## OPEN
KiCad 10 ERC/DRC on the owner PC; JLC DFM re-run; CPL: R27 rotation +180 and new XY, C1 XY (update JLC CPL); case fit for C1; all earlier engineering risks unchanged.

## KiCad 10.0.7 on the owner's PC (TEST, Dec 13 PT)
Hashes match (pcb b8538d6b..971d, sch 0781489f..a4c2). ERC: 1 error (same intended U6 ST to GND), 0 warnings. DRC (parity, refill): 0/0/0.
R27 pad1 /PMS_TX, pad2 /PMS_TX_MCU, connected. C17 pad 1: all three 5V tracks end inside the pad, none runs alongside the opening.
Gerbers: aqs-v3.0-rc3-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip, 178,730 bytes, sha256 a1dce60a9bff6872a10c62d0cf463a20ba40e13f01c787676e6d6387d0ade525 (15 files). Renders in aqs-v3.0-rc3\pictures\. JLC DFM re-check pending (owner picks the file).

## JLC DFM re-check of rc3 (Dec 13 PT, owner signed in, uploaded via owner's Chrome; no cart/order)
Detected 2 layer 90x70 mm. Red rows vs rc2: THT-to-SMD 16 -> 0 (28 orange); mask exposing trace 1 -> 0; silk-to-pad 1 -> 0; silk-to-hole 7 -> 10 RED (0-0.1 mm, limit 0.13).
Silk-to-hole hits come from 3 vias: between C5/R5 (as rc2), under the JP3 label / "3" mark, and at (134.6,163.7) near U5/C16/C17. Cosmetic (ink in via hole; JLC trims).
Orange only: mask bridge 3, mask opening multi-segment 4, silk line width 100, PTH without pad 8, routing rows 2 and 4.
Screenshots: C:\Users\johan\Projects\aqs-v3.0-rc3\jlc-dfm-review\ (01-07).
