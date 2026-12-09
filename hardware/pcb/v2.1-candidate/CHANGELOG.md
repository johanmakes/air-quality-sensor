# CHANGELOG: v1.4 → v2.1 ENGINEERING CANDIDATE

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026.
- **Base:** `pcb/v1.4/` (26/26 SHA-256 OK before and after this work; the v1.4 source zip is `fbff14db…`). Nothing in v1.4 was edited.
- **Where the candidate source lives:**
  - working copy `/home/user/aqs21` (container);
  - archive `source/aqs-pcb-v2.1-candidate-source.zip`.

**Evidence labels:**
- **DS**: datasheet.
- **MFR**: manufacturer page or schematic.
- **CAD**: read from the KiCad files.
- **CALC**: calculated.
- **ASSUME**: assumption.
- **UNKNOWN**: not given by any source read.

No entry here was tested. "Implemented in CAD" means the change is in the candidate schematic and PCB, not that it works.

## Power path

| ID | Original (v1.4) ref / value / footprint | Replacement (v2.1) | Reason | Manufacturer evidence | Justification | Uncertainty | In CAD |
|---|---|---|---|---|---|---|---|
| CH-01 | **U4** TPS61023DRLR, SOT-563 (DRL-6). Adjustable, set to 4.85 V by R26/R27 | **U4** TPS610333DRLR, SOT-583 (DRL-8). Fixed 5.0 V; FB tied to VIN; MODE = VIN (forced PWM); EN = VIN; PG = GND | v1.4 had an external divider (2 single-fault paths to over-voltage). The TPS61023 also has **no maximum current limit**, so the over-voltage race could not be bounded | **DS** TI SLVSGI6D rev D:<br>• VOUT 4.93/5.00/5.07 V (FB = VIN, VIN < VOUT, PWM).<br>• Valley ILIM 1.55/1.85/2.25 A, specified at VIN 3.6 V.<br>• OVP 5.5/5.75/6.0 V.<br>• MODE has an internal pull-down (auto-PFM if open). | Normal-operation 5V is guaranteed inside 4.93–5.07 V with no external tolerance stack. The fault current now has a DS maximum. | **These are not established:**<br>• Behaviour if the FB–VIN joint opens: UNKNOWN.<br>• ILIM at VIN 3.0 V: UNKNOWN.<br>• OVP response time: UNKNOWN.<br>• Pre-charge maximum: 0.8 A in the table, but the DS text gives a 0.9 A typical figure. | Yes |
| CH-02 | **R26** 715 k 0.1 % 0603, **R27** 100 k 0.1 % 0603 | Removed | The TPS610333 needs no divider (DS §8.3.3: "FB should be connected with VIN") | **DS** SLVSGI6D | Removes two fault paths (R27 open → OVP; R26 short) | — | Yes |
| CH-03 | 5V cut-off: **Q3** Si2319CDS, **U3** TL431B, **Q4** 2N3906, **R18–R23**, **C8** | Removed | No detector in the cut-off has a maximum response time, so the race to 5.5 V could not be shown to be won:<br>• TL431: none.<br>• Q3 turn-off: depends on the gate network. | **DS** TL431 (no response spec); v1.4 engineering resolution | The cut-off gave no defensible bound. It added parts, heat and a P-FET in series with 5V. | Removing it leaves **no** over-voltage barrier after U4 (see CH-12, FAULT-ANALYSIS F-1) | Yes |
| CH-04 | **J1** JST-PH battery socket; reverse network **Q2** AO3401A, **Q5** AO3400A, **Q6** BSS138, **R24** 100 k, **R25** 1 k | Removed. The pack plugs into the **#4755's own BATT JST** (Adafruit's intended use) | v1.4 put the PCM-tripped pack behind Q2/Q5. The BQ24074 then could not see it: there was no defined recharge path (H5). Q2 heating at peak current was also a concern. | **MFR** Adafruit 4755 Eagle schematic (BATT JST pin 1 GND / pin 2 VLIPO); **DS** BQ24074 | Defined recharge path. Two series FETs are gone, which lowers path resistance by about 0.17 Ω (CALC). | **Board-level reverse-polarity protection is lost.** The keyed JST and the matched Adafruit pack are the only defence. This is decision E-1 for the student and the engineer. | Yes |
| CH-05 | **J2** 4-pin wire header: 1 LIPO, 2 GND, 3 OUT, 4 GND | **J2** 1 not connected, 2 GND, 3 CHG_OUT, 4 GND. Silk text "nc" and "Pack plugs into the 4755, not this board" | Prevents landing a battery wire on the board | **CAD** | Pad 1 kept for mechanical reuse of the 4-pin header | — | Yes |
| CH-06 | **F1** Littelfuse 0251002.MXL in the battery line (J1 → Q2) | Same part, moved to the #4755 OUT line: CHG_OUT → F1 → CHG_F → J3 switch → BAT | With the pack on the #4755, the board's only supply entry is OUT | **DS** Littelfuse 251 rev 09/26/24: 47.3 mΩ, I²t 0.405 A²s | Protects the board wiring and everything after J2.3, against current from the pack **and** from USB | **Not covered by F1:** pack leads and the #4755. Coordination with the BQ24074 short-circuit cut-off: UNKNOWN. **M2 burst ≈ 114 % of the 75 %-derated rating (CALC).** | Yes |
| CH-07 | **C10, C11** 22 µF 1206 (output) | **C14** 10 µF 25 V 0805 added right across VOUT/GND (hot loop). **C12, C13** 22 µF 1206 added. 4 × 22 µF + 10 µF total | The v1.4 output loop was long. More effective capacitance lowers the dV/dt in a fault. | **DS** SLVSGI6D: COUT effective 4–1000 µF (≤ 1 A); layout text | Shorter hot loop; effective C about 15–40 µF at 5–6 V (ASSUME DC-bias) | DC-bias derating of the exact MLCCs is not read (ASSUME). TI Fig 9-12 not viewed (L-1). | Yes |
| CH-08 | Boost layout (TI Fig 10-1 for the TPS61023 not followed) | New locked copper in `scripts/boost_layout.py`:<br>• SW leaves between the pad rows to L1.<br>• C14 across pins 8/6.<br>• C9 at VIN/GND.<br>• Bottom-layer keep-out under the boost. | v1.4 verdict REVISE (layout) | **DS** SLVSGI6D layout text (minimise SW area; CIN/COUT close) | Follows the DS text | **Not compared with TI Fig 9-12** (not viewed): open item L-1 | Yes |
| CH-09 | — | **TP1** BAT, **TP2** 5V, **TP3** GND, 2 mm pads | Test points for a future measurement only; no power-up of v2.1 is planned or approved | — | — | — | Yes |
| CH-10 | Net classes: BATT_J, BATT_IN, BATT_POS, BATT_NEG_IN, CHG_OUT, BAT | Battery class (0.8 mm): CHG_OUT, CHG_F, BAT. Power class: 5V, XIAO_5V. Rule "TPS61023 fine pitch" renamed "Boost IC fine pitch" (0.18 mm inside the BOOST_IC area only) | Nets were renamed and removed | **CAD** | — | JLC minimum spacing at order time: not checked | Yes |

