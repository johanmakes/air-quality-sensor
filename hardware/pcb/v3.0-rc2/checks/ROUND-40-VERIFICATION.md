# Round 40 verification (v3.0-rc2, Dec 10 2026) - NOT VALIDATED, CAD checks only
Tools: KiCad 7.0.11 (container), gerbv. KiCad 10.0.7 rerun: NOT DONE yet (file transfer to the owner PC not available in this session).

## U6 (Gerber F_Cu vs board)
- Riser X136.500 Y-104.350 -> Y-106.8326, diagonal end X136.758 Y-106.8326, jog X136.500 -> X136.758 at Y-106.833 (aqs-F_Cu.gtl lines ~1020-1027). Matches the board file.
- Discrepancy (minor, CAD): riser/diagonal end at Y-106.8326 vs jog at Y-106.833 (0.4 um, rounding of the rc1 coordinate). Copper overlaps fully; no electrical effect.
- DRC 0 includes the 0.25 mm Power clearance on the jog. Pads 2/5 on GND zone thermals (render renders/rc2-U6-closeup.png).

## JP3 / JP4 (Gerber F_Cu, EtchedComponent regions)
- JP3 strip X182.4-182.9, Y-154.2..-154.8: pad 2 (BME_P3) ends at 182.5, pad 3 (SDA) starts at 182.55 -> joins pads 2-3 only. Pad 1 (SCL) ends at 181.25 -> 1.15 mm away.
- JP4 strip X181.1-181.6, Y-159.2..-159.8: pad 1 (SCL) ends at 181.25, pad 2 (BME_P4) starts at 181.5 -> joins pads 1-2 only. Pad 3 (SDA) starts at 182.55 -> 0.95 mm away.
- Board: net-tie groups "2, 3" (JP3) and "1, 2" (JP4); DRC 0 (no shorting_items).

## Review-only JLC files (review-jlc/)
- BOM 31 lines / 44 refs, CPL 44 rows: same reference set (checked by script). All BOM lines have an LCSC code.
- Left out: H1-H4, JP3-JP8, TP1-TP3 (PCB features), F1 (DNP), D3/D4 (not fitted).
- CPL rotations are KiCad rotations, NOT checked against JLC's preview (JLC often needs offsets). OPEN.
- Gerbers: F/B Cu, F/B Mask, F/B Paste, F/B Silk, Edge.Cuts, PTH + NPTH drill + maps + job file (2-layer board: complete set).
