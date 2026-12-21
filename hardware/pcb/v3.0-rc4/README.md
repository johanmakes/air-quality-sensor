# AQS v3.0-rc4 candidate (2026-12-13/14) - REVIEW ONLY, NOT VALIDATED, NOT FOR MANUFACTURE

Base: v3.0-rc3 (pcb b8538d6b...971d, sch 0781489f...a4c2). rc3 stays unchanged.

## What changed (SILKSCREEN + TEXT ONLY, copper identical to rc3) [CAD]
Purpose: clear JLC DFM "silkscreen to hole" (10 red, from 3 vias) seen on rc3.
1. U5 corner mark (F.SilkS): two short segments shortened so they stop before the GND via at (134.6,163.7).
2. R5 outline: left edge moved x 158.23 -> 158.5 (3 segments) to clear the SCL via at (158.039,132.879).
3. JP3 reference text moved -0.8 mm in x to clear the SDA via at (184.219,152.825).
4. Labels: front "AQS v3.0-rc4", back "v3.0-rc4 2026-12-13 REVIEW ONLY", schematic rev v3.0-rc4, date 2026-12-13.

## Checks (container, KiCad 7) [CAD/CALC]
- Copper fingerprint (tracks, vias, pads, zones) identical to rc3.
- Min silk-to-via-hole: 0.172 mm (JLC limit 0.13 mm). Silk-text-to-pad overlaps: 0.
- DRC: 0 errors, 0 unconnected, 0 footprint errors.
- DRC WARNINGS (2, NOT hidden): lib_footprint_mismatch on U5 and R5. Cause: the silk edits were made on the board copies of these footprints, so they no longer match the project library copy. Electrical effect: none expected (silk only) [ASSUME, verify on KiCad 10]. Option: update the library copies later.
- rc4 hashes: pcb a6cf0429ba60d342d1b458582c8bf836793f98a20f30dc56d1396a5d44bad3d1, sch 21fde012b0e2eaf8db2283378f7a324be1e595732e4c80b767dc6f93f087ab4e.

## Still to do
- KiCad 10 ERC/DRC on the PC (expect ERC 1 intended U6 ST error; DRC 0 errors + the 2 warnings above).
- Review Gerbers + JLC DFM re-check (stop before cart).
- CPL update (R27 rot/XY, C1 XY from rc3), case fit for C1 +0.3 mm.
- Open engineering risks unchanged: X1, X1-D, X3, X6, X11, display (see rc1 RELEASE-GATES-R36.md).

## Files
- rc3-to-rc4.gitpatch (sha d2357399...087a), r4_silk_vias.py, checks/DRC-KiCad7-rc4.txt, aqs-pcb-v3.0-rc4-source.zip

## PC results (2026-12-14, KiCad 10.0.7 + JLC online DFM) [CAD/TEST]
- Patch applied on rc3 with matching hashes; Gerber compare vs rc3: copper, mask, drill, outline identical.
- ERC: 1 error (intended U6 ST to GND, TI SLVSEZ8A), 0 warnings.
- DRC: 0 errors, 0 unconnected; 2 warnings lib_footprint_mismatch U5, R5 (expected, see above).
- Review zip on PC: aqs-v3.0-rc4\aqs-v3.0-rc4-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip, sha256 7a192da6...a9fa46.
- JLC DFM: 0 red rows (rc3 10, rc2 25). Silk-to-hole: 1 warning (0.17 mm vs 0.13 mm limit, via near U5/C1). Other rows = rc3 (orange warnings unchanged). JLC auto-saved the upload under Projects > Quotes (not cart). Nothing ordered.
- PC report: C:\Users\johan\Projects\aqs-v3.0-rc4\checks\KiCad10-and-JLC-DFM-rc4.md; screenshots rc4\jlc-dfm-review\.
- Online DFM is not a physical test; board remains REVIEW ONLY, not electrically tested.
