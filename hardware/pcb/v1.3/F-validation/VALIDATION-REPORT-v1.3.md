# F. Validation report: AQS carrier PCB v1.3 (CAD checks only)

**These are checks of the design files. They do not show that the board is safe or that it works. No board has been built, powered or tested.**

Date: Dec 8, 2026. Files checked: `source/aqs-pcb-v1.3/kicad/aqs.kicad_pcb` and `aqs.kicad_sch` (identical to the files the Gerbers were exported from: byte-compared).

## Summary

| Check | Tool, version | Result | Evidence file |
|---|---|---|---|
| DRC | KiCad **7.0.11** pcbnew Python API (`pcbnew.WriteDRCReport`, via `scripts/finish.py`, after zone refill) | **0 violations, 0 unconnected pads, 0 footprint errors** | `drc-v1.3.rpt` |
| ERC (KiCad) | KiCad 8 or 9 `kicad-cli sch erc` | **NOT RUN.** KiCad 7.0.11's CLI has no ERC command. A KiCad 9 image was downloadable here but running it was refused by this environment's safety rules | — |
| ERC pre-check (script) | Own Python script on the KiCad-exported netlist (`kicad-cli sch export netlist`, 7.0.11) | 0 errors; 3 warnings, all explained below | `erc-precheck-v1.3.txt` |
| Schematic vs PCB | Own script: every schematic pin's net vs every PCB pad's net | **177 pins, 0 differences** | `schematic-vs-pcb-v1.3.txt` |
| Gerber vs PCB | Own script: every pad flash in F.Cu/B.Cu Gerbers vs board pads (position + net attribute) | **F.Cu 177/177, B.Cu 151/151, 0 missing / extra / mismatched** | `gerber-drill-check-v1.3.txt` |
| Drill vs PCB | Same script: Excellon hits vs board holes (pads + vias + NPTH) | **166/166 match within 2 µm** | same |
| Footprints moved vs v1.2 | Own script: position, rotation, footprint name, side of every footprint | **0 moved; 2 added (F1, D3)** | report §8 |
| Pad nets changed vs v1.2 | Same script | Exactly: F1.1/F1.2, D3.1/D3.2 (new), J3.1 TP_OUTP → TP_OUTF, J8.6 PMS_RESET → none | report §8 |
| Power track widths | Own script | All 10 power nets (TP_OUTP, TP_OUTF, BAT, 5V_RAW, 5V, XIAO_5V, BATT_IN, BATT_POS, BATT_NEG, BATT_NEG_IN) 0.6 mm only; GND by pours | — |
| BOM vs PCB | Own script: every reference in C-BOM-v1.3.csv vs board footprints | Every board reference is in the BOM; BOM-only lines are modules/PCB/cable | — |
| JLC CPL vs PCB | Own script | 7/7 positions match the board to 0.001 mm, all top side. **Rotations NOT VERIFIED** (need JLC preview) | — |
| JLC DFM / Gerber viewer | JLC website | **NOT RUN** | — |

Commands (run from `kicad/`, KiCad 7.0.11, Freerouting 2.1.0 on Java 21):

```
bash ../scripts/build.sh 60          # gen_lib, gen_sch, gen_pcb, Freerouting, refill + DRC report
kicad-cli sch export netlist -o sch.net aqs.kicad_sch
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask -o gerb/ aqs.kicad_pcb
kicad-cli pcb export drill --excellon-separate-th --excellon-units mm -o gerb/ aqs.kicad_pcb
```

## DRC: what is switched off, and why

DRC reports 0 violations with these project settings. These rule categories are set to "ignore" (unchanged since v1):

| Ignored check | Why it is acceptable here | Risk it hides |
|---|---|---|
| `missing_courtyard` | Some library footprints (mounting holes, solder jumpers) have no courtyard | Two parts could overlap without a courtyard warning. Mitigated: positions were placed by hand with gaps, and the renders show no overlap |
| `pth_inside_courtyard`, `npth_inside_courtyard` | Header pins and mounting holes sit inside module keep-out outlines on purpose | Same as above |
| `footprint_type_mismatch` | THT/SMD attribute differences in library footprints | None electrical |

Custom rule: GND pads may connect with a single thermal spoke (`min_resolved_spokes 1`), because GND pads also have routed tracks or a second layer pour. Silk overlap **is** checked and is 0.

Earlier audits saw "61 warnings" when DRC ran in a different environment: those were `lib_footprint_issues` (library path not set), not design errors. In this run the library path is set and none appear.

## ERC pre-check warnings (all 3 explained)

| Warning | Net | Explanation | Expected in real KiCad 8/9 ERC |
|---|---|---|---|
| Power input not driven | GND (LED1.3, U1.13, U2.7) | Ground comes from the TP4056 module through J2.4 (a passive header pin) | **Should not appear:** v1.3 adds PWR_FLAG #FLG01 on GND. The script cannot see power flags because KiCad's netlist export leaves power symbols out |
| Power input not driven | 5V (LED1.1, U2.14) | 5 V comes from the MT3608 module through Q3 (passive pins) | **Should not appear:** #FLG02 |
| Power input not driven | XIAO_5V (U1.14) | Fed through D1 (passive) | **Should not appear:** #FLG03 |

v1.2's fourth warning (single-pin net PMS_RESET) is gone: J8.6 is now a no-connect.

## What a real KiCad 8/9 ERC run may still report (prediction, NOT VERIFIED)

1. **Library warnings** (`lib_symbol_issues` / `lib_symbol_mismatch`): the schematic embeds symbols from KiCad 7's libraries and a project library `aqs`. Newer KiCad versions may say a symbol differs from their own library copy. Not a design error; do not "update symbols from library" without re-checking the pin numbers.
2. **Footprint link warnings** (KiCad 9, if enabled): the PCB was generated from a script, not with "Update PCB from Schematic", so footprints are not linked to symbol UUIDs. KiCad may offer to re-link them; the references and nets are identical (0 differences above).
3. **Off-grid pins/labels** are unlikely (everything is snapped to 2.54 mm) but possible for library symbols with odd pin offsets.
4. Anything else (pin conflicts, unconnected pins, driver conflicts) would be a real finding and must be fixed before ordering.

**To close this item, you need to run:** open `aqs.kicad_sch` in KiCad 8 or 9 → Inspect → Electrical Rules Checker → Run ERC, and save the report. Or: `kicad-cli sch erc --format report -o erc.rpt aqs.kicad_sch`.

## What these checks do NOT cover

- Whether any part works as its datasheet says, or as assumed (only physical testing shows that).
- Pin drawings of Q2 (AO3401A), Q3 (Si2319CDS) and Q5 (AO3400A) against the footprint: **NOT VERIFIED by eye** (datasheet PDFs could not be opened here). Q6 (BSS138LT1G) pin order confirmed from onsemi text.
- Mechanical fit of F1's leads in 0.8 mm holes, and the case fit of the modules.
- JLC's DFM check, stock and placement preview.
- Thermal behaviour.
