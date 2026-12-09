# Battery-to-U4 path resistance and low-battery thresholds (round 7)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026.
- **Scope:** documentation only. No PCB, BOM or F1 change.
- **Source of all numbers:** `calc/aqs_v21_calc.py`, sections 5a–5c (output in `calc/calc-output-v2.1.txt`). Nothing here was measured; there are no TEST values.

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
| | **Total R_path** | **235** | **296** | **531** | | |

**Findings**

- The 237 mΩ used until now is close to the **low** bound. It is not conservative.
- Only 147 mΩ of the high bound is DS-backed (BQ FET 100 mΩ max + F1 47 mΩ cold). The rest is CALC or ASSUME.
- All BAT segments together are about 110 mm long. The net branches to TP1, R1 and C2, so the series path J3 → U4 is only about 24 mm of copper (0.3–0.8 mm wide) plus one via. The board copper is a small share of R_path.

## 3. BAT node and U4 margin per mode

Assumptions: VOUT 5.07 V (DS max), η 0.85 (ASSUME). ILIM 1.55 A is the DS minimum, specified **at VIN 3.6 V only**. It is assumed to hold below 3.6 V, which is **UNPROVEN**.

Each cell gives: I_in / BAT node / U4 margin.

| Mode | Cell | R low 235 mΩ | R nom 296 mΩ | R high 531 mΩ |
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

Recommendation (CALC; needs bench confirmation by a qualified person):

- Keep the D8 rule that forbids M2b (the OLED never full-on).
- Gate peak events on a light-load reading of at least **3.6 V**. This covers M2 even with the high R_path.
- Alternatively, sample VBAT_ADC during a known peak and use the D8 BAT-node limit of 3.2 V. That is above the 2.62 V needed for M2 and the 3.08 V needed for M2b.
- Keep the D8 BAT-node shutdown at 3.0 V.

These are operating limits, **not protection**:

- They do not limit current.
- They do not act if the firmware hangs.
- They do not replace the PCM, which is the only over-discharge protection, or the BQ24074 and F1, which are the over-current elements. **F1 is NOT COORDINATED.**
- **TPS610333 ILIM below VIN 3.6 V remains UNPROVEN.** U4 is not a battery-current cap.
