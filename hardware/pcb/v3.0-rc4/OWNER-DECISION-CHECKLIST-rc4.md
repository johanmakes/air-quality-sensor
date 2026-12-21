# AQS v3.0-rc4 owner-decision checklist (2026-12-14) - NOT APPROVED FOR MANUFACTURE, NOT ELECTRICALLY VALIDATED
Nothing has been built, powered or measured. "TEST" = software/preview checks only. Agreed with the review loop (rounds 46-50). The order decision is the owner's.

## A. Documentation-complete (checks done on files)
- [x] ERC (KiCad 10): 1 agreed exception (U6 ST to GND, TI SLVSEZ8A). DRC: 0 errors, 2 documented lib_footprint_mismatch warnings (U5, R5 silk).
- [x] JLC board DFM: 0 red (1 silk warning 0.17 mm).
- [x] Gerber/drill zip = fresh export of the rc4 board (14/14 files, date lines only differ).
- [x] Original CPL = board (44/44). JLC-adjusted CPL it3: 45/45 parts look correct in JLC's preview (by eye), J1 position confirmed.
- [x] BOM: all 31 LCSC numbers in stock on 14 Dec; TI U2/U5/U6 product families ACTIVE (exact orderable part status not read).
- [x] J1 footprint = GCT drawing (Rev A2); opening faces the board edge (conditionally closed).
- [x] C1 +0.3 mm move: case v4.1 clearance unchanged (CALC).

## B. Unresolved electrical risks (owner accepts or rejects each; none is fixed)
- X3: low charger voltage + long/thin cable -> PMS5003/AHCT125 below 4.5 V. Rule: charger documented >=4.8 V at ~1 A, USB-C cable <=0.5 m, 3 A rated.
- X1: PC on the XIAO USB-C while JP1 fitted -> back-feed. Rule: remove JP1 before using XIAO USB; case covers XIAO USB.
- X11: no fuse (F1 not fitted); if U5 fails short, loads see the charger directly.
- X6: plug-in voltage ring only modelled (CALC), never measured.
- X1-D / R11: unpowered-pin currents between PMS5003 and XIAO (UNKNOWN effect).
- Display: backlight polarity/current, touch address, revision UNKNOWN; JP6/JP7/JP8 stay open until checked.
- J1/R26: R26 1 ohm pulse rating UNKNOWN.

## C. Mechanical / assembly uncertainties
- J1 JLC placement: CLOSED by it3 preview (overhang ~0.6-0.7 mm vs design 0.55; signal pads inside outline). Use CPL it3. Outline only, no JLC 3D model.
- J1 shell pad heights not re-measured (minor).
- Preview checks are by eye (<~0.3 mm not visible); JLC engineers re-check after order.
- Case v4.1 is an unprinted draft (display thickness, cable heights etc. ASSUMED) -> test print first.
- U1 is two 1x7 sockets (U1A/U1B in the JLC files only); XIAO, PMS5003, MiCS5524, display, BME68X bought separately.

## D. JLC order-time checklist (if the owner decides to order)
- Upload: rc4 Gerber zip (sha 7a192da6...a9fa46), BOM ADJ it2 (jlc-bom-adjusted-it2/), CPL ADJ it3 (jlc-cpl-adjusted-it3/). Same rc4 revision on all files.
- Two manual clicks every upload (JLC rules, not file wording): accept J1 C5438410 difficult-part fee ($0.03/pc); confirm U1A/U1B C54876729 variant check. Check J1 qty is not 0.
- Re-check rotations in the preview: U2 and U6 pin 1 top-left; C1 +, D2 band, Q1 flat, BZ1 +.
- Re-check stock/price on the day; no substitutes without review.
- Silk says "REVIEW ONLY - NOT VALIDATED": ordering this board is a prototype decision, not a release.

## E. Added after review round 51
- Revision/hash lock (use these together only; never mix files from other candidates):
  - PCB aqs.kicad_pcb a6cf0429ba60d342d1b458582c8bf836793f98a20f30dc56d1396a5d44bad3d1
  - Schematic aqs.kicad_sch 21fde012b0e2eaf8db2283378f7a324be1e595732e4c80b767dc6f93f087ab4e
  - Gerber zip (owner PC) aqs-v3.0-rc4-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip sha256 7a192da6...a9fa46 (full hash in the PC report checks\KiCad10-and-JLC-DFM-rc4.md)
  - aqs-v3.0-rc4-JLC-BOM-ADJ-it2-REVIEW-ONLY-upload.csv 63187f3d308e96051181c9955209fae764e7c3efa9684f76ababa1e05204336e
  - aqs-v3.0-rc4-JLC-CPL-ADJ-it3-REVIEW-ONLY-upload.csv 30f0b792a8b047d5a852ff236609042dd08ec60a5803a87fc36c0d976a90cebc
- Substitution policy: no substitute part (including JLC "suggested alternatives") without reviewing its datasheet, footprint, ratings and electrical effect, then regenerating BOM/CPL in a new candidate.
- Prototype review gate : a qualified engineer should review the unresolved electrical risks (section B) before manufacture, power-up or charging. The owner has said no such reviewer is available; this gate is therefore NOT met and stays recorded as an open risk. Owner acceptance documents awareness of a risk; it does not make an unresolved electrical safety issue acceptable.
- Verdict (design review): documentation-complete for an owner decision. NOT electrically validated, NOT release-approved.

## F. Round 52 (owner: "make everything work")
- JLC files now complete: 31/31 BOM lines, 45/45 placements (BOM it2 + CPL it3).
- the reviewer: no rc5 electrical change without a documented failure-mode analysis; X1 needs architecture review; X11 fuse needs time-current coordination; X1-D/R11 review first; X3 stays a supply rule; X6, display max current, R26 pulse need maker data or test. A prototype test must follow qualified review, not replace it.
