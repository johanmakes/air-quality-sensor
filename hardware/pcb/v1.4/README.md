# AQS carrier PCB v1.4: TPS61023 power redesign

Dec 8, 2026.

**Status:**
- Design complete on paper.
- **Not ready to order** (VERDICT-v1.4.md).
- **Nothing built, nothing tested, nothing ordered.**

**Earlier versions are untouched:** v1.3 (`pcb/AQS_v1.3_CORRECTED/`, SHA256 re-checked: all OK) and v1.2.

**Read in this order:**
1. `VERDICT-v1.4.md`: verdict table, readiness answers, plain-English summary.
2. `REPORT-06-UNRESOLVED-RISKS.md`: what you must do before ordering (§A).
3. `REPORT-03-DESIGN-CHANGES.md`: every change from v1.3, with reasons.
4. `REPORT-04-ELECTRICAL-VERIFICATION.md`: calculations and datasheet checks.
5. `REPORT-05-PCB-AND-MANUFACTURING.md`: layout, DRC (including ignored checks), Gerbers, BOM, CPL, footprints.
6. `REPORT-07-PROTOTYPE-VALIDATION-PLAN.md`: for a qualified professional.
7. `REPORT-01` (baseline) and `REPORT-02` (architecture and the charger/battery decision).

| Folder / file | Contents |
|---|---|
| `C-BOM-v1.4.csv` | Full parts list: every board part, the modules and the battery |
| `E-manufacturing/` | Gerber zip, JLC assembly BOM and CPL, assembly and wiring notes |
| `F-validation/` | DRC report, ERC pre-check, schematic-vs-PCB, Gerber/drill check, calculation output, v1.3 unchanged check |
| `schematic-v1.4.pdf`, `aqs-v1.4.step`, `board-top/bottom-v1.4.png` | Schematic, 3D model, renders from the Gerbers |
| `source/aqs-pcb-v1.4-source.zip` | KiCad 7 project, generator scripts, calculation scripts. Rebuild: `cd kicad && bash ../scripts/build.sh 100`. Routing is not deterministic, so rerun if one connection is left |
| `SHA256SUMS-v1.4.txt` | Checksums of this folder |

**Power path:**

Adafruit #2011 pack → J1 → F1 2 A → Q2/Q5/Q6 reverse protection → Adafruit #4755 (BQ24074) → J3 switch → U4 TPS61023 (4.85 V) → Q3 cut-off (trips at 5.20–5.34 V) → 5 V loads.
