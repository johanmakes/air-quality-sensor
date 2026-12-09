# Battery-to-U4 path resistance, battery measurement and low-battery thresholds (rounds 7–9)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026.
- **Scope:** documentation only. No PCB, BOM or F1 change.
- **Source of all numbers:** `calc/aqs_v21_calc.py`, sections 5a–5e (output in `calc/calc-output-v2.1.txt`). Nothing here was measured; there are no TEST values.

## 1. Definitions (kept separate everywhere)

- **Cell voltage:** the loaded cell terminal voltage inside the pack, before the PCM. The cell's own internal resistance is not part of R_path; it is already inside this voltage.
- **BAT node:** the board net BAT. It is U4's VIN, and it is what VBAT_ADC measures (R1/R2 100 k 1 % divider).
- **BAT node = cell − I_in × R_path.** R_path includes the GND return.

## 2. Element breakdown (mΩ)

| # | Element | Low | Nom | High | Label | Source / condition |
|---|---|---|---|---|---|---|
| 1 | Pack PCM FETs + pack leads | 40 | 60 | 100 | ASSUME | #2011 PCM FET RDS(on) not published (UNKNOWN). An 8205-class dual N-FET is assumed. |
| 2 | #4755 BATT JST-PH, + and − contacts | 10 | 20 | 40 | ASSUME | JST PH contact resistance not read |
| 3 | BQ24074 BAT→OUT FET | 50 | 50 | 100 | DS → CALC | SLUS810K: VDO(BAT-OUT) 50 mV typ / 100 mV max at IOUT 1 A, VIN 0 V, VBAT > 3 V, TJ 0–125 °C. Divided by 1 A. DS gives no MIN. Below VBAT 3 V: UNKNOWN. Read from rev K; current rev N not re-read. |
| 4 | #4755 board copper, OUT and GND | 5 | 10 | 20 | ASSUME | Adafruit layout not extracted |
| 5 | Wires #4755 → J2, OUT and GND | 17 | 17 | 40 | CALC / ASSUME | 24 AWG at 84.2 mΩ/m × 2 × 10 cm. Lengths are ASSUME. High case: 26 AWG, 2 × 15 cm. |
| 6 | J2 header contacts, OUT and GND | 10 | 20 | 40 | ASSUME | 2.54 mm header/socket, not read |
| 7 | PCB copper J2.3 → F1 → J3 → U4 VIN | 31 | 31 | 40 | CAD → CALC | Shortest routed path: CHG_OUT 4.2, CHG_F 9.7, BAT J3.2→U4 16.5, BAT via 0.7. Assumes 1 oz copper at 25 °C. High = +30 % ASSUME (hot copper, plating tolerance). |
| 8 | J3 header contacts, to the switch and back | 10 | 20 | 40 | ASSUME | not read |
| 9 | Switch wires, 2 × 5 cm | 8 | 8 | 15 | CALC / ASSUME | 24 AWG; lengths ASSUME |
| 10 | NKK CWT12AAS1 contacts | 5 | 10 | 20 | MFR | NKK "Series CW Miniature Power Rockers": 20 mΩ max. The sheet does not say whether this is initial or after life. |
| 11 | F1 Littelfuse 0251002 | 47 | 47 | 71 | DS / ASSUME | 47.3 mΩ cold (DS). Hot resistance is not in the DS; +50 % ASSUME. |
| 12 | GND return: plane, via, #4755 GND | 2 | 3 | 5 | ASSUME | plane not extracted |
| | **Total R_path** | **235** | **296** | **531 (ASSUMED HIGH-CASE)** | | |

**Findings**

- **531 mΩ is an ASSUMED HIGH-CASE, not a proven worst case.** Most of its elements are ASSUME, so the true worst case could be higher or lower.

- The 237 mΩ used until now is close to the **low** bound. It is not conservative.
- Only 147 mΩ of the high bound is DS-backed (BQ FET 100 mΩ max + F1 47 mΩ cold). The rest is CALC or ASSUME.
- All BAT segments together are about 110 mm long. The net branches to TP1, R1 and C2, so the series path J3 → U4 is only about 24 mm of copper (0.3–0.8 mm wide) plus one via. The board copper is a small share of R_path.