## LED and other parts

| ID | Original | Replacement | Reason | Evidence | Justification | Uncertainty | In CAD |
|---|---|---|---|---|---|---|---|
| CH-11 | **LED1** Opsco SK6812 on the WS2812B land (1.5 × 1.0 mm, WS2812B numbering) | Dedicated footprint `aqs:LED_SK6812_OPSCO_B1_PLCC4_5.0x5.0mm`:<br>• Pads 1.8 × 1.2 mm at ±2.55/±1.6.<br>• Numbering as Opsco B/1: 1 GND, 2 DIN, 3 VDD, 4 DOUT.<br>• Fab chamfer and silk pin-1 triangle at pad 1. | Opsco numbers its pins differently from WS2812B. A JLC preview could have rotated the part. | **DS** Opsco SK6812 B/1 (11 Aug 2025): pin table; recommended land 1.8 × 1.2 mm | Physical net per corner is unchanged from v1.4 (VDD TL, DIN TR, GND BR, DOUT BL, top view, as read on 9 Dec) | The corner mapping depends on one visual reading of the drawing. An independent re-reading is open item M-3. | Yes |
| CH-12 | — | **Not implemented:** an over-voltage disconnect after U4 (option C2: LTC4365 + ≥ 100 µF effective) | P1 single fault (FB open) still not met | **DS** ADI LTC4365 rev B: tFAULT max at 12 V only | Cannot be proven at 5 V from the DS, so it was not put in CAD as if it solved P1 | UNRESOLVED (FAULT-ANALYSIS F-1) | **No** |
| CH-13 | Silk "MESA NEDC 2026-27" and team names; v1.4 schematic notes and title block | "AIR QUALITY SENSOR v2.1 / CANDIDATE - NOT APPROVED". Back: "v2.1 ENGINEERING CANDIDATE / NOT APPROVED FOR / MANUFACTURING OR POWER-UP", "Designed by Johan". Schematic notes rewritten for v2.1 (pack on the 4755 JST; no board battery connector); title block rev "v2.1 candidate" | Matches the repo framing and the candidate label; the old notes contradicted v2.1 | — | — | — | Yes |
| CH-14 | Calc scripts: `calc_v14.py`, `cutoff.py` (v1.4); `aqs_power_calc.py` (v2.0) | `calc/aqs_v21_calc.py` + `calc-output-v2.1.txt` | Corrections C-1 … C-7 (printed in section 0 of the output) | — | — | Many inputs are ASSUME | n/a |
| CH-15 | — | `scripts/erc_lite.py` (reduced ERC + schematic/PCB comparison) | KiCad 7 CLI has no ERC | — | — | It is **not** KiCad ERC. A real ERC in KiCad 8/9 is still required. | n/a |
| CH-16 | J9 silk "GND VCC SCL SDA RES DC CS"; note "OLED: wire each pin to the same name on the screen"; schematic J9 note "DC=GND (0x3C), CS=GND"; title comment "SSD1309 2.42in OLED" | J9 silk **"GND VIN SCL SDA nc nc nc"**; note **"OLED #938: 4 wires only, GND VIN SCL SDA by name"**; schematic J9 note and title comment name the Adafruit #938 (4 wires, never 5 V, J9.5–7 not connected, 0x3D) | Display changed to the Adafruit #938 (after review) | **CAD**: silk text only. Copper, footprint, pad and net hash unchanged (2a5d877d…); netlist identical apart from note/comment fields | Lowers the display peak from 196 mA to UNKNOWN (MFR average ~40 mA) | SSD1306 VBAT ≥ 3.3 V **NOT VERIFIED (functional risk)**; APX803 threshold and CS behaviour UNVERIFIED; full-on current UNKNOWN; M2b and the OLED ≤ 30 % rule stay | Yes |
| CH-17 | J9.5/J9.6/J9.7 F.Silk "nc" at (129.81/132.35/134.89, 105.3) mm, rot 90 | Same three F.Silk texts now **"--"** (same position, rotation, font); `scripts/gen_pcb.py` J9 labels 5/6/7 = "--" | "nc" could be read as "no connection", but J9.5 = OLED_RES and J9.6/7 = GND are live nets (proposal §9; both reviews agree) | **CAD**: silk text only, edited in the board file directly. **Regeneration was deliberately skipped**: `build.sh` re-runs the autorouter and would change copper. This is therefore a **verified direct edit, not a reproducible regeneration**: gen_pcb.py was updated to match, but rerunning the scripts would not reproduce this exact board. Verification: connectivity hash, DRC, render, v1.4 hashes 26/26. Pads/tracks/zones/nets hash identical before vs after (487 items, acfc68e1…); J9 nets 1 GND, 2 3V3, 3 SCL, 4 SDA, 5 OLED_RES, 6 GND, 7 GND unchanged; DRC 0 (KiCad 7); ERC-lite 0. Board file 081e26f0… → ed347c56…; gen_pcb.py 62f08e8e… → aef83b20…; top render 985c54ff… → 9f957fec…; DRC report 1fe0de0a… → 51b93e5f…; source zip a4dc9829… → aebab1e3… | None electrical | None new | Yes |

## Explicitly NOT changed

- The XIAO, sensors, AHCT125 level shifter, D1 back-feed diode, buzzer and button circuits.
- Every THT footprint position except C1, which moved 1.4 mm down to clear the new output capacitors.
- Gerbers, drill files, JLC BOM and CPL. **No fabrication files were generated for v2.1**, because the checks are not complete (see FINAL-ENGINEERING-REPORT §6).
