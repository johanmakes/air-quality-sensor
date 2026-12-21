# Round 48 evidence summary (2026-12-14) - full report on owner PC: aqs-v3.0-rc4\checks\ROUND48-FAB-AND-ASSEMBLY-EVIDENCE.md, 16 screenshots in aqs-v3.0-rc4\jlc-assembly-preview\

## Fabrication files [CAD]
- All 14 files in aqs-v3.0-rc4-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip are identical to a fresh KiCad 10 export from the pristine rc4 board (pcb a6cf0429...), except date/time comment lines. No missing/extra layer files (README note only). Gate 5 -> PASS.

## CPL vs board [CAD]
- kicad-cli pos export vs CPL: 44 parts, 0 mismatches (X, Y negated, rotation). Excluded on purpose: D3, D4, F1 (not fitted), H, TP, JP3-JP8.

## JLC assembly preview (owner-approved upload, preview only; nothing in cart, no paid parts chosen) [TEST: JLC web preview, not a physical check]
BOM matching: 31/31 lines matched, but:
- J1 USB4135 came back qty 0 / unticked (JLC "difficult part" fee $0.03/pc noted); set "Do not place" in the DRAFT only so the preview opens. OPEN.
- U1 socket matched as ONE 1x7 header; board needs two. OPEN (BOM line "C54876729 (x2)" not understood; needs two designators/lines).
- Nearly all parts Extended; Basic only C17, R19/R20, R22, R24, R27.
Placement preview:
| Part | Result |
|---|---|
| U5 | OK |
| R27 | OK at 180 deg |
| C1 | polarity OK, body offset ~1 mm |
| D2 | band OK, offset ~3.8 mm |
| Q1 | flat side OK, offset ~2.5 mm |
| BZ1 | + OK, offset ~3.8 mm |
| U6 | rotated 90 deg |
| U2 | rotated 90 deg + offset |
| U1 | rotated 90 deg, one row only |
| J5, J8, J9, J10, JP1 | rotated 90 deg + offset |
| J1 | not shown (not placed in draft) |
Cause (ASSUME, consistent with offsets): KiCad THT footprint origin = pin 1, JLC expects body centre; JLC rotation convention differs from KiCad for several packages. CPL itself matches the board.
Conclusion: CPL is NOT assembly-ready. Needs a JLC-adjusted CPL (separate file/candidate) + rerun preview; fix J1 and U1 BOM lines.
