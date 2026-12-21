# AQS Power Calculations (v1.4 and proposed v2.0 "B2")

Date: 9 Dec 2026.

- Every number here is **CALC**: calculated from DS/MFR/CAD inputs, or ASSUME where stated. **Nothing was measured.**
- Script: `calc/aqs_power_calc.py`, written in plain Python 3 with no libraries. Its full output is `calc/calc-output.txt`. Re-run it with `python3 -I calc/aqs_power_calc.py`.
- Sources [S#]: `REFERENCES.md`.

---

## C1. Load budget

### Loads on the 5V rail

| Load | Typical | Peak | Basis |
|---|---|---|---|
| PMS5003 | 100 mA | 100 mA | DS [S12] "≤ 100 mA" (max used as typical too) |
| PMS5003 fan start-up extra | 0 | +100 mA | **ASSUME**: in-rush UNKNOWN |
| MiCS5524 breakout heater | 35 mA | 35 mA | MFR [S13] 25–35 mA |
| SK6812 LED | 5 mA | 37 mA | DS [S8] 12 mA per channel × 3 + about 1 mA IC (ASSUME) |
| Buzzer | 0 | 30 mA | **ASSUME** (PUI sheet not retrieved) |
| SN74AHCT125 | 1.5 mA | 3 mA | DS [S16] ICC 20 µA + ΔICC 1.5 mA per input at 3.4 V |
| XIAO 5V pin | 125 mA | 444 mA | CALC from 3V3 132/440 mA, SGM6029 VIN 3.85–3.95 V, η 0.85–0.88 (ASSUME) |

### Loads on the 3V3 rail (from the XIAO)

- 132 mA typical, 440 mA peak.
- ESP32-S3 TX peak: 340 mA (802.11b, 21 dBm) [S11 Table 5-7].
- BME680 heater: 12–18 mA [S14].
- OLED: **ASSUME** (panel current UNKNOWN).

### Operating modes (5V rail)

| Mode | Description | 5V current |
|---|---|---|
| M1 | All on, continuous: PMS, MiCS, OLED, Wi-Fi idle, LED dim | **266 mA** |
| M2 | Peak: TX burst + LED white + buzzer + PMS start | **749 mA** |
| M3 | Peak without the fan start | **649 mA** |
| M4 | Duty-cycled low power: PMS sleep, Wi-Fi off, OLED dim | **88 mA** |

The earlier assumption was 270 mA average and 670 mA peak. M1 confirms the average. The peak is higher if the PMS start overlaps a TX burst.

---

## C2. Path resistance and battery current

### Path resistance (CAD + DS + ASSUME)

| Design | Total | Made up of |
|---|---|---|
| v1.4 | **330 mΩ** | Cell, PCM, J1, F1 47.3 mΩ, Q2, Q5, J2 wires, #4755 BAT FET, J3, traces |
| B2 | **177 mΩ** | J1, Q2, Q5 removed; F1 moved |

### Battery current, cell at 3.0 / 3.3 / 3.7 V (ranges over efficiency assumptions)

| Mode | v1.4 (4.85 V boost) | B2 (5.28 V boost + LDO) |
|---|---|---|
| M1 | 0.49–0.52 / 0.45–0.47 / 0.39–0.41 A | 0.53–0.55 / 0.48–0.50 / 0.42–0.44 A |
| M2 | 1.60–1.69 / 1.39–1.47 / 1.19–1.26 A | 1.58–1.66 / 1.41–1.48 / 1.23–1.29 A |
| M3 | 1.34–1.41 / 1.17–1.24 / 1.02–1.07 A | 1.35–1.42 / 1.21–1.27 / 1.06–1.11 A |
| M4 | 0.16–0.17 / 0.14–0.15 / 0.13 A | 0.17–0.18 / 0.16 / 0.14 A |

The LDO adds about 6 % at M1. At M2, B2's lower path resistance offsets it.

### Pack limit

- Pack continuous discharge 1C = 2 A [S18]. M2 at a 3.0 V cell reaches 83 % of it.
- The PCM over-current threshold is UNKNOWN (H4).

---

## C3. Fuse F1, Littelfuse 0251002 [S10]

### Data

- Resistance 0.0473 Ω, drop 0.141 V.
- Melting I²t 0.405 A²s.
- Opening times: 200 % ≤ 1 s; 275 % ≤ 300 ms; 400 % ≤ 30 ms; 1000 % ≤ 4 ms.
- **Not given:** clearing I²t and temperature re-rating.

### Loading

- Continuous rating after the standard 25 % derating: 1.50 A. Temperature re-rating is UNKNOWN.
- M1: 35 % (v1.4), 37 % (B2).
- M3: 94 %.
- M2: 111–113 %, **if sustained**.

### Burst I²t compared with the 0.405 A²s melting I²t

| Burst at 1.6 A | I²t | Share of melting I²t |
|---|---|---|
| 10 ms | 0.026 A²s | 6 % |
| 50 ms | 0.128 A²s | 32 % |
| 500 ms | 1.28 A²s | 316 % |

The fan start must be short, or the peak loads must not coincide (firmware: stress reduction only).

### Fault clearing

- 8 A (400 %) opens in ≤ 30 ms.
- 20 A opens in ≤ 4 ms.
- The pack PCM may act first (UNKNOWN).

---

## C4. Q2/Q5 (v1.4 only; removed in B2)

| Mode | Q2 dissipation | Q2 rise (RθJA 250–400 °C/W, ASSUME) | Q5 dissipation |
|---|---|---|---|
| M1 | 30 mW | +7 to +12 °C | 17 mW |
| M3 (sustained) | 220 mW | +55 to +88 °C | 124 mW |
| M2 (sustained) | 315 mW | +79 to +126 °C | 178 mW |

### BATT_POS short through Q2

- Q2 dissipates 2.8–11.1 W at 6–10 A (Rds 78–111 mΩ hot) until F1 opens (≤ 30 ms at 8 A).
- The AO3401A single-pulse limit (Fig 10, read by eye, 25 °C, 1 in² 2 oz [S9]) is about 17 W at 10 ms, 9 W at 30 ms and 4 W at 100 ms.
- **Not within margin.**

---

## C5. Boost and LDO set points

TPS61023 VFB 580/595/610 mV [S1]; 0.1 % resistors.

| | R26 / R27 | Min / typ / max output |
|---|---|---|
| v1.4 | 715k / 100k | 4.719 / 4.849 / 4.980 V |
| B2 | 787k / 100k | 5.135 / 5.278 / 5.420 V |

- Output ripple: about ±11 mV (earlier CALC: ≤ 21 mV p-p at 0.67 A with 15–32 µF). The B2 maximum including ripple is **5.43 V**, below 5.5 V.
- The TPS61023 recommended VOUT range is 2.2–5.5 V [S1], so 5.43 V is inside it.

### LP38692MP-5.0 [S5]

- Accuracy: ±2.5 % at 25 °C; ±5 % from −40 to 125 °C, with VIN ≥ VOUT + 1 V.
  - **Note:** at a 5.28 V input, VIN − VOUT is about 0.28 V, which is below the 1 V condition. Regulation then depends on the dropout curve. The ±5 % band is taken as the bound only where the LDO is out of dropout. This is a reviewer question (E-2).
- Dropout: 45/100 mV at 0.1 A; 450/800 mV at 1 A. Interpolated to the load (CALC):

| Load | Dropout typ / max | 5V minimum |
|---|---|---|
| 250 mA | 112 / 217 mV | 4.75 V |
| 500 mA | 225 / 411 mV | 4.72 V |
| 650 mA | 293 / 528 mV | 4.61 V |

The minimums are min(4.75 V, 5.135 V − dropout).

- Loads' minimum supply: PMS5003 4.5 V, AHCT125 4.5 V, SK6812 3.7 V. **4.61 V passes, with a 0.11 V margin.**

### LDO dissipation (RθJA 68.5 °C/W, JEDEC [S5])

| Condition | Dissipation | Rise |
|---|---|---|
| M1 typical: (5.28 − 5.0) V × 0.27 A | 76 mW | +5 °C |
| Worst normal: (5.42 − 4.75) V × 0.65 A | 0.44 W | +30 °C |
| Boost FB fault (input up to about 6.2 V): 1.45 V × 0.27 A | 0.39 W | +27 °C |
| Boost FB fault: 1.45 V × 0.65 A burst | 0.94 W | +65 °C |
| 5V short: foldback about 450 mA typical when VIN − VOUT > 5 V; 5.28 V × 0.45 A | 2.4 W | Thermal shutdown (160 °C typical) |

The 5V-short behaviour is typical only.

---

## C6. Inductor current (B2, M2, 3.0 V cell)

- Input current about 1.66 A.
- Duty ≈ 1 − 3.0/5.28 = 0.43.
- Ripple ≈ 3.0 × 0.43 / (1 µH × 1 MHz) ≈ 1.3 A p-p. fsw = 1 MHz is **ASSUME**.
- Peak ≈ 2.3 A.
- L1 Isat 9.0 A typical [S19]: large margin on typical values. The TPS61023 current-limit minimum was not recorded in this review, so the engineer should check it against 2.3 A (E-6).

---

## C7. XIAO supply margin

- The path is 5V → D1 1N5817 → XIAO 5V pin → internal LMBR4010 → SGM6029 buck → 3V3.
- The margins below are the 3V3 output against the ESP32-S3 3.0 V minimum [S11].

| Case | 3V3 load | Margin to 3.0 V | Margin to 3.3 V |
|---|---|---|---|
| v1.4, 5V min 4.62 V | 125 mA | +0.62 V | +0.32 V |
| v1.4, 5V min 4.62 V | 440 mA | **+0.39 V** | +0.09 V |
| B2, LDO worst 4.60 V | 440 mA | **+0.37 V** | +0.07 V |
| B2, LDO in regulation 4.75 V | 440 mA | +0.52 V | +0.22 V |

The earlier "90 mV margin" was measured to 3.3 V, not to the 3.0 V minimum (correction X3).

---

## C8. Over-voltage race (why detect-and-disconnect cannot be bounded)

- dV/dt = I_fault / C_eff.
- The TPS61023 gives **no maximum current** [S1], so I_fault has no upper bound.
- The table gives the time from a detector's maximum trip point to 5.5 V:

| C_eff | I_fault | From the TL431 cut-off trip (5.335 V) | From the eFuse OVLO trip |
|---|---|---|---|
| 15 µF | 1.5 A | 1.65 µs | 1.39 µs |
| 15 µF | 5 A | 0.50 µs | 0.42 µs |
| 32 µF | 3.5 A | 1.51 µs | 1.27 µs |
| 64 µF | 1.5 A | 7.04 µs | 5.93 µs |
| 64 µF | 5 A | 2.11 µs | 1.78 µs |

### Detector timings

| Detector | Response |
|---|---|
| TL431 | None specified |
| TPS25947 | tOVLO 1.2 µs, typical only |
| TPS25200 | 0.6 µs, "for reference only"; its clamp is 5.25–5.55 V |
| LTC4365 | tFAULT 2 µs max (at 12 V, 50 mV overdrive) + gate turn-off 2–4 µs |

Even a guaranteed 2 µs detector loses the race at the higher currents, and the current itself is unbounded. **Conclusion: bound the voltage at its source (LDO reference), not by racing it.**

---

## C9. B2 under a boost feedback fault

- The boost rises to its OVP, 5.5–6.0 V [S1], plus about 0.2 V overshoot (ASSUME).
- The LDO input stays inside its 2.7–10 V operating range and 12 V abs max [S5], so it keeps regulating.

| Case | 5V |
|---|---|
| Steady state | ≤ 5.25 V (DS ±5 %) |
| Transient | **UNKNOWN** (typical plots only) |
| Single fault "LDO short" | 5V = boost ≤ 5.43 V |
| Double fault | about 6.0–6.2 V (as in v1.4) |

---

## C10. Charger (#4755, BQ24074 [S6][S7])

| Setting | Value | Note |
|---|---|---|
| Charge current (ISET R9 1 kΩ, KISET 797/890/975) | 0.80–0.97 A (typ 0.89) | = 0.40–0.49 C for a 2000 mAh pack |
| Input limit (ILIM R1 1 kΩ, KILIM 1500/1610/1720) | 1.50–1.72 A | R1 is below TI's 1.1 kΩ minimum |
| VO(REG) (OUT on USB) | 4.3/4.4/4.5 V | |
| VBAT(REG) | 4.16–4.23 V | |
| Safety timers | **Disabled** (TMR to GND) | |
| Battery temperature | **Not monitored** (TS fixed 10 kΩ) | |

### Dissipation and temperature

- Dissipation on USB 5 V, with the SK34A drop 0.35 V (ASSUME), 1.3 A in and 0.89 A charge at 3.6 V: **about 1.04 W**.
- TJ(REG) 125 °C reduces the charge current if the chip gets hot [S7]. The module's RθJA is UNKNOWN.

---

## C11. Start-up (switch closed)

| v1.4 into C2 100 µF via 330 mΩ | Value |
|---|---|
| τ | 33 µs |
| Ideal peak | about 11 A |
| Peak with C2's ESR (0.30–1.0 Ω) | about 3–10 A (more realistic) |

For B2 (177 mΩ path) the ideal peak is higher, but C2's ESR still dominates, giving a similar 3–10 A. Whether the pack PCM's short detection trips on this is UNKNOWN (H18).

| Other start-up behaviour | Value | Basis |
|---|---|---|
| BQ24074 OUT short detection | VO(SC2) 200–300 mV with a 250 µs deglitch: not reached on paper | DS |
| TPS61023 | Pre-charge 200–350 mA while VOUT < 0.4 V; soft start 700 µs typical | DS |
| TPS61023 junction at the 0.65 A peak | 0.23 W × 142.7 °C/W = +33 °C (JEDEC; 60 % of losses in the IC, ASSUME) | CALC |

---

## C12. Run time (CALC + ASSUME)

Pack 2000 mAh nominal [S18], 85 % usable (ASSUME), average cell 3.7 V.

| Mode | v1.4 | B2 |
|---|---|---|
| M1 | about 4.2 h (0.40 A) | about 3.9 h (0.43 A) |
| M4 | about 13 h | about 12 h |
