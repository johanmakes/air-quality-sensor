# AQS Risk Register (v1.4 and proposed v2.0 "B2")

Date: 9 Dec 2026.

- This supersedes the K1–K19 list in `pcb/reviews/v1.4-engineering-resolution/`. That file is unchanged; this register maps each K-number in the last column.
- Likelihood and severity are judgements. They are **not** measured.
- Severity: 5 = fire or battery damage possible; 4 = parts destroyed; 3 = device stops working; 2 = degraded; 1 = cosmetic.
- Likelihood: 1 = remote, 5 = expected.

| ID | Risk | Cause | Consequence | Sev | v1.4 L | v1.4 status | B2 mitigation | B2 L | Residual / owner | Evidence | Maps to |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R01 | 5V over-voltage in a boost FB fault | FB open or R27 fault → U4 regulates at OVP 5.5–6.0 V | LED1, PMS, U2, MiCS destroyed | 4 | 2 | Cut-off race not bounded | LDO bounds ≤ 5.25 V steady state | 1 | LDO transient UNKNOWN; engineer | DS S1 S5, CALC | K2, H1 |
| R02 | Double fault | FB fault + LDO short (B2) or + Q3 failed on (v1.4) | As R01 | 4 | 1 | Accepted | None added (option C adds an eFuse) | 1 | Accept in writing; engineer | DS | K3, H2 |
| R03 | Boost loop layout | Parts in a row, not per TI Fig 10-1 | Ringing on SW (7 V abs max), EMI, FB noise | 3 | 3 | Open | D-1 placement plan | 2 | Layout review; engineer | DS S1, CAD | K1, H3 |
| R04 | Pack PCM thresholds unknown | No code-101 data or SME8205 sheet | Cell protection levels not verifiable | 5 | 3 | Blocked | Same (pack unchanged) | 3 | Ask Adafruit/PKCELL or change pack; student → engineer | UNKNOWN | K5, H4 |
| R05 | Tripped pack cannot be recharged in the device | Q5/Q6 between the pack and the charger | Dead device; student improvises a charger | 3 | 3 | Open | Pack on the #4755 directly | 1 | PCM recovery condition UNKNOWN | CAD, MFR S6 | K4, H5 |
| R06 | Reversed pack | Third-party pack with the opposite JST polarity | BQ24074 BAT below abs min; heat in the PCM | 5 | 1 | Protected (Q2/Q5/Q6) | **Not protected in B2**: keyed connector, Adafruit pack only, meter check | 2 | **Decision: student + engineer (B2 vs B)** | MFR S6 | new |
| R07 | Charging outside 0–45 °C | Timers off, TS fixed on the #4755 | Cell degradation; in the extreme, swelling | 5 | 2 | Not known before this audit | D-8 NTC to TS, or a pack with an NTC (review) | 1 | Needs qualified review; until then charge only at room temperature, not in the case in sun | MFR S6, DS S7 | H14 |
| R08 | Charger heat in a closed case | About 1.04 W dissipation | Case warm; pack warmer | 3 | 3 | Open | Ventilation; pack away from the charger and boost | 2 | Enclosure design; student | CALC | K19 |
| R09 | F1 nuisance opening | M2 sustained > 1.5 A | Device dies; fuse to replace | 3 | 2 | Open (X1) | Firmware load staggering (not protection) | 2 | Engineer reviews the fuse curve | DS S10, CALC | K6, H6 |
| R10 | Q2 overheats or fails in a short | 4–11 W for ≤ 30 ms vs the SOA curve | Q2 fails short or open | 4 | 2 | Not within margin | Q2 removed | 0 | — | DS S9, CALC | K7, K8, H7, H8 |
| R11 | Switch-on in-rush trips the PCM | C2 100 µF on a stiff source | Device appears dead | 3 | 2 | Unknown | USB resets the PCM in B2; engineer may reduce C2 | 2 | PCM data needed | CALC, UNKNOWN | H18 |
| R12 | 5V sag at peak | LDO dropout at 650 mA | PMS/AHCT below 4.5 V | 2 | 2 | 4.62 V min | 4.61 V min (CALC) | 2 | Margin 0.11 V; measurement later | DS S5, CALC | K14 |
| R13 | XIAO brown-out at TX peak | 5V sag + D1 + LMBR4010 + SGM6029 | Resets during Wi-Fi | 3 | 1 | +0.39 V margin to 3.0 V | +0.37 V | 1 | — | CALC | K15 |
| R14 | Load budget wrong | Buzzer, OLED, PMS in-rush UNKNOWN | All margins move | 3 | 3 | Open | Same; supervised measurement | 3 | Student with teacher | ASSUME | K14, H9 |
| R15 | ERC error not found | ERC not run in KiCad 8/9 | Wrong connection manufactured | 4 | 2 | Blocked | Run ERC on the student's PC | 1 | Student | — | K11, K18, H10 |
| R16 | LED1 placed one corner off | Opsco numbering differs from the footprint | 5V on LED GND; LED destroyed | 4 | 2 | Found in this audit | Preview check; dedicated footprint (D-9) | 1 | Student, JLC preview | DS S8, CAD | K12, H15 |
| R17 | JLC rotation wrong (U4, LDO, LED1) | KiCad vs JLC conventions | Part destroyed at first power | 4 | 2 | Blocked | Preview every SMD part | 1 | Student | CAD | K13, H12 |
| R18 | Wire swap at J2 | Hand harness | LIPO on OUT bypasses the charger limits | 4 | 2 | Open | J2 reduced to OUT + GND (D-7) | 1 | Continuity check | CAD | K16, H13 |
| R19 | Back-feed into a USB host | XIAO 5V pin = VBUS; D1 feeds it | Host port driven while off | 1 | 3 | Open | Procedure: board off before USB | 2 | Engineer judgement | MFR S15 | H17 |
| R20 | Unpowered PMS/U2 driven by the XIAO | XIAO on USB, board off; UART TX via R11 1 kΩ about 2.6 mA | Partial power of the 5V rail; latch-up UNKNOWN | 2 | 3 | Open | Firmware drives pins low/high-Z when VBAT_ADC ≈ 0 | 2 | — | CALC, DS S16 no Ioff | H17 |
| R21 | Low-battery reading wrong | VBAT_ADC reads OUT after the switch, not the cell | Wrong cut-off or display | 2 | 3 | Open | Firmware current correction, USB heuristic | 2 | Calibrate against a meter | CAD, DS S7 | H16 |
| R22 | Deep discharge in storage | Board drain + #4755 + PCM quiescent | Pack trips over-discharge | 3 | 2 | R24 drain 42 µA | R24 path removed; #4755 IQ UNKNOWN | 2 | Charge before storage | CAD | new |
| R23 | BME680 reads high temperature | Heat from the charger, boost, LDO, MiCS heater | Wrong T/RH readings | 2 | 4 | Keep-out strips exist | LDO placed away from the corner | 3 | Enclosure partition; firmware offset after comparison | CAD | new |
| R24 | ESD at the button, OLED cable, external LED header | No TVS on the board | GPIO or LED damage | 2 | 2 | Open | Keep cables inside the case; optional ESD diode on J6 | 2 | Engineer | — | new |
| R25 | TL431B temperature range | 0–70 °C part | Out of spec below 0 °C | 2 | 1 | Open | Removed in B/B2 | 0 | — | DS | K10 |
| R26 | TPS61023 max current not specified | DS gives no max | Unbounded fault current | 3 | 1 | Accepted | Same; the pack PCM and F1 bound it | 1 | Engineer | DS S1 | K9 |
| R27 | #4755 ILIM resistor below the TI range | R1 1 kΩ < 1.1 kΩ | Input limit outside the DS band | 1 | 2 | Accepted | Same | 2 | Ask Adafruit if needed | DS S7, MFR S6 | K17 |
| R28 | PCB silkscreen names | v1.4 silk lists an event name and other names | Not a technical risk | 1 | — | Noted | Decide the text for v2.0 | — | Student | CAD | new |
| R29 | EN1/EN2 defaults unknown | Solder jumpers SJ1/SJ2 not read | Input current mode not as expected | 2 | 2 | Open | Read the jumpers by eye | 1 | Student | MFR S6 | H13 |
| R30 | LDO stability with C1 electrolytic in parallel | DS ESR window 5–500 mΩ for one capacitor | Oscillation on 5V | 3 | — | — | C14 ceramic at OUT; engineer decides on C1 | 2 | Engineer | DS S5 | new |

## Top five, by severity × likelihood (v1.4)

1. **R04:** pack PCM unknown (5 × 3).
2. **R07:** charging temperature not controlled (5 × 2), found in this audit.
3. **R05:** no recharge path for a tripped pack (3 × 3).
4. **R03:** boost layout (3 × 3).
5. **R01:** over-voltage in a feedback fault (4 × 2), the root of the architecture change.

**Firmware appears only as stress reduction (R09, R20, R21). It is never listed as protection.**