## 3. BAT node and U4 margin per mode

Assumptions: VOUT 5.07 V (DS max), η 0.85 (ASSUME). ILIM 1.55 A is the DS minimum, specified **at VIN 3.6 V only**. It is assumed to hold below 3.6 V, which is **UNPROVEN**.

Each cell gives: I_in / BAT node / U4 margin.

| Mode | Cell | R low 235 mΩ | R nom 296 mΩ | R assumed high-case 531 mΩ |
|---|---|---|---|---|
| M1 | 3.0 V | 0.55 A / 2.87 V / +223 % | 0.56 A / 2.84 V / +219 % | 0.59 A / 2.69 V / +202 % |
| M1 | 3.7 V | 0.44 A / 3.60 V / +303 % | 0.44 A / 3.57 V / +300 % | 0.46 A / 3.46 V / +288 % |
| M2 | 3.0 V | 1.71 A / 2.60 V / +3 % | 1.80 A / 2.47 V / −2 % | collapse |
| M2 | 3.3 V | 1.51 A / 2.95 V / +17 % | 1.57 A / 2.84 V / +13 % | 1.97 A / 2.25 V / −11 % |
| M2 | 3.5 V | 1.40 A / 3.17 V / +26 % | 1.45 A / 3.07 V / +22 % | 1.72 A / 2.59 V / +3 % |
| M2 | 3.7 V | 1.31 A / 3.39 V / +35 % | 1.35 A / 3.30 V / +31 % | 1.54 A / 2.88 V / +15 % |
| M2b | 3.3 V | 1.83 A / 2.87 V / −3 % | 1.93 A / 2.73 V / −8 % | collapse |
| M2b | 3.5 V | 1.69 A / 3.10 V / +5 % | 1.77 A / 2.98 V / 0 % | 2.32 A / 2.27 V / −24 % |
| M2b | 3.7 V | 1.58 A / 3.33 V / +12 % | 1.63 A / 3.22 V / +8 % | 1.99 A / 2.64 V / −11 % |
| M2b | 4.2 V | 1.35 A / 3.88 V / +29 % | 1.39 A / 3.79 V / +27 % | 1.56 A / 3.37 V / +13 % |

- **Collapse:** V_cell² / (4·R_path) is less than the input power, so the path cannot supply the load and 5V falls. This is a brown-out, not an over-voltage.
- **Minimum BAT node for zero margin.** This value does not depend on R_path; it depends only on U4, η and the ILIM assumption.
  - M2: 2.52 V.
  - M2b: 2.97 V.
- **Cell voltage at that point** (R low / nom / high):

  | Mode | Cell voltage needed |
  |---|---|
  | M2 | 2.93 / 3.04 / 3.45 V |
  | M2b | 3.38 / 3.49 / 3.91 V |

- With the high R_path, **M2b is not supported at any cell voltage below about 3.9 V.** The D8 rule (OLED ≤ 30 % lit, so M2b never happens) therefore stays essential.

## 4. Resistance reductions that the evidence supports (not applied; PCB unchanged)

| Reduction | Evidence | Expected effect |
|---|---|---|
| Shorter and heavier wires #4755 → J2 and to the switch (22 AWG, ≤ 5 cm) | CALC from AWG tables | Saves up to about 35 mΩ in the high case |
| Solder the #4755 → board wires, or use a rated crimp housing instead of a 2.54 mm header/socket pair | Contact resistance of J2/J3 not read (ASSUME) | Saves up to about 80 mΩ in the high case |
| A second BAT via, or route BAT on top only | CAD: via ≈ 0.7 mΩ | Negligible for resistance. It helps only with the via's current density and single-point failure (SR-5). |
| Wider BAT/CHG copper | CAD: board total 31 mΩ | Small (< 15 mΩ) |
| Lower-RDS(on) path parts (the BQ24074 FET, the PCM) | DS max 100 mΩ for the BQ FET is fixed by the #4755 module | Not available without changing the module or the pack |
| Raising F1's rating to lower its resistance | an earlier review advised against it; coordination is unknown | **Not recommended** |

