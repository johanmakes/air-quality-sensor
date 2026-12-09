# Air quality sensor PCB: status and requirements (authoritative summary, 9 Dec 2026)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

This file is the one place that says where the board stands. If another document disagrees, this one wins, and the other should be corrected.

## 1. The two-minute version

- **Nothing has been built, powered or tested.** Every number in these files is a datasheet value, a calculation or an assumption. None is a measurement.
- **v1.4** is the old baseline. It is kept unchanged (26/26 file hashes still match). It needs a major power redesign and must not be ordered.
- **v2.1** is the current *engineering candidate*. It has a new power section (a fixed 5 V boost chip, the battery plugged into the Adafruit charger). It passes the checks I could run here (KiCad 7 DRC 0, a reduced electrical check 0). **That does not make it correct or safe.**
- **v2.1 must not be ordered or powered.** Four safety requirements are **not met**, and they are now mandatory for the next revision (v2.2):
  1. **Over-voltage on 5V (V22-1).** If one solder joint on the boost chip fails, the 5V rail may rise to about 6 V. Two parts are rated 5.5 V. No protection part has a guaranteed fast enough response at 5 V.
  2. **Battery reading backup (V22-2).** If one resistor in the battery-voltage reader fails, the reading can be wrong. A second, independent measurement is needed.
  3. **Boost chip layout (V22-3).** The feedback link runs under the chip between two ground pads. The next layout must route it outward.
  4. **Charging temperature (V22-4).** The charger does **not** check battery temperature. A fixed resistor tells it "always fine". The battery may be charged only at 0–45 °C. The next board needs hardware that stops charging when it is too hot, too cold, or the sensor is broken.
- **No v2.2 design work has started.** Starting it is the owner's decision.
- **No qualified reviewer is available.** Tool-assisted reviews and calculations are not a substitute and do not make anything safe.

## 2. v2.1 candidate status

| Area | Status | Evidence |
|---|---|---|
| Files | `pcb/v2.1-candidate/`, SHA256SUMS checked | CAD |
| DRC | 0 violations, KiCad 7, with library paths set | CAD (`checks/DRC-REPORT-kicad7.txt`) |
| ERC | Reduced script only (ERC-lite 0, 158 pins match). **Real KiCad 8/9 ERC not run** | CAD |
| Steady-state 5V | 4.93–5.07 V from the TPS610333 datasheet, in forced PWM | DS |
| Last CAD change | CH-17: J9 silk "nc" → "--" only. Direct edit, verified, **not reproducible by regeneration** (build.sh re-routes) | CAD |
| Fabrication files | **None generated, on purpose** | — |
| Power-up | **Not recommended.** No plan for one exists | — |

## 3. Mandatory v2.2 requirements (all OPEN)

| ID | Requirement | Hardware / firmware | Status | What we have (evidence) | UNKNOWN | Exact evidence that would close it |
|---|---|---|---|---|---|---|
| **V22-1** (P1b) | 5V stays within the abs max of every 5V load under the defined single faults, including FB open (F-1) and FB–GND bridge (F-1b), from **guaranteed** datasheet values | Hardware | **NOT MET** | TPS610333 OVP 5.5/5.75/6.0 V, no delay spec (DS SLVSGI6D); 9 protection options compared, none guaranteed (P1B-OV-OPTIONS.md) | FB-open and FB-GND behaviour; OVP response time; LTC4365 timing at 5 V | A part or architecture whose datasheet guarantees (min/max, at our voltage) that 5V stays ≤ the lowest 5V-load abs max during the fault; or a manufacturer statement (TI) that bounds FB-open/OVP behaviour; plus a fault analysis of the new parts |
| **V22-2** (M-20 F) | An independent battery measurement with its own path and failure analysis | Hardware (+ firmware to read it) | **NOT MET** | Firmware range check A detects an open R2 (CALC), but it is detection, not protection; GPIO2 stress UNRESOLVED (M20-R2-OPEN-ANALYSIS.md) | Part; GPIO2 injection tolerance | A selected part with datasheet accuracy, its own connection and a single-fault analysis showing a plausible wrong reading is caught |
| **V22-3** | U4 FB-to-VIN strap routed outward, not under the body between GND pads | Hardware (layout) | **NOT MET** (v2.1 strap runs between pads 4 and 6, 0.20–0.26 mm gaps) | CAD | — | v2.2 layout showing the strap leaving pad 5 away from GND pads, checked by DRC and a drawing review. Does **not** close V22-1 |
| **V22-4** (P6) | Hardware, firmware-independent charge-temperature protection that **defaults to charge-OFF** when the temperature is invalid or outside 0–45 °C | Hardware | **NOT MET** | #4755 TS = fixed 10 kΩ (MFR Eagle, re-checked; REV_B is an empty file); pack has no thermistor (MFR); BQ24074 TS window (DS SLUS810N); a plain NTC cannot be guaranteed inside 0–45 °C (CALC, **preliminary**) | Thermal coupling of any off-pack sensor; a charger or comparator design; NTC tolerances | A schematic whose datasheet limits guarantee charging stops below 0 °C and above 45 °C including all tolerances, a fault analysis showing sensor open/short gives charge-OFF, and a defined sensor mounting with a documented thermal path. With the fixed 10 kΩ on TS, **temperature monitoring is disabled; charging-temperature protection is not provided.** |

