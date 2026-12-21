# Round 33 proposal: TPS259470A eFuse at the input (PROPOSAL ONLY — not in CAD)

EXPLORATION, NOT FOR MANUFACTURE. Nothing here is measured. Needs design review agreement before CAD.
Source: TI **TPS25947xx datasheet SLVSFC9C** (read on ti.com, 9 Dec): §4, §5, §6.1, §6.3, §6.5, §6.6, §6.7, §7.3.3, §7.3.5.3, §8.2.6, §8.3.1.

## 1. Why
- X6: U5 TPS22918 VIN abs max 6 V vs plug-in ring 8.6–9.9 V (CALC). An input part with a high abs max survives the ring itself.
- X11: TPS22918 has no current limit; the fuse is too slow to protect it.
- X3: TPS22918 RON 79 mΩ max vs TPS25947 45 mΩ max.

## 2. Datasheet numbers (DS SLVSFC9C)

| Item | Value | Where |
|---|---|---|
| IN abs max | **28 V** (–40…125 °C); min max(–15, VOUT–21) | §6.1 |
| IN slew rate abs max | **rising 100 V/µs, falling 10 V/µs** | §6.1 |
| EN/UVLO, OVLO pins abs max | 6.5 V | §6.1 |
| VIN recommended | 2.7–23 V; IMAX 5.5 A | §6.3 |
| RON | 28.2 mΩ typ (12 V, 25 °C); **45 mΩ max** (2.7–23 V, 3 A, –40…125 °C) | §6.5 |
| OVLO threshold (pin) | rising 1.183 / 1.20 / 1.223 V; falling 1.076–1.116 V | §6.5 |
| Current limit (RILM 1.65 kΩ) | **1.80 / 2.03 / 2.20 A**; RILM 3.32 kΩ: 0.85 / 1.01 / 1.15 A | §6.5 |
| Fast trip | scalable 2× ILIM (201 % typ), fixed 22.2 A, response 500 ns | §6.5/6.6 |
| Current-limit response | tLIM 400 µs (single value in the table; column not confirmed) | §6.6 |
| Reverse current blocking | VREVTH –36.45 / –29.3 / –22.3 mV; tRCB 1 µs | §6.5/6.6 |
| Thermal shutdown | 154 °C, 10 °C hysteresis; auto-retry 110 ms (A variant) | §6.5/6.6 |
| tD,ON at 2.7 V | 0.09 ms (dVdt open), 0.97 ms (3300 pF) | §6.7 |
| CIN guidance | ~1 µF ceramic, rated ≥ 2 × VIN; TVS optional; Schottky OUT→GND and ≥ 1 µF at OUT suggested | §8.3.1 |
| Package | RPW 10-pin QFN: 1 EN/UVLO, 2 OVLO, 3 AUXOFF (470x), 4 FLT (470x), 5 IN, 6 OUT, 7 DVDT, 8 GND, 9 ILM, 10 ITIMER | §5 |

**Variant:** TPS259470A (adjustable OVLO, active current limit, auto-retry). TPS259472x is **unsuitable**: its fixed OV clamp with OVCSEL open is 5.25–6.2 V, which could clamp a normal 5.25 V input. Orderable suffix (…RPWR) **not confirmed** (orderable addendum not read).
**Footprint:** KiCad 7/9 standard libraries have **no RPW footprint**. A hand-made footprint needs TI's land pattern (mechanical pages not read). This **blocks CAD**.

## 3. Proposed connection (values CALC, to agree)
- IN = VBUS_F (after F1 or with F1 removed, §4), OUT = 5V. **U5, R18, C16 removed.**
- **EN/UVLO divider** 390 k / 150 k (1 %): UVLO rising 4.20–4.47 V (IN at a 4.75 V source under load ≈ 4.59 V, so ≥ 0.12 V margin, CALC). A direct EN-to-IN tie is **not** used: the DS allows it below 5 V, but the ring (≤ 10.4 V) would exceed EN's 6.5 V abs max. Divider puts EN at ≤ 2.9 V during the ring.
- **OVLO divider** 374 k / 100 k (1 %): OVLO 5.52–5.89 V (CALC from the DS threshold + resistor tolerance; pin leakage ±0.1 µA adds ±8 mV). During the ring, OVLO pin ≤ 2.2 V.
  - This keeps steady-state OUT ≤ 5.89 V, under U6 and XIAO 6 V abs max. It is **above** PMS5003's 5.5 V maximum, so A1 (charger ≤ 5.25 V) is still needed.
  - **No transient protection is claimed from OVLO.** On plug-in the eFuse is still in its turn-on delay, so OUT is off during the first ring; OVLO response (1.2 µs in §6.6) is not used as a protection argument.
