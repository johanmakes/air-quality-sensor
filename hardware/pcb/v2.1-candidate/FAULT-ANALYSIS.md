# FAULT ANALYSIS — AQS v2.1

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

This is analysis only. No fault was, or should be, created on real hardware. Numbers come from `calc/calc-output-v2.1.txt` (CALC) unless labelled otherwise.

## 1. Current path and protection boundaries

```
 [Pack #2011]                 [Adafruit #4755 module]                       [Carrier PCB v2.1]
  cell ─ PCM (R5402N + SME8205) ─ JST-PH ─ BATT ─ BQ24074 BAT↔OUT FET ─ OUT ── wire ── J2.3 CHG_OUT
                                              │       │                                  │
                                    USB-C ─ SK34A ─ IN                                 F1 2 A (0251002)
                                                                                         │ CHG_F
                                                                               J3 ── panel rocker ── J3
                                                                                         │ BAT (+C2 100 µF, C9 10 µF, TP1, R-divider to ADC)
                                                                               L1 ─ U4 TPS610333 ─ 5V (+C14, C10–C13, C1, TP2)
                                                                                         │
                                       PMS5003, MiCS5524, SK6812, buzzer, AHCT125 ───────┤
                                                       D1 1N5817 ─ XIAO 5V pin ─ SGM6029 ─ 3V3 ─ ESP32-S3, OLED, BME680
   GND: pack − ─ PCM FETs ─ JST ─ module GND ─ J2.2/J2.4 ─ board GND plane
```

| Boundary | Protected by | Protects | Does NOT protect | Evidence |
|---|---|---|---|---|
| B1 cell → pack leads | Pack PCM (over-current, short, over-discharge, over-charge) | cell, pack leads | — | PCM thresholds and delays **UNKNOWN** (code-101 values not published) |
| B2 module BATT → OUT | BQ24074 battery-path short-circuit detection (VO(SC2), 250 µs deglitch, 60 ms retry) | module, wiring to J2 | a short below the trip current | DS [S7]. Trip current 2–6 A is an estimate (CALC) |
| B3 J2.3 → BAT | F1 2 A very fast | J2 wiring, J3 switch and wiring, board battery traces, U4 input | pack leads, #4755, anything before J2.3 | DS [S10] |
| B4 BAT → 5V | U4 valley current limit ≤ 2.25 A, OVP, TSD 170 °C typ | U4, L1, 5V copper from over-current | **5V loads from over-voltage** (see F-1) | DS [S1] |
| B5 USB → board 5V | D1 1N5817 (blocks USB VBUS from reaching board 5V) | USB host from board back-feed; board from USB | — | DS 1N5817; leakage at temperature UNKNOWN |

Every battery-current path passes through **PCM → BQ24074 → F1**. USB charging current goes through the module only and never enters the board except via OUT → F1. **No path bypasses the PCM or F1 (CAD: J2.1 has no connection, and there is no other battery connector on the board).**

## 2. Normal operation (CALC, ASSUME η)

| Mode | 5V load | Battery at 3.0 V cell | Battery at 3.7 V | 5V |
|---|---|---|---|---|
| M1 continuous | 264 mA | 0.50–0.55 A | 0.40–0.44 A | 4.93–5.07 V (DS) |
| M2 worst peak | 745 mA | 1.56–1.71 A | 1.20–1.31 A | 4.93–5.07 V + transient (UNKNOWN) |
| **M2b** (OLED full-on 196 mA, MFR) | 881 mA | **1.91–2.10 A** | 1.45–1.58 A | **Exceeds U4 capability below about a 3.4 V cell** (−16 % at 3.0 V, CALC): 5V sags (P2) |
| M3 | 645 mA | 1.32–1.45 A | 1.03–1.12 A | same |
| M4 low power | 89 mA | 0.17–0.18 A | 0.13–0.14 A | same |

U4's input is the BAT node, not the cell: at M2 and a 3.0 V cell it is about 2.59 V, which gives a capability of 0.77 A vs 0.745 A (**+3 %**). M2b has negative margin below about a 3.4 V cell. Both rest on the 1.55 A valley minimum also holding below 3.6 V (DS gives it at 3.6 V only). Corrected 9 Dec: the first issue used the cell voltage.

## 3. Start-up

