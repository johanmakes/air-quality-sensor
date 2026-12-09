# REQUIREMENTS MATRIX — AQS v2.1

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

"Result" means the result of analysis, CAD inspection or datasheet reading. **No requirement has been verified by TEST.**

## 1. Requirements, challenged and made measurable

| ID | Original | Problem with the original | Revised, measurable version |
|---|---|---|---|
| P1 | 5V within component limits in normal operation and defined single faults | "Component limits" and "defined single faults" were not listed | **P1a:** 5V within 4.5–5.5 V for all loads 0–M2, cell 3.0–4.2 V, −0 to 45 °C, from DS guaranteed values. **P1b:** after any one of the single faults in FAULT-ANALYSIS §5, 5V never exceeds 5.5 V (the lowest downstream limit: SK6812 abs max, PMS5003 max) for any duration. |
| P2 | 5V high enough for every load | Mixes steady state and transients | **P2:** 5V ≥ 4.5 V steady state at M2 with a 3.0 V cell; transient dips ≥ 4.5 V or documented per load |
| P3 | XIAO 3V3 within its range | The ESP32-S3 range is 3.0–3.6 V (DS). The brown-out threshold is firmware-set. | **P3:** SGM6029 input ≥ 3.3 V + headroom at 440 mA, with 5V at its minimum |
| P4 | Battery protection never bypassed; recovery understood | — | **P4a:** no conductive path from the cell that avoids the PCM. **P4b:** a documented, manufacturer-supported way to recharge after a PCM trip. |
| P5 | Battery current paths have justified protection | "Justified" was undefined | **P5:** each battery-current path has a protective device whose DS trip time at the path's prospective short current is shorter than the wiring's damage time; continuous use ≤ 75 % of rating |
| P6 | Charging within the battery temperature limits | — | **P6:** charging is inhibited outside 0–45 °C (pack MFR) by hardware |
| P7 | Practical for JLC + student THT | — | **P7:** every SMD part is in the JLC/LCSC catalogue (stock re-checked at order); every THT part is hand-solderable; DRC 0 with the fab's minimums |
| P8 | Firmware not the only protection | — | **P8:** for every fault in FAULT-ANALYSIS, the listed protection is hardware; firmware only keeps the device inside the analysed range |
| P9 (new) | — | Missing | **P9:** no back-powering of an unpowered peripheral or USB host beyond the DS limits (D1, AHCT125 Ioff) |
| P10 (new) | — | Missing | **P10:** every design file carries the candidate label until a qualified review approves a release |

## 2. Verification matrix

| Req | Verification method | Evidence | Result | Remaining gap |
|---|---|---|---|---|
| P1a | DS limit check | U4 4.93–5.07 V (DS S1), FB/MODE/EN to VIN (CAD) | **Met on paper** (steady state) | Load-step overshoot not specified (plots only); needs measurement on a future reviewed design (not v2.1) |
| P1b | Fault analysis | FAULT-ANALYSIS F-1; P1B-OV-OPTIONS.md | **NOT MET — mandatory v2.2 requirement** (decision 9 Dec; not accepted as a prototype risk) | FB-open behaviour UNKNOWN; no proven OV barrier (C2 unresolved); 9 options compared, none meets P1b from DS guarantees |
| P2 | CALC | U4 ≥ 4.93 V while inside the current limit; M2 within capability by only +3 % at a 3.0 V cell; **M2b exceeds it below about a 3.4 V cell** | **NOT MET for M2b**; M2 marginal | ILIM at 3.0 V UNKNOWN; transient dips UNKNOWN |
| P3 | CALC | SGM VIN 3.86 V, output 3.68 V at 440 mA (margin +0.38 V to 3.3 V) | **Met on paper, UNVERIFIED** | XIAO diode drop and SGM efficiency ASSUME; SGM6029 variant (0.6 A or 1 A) UNKNOWN vs 576 mA M2b peak |
| P4a | CAD inspection | No battery connector on the board; J2.1 not connected; pack on the #4755 JST | **Met (CAD)** | Module wiring as in Adafruit's schematic (MFR), not inspected physically |
| P4b | DS + MFR | Pack on the BQ24074 → pre-charge path exists | **Path defined**; release behaviour UNKNOWN | PCM data |
| P5 | DS + CALC | F1 covers J2.3 onward; BQ24074 SC before it; PCM before that | **Partly met** | Pulse/temperature derating UNKNOWN; M2 burst 104–114 % of the derated rating; PCM delays UNKNOWN; BQ24074 trip current estimated |
| P6 | MFR schematic; P6-CHARGE-TEMPERATURE.md | TS fixed 10 k, no NTC; a plain NTC on TS cannot be guaranteed inside 0–45 °C (CALC) | **NOT MET** | Needs an NTC-equipped pack and a matched TS network: qualified review |
| P7 | CAD checks | DRC 0 (KiCad 7, net-class rules, 0.18 mm fine-pitch area at U4); ERC-lite 0; parts have LCSC numbers | **Partly met** | Real KiCad ERC not run; JLC DFM and preview not run; stock not re-checked; SOT-583 land vs TI drawing (L-2) |
| P8 | Review | No firmware exists. Hardware protections listed in FAULT-ANALYSIS. | **Met by design intent** | Firmware not written |
| P9 | DS | D1 present. AHCT125 has no Ioff spec. | **NOT MET / UNKNOWN** | Ioff-rated buffer to be qualified (M-9) |
| P10 | CAD + docs | Silk front and back; all documents labelled | **Met** | — |