The largest unknowns are the PCM, the JST and the two header pairs. They should be identified (part numbers, DS) before any change is chosen.

## 5. Firmware low-battery thresholds: load management only

VBAT_ADC reads the **BAT node**, not the cell. Assumed error: ±50 mV after calibration, plus 2 % divider ratio (ASSUME). The threshold needed to keep margin ≥ 0 depends on when the reading is taken:

| When the reading is taken | M2 | M2b |
|---|---|---|
| During the peak (reads the BAT node directly) | ≥ 2.62 V | ≥ 3.08 V |
| At light load, so it reads about the cell voltage (R low / nom / high) | ≥ 3.04 / 3.15 / 3.57 V | ≥ 3.50 / 3.61 / 4.04 V |

Evaluation of the candidate thresholds of 3.4 V and 3.5 V, read at light load:

- They cover M2 for the low and nominal R_path, but **not** for the high R_path.
- They do **not** cover M2b for any R_path.

**Superseded by §6 (round 8).** The light-load column above wrongly treated the light-load reading as the cell voltage, and it used a smaller ADC error. §6 is the current model.

These are operating limits, **not protection**:

- They do not limit current.
- They do not act if the firmware hangs.
- They do not replace the PCM, which is the only over-discharge protection, or the BQ24074 and F1, which are the over-current elements. **F1 is NOT COORDINATED.**
- **TPS610333 ILIM below VIN 3.6 V remains UNPROVEN.** U4 is not a battery-current cap.

## 6. Battery measurement model behind the gate (round 8; calc §5d–5e)

### 6.1 Sense circuit (CAD)

```
BAT ──R1 100 k──┬── VBAT_ADC ──► XIAO D1 = GPIO2 = ADC1_CH1
                R2 100 k   C3 100 nF
                │           │
               GND         GND
```

| Item | Value | Label |
|---|---|---|
| R1, R2 | YAGEO MFR-25FBF52-100K, 1 % | BOM |
| R1, R2 TCR | not read; ±100 ppm/°C each | ASSUME |
| C3 | TDK FG18X7R1H104KNT06, X7R ±10 % | BOM |
| Ratio | 0.500 | CALC |
| Ratio error | ±1.0 % from two 1 % parts | CALC |
| TCR drift, ±20 °C | ±0.2 % | ASSUME |
| Filter τ = (R1‖R2)·C3 | 5.0 ms (4.5–5.5 ms) | CALC |
| Divider drain from BAT | about 21 µA at 4.2 V, continuous, also while the switch is on and the XIAO is off | CALC |

- **Where it measures:** the **BAT node** (U4 VIN), after the whole R_path drop. It does not measure the cell.
- **ADC channel:** ADC1, which can be read while Wi-Fi runs. ADC2 is shared with Wi-Fi (ESP-IDF docs).
- **Input range:** a 3.0–4.2 V BAT node gives 1.50–2.10 V at the pin. This needs ATTEN3 (`ADC_ATTEN_DB_12`, 0–3100 mV); ATTEN2 ends at 1.6–1.75 V.

### 6.2 ADC accuracy (Espressif)

- **DS (round 9, chip datasheet):** ESP32-S3 Series Datasheet v2.2, Table 5-6 "ADC Calibration Results". Total error **after hardware and software calibration**, ATTEN3 (0–2900 mV): **±50 mV**. The same values appear in ESP32-S3-PICO-1 v1.1 Table 3-6. Table 5-6 states no temperature, supply or Wi-Fi conditions.
- **Do the conditions apply to our circuit?**

  | Condition | Our circuit | Applies? |
  |---|---|---|
  | ATTEN3, input inside 0–2900 mV | 1.5–2.1 V at the pin | Yes (CAD/CALC) |
  | "After hardware and software calibration" | Only if firmware uses the ESP-IDF curve-fitting calibration and the eFuse data is present | Firmware requirement |
  | 100 nF on the pin, DC input (Table 5-5) | C3 100 nF; a slow-moving DC signal | Yes |
  | 25 °C, Wi-Fi off (Table 5-5 INL/DNL) | 0–45 °C, Wi-Fi on | **No.** The out-of-condition error is UNKNOWN. This is why the ±25 mV ASSUME term stays. |
  | Source impedance | 50 kΩ Thevenin, buffered by 100 nF | Not stated in the DS. ASSUME OK because of C3; unverified. |
