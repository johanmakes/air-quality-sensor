# v3.0-rc4 release gates (2026-12-14): NOT FOR MANUFACTURE · NOT VALIDATED

Nothing has been built, powered or measured. "TEST" below means software checks (KiCad, JLC online DFM), never a physical test. Passing a gate means the check was done on the files; it does NOT mean the board is safe, correct or approved. The order decision belongs to the owner. Unchanged detail is in ../v3.0-rc1-FROZEN-2026-12-09/RELEASE-GATES-R36.md (§3 DRC rules, §6 stencil, §7 BOM, §8 footprints, §10 register).

## Gate summary (rc4)
| # | Gate | Result |
|---|---|---|
| 1 | Single candidate, frozen history | DONE. rc4 is the only active candidate; rc1/rc2/rc3 kept unchanged in their folders |
| 2 | ERC on current KiCad | PASS with 1 agreed exception. KiCad 10.0.7 on owner PC: 1 error (U6 ST pin to GND; TI SLVSEZ8A "Connect to GND if not required"), 0 warnings |
| 3 | DRC | PASS with 2 documented warnings. KiCad 10: 0 errors, 0 unconnected; 2 lib_footprint_mismatch (U5, R5: silk edited on the board copies). Also recorded (not a DRC flag): R20 pad-1 /CC2 diagonal clearance 0.048 mm figure from the rc3 review, not flagged by KiCad or JLC; keep visible |
| 4 | Fab DFM viewer on the exact Gerbers | PASS (JLC online DFM, 0 red). One warning: silk 0.17 mm from a via near U5/C1 (limit 0.13). Same orange warnings as rc3. Zip sha256 7a192da6...a9fa46 (owner PC) |
| 5 | Gerbers vs board | PASS (round 48: all 14 files = fresh rc4 export except date lines). Earlier note: rc4 Gerbers compared with rc3: copper, mask, drill, outline identical. A full Gerber-vs-board layer check was last done on rc1 (R36 §5) |
| 6 | Stencil and assembly | Unchanged from R36 (U5 pads 5/6 single vs split aperture still a recorded difference from TI) |
| 7 | BOM MPN + LCSC | Unchanged lines (rc4 footprints/values = rc2). GAPS stay: stock data 9 Dec (stale); 10k/4.7k axial and 100 nF disc showed 0; buzzer MPN; BME680 board chosen as Waveshare BME68X (round 37) with supplied PH2.0 cable |
| 8 | Footprints vs drawings | U5, U1, J1 PASS (R36); U6 = TI DCK0006A pads (rc2) |
| 9 | Case | Case v4.1 draft; C1 +0.3 mm clearance unchanged (checks/CPL-AND-CASE-FIT-rc4.md). Not printed |
| 10 | Risk register | Unchanged and OPEN: X3, X1, X11, X6, X1-D, R11, Display, J1/R26, Q1, Supply (R36 §10). Process line "ERC/DFM not run" is now closed by gates 2 and 4 |
| 11 | Release identity | v3.0-rc4, silk "AQS v3.0-rc4 / REVIEW ONLY - NOT VALIDATED", back "v3.0-rc4 2026-12-13 REVIEW ONLY", sch rev v3.0-rc4. pcb a6cf0429...3d1, sch 21fde012...b4e |
| 12 | CPL | Original CPL = board 44/44 [CAD]. JLC preview of original CPL: many THT parts turned/shifted. Separate JLC-adjusted CPL it2 (jlc-cpl-adjusted-it2/, board untouched): 45/45 look correct in JLC preview [TEST, by eye]. it3 fixes J1 JLC reference (pad centre; overhang 0.6-0.7 vs 0.55 design). J1 opening faces edge per GCT drawing Rev A2 (checks/J1-GCT-DRAWING-vs-FOOTPRINT-R50.md). Current JLC CPL = it3. J1 and U1A/U1B need manual JLC confirmation each upload |

## What still stands between rc4 and an order decision
1. J1: closed by GCT drawing + it3 preview (outline only, no JLC 3D model).
2. Lifecycle status of U2/U5/U6 not read (stock all >0 on 14 Dec, see checks/LCSC-STOCK-2026-12-14.md).
3. The owner accepts or rejects each OPEN risk (X3 charger/cable rule, X1 JP1 procedure, X11 no fuse, X6 not measured, X1-D, R11, display BL/touch jumpers open).
4. Case test print.