- **ILM** 1.65 kΩ → 1.80–2.20 A, or 3.32 kΩ → 0.85–1.15 A (load is 0.74–0.79 A CALC; too close). Recommended: 1.65 kΩ. Trade-off: U6 LM66100 IMAX 1.5 A (DS) is below 2.2 A if the XIAO branch shorts; short-time U6 rating is UNKNOWN.
- **DVDT** 3300 pF C0G, rated ≥ VIN + 5 V (DS §6.3) → slew ≈ 0.5–0.6 V/ms (DS table at 2.7/12 V; 5 V interpolated), inrush into 110 µF ≈ 60 mA (CALC).
- **ITIMER** open (fastest response) — to agree. AUXOFF/FLT unused (FLT could go to a GPIO, none free).
- Keep C15 1 µF 25 V at IN, C17 10 µF + C1 100 µF at OUT. Schottky OUT→GND: optional per DS, not chosen.

## 4. X6 with the eFuse and/or a snubber (`calc/x6_snubber_r33.py`)

| Case (5.25 V step; ×1.048 for 5.5 V) | Peak at IN | Max rise / fall slope | vs TPS22918 (6 V) | vs TPS25947 (28 V, 100 / 10 V/µs) |
|---|---|---|---|---|
| No snubber | 8.59–9.94 V | 8.9 / –6.7 V/µs | **exceeds** | inside abs max; falling slope 67 % of its limit (×1.048 → 70 %) |
| Rs 1 Ω + Cs 4.7 µF | 5.27–6.40 V | 5.3 / –0.9 V/µs | **still exceeds in some cases** | large margin |
| Rs 0.5 Ω + 4.7 µF | 5.38–7.03 V | 3.9 / –0.3 | exceeds | margin |
| Rs 2.2 Ω + 4.7 µF | 6.06–7.23 V | 6.8 / –2.7 | exceeds | margin |

- **Snubber alone does not close X6 with the TPS22918.** eFuse alone survives by abs max; **eFuse + 1 Ω/4.7 µF snubber** gives margin on peak and slope.
- Snubber stress (CALC): energy per plug-in ≈ ½·Cs·V² ≈ 60–65 µJ; peak Rs power 10–23 W for < 1 µs; no steady dissipation. **Rs pulse rating UNKNOWN** until a resistor datasheet is read. Total input C 5.7 µF nominal (< 10 µF). Cs/C15 25 V vs ≤ 10.4 V peak: ≥ 2 × as the DS suggests.
- Model limits: lumped L/R/C, ASSUME cable L 0.45–2.2 µH, contact R 0.07 Ω, ceramic derating; contact bounce not modelled.

## 5. X3 with the eFuse and a cable rule (`calc/x3_budget_r33.py`, display 120 mA ASSUME)

| 4.75 V source, worst contacts | 0.5 m 24 AWG | 1 m 20 AWG | 1 m 24 AWG (excluded by rule) |
|---|---|---|---|
| TPS22918 + 2 A fuse (today) | –22 mV FAIL | –8 mV FAIL | –92 mV FAIL |
| TPS22918, no fuse | +17 mV | +31 mV | –52 mV FAIL |
| eFuse + 2 A fuse | +6 mV | +20 mV | –63 mV FAIL |
| **eFuse, no fuse** | **+44 mV** | **+58 mV** | –24 mV FAIL |

- XIAO regulator passes in every case (≥ +297 mV).
- **The only combination with a usable margin at 4.75 V is eFuse + no separate fuse + cable ≤ 0.5 m (or 1 m 20 AWG).** +44 mV rests on ASSUME contact resistance and the copper table; it is not a guarantee.
- A cable's wire gauge is rarely printed; "0.5 m, 3 A rated" is the checkable rule (3 A cables having thicker VBUS wires is ASSUME).
- **Fuse coordination:** a 2 A fuse sits inside the eFuse limit band (1.8–2.2 A), so they do not coordinate cleanly. Options: no fuse (eFuse limits + thermal shutdown; an input-side short before the eFuse is then up to the charger's OCP, UNKNOWN), or a fuse rated above 2.2 A (lower R, value UNKNOWN until a part is chosen) as a backup for eFuse failure.

## 6. What this does not fix
- X1 (PC back-feed): the eFuse's reverse blocking stops PC current reaching the **charger**, but not the board 5V (see ENGINEERING-STATUS §3).
- A1 (charger max ≤ 5.25 V) for PMS5003.
- Short between J1 and the eFuse: charger OCP only.
