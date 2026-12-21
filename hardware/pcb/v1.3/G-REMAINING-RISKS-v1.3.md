# G. Remaining risks: AQS carrier PCB v1.3

**No prototype has been built or tested. Every risk below is still open unless it says otherwise. Labels: CAD, DS (manufacturer text), CALC, ASSUME, EXTRAP, NOT VERIFIED.**

## Blocks normal battery use (level C)

| # | Risk | Why it is open | What closes it |
|---|---|---|---|
| R1 | **TP4056 module not identified.** Its protection IC, over-discharge, over-charge and over-current thresholds, and whether it has a protection stage at all, are unknown | Generic module; datasheets not read (NOT VERIFIED) | Read the IC markings, read those datasheets; continuity and bench-supply cut-off checks (report §9, steps 2 and 5) |
| R2 | **No physical test of any protection**: reverse battery, over-voltage cut-off, fuse/TVS coordination | Nothing built | Supervised bench tests in report §9. No deliberate fault tests |
| R3 | **Q2/Q5 temperature at a sustained 1.5 A** is undecided: estimates run from 88 °C to beyond the 150 °C rating, depending on thermal resistance (250–500 °C/W, ASSUME) and ambient | Track copper on the Q2/Q5 nets is only 6.9–14.8 mm² per net in v1.3 (CAD, measured); no transient data read | Measure battery current profile and Q2/Q5 temperature in the closed case. If too hot: v1.4 copper change |
| R4 | **Firmware 3.2 V low-battery shutdown** not written. Q2/Q5 Rds(on) is only specified down to \|VGS\| = 2.5 V (DS); below ~3.2 V battery the FETs are outside their specified region | Firmware not written | Implement, calibrate the BAT/2 ADC against a meter, check on a bench supply |
| R5 | **Charging behaviour with the device on**: the TP4056 sees the load current and may never terminate (ASSUME, M2) | Module not identified | Measure in supervised charging test; until then do not leave charging unattended |
| R6 | **MT3608 feedback-open fault: bounded on paper, not tested.** See R7–R9 | v1.3 adds D3 + F1 | Accept the residual risk in writing (student + teacher), or a v2 converter with built-in over-voltage protection |

## v1.3 protection: what it does and does not cover

| # | Risk | Status after v1.3 |
|---|---|---|
| R7 | Fault current between 2 A and 4 A while D3 holds | F1's opening time is **guaranteed only from 200 % (4 A, ≤ 1 s)** (DS). Between 100 % and 200 % the datasheet only says it lasts ≥ 4 h at 100 %; opening time is not specified. The MT3608 switch limit is 4 A (DS, one value, at VIN 5 V, not a guaranteed min/max), so the input current in this fault may sit in that unspecified band. D3 would then dissipate more than its 5 W steady-state rating (CALC) and is expected to fail; TVS diodes usually fail short (ASSUME), which drives F1 above 1000 % (≤ 4 ms). **Expected outcome: F1 opens. Not guaranteed by any datasheet.** A hot TVS (seconds) is possible before that |
| R8 | D3 fails **open** instead of short | v1.2 behaviour returns (output unbounded, cut-off can fail toward ON). ASSUME this is the less likely failure mode; NOT VERIFIED |
| R9 | DC clamp voltage of D3 at 1–4 A and high temperature | DS gives VC 11.3 V at 53 A for a 10/1000 µs pulse; the DC clamp at a few amps should be lower, but rises with temperature (EXTRAP). Everything on 5V_RAW is rated ≥ 30 V, so the margin is large (≥ 2.6×) |
| R10 | Faults **before** F1 (battery, J1, Q2/Q5, TP4056 module, J2 wiring) | Not covered by F1. Only the battery pack's own protection (NOT VERIFIED) and the module's (NOT VERIFIED) apply |
| R11 | **B+/B− swapped at J2** | Not covered by the reverse-battery circuit (REV3.1 §1.4). Procedural: colour-coded wires and continuity check |
| R12 | F1 nuisance opening | Normal estimated currents 0.64 A average, 1.5 A combined worst-case peak (ASSUME, from REV3.1 load budget) = 32–75 % of 2 A. Littelfuse's temperature re-rating curve was not read (NOT VERIFIED); inside a warm case the effective rating is lower |
| R13 | F1 mechanical fit (lead diameter vs 0.8 mm holes, body length vs 10.16 mm pitch) | NOT VERIFIED. Check on arrival |

## Other open items

| # | Risk | Status |
|---|---|---|
| R14 | **KiCad 8/9 ERC not run** | Must be run by you (F) |
| R15 | **AO3401A (Q2), AO3400A (Q5), Si2319CDS (Q3) pin drawings** not checked by eye against SOT-23 pad order G-S-D | NOT VERIFIED (PDFs blocked here). A wrong pinout would defeat reverse protection or the cut-off |
| R16 | **JLC placement preview, stock, Extended-part fees** | NOT VERIFIED |
| R17 | **WS2812B supply rating.** One Worldsemi copy lists VDD +3.5 to +5.3 V as the absolute maximum; the cut-off can let 5V reach 5.41 V before tripping (CALC) | A 0.1 V excess only if the boost drifts into the 5.30–5.41 V band. Keep the boost at 5.0 V. LED1 is not essential |
| R18 | **TL431B over temperature.** The 5.205–5.412 V window uses 25 °C limits; over 0–70 °C the reference can drift further (EXTRAP, ~±0.04 V on the trip) | Keep the boost at 5.0 V. The trip point is a calculation only: no over-voltage test is in the plan |
| R19 | **XIAO 3V3 regulator load** (OLED + BME680 + pull-ups) | XIAO regulator rating NOT VERIFIED here |
| R20 | **MiCS5524 pin order** on the breakout | Check the printing; wire by name if it differs (D) |
| R21 | **BME680 module** | Adafruit #3660 wired with 4 wires is the only documented option (D) |
| R22 | **Sensor self-heating**: XIAO, MT3608 and MiCS heater warm the BME680 temperature/humidity readings | Slot isolation helps (CAD) but the offset is unknown. Measure against a reference thermometer; correct in firmware |
| R23 | **Case fit** of F1/D3 under the screen (both lie flat, ~4 mm), switch body depth, module heights | Case not printed |
| R24 | DW01-type module may start with its output off until a charger is connected (ASSUME, typical of DW01 designs) | If the board is dead on first battery connection, plug USB in once |
| R25 | **R24 value** (100 kΩ kept) | Your decision card is still open |