## 4. Other blockers (also OPEN)

| Item | Status | Evidence needed |
|---|---|---|
| **F1 fuse coordination** (M-6) | NOT COORDINATED. Peak bursts reach about 140 % of F1's derated rating in the full-white-OLED case (M2b) | Littelfuse derating, pulse-cycling and interrupting data; or a re-sized fuse with a coordination calculation |
| **M-2** boost current limit | ILIM is specified only at VIN 3.6 V; below that UNPROVEN | TI statement or datasheet limits over VIN 3.0–4.2 V |
| **M-3** SK6812 corner mapping | Read once; needs an independent re-read | A second reading of the Opsco drawing against `aqs.pretty` |
| **U4 pin 1** | Pad sizes match TI DRL0008A; the pin-1 corner on TI's drawing not visually confirmed | View the TI package drawing and the JLC preview |
| **M-20** R2 open | OPEN (firmware check A mandatory; GPIO2 stress UNRESOLVED) | See V22-2 |
| **M-11** KiCad 8/9 ERC | Not run | Run real ERC in KiCad 8 or 9 and record the report |
| **M-12** JLC DFM / assembly preview | Not run | Upload for preview only (no order) and record the findings |
| Charger timers | #4755 TMR grounded → safety timers off | Decision with V22-4; a charger with timers or a reasoned acceptance |
| Charger ILIM | #4755 1 kΩ is below the 1.1 kΩ recommended minimum | Re-check against SLUS810N; module change or acceptance |
| M-22 OLED | SSD1306 VBAT 3.3 V min not guaranteed on the #938 (functional risk); full-on current UNKNOWN | Adafruit/Solomon data or a different module |
| M-7 pack PCM | Thresholds and delays UNKNOWN | Ricoh R5402N code table, or a pack with a published protection spec |

## 5. Unresolved questions (to manufacturers; **not posted**)

1. TI (TPS610333): FB-open and FB-to-GND behaviour; OVP response time; ILIM over VIN 3.0–4.2 V. Draft in `P1B-TPS610333-FB-OVP.md` §5. The owner would post it.
2. ADI (LTC4365): fault response time at VIN ≈ 5 V.
3. Adafruit (#4755): which board revision ships; whether it matches the GitHub files.

## 6. Before any future design can be called "reviewed"

All of these, written down with the evidence attached:
1. Every V22 requirement closed with the evidence in §3, not with typical values or calculations alone.
2. Every blocker in §4 closed or explicitly accepted by a **qualified person** who signs the acceptance. (None is available now, so nothing can be accepted.)
3. Real KiCad 8/9 ERC clean, DRC clean, and the JLC preview reviewed, with reports saved.
4. Footprints and pin-1 marks re-checked against the manufacturer drawings by a second reader.
5. A fault analysis updated for the new design.
6. An independent review by a qualified electrical engineer. Reviews by AI tools **do not count**.

Even then, "reviewed" would mean "ready for a supervised prototype build by a qualified person", not "safe".

## 7. Where the details are

`POWER-DIRECTIONS-COMPARISON.md` (the three directions for the owner), `V2.2-REQUIREMENTS.md` (list), `P1B-OV-OPTIONS.md`, `P1B-TPS610333-FB-OVP.md`, `M20-R2-OPEN-ANALYSIS.md`, `P6-CHARGE-TEMPERATURE.md`, `FAULT-ANALYSIS.md`, `MISSING-INFO-AND-VALIDATION.md`, `REQUIREMENTS-MATRIX.md`, `CHANGELOG.md`, `FINAL-ENGINEERING-REPORT.md`.
