# M-20: battery-sense R2 open — analysis

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP.** Analysis and documents only: no PCB, schematic, BOM, firmware or case change. **P1b (FB-open over-voltage) and P6 (no charge-temperature sensing) remain UNRESOLVED.**

**Files consulted:**
- `/home/user/aqs21/scripts/design.py` (R1, R2, C3, U1 pin map; CAD)
- `kicad/aqs.kicad_pcb` (nets; CAD)
- `UPDATED-BOM.csv` (R1/R2 YAGEO MFR-25FBF52-100K 1 %; C3 TDK FG18X7R1H104KNT06)
- `PATH-RESISTANCE.md` §6
- `calc/aqs_v21_calc.py` §5d–5e
- ESP32-S3 Series Datasheet v2.2, Tables 5-1, 5-4, 5-6 (DS, S25)
- BQ24074 VO(REG) values as already cited in the candidate (DS, SLUS810)

## 1. Circuit (CAD)

```
BAT ──R1 100k──┬── VBAT_ADC ── XIAO D1 = GPIO2 (ADC1_CH1)
               ├── R2 100k ── GND
               └── C3 100 nF ── GND
```

- **BAT** is the node after the switch. It comes from BQ24074 OUT, so its maximum is the battery voltage (≤ 4.2 V) on battery, and VO(REG) **4.3 / 4.4 / 4.5 V** with USB in (DS). It is **not** limited to 4.2 V.
- **GPIO2 path inside the XIAO:** a direct pad connection is ASSUMEd. The Seeed schematic was not read (UNKNOWN).

## 2. What happens when R2 opens

| Quantity | Value | Label |
|---|---|---|
| DC pin voltage with no clamp | equals BAT (no divider): 3.0–4.5 V | CALC |
| ESP32-S3 input limit | VIH max = VDD + 0.3 V = 3.6 V at 3.3 V (Table 5-4). There is no separate I/O abs-max row, no injection-current rating and no statement about pad ESD diodes in the excerpt read. | DS / UNKNOWN |
| Above about 3.6 V | The pin is outside its rated range. If a pad diode to VDD conducts, the current is ≤ (4.5 − 3.3)/100 k = **12 µA** (upper bound, Vf ignored). **Review: this CALC does NOT show the pin tolerates the fault.** There is no injection rating, so GPIO2 survival is **UNRESOLVED**, not acceptable. | CALC / UNRESOLVED |
| ADC reading | ATTEN3 full scale is about 3.1 V (effective range 0–2900 mV calibrated). With the pin at ≥ 3.0 V, the raw value is at or near **full scale (saturated)**. | DS / CALC |
| Firmware's computed BAT | raw × 2 ≈ **≥ 6.0 V**, while the physical maximum is 4.5 V. **Out of range.** | CALC |
| BAT 2.5–3.0 V (deep discharge) | computed 5.0–6.0 V: still out of range | CALC |

**Main result:** an **open R2 does not produce a plausible high reading. It produces an impossible one** (≥ 5 V computed for any BAT ≥ 2.5 V). A range check therefore detects it.

**Also note:** with the XIAO unpowered (for example a U4 fault) while BAT is present, the divider back-feeds the pin even when intact: ≤ 2.25 V through a 50 k Thevenin source, ≤ 45 µA (CALC; ≤ 4.5 V/100 k with R2 open). The back-power effect is UNKNOWN.

## 3. Failure modes of the sense path

| Fault | Reading | Range check catches it? |
|---|---|---|
| R2 open | saturated, computed ≥ 5 V | **Yes** |
| R1 short | pin = BAT, saturated | **Yes** |
| R1 open, R2 short, C3 short | about 0 V | **Yes** (reading < 2.5 V → sensor fault) |
| C3 open | noisier; mean value unchanged | No (minor; averaging covers it) |
| **R2 drifts high** (e.g. +50 % from a crack or corrosion) | reads **20 % high**: a 3.0 V BAT reads 3.6 V, which is plausible | **No — residual** |
| R1 drifts low | reads high, plausible | **No — residual** |
| ADC reference/calibration error, eFuse missing | common-mode error | Partly (missing eFuse is detectable by the API) |
| Firmware hang | no gate | No |