| Step | What happens | Bound | Basis |
|---|---|---|---|
| S1 pack plugged into the #4755 | PCM closes. BQ24074 BAT→OUT FET on (no USB) | — | DS behaviour; module OUT capacitance UNKNOWN |
| S2 J3 switch closes | C2 + C9 (110 µF) charge from OUT through about 157 mΩ (ASSUME) | i0 ≤ 27 A, τ 17 µs, I²t 0.006 A²s (1.5 % of F1 melting) | **RC only**. Pack/PCM/BQ24074 dynamics UNKNOWN. **Not a proof that start-up is safe.** The τ is shorter than the BQ24074 250 µs deglitch on paper, but an OUT dip below VO(SC2) is possible and not analysed. |
| S3 U4 pre-charge (VOUT < VIN) | 330 mA typ while VOUT < 0.4 V; max 1.1 A (table) for VOUT > 0.4 V | ≤ 1.1 A (DS table; DS text says 0.9 A typ: conflict) | DS §7.5, §8.3.2 |
| S4 soft start | 0.86 ms typ to 5 V; about 198 µF nominal on 5V → about 1.15 A average | soft-start time has no min (UNKNOWN), so the average charging current is not bounded by DS | CALC |
| S5 XIAO boots | ESP32 Wi-Fi calibration bursts (340 mA peak on 3V3) | M2 path | DS ESP32-S3 |
| S6 PMS5003 fan starts | in-rush **UNKNOWN** (100 mA extra ASSUME) | — | — |

## 4. Shutdown and removal

| Event | Behaviour | Risk |
|---|---|---|
| J3 opened | U4 stops. 5V decays through the loads. No sequencing. | PMS/OLED see a slow brown-out. Firmware cannot act (no warning signal). Low risk (ASSUME). |
| Pack unplugged with the switch on | OUT falls. The BQ24074 has no input, so U4 runs down to its VIN UVLO. | Same as above |
| USB plugged with the switch on | OUT supplied from USB through the BQ24074 input current limit (1.50–1.72 A, ILIM 1 k below DS min 1.1 k) | ILIM resistor below the DS minimum: behaviour at 1 k is not guaranteed (UNKNOWN) |
| USB on the XIAO while the board is off | XIAO powered from USB. D1 blocks feed into 5V. **3V3 GPIOs drive the unpowered AHCT125 inputs.** | AHCT125 Ioff not specified (UNKNOWN). Possible back-powering of 5V through input clamp diodes. Open item M-9. |

## 5. Single faults

| ID | Fault | Effect | Result vs requirement | Status |
|---|---|---|---|---|
| **F-1** | U4 FB-to-VIN joint or trace open | DS does not say what happens (no internal pull documented). Worst case: regulation lost, rail rises to OVP 5.5–6.0 V, plus energy overshoot about 0.03–0.07 V, plus an unknown comparator delay (0.03–0.09 V/µs) | SK6812 (5.5 V abs) and PMS5003 (5.5 V) exceeded | **P1b NOT MET — mandatory v2.2 requirement V22-1.** Not accepted as a residual risk (decision 9 Dec). See P1B-OV-OPTIONS.md, P1B-TPS610333-FB-OVP.md |
| **F-1b** | U4 FB (pad 5) solder-bridged to GND (pad 6) | **CAD:** the FB-to-VIN strap is a 0.3 mm track under the U4 body between GND pads 4 and 6, copper gaps about 0.20–0.26 mm (CALC from pad 0.67 × 0.30 mm, 0.5 mm pitch). A bridge also shorts BAT to GND through that track. **Regulator response: UNKNOWN** (SLVSGI6D states nothing for FB at GND on the fixed-only part; TI question not posted yet). "Rail driven to OVP" is an **ASSUME** worst case, not a certainty; a BAT–GND short could instead dominate | If the ASSUME worst case holds: same as F-1 (5.5 V loads exceeded). Otherwise: supply short, BQ24074 battery-path SC protection (DS) | **OPEN, UNKNOWN pending TI.** v2.2 mitigation recorded as a mandatory layout requirement (route the strap outward, V22-3); does not close P1b |

| F-2 | U4 MODE pin open | 1 MΩ internal pull-down → auto-PFM. Output regulated but no DS bound (PFM ref 606 mV typ) | Normal bound lost; not an over-voltage per DS | Residual (direct trace, CAD) |
| F-3 | U4 EN open | EN internal state: UNKNOWN; worst case the converter is off | Loss of function | Fail-safe direction (ASSUME) |
| F-4 | U4 internal fault (switch short to GND) | Battery short through L1: limited by the BQ24074 SC detection and then F1 | F1 400 % ≤ 30 ms (DS). BQ24074 trip 2–6 A (CALC) | Coordination NOT proven |
| F-5 | U4 high-side (sync rectifier) short | 5V ≈ BAT (3.0–4.2 V) | P2 not met, but no over-voltage | Brown-out, firmware cannot fix |
| F-6 | L1 open / C9 open | No output, or unstable | Loss of function | — |
| F-7 | Output cap short (C10–C14, C1) | U4 current limit, output short protection (foldback, about 330 mA when VOUT < 0.4 V typ) | U4 limits. MLCC heating at the short: UNKNOWN | DS §8.3.9 (typ) |
| F-8 | 5V load short downstream | As F-7 | — | — |
| F-9 | BAT trace short to GND | BQ24074 SC → F1 | As F-4 | — |
| F-10 | Pack inserted reversed into the #4755 | JST-PH is keyed. If forced: BQ24074 and module see −V | **No board or module protection** (E-1) | Accepted only as a documented restricted risk: captive pack, no user replacement (reviewer suggestion) |
| F-11 | D1 short | USB VBUS ↔ board 5V tied | USB host back-fed by U4 (5.07 V max vs host VBUS) | Open; same as v1.4 |
| F-12 | D1 open | XIAO unpowered from the board | Loss of function | — |
| F-13 | F1 open | No 5V | Fail-safe | — |
| F-14 | Battery cell / PCM fault | Outside the board. PCM data UNKNOWN | — | Qualified review |