- **DS:** Table 3-5 gives DNL ±4 LSB and INL ±8 LSB at 25 °C, Wi-Fi off, with 100 nF on the pin.
- **UNKNOWN:** error over 0–45 °C, over supply and with Wi-Fi on. ASSUME an extra ±25 mV at the pin until it is measured.
- **ESP-IDF:** the chip reference varies 1000–1200 mV, so the eFuse curve-fitting calibration must be used. Espressif suggests a 100 nF bypass (C3 already does this) and multisampling.

### 6.3 Worst-case error at the BAT node (linear sum, not RSS)

| Term | at 3.6 V | Label |
|---|---|---|
| ADC ±50 mV × 2 | ±100 mV | DS/CALC |
| Divider ratio + TCR | ±43 mV | CALC/ASSUME |
| Pin leakage × 50 k | ±5 mV | ASSUME |
| **Subtotal** | **±148 mV** | |
| Temperature, supply, Wi-Fi | ±50 mV | ASSUME |
| **Total used** | **±198 mV (PROVISIONAL ESTIMATE)** | |

**±198 mV is a provisional estimate**, kept as a linear sum. A bench calibration alone is not a reason to switch to RSS. A one-point calibration could later shrink the terms themselves, but only once it has been done and documented.

### 6.4 Conservative threshold

A light-load reading is **not** the cell voltage. In the M1 baseline, reading = cell − I_M1·R_path. M2 must be supported whenever the measured reading is at or above the gate. The required gate is therefore reading(M1, at the cell M2 needs) + error:

| R_path | Cell M2 needs | M1 reading at that cell | Gate needed |
|---|---|---|---|
| 235 mΩ | 2.93 V | 2.80 V | 3.00 V |
| 296 mΩ | 3.04 V | 2.88 V | 3.08 V |
| 531 mΩ (assumed high-case) | 3.45 V | 3.19 V | 3.39 V |

- **Gate = 3.6 V** on a reading taken in the M1 baseline state, with 0.1 V hysteresis (re-enable at 3.7 V). This leaves about 0.2 V above the 3.39 V requirement.
- **If the load at the time of the sample is lighter or unknown**, the reading is close to the cell voltage, and the gate must be **≥ 3.65 V → use 3.7 V**. Firmware must fix the load state when it samples.
- **M2b** stays forbidden at any reading (OLED rule).

### 6.5 Sampling delay, filtering, firmware response, load transients

How much of a BAT-node drop the filtered reading shows (τ 5 ms), by step duration:

| Step duration | Shown |
|---|---|
| 0.5 ms | 9.5 % |
| 1 ms | 18 % |
| 5 ms | 63 % |
| 25 ms | 99 % |

- Wi-Fi TX bursts (ASSUME sub-ms to a few ms) are mostly hidden by the filter. **The D8 "sample during a peak, 3.2 V" rule is therefore not reliable for TX.** It applies only to steps longer than about 25 ms, such as the PMS fan start, whose duration is UNKNOWN.
- The gate must be a **pre-check** before a peak event is enabled.
- **Proposed firmware model:**
  - Sample every 1 s, averaging 16 samples, at least 25 ms after any load change, in the M1 baseline state.
  - Check the gate before Wi-Fi TX, LED white, the buzzer or the PMS start.
  - Below the gate, turn Wi-Fi off; do not just skip a send.
  - The cell voltage changes over minutes, so a 1 s period adds no meaningful error. The response to a crossing takes ≤ 1 s plus one task cycle.
- **Failure modes:**
  - Firmware hang: no gate at all.
  - R1 open: the pin reads about 0 V, which is fail-safe if firmware treats a reading below 2.5 V as "sensor fault, M1 only".
  - **R2 open:** the pin is pulled toward BAT through 100 k and clamped, so it reads **high**. *(Superseded by M20-R2-OPEN-ANALYSIS.md: the reading saturates (computed ≥ 5 V, impossible) and is detected by firmware check A; detection, not protection. Drift is the residual. M-20 OPEN.)*
  - ADC calibration eFuse missing: the calibration API returns not-supported. Firmware must then disable peak events.