Metal-film resistors are assumed to fail mostly open (ASSUME; not from the YAGEO DS). The dominant mode is therefore covered by a range check, and the residual is drift.

## 4. Detection options

**Independence key:** "Independent" means it does not share R1/R2, the GPIO2 pad or the ESP32 ADC reference.

| # | Option | Hardware change | Independent? | Catches | Limits / new failure modes |
|---|---|---|---|---|---|
| A | **Range/saturation check:** raw ≥ about 3900 counts, or computed BAT > 4.6 V, or < 2.5 V → sensor fault → M1 only, Wi-Fi peaks off, warning on the screen | none (firmware) | **No** (same ADC). It works because the fault creates an impossible value. | opens and shorts | Misses drift. Depends on firmware being correct. |
| B | **Load-step plausibility:** at a known load step (PMS start), BAT should dip by I·R_path (about 50–250 mV); a frozen reading fails | none | No | stuck readings | Weak: drift still dips; needs a known load; R_path is uncertain |
| C | **Trend check:** BAT should fall slowly on battery and rise when charging | none | No | some stuck faults | Needs charge state. #4755 CHG/PGOOD are **not wired** to the XIAO (all pins used; CAD), so cross-checking them needs a hardware change. |
| D | Cross-check with #4755 PGOOD/CHG | one GPIO plus wiring | Partly (separate signal) | "reading says low while USB is in and charging" | No free GPIO (M-20). Only a coarse check. |
| E | Second divider on another ADC1 pin | pin reassignment | **No**: same ADC/reference; different resistors | R2 drift (compare the two) | No free pin; GPIO3 is a strapping pin; 21 µA more drain |
| F | **External I²C ADC or fuel gauge** (part to be chosen; e.g. a battery fuel-gauge IC; DS needed) | new part on the existing I²C bus | **Yes**: own reference and own input | drift, ADC reference error | I²C bus fault takes out both the screen and the gauge; new part errors; quiescent drain; the cell is behind the BQ24074 FET, so placement must be defined |
| G | Hardware window comparator gating peak loads | comparator, reference, a gate | Yes | everything, without firmware | Large change; the gate would have to switch peak loads; overkill for a load-management function |

**Truly independent:** F, and G if built. **Share a failure point:** A–C (same ADC and divider), D (same firmware), E (same ADC).

## 5. Severity in context

- M-20 affects the **load-management gate only**. If it fails undetected, the firmware allows peak events at a low BAT node.
- The result is 5V sag, brown-out and resets: a **functional/reliability** problem.
- **Cell over-discharge protection is the PCM**, which does not depend on this divider. PCM thresholds are UNKNOWN (M-7).
- So M-20 does not remove a safety layer, given that the PCM works as assumed.

## 6. Recommendation

1. **Keep M-20 as a documented residual risk for the prototype**, but **make option A a firmware requirement** (raw-saturation, > 4.6 V and < 2.5 V → sensor fault → M1 only). This catches the dominant failure modes (open/short). The residual is narrowed to **drift** and firmware failure.
2. **Make an independent battery measurement (option F) a requirement for the next board revision (v2.2+)**, with a part selected from its datasheet. Until then, a supervised bench check of the VBAT reading against a meter at first power-up (by a qualified person) is listed as validation V-item.
3. Do not reshuffle pins now (as agreed earlier).

## 7. Review decisions

- Check A is **mandatory in firmware**. It must fail safe (M1 only, no peaks) on any invalid, saturated or out-of-range reading. It is **fault detection, not protection**.
- Option F (an independent measurement with its own path and failure analysis) goes on the **v2.2 requirements list**.
- The GPIO2 electrical stress question under R2-open is **UNRESOLVED**.
- **M-20 stays OPEN.**