## 6. Double faults (relevant)

| Faults | Effect |
|---|---|
| F-1 + OVP failure | Rail up to the U4 abs max region (7 V) — all 5V loads at risk |
| F-4 + BQ24074 SC not tripping (current below the threshold) | F1 must clear at 2–6 A: 200 % ≤ 1 s, 400 % ≤ 30 ms (DS). Below about 3 A, the time is longer and not specified for every point: wiring heating UNKNOWN |
| F-10 + forced insertion | No protection anywhere |

## 7. Charger checks (#4755, from Adafruit's Eagle schematic and the BQ24074 DS)

| # | Check | Finding | Evidence | Status |
|---|---|---|---|---|
| 1 | TMR | Tied to GND → fast-charge and pre-charge **safety timers disabled** | DS + MFR | Open (qualified review) |
| 2 | TS | Fixed 10 k via the THERM jumper → **no battery temperature sensing** | DS + MFR | P6 not met |
| 3 | THERM jumper | Selects the fixed 10 k. Cutting it allows an external NTC. With a 10 k NTC, hot ≈ 47–55 °C (CALC from DS VHOT) vs the pack's 45 °C charge limit. A different NTC/network would be needed. | CALC | Open |
| 4 | ILIM 1 k | R1 = 1 k on the Adafruit schematic (MFR). BQ24074 Rev N recommended RILIM is 1100–8000 Ω (DS §8.3), so 1 k is **below the recommended minimum** and the 1.50–1.72 A limit is not guaranteed. RISET 590–8900 Ω: the 1 k ISET is inside the range. | DS + MFR | Open |
| 5 | Charge current | ISET 1 k with the 1 A jumper → 0.80–0.97 A (KISET 797–975). 0.5 A option per Adafruit. | DS + MFR | 0.5 C for the 2 Ah pack: within the 1C max charge (MFR); recommend 0.5 A after review |
| 6 | Thermal | Worst about 1.69 W at a 3.0 V cell, 1 A (ASSUME VOUT 4.4 V, SK34A 0.35 V). TJ(REG) 125 °C reduces the charge current. | DS + CALC | Module RθJA UNKNOWN |
| 7 | EN1/EN2 | Solder jumpers. The default gives ILIM-resistor mode (1.50–1.72 A as above) | MFR | — |
| 8 | OUT during battery faults | If the PCM trips, OUT collapses (no USB) or is supplied from USB (with USB). Battery-path SC: 250 µs deglitch, then BAT FET off, retry 60 ms. | DS | Behaviour with PCM latch: UNKNOWN |
| 9 | Recovery after a PCM trip | The pack is now on the BQ24074 directly, so plugging in USB lets the BQ24074 apply its pre-charge to the pack terminals (the usual PCM wake method). Whether this PCM releases that way: UNKNOWN. | DS + MFR (layout) | **Defined path exists**; release behaviour UNKNOWN |
| 10 | Fuse coverage | F1 covers J2.3 onwards, for both battery and USB-sourced current. It does not cover the pack leads or the module. | CAD | Documented boundary |

## 8. Unresolved risks (summary)

1. F-1: P1 single-fault over-voltage.
1a. M2b (full-white OLED): boost, pack 1C and F1 all at or over their limits at a 3.0 V cell.
2. Pack PCM thresholds and delays.
3. No charge temperature sensing (P6).
4. Timers disabled.
5. ILIM below the DS minimum.
6. F1 pulse/temperature derating, and coordination with the BQ24074 and PCM.
7. AHCT125 Ioff.
8. Start-up interaction with the BQ24074 SC detection.
9. Reverse pack insertion (E-1): accepted only as a documented restricted risk (captive keyed JST-PH, no user battery replacement, polarity check at assembly). **No engineer has accepted it.**
10. TI Fig 9-12 layout comparison (L-1).
11. SOT-583 land vs the TI DRL drawing (L-2).
