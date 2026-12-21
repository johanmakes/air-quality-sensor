# AQS carrier PCB v1.3 (corrected revision)

**No physical prototype has been built or tested. Clean CAD checks do not make the design safe.**

v1.3 is a corrected copy of v1.2. **The v1.2 folder (`pcb/v1.2/`) was not modified**: its 24 files were hashed before the work and re-checked after publishing (`BACKUP-v1.2/`).

## What changed, in one paragraph

Two through-hole parts were added to bound the one v1.2 fault that had no limit (the MT3608 boost running away if its feedback opens): **D3, a Littelfuse P6KE7.5A TVS on 5V_RAW**, and **F1, a Littelfuse 0251002.MXL 2 A very fast fuse** between the TP4056 module and the power switch. The schematic got power flags for ERC, J8.6 became an explicit no-connect, and silk/docs were corrected. No v1.2 part moved; the SMD parts and JLC files are unchanged.

## Files

| Deliverable | File |
|---|---|
| A. Final engineering report | `A-ENGINEERING-REPORT-v1.3.md` |
| B. Change log table | `B-CHANGE-LOG-v1.3.md` |
| C. Final BOM | `C-BOM-v1.3.csv` |
| D. Connector pinouts + safe sensor wiring | `D-CONNECTOR-PINOUTS-v1.3.md` |
| E. Manufacturing package | `E-manufacturing/` (Gerbers + drills zip, JLC BOM + CPL, assembly notes) |
| F. Validation (DRC, ERC pre-check, schematic vs PCB, Gerber/drill) | `F-validation/` |
| G. Remaining risks | `G-REMAINING-RISKS-v1.3.md` |
| Schematic, 3D, renders | `schematic-v1.3.pdf`, `aqs-v1.3.step`, `board-top-v1.3.png`, `board-bottom-v1.3.png` |
| KiCad project + generator scripts | `source/aqs-pcb-v1.3-source.zip` |
| v1.2 backup record | `BACKUP-v1.2/` |

## Status

| Question | Answer |
|---|---|
| Bare PCB files ready? | **Conditionally**: after you run KiCad 8/9 ERC and check the Q2/Q3/Q5 pin drawings by eye |
| JLC assembly files ready? | **Not yet**: need JLC placement preview and stock check |
| Supervised prototype evaluation? | **Yes, after the two items above**, following report §9 |
| Normal battery use? | **No**: see G |

## Rebuild

KiCad 7.0.11 + Freerouting 2.1.0 (Java 21). Unzip `source/aqs-pcb-v1.3-source.zip`, edit the path in `scripts/build.sh`, then `cd kicad && bash ../scripts/build.sh 60`. Routing is not deterministic: re-run if DRC reports an unconnected item. `scripts/design.py` is the single source for parts and nets.