### 6.6 Open-R2 failure and a second, independent divider (study only, NOT implemented)

**Failure.** If R2 opens, VBAT_ADC is pulled toward BAT through R1 and clamped at the pin. The reading goes high, so the gate always passes. This is a credible dangerous failure (agreed in review). *(Superseded: see M20-R2-OPEN-ANALYSIS.md; saturated reading detected by check A.)*

**Option: a second divider on a separate ADC1 pin**, with firmware comparing the two readings. Two pins on the same divider would not help.

**Free ADC1 pin (CAD):** none.
- All 11 XIAO header pins are used.
- ADC1 is GPIO1–GPIO10. Our map: GPIO1 MICS_ADC, GPIO2 VBAT_ADC, GPIO3 BTN, GPIO4 MICS_HEAT_OFF, GPIO5/6 I2C, GPIO7 PMS_SET, GPIO8 BUZ, GPIO9 LED.
- The XIAO's back pads (JTAG GPIO39–42) are not ADC pins (ASSUME from the Seeed pinout; not re-read).
- A second divider therefore needs a pin reassignment or an external converter.

| Route | What it needs | New failure modes |
|---|---|---|
| A. Move BTN (GPIO3) or PMS_SET (GPIO7) to a JTAG back pad and use the freed ADC1 pin | Wire to a back pad of a socketed XIAO; CAD change | GPIO3 is a strapping pin (JTAG source; ignored by default eFuse, ASSUME), so a divider on it must not upset boot. A back-pad wire is fragile. Both readings use the **same ADC and reference**, so a reference or calibration error is common-mode and is **not** caught. |
| B. An external I2C ADC or fuel gauge on the existing I2C bus (part not chosen) | New part with a DS, CAD change | An I2C bus fault removes both the display and the second reading; the part has its own error budget; it adds quiescent current. It is independent of the ESP32 ADC reference. |

**Common to both routes:**
- Extra drain of about 21 µA for each 200 kΩ divider (CALC).
- Firmware needs comparison logic. If the readings differ by more than the combined error (about 0.4 V), it should treat that as a fault and allow M1 only. A single open in **either** divider is then detected unless both fail the same way.
- A different ratio on the second divider (for example 1:3) makes the fault patterns distinguishable.
- It is still firmware: no gate during a hang. It is not protection.

**Status:** register item M-20. No CAD change until a route is chosen and its new failure modes are reviewed.

### 6.7 What it cannot do

The gate is **load management only**:
- It does not limit current.
- It does not act on a fault or during a firmware hang.
- It does not replace the PCM (over-discharge) or the BQ24074 and F1 (over-current). **F1 is NOT COORDINATED.**
- **TPS610333 ILIM below VIN 3.6 V remains UNPROVEN.**

## 7. Soldered #4755 → board wires instead of the J2 header pair (conditionally agreed, NOT implemented)

This change is agreed in principle, but only once the following are written down and the case drawing and the electrical drawing agree. Until then the CAD and BOM stay as they are.

| Condition | Status |
|---|---|
| Wire gauge and length for OUT and GND (for example 22 AWG, ≤ 5 cm), with insulation rating and colour (red OUT, black GND) | OPEN: to be fixed in a wiring drawing |
| Connection points: #4755 OUT/GND pads → J2.3 (CHG_OUT) and J2.2/J2.4 (GND), soldered into the J2 holes with no header | OPEN |
| Polarity check (future design only; no power-up of v2.1 is planned or approved) | OPEN |
| Strain relief: wire tie or adhesive anchor on both boards, so no flexing at the solder joints; mechanical drawing of the case bay | OPEN: needs the case v3.3 bay for the #4755 |
| No fuse or protection element bypassed: F1 stays in series at CHG_OUT → CHG_F, and the pack still plugs into the #4755 JST behind its PCM | Holds in the current CAD (CAD) |
| Saving about 80 mΩ in the high case | ASSUME (header contact resistance not read) |
