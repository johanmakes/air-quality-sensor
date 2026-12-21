# KiCad 10.0.7 ERC + DRC on v3.0-rc1 (owner's PC, 9 Dec 2026 ~3 PM PT)
Run on the owner's Windows PC (only KiCad 10.0.7 installed; 8/9 not installed, nothing installed). Files read from the source zip, not saved over (aqs.kicad_prl restored; hashes checked). Full reports stay on the owner's PC: Projects\aqs-v3.0-rc1\src\kicad\erc-report.txt, drc-report.txt. Exit codes ERC 5 / DRC 5 (= violations present).

## ERC: 1 error, 8 warnings
- ERROR pin_to_pin: U6 pin 5 ST (open collector) on GND with #FLG01 power output. Reviewed: TI LM66100 DS SLVSEZ8A pin table: ST "Connect to GND if not required." Connection is intended; KiCad pin-type rule (same in KiCad 7). Proposed: ERC exclusion with this reason.
- 8 lib_symbol_mismatch (JP3-JP8, J1, Q1): KiCad 7 symbol copies vs KiCad 10 library. Not electrical.
- Skipped by project settings: single global label, four-way connection, SPICE, footprint filters.

## DRC: 0 clearance / edge / courtyard / unconnected errors; 48 + 236 warnings
- 48 lib_footprint_mismatch (all standard-library footprints; none of the 3 aqs.pretty ones).
  - Checked J1 against current KiCad library: pads identical (size/position); only shield pad named S1 (ours) vs SH (library). No action.
  - Checked U6 SOT-363: REAL GEOMETRY DIFFERENCE. Board copy 0.65 x 0.40 pads at +-0.95 mm; current KiCad 1.025 x 0.35 at +-0.8375; TI LM66100 DS (LCSC copy, Rev A) land pattern 4210356-3/C: 0.9 x 0.4 pads, 0.65 pitch, rows 2.2 mm apart (read from a scanned drawing; centre-to-centre reading = ASSUME). Board pads end ~0.28 mm short of TI's toe extension. FINDING (minor, conditional): solder fillet smaller than TI example. Proposed fix = TI example pads; CAD change -> needs the reviewer + the designer agreement.
  - F1 is DNP (not fitted). Others not compared one by one: UNKNOWN whether pad geometry changed.
- 45 "Missing symbol field 'Note'" (KiCad 9+ field-sync check; metadata only).
- 9 'Exclude from BOM' mismatches (JP3-JP8, TP1-TP3): decide before making the JLC BOM (these are PCB features, should be excluded).
- 182 net_conflict: 170 = bare net names on the board vs "/name" in the schematic; 12 = single-pin unconnected nets left netless on the board. Pad-for-pad connectivity matches; names only.
- Skipped by project settings: missing courtyard, track end not centred on via, PTH/NPTH inside courtyard, footprint filters, component type.
- U5 AUXOFF/FLT/ITIMER unconnected: allowed per TPS259470A DS SLVSFC9C pin table (round 34). U2 unused outputs and J8.6-8 open: intended.

Status: gate 2 = RUN ON KiCad 10.0.7 (not 8/9). No zero-error claim; DRC result is not proof of electrical correctness.

## Cleanup rerun (9 Dec ~3:10 PM PT, KiCad 10.0.7, owner PC) — source/aqs-pcb-v3.0-rc1-cleanup-source.zip
Bookkeeping only, COPPER UNCHANGED (track/via/zone/pad fingerprint identical before/after; KiCad 7 DRC 0/0/0 incl. the 4 previously-ignored courtyard/type checks now set to error; netlist-vs-board parity 182/182 pads).
Changes: standard symbols/footprints copied into the aqs libraries (aqs: lib ids); board nets renamed to schematic names (/X) + 10 single-pin unconnected-(...) nets; schematic Note fields copied to footprints; JP3-8/TP1-3 in_bom no; netclass patterns and the GND single-spoke DRC rule updated to "/GND" (without it, 9 starved-thermal errors appear); aqs.kicad_sym footprint defaults synced (U2, D4, U6).
Result: DRC 0 violations, 0 unconnected, 0 parity (exit 0). ERC 1 error, 0 warnings: the intentional U6 ST-to-GND item (TI SLVSEZ8A: "Connect to GND if not required"). CLI-made exclusion keys did not match (4 formats tried, reverted); exclusion to be added in the KiCad GUI (owner) or left documented here.
Still default-ignored by KiCad 10 (not project settings): ERC global-label-once, four-way junction, SPICE, footprint filters; DRC track-end-not-centred-on-via, tuning profile, footprint filters.
