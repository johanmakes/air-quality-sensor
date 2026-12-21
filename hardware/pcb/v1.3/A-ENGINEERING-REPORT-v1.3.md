# A. Final engineering report: AQS carrier PCB v1.3 (corrected revision)

**No physical prototype has been built, powered or tested. Nothing in this report is a hardware result. Passing DRC and the other CAD checks does not make the design safe.**

Date: Dec 8, 2026. Revision folder: `pcb/AQS_v1.3_CORRECTED/`. The original v1.2 folder `pcb/v1.2/` was **not modified** (all 24 files re-hashed after publishing: see `BACKUP-v1.2/`).

## Evidence labels

| Label | Meaning |
|---|---|
| **CAD** | Read from the v1.3 KiCad files or the Gerbers exported from them |
| **DS** | Manufacturer datasheet text, under its printed conditions (source named) |
| **MFR** | Manufacturer product page or guide (not a datasheet) |
| **CALC** | Arithmetic shown here; inputs labelled |
| **ASSUME** | Stated engineering assumption, not guaranteed |
| **EXTRAP** | Beyond or between datasheet points |
| **NOT VERIFIED** | Not checked, or could not be checked |

Verification types, as you asked: CAD-verified, datasheet-verified, calculation-verified, manufacturer-verified, mechanically verified, assembly-preview verified, physically tested, not verified. **In this revision nothing is mechanically verified, assembly-preview verified or physically tested.**

---

## 1. What was done

1. **Inventory and backup.** All 24 files in `pcb/v1.2/` hashed with SHA-256 before any work (`BACKUP-v1.2/v1.2-sha256-before.txt`); a copy of the v1.2 source zip is kept in `BACKUP-v1.2/`. Work was done in a separate copy of the generator project; v1.2 was never opened for writing.
2. **Audit** of the v1.2 design against your sections 4–9, using the earlier REV3/REV3.1/pre-manufacturing findings as leads, not as conclusions.
3. **Corrections** (full list in `B-CHANGE-LOG-v1.3.md`):
   - **D3, P6KE7.5A TVS on 5V_RAW** and **F1, 2 A very fast fuse after the TP4056 module**: bounds the MT3608 open-feedback fault, which v1.2 left unbounded.
   - **PWR_FLAGs** on GND, 5V, XIAO_5V; J8.6 made an explicit no-connect: removes the expected ERC warnings.
   - Silk, schematic sheet size, version marks and documentation errors.
4. **Regenerated** schematic, PCB (re-routed), Gerbers, drills, STEP, renders, BOM, assembly files.
5. **Validated** with DRC, schematic-vs-PCB, Gerber/drill, BOM and CPL checks (`F-validation/`).

---

## 2. Battery, charging and reverse polarity (your §4)

**Power path [CAD]:** LiPo → J1 → Q2 (P-FET, plus line) / Q5 (N-FET, minus line) / Q6 interlock → TP4056 module B+/B− (J2.1/J2.2) → module OUT+ (J2.3) → **F1 (new)** → J3 switch → BAT → MT3608 module (J4) → 5V_RAW → **D3 clamp (new)** → Q3 cut-off → 5V → loads; 5V → D1 → XIAO 5V pin → XIAO 3V3 regulator → 3V3 loads. GND = module OUT− (J2.4) only.

| Item | Finding | Label |
|---|---|---|
| Reverse battery at J1, no USB | Q2 and Q5 stay off (gate bias wrong way); Q6 off; the battery is isolated. Bound ≤ 1.2 µA at 25 °C | CAD + DS + CALC (REV3) |
| Reverse battery at J1, USB connected | Q2 held off by R24 + Q6; no guaranteed bound above 25 °C (≈ 250 µA conditional). **Device runs normally from USB, so the fault can go unnoticed.** Rule: after any battery change, confirm it runs on battery alone first | CALC + ASSUME |
| B+/B− swapped at J2 | **Not protected.** Q2/Q5 turn on and the module sees a reversed cell | CAD (REV3.1 §1.4) |
| Unswitched drain (R24/Q6 path bypasses the switch and module) | 32 / 37 / 42 µA at 3.2 / 3.7 / 4.2 V with R24 = 100 kΩ. It flows even with the switch off. The module's own drain and the cell's self-discharge come on top (NOT VERIFIED). Unplug the battery for storage | CALC |
| Over-current after the module | **v1.3: F1 2 A.** Before v1.3: none on the board | CAD + DS |
| Charging | TP4056 module unidentified; with the device on, the charger sees load current and may never terminate (ASSUME). Charge only supervised until measured | NOT VERIFIED |
| Over-discharge | Depends on the module's protection IC (NOT VERIFIED) and a firmware 3.2 V shutdown (not written). Battery ADC exists: BAT/2 on XIAO D1 (R1/R2 100k/100k) | CAD |

**R24 stays 100 kΩ** (no change; your card is still open). 47 kΩ would roughly double the unswitched drain (68–89 µA) for a gate-bias benefit that matters only in a hot, reversed-battery-plus-USB case.

---

## 3. Boost converter and the open-feedback fault (your §5)

### 3.1 v1.2 behaviour (the problem)

MT3608: SW pin absolute maximum 30 V; switch current limit 4 A at VIN 5 V, 50 % duty (single value); max duty 90 %; FB 0.588–0.612 V; "under-voltage lockout, current limiting, and thermal overload protection"; **no output over-voltage protection** [DS, Aerosemi MT3608 Rev1.0]. If the module's trimmer wiper lifts, FB falls and the output rises with nothing to stop it. REV3.1 showed the cut-off then **fails toward ON**: above ~40–47 V, Q3 or R20 can fail, R22 turns Q3 fully on, and the high voltage reaches the 5 V loads and C1 (16 V).

### 3.2 v1.3 fix: D3 clamp + F1 fuse

**D3 = Littelfuse P6KE7.5A** [DS, Littelfuse P6KE text via distributor mirror]: stand-off VR 6.4 V, IR ≤ 500 µA at 6.4 V; VBR ≥ 7.13 V at 10 mA; VC 11.3 V at IPP 53 A (10/1000 µs); 600 W peak; 5.0 W steady state on an infinite heat sink at TL 75 °C; TJ −55 to 175 °C.

**F1 = Littelfuse 0251002.MXL** [DS, Littelfuse 251/253 datasheet rev. 09/26/24]: 2 A, 125 V, 300 A DC interrupting; 100 % ≥ 4 h; 200 % ≤ 1 s; 275 % ≤ 300 ms; 400 % ≤ 30 ms; 1000 % ≤ 4 ms; nominal melting I²t 0.405 A²s; cold resistance 0.0473 Ω.

**Normal operation [CALC]:**
- 5V_RAW = 5.0 V is 1.4 V below D3's stand-off: D3 does not conduct. Leakage ≤ 500 µA (the 6.4 V bound; ASSUME lower at 5.0 V) → ≤ 2.5 mW, only while switched on.
- The cut-off trips at ≤ 5.41 V, below D3's 7.13 V minimum breakdown, so D3 never interferes with the cut-off.
- F1 at 0.64 A average / 1.5 A worst-case peak (ASSUME, REV3.1 load budget) = 32 % / 75 % of rating. Drop 30 mV / 71 mV; loss 19 mW / 106 mW.
- Switch-on inrush into C2 (100 µF): with ~0.3 Ω loop resistance (ASSUME) the peak is ~14 A for τ ≈ 30 µs, I²t ≈ 0.003 A²s = 0.7 % of F1's 0.405 A²s. F1 does not open.

**Feedback-open fault [CALC + ASSUME, never to be tested deliberately]:**
1. 5V_RAW rises. At 5.20–5.41 V the cut-off trips; Q3 disconnects the 5 V loads (as in v1.2).
2. At ≥ 7.13 V D3 starts to conduct and holds 5V_RAW at about 7–11 V. Every part on 5V_RAW stays inside its ratings: Q3 VDS 40 V and VGS ±20 V, U3 37 V, Q4 40 V, R20 ≤ 0.03 W, MT3608 SW ≈ 12 V < 30 V. **So the cut-off can no longer be driven into its fails-on state by over-voltage.** Even if the cut-off had failed, the 5 V rail would see ≤ ~11 V instead of 30–47 V (C1 16 V not exceeded; the 5 V loads would still be over-stressed).
3. The boost, limited by its ~4 A switch current, pushes roughly 8–13 W into D3. That exceeds D3's 5 W steady-state rating.
4. Then either the battery current exceeds 4 A and F1 opens within 1 s, or D3 overheats and, as TVS diodes usually do (ASSUME), fails short; the boost's inductor and diode then short the battery through F1 and F1 opens in ≤ 4 ms (≥ 1000 %).

**What is not guaranteed** (see G, R7–R9): F1's opening time between 2 A and 4 A is not specified; D3 could fail open (then v1.2 behaviour returns); D3 can get hot for seconds. **This bounds the fault on paper; it has not been tested and must not be tested deliberately.**

### 3.3 Other boost points

- Set the module to 5.0 V on a current-limited bench supply before wiring; lock the trimmer with glue or nail varnish.
- The module's own output capacitor and diode ratings are unknown (NOT VERIFIED); with D3, they see ≤ ~11 V instead of up to 30 V.
- A boost module or IC with built-in output over-voltage protection would be a cleaner v2 path; not needed for a supervised prototype after D3 + F1.

---

## 4. MOSFETs (your §6)

| Ref | Part | Role | Ratings used | Pin order G-S-D on SOT-23 | Label |
|---|---|---|---|---|---|
| Q2 | AO3401A (LCSC C15127) | Reverse battery, plus line | −30 V, TJ ≤ 150 °C, Rds(on) 75 mΩ max at 125 °C | Footprint pads 1 G, 2 S, 3 D | Ratings DS (text); **pin drawing NOT VERIFIED** |
| Q5 | AO3400A (C20917) | Reverse battery, minus line | 30 V; 26.5 → 38 mΩ (25 → 125 °C, 10 V) | same | Ratings DS (REV3); **pin drawing NOT VERIFIED** |
| Q6 | BSS138LT1G (C82045) | Interlock for Q2 | 50 V; Vth ≥ 0.8 V | Case 318 Style 21: 1 G, 2 S, 3 D | **DS-verified (onsemi text)** |
| Q3 | Si2319CDS-T1-GE3 (C146287) | 5 V cut-off switch | −40 V, ±20 V gate, < 108 mΩ at −4.5 V | same | Ratings DS (REV3); **pin drawing NOT VERIFIED** |

Q3 gate drive at 5.0 V: VGS = 0.215 − 5.0 = −4.785 V (R22/R23 divider from OVP_REF ≈ 2.36 V) [CALC], so it is used at its −4.5 V Rds(on) row.

Thermal [CALC on DS + ASSUME, REV3.1 method; copper re-measured in v1.3: Q2/Q5 nets 6.9–14.8 mm² of track, Q3 5V 90 mm² / 5V_RAW 35 mm²]:
- Q2 at 0.64 A average: TJ 34–60 °C. Q3 at 0.65 A: 12–26 °C rise. Planning-safe.
- **Q2 at a sustained 1.5 A: 88 °C to beyond 150 °C — undecided; needs measurement.** Short peaks heat much less (ASSUME).

---

## 5. Over-voltage cut-off calculations (your §7)

Circuit [CAD]: R18 11.3 kΩ 1 % (5V_RAW–REF), R19 10.2 kΩ 1 % (REF–GND), R23 1 MΩ (gate–REF), R22 100 kΩ (gate–GND), U3 TL431B (Vref 2.495 V ±0.5 % at 25 °C, Iref 2 µA typ / 4 µA max [DS, TI, from earlier reviews]), Q4 2N3906, R20 3.3 kΩ, R21 10 kΩ, C8 1 nF.

**Trip (Q3 on, gate ≈ 0 V):** R23 + R22 = 1.1 MΩ from REF to GND, in parallel with R19: R_low = 10.2k ∥ 1.1M = 10.106 kΩ.
V_trip = Vref × (1 + R18 / R_low) + Iref × R18 = 2.495 × (1 + 11.3 / 10.106) + Iref × 11.3k
= 2.495 × 2.1181 + Iref × 11.3k = **5.285 V (Iref = 0), 5.307 V (Iref = 2 µA typical)**.

**Release (tripped, gate ≈ 5V_RAW):** R23 now from 5V_RAW to REF, in parallel with R18: R_high = 11.3k ∥ 1M = 11.174 kΩ.
V_release = 2.495 × (1 + 11.174 / 10.2) + Iref × 11.174k = **5.228 V (Iref = 0), 5.251 V (typical)**.

**Hysteresis:** 55–58 mV.

**Tolerance sweep** (Vref 2.483 / 2.495 / 2.507 V, each resistor ±1 %, Iref 0 / 2 / 4 µA, all 243 corners) [CALC]:
- Trip **5.205 – 5.412 V**
- Release **5.149 – 5.354 V**
- Hysteresis 0.055 – 0.058 V

This uses 25 °C reference limits. TL431B drift over 0–70 °C adds roughly ±0.04 V (EXTRAP, NOT VERIFIED). With the boost at 5.0 V, the lowest trip has 0.205 V (4.1 %) margin for ripple, load steps and trimmer drift.

**Margin to D3:** highest trip 5.41 V < D3 VR 6.4 V < VBR min 7.13 V [CALC + DS]. The two functions do not overlap.

**Cut-off weaknesses that remain:** fails toward ON if U3, R20 or Q4 opens (now no longer forced by over-voltage, but a random part failure is still possible); WS2812B's 5.3 V absolute-maximum (one Worldsemi copy) is below the 5.41 V worst-case trip.

---

## 6. XIAO power and sensors (your §8)

**XIAO ESP32-S3 [CAD + MFR]:** fed 5V → D1 (1N5817) → XIAO 5V pin. Seeed: the 5V pin is VBUS; feeding it needs a diode, which D1 provides. With USB-C plugged into the XIAO for programming, D1 blocks USB from back-feeding the board's 5 V rail. The XIAO's 3V3 pin is an output and powers the OLED, the BME680 and the I2C pull-ups; the regulator's current rating was not checked (NOT VERIFIED).

| Sensor | Connector [CAD] | Finding | Decision |
|---|---|---|---|
| MiCS5524 (Adafruit #3199) | J5: 5V, GND, AO, EN | Signals match the breakout (MFR). Physical order UNVERIFIED. EN is driven at 5 V by U2 (heater off = high; R5 pull-up keeps it off at boot). AO is halved by R3/R4 for the ESP32 ADC | **No redesign.** Documented rule: plug in only if the printed order is 5V-GND-AO-EN; otherwise 4 wires by name (D) |
| BME680 | J10: 3V3, GND, P3, P4, SDO, CS, with JP3/JP4 selecting SCL/SDA | No 6-pin board verified to plug in. Adafruit #3660 (7 pins) wired with 4 wires works with the board as is (MFR) | **No redesign**: changing J10 to fit one specific board changes connector compatibility and would need your approval. The 4-wire arrangement is documented, unambiguous, and needs no copper change (D) |
| PMS5003 | J8: 5V GND SET RX TX (RST nc) | Adapter order confirmed by search in v1; check your adapter | J8.6 now an explicit no-connect |
| OLED SSD1309 | J9: GND 3V3 SCL SDA RES DC(GND) CS(GND) | Wire by name | — |

**Sensor heat [CAD + ASSUME]:** the BME680 sits in the bottom-right corner, cut off by two milled slots with a 4 mm bridge; the MiCS heater (~25–35 mA at 5 V, MFR) is ~45 mm away at the top-right; the XIAO, MT3608 and TP4056 are the main heat sources. The temperature/humidity offset is unknown and must be measured against a reference.

---

## 7. PCB layout and manufacturing (your §9)

- 90 × 70 mm, 2 layers, 1.6 mm; GND pours on both layers; power nets 0.6 mm; signals 0.3 mm; vias 0.8/0.4 mm [CAD].
- New parts: **F1** at (114.0, 153.8), horizontal, between J3 and J2. **D3** at (123.5, 138.5), horizontal, below the board title. Both lie flat (~3.4–3.6 mm high, ASSUME), under the 10.2 mm screen clearance.
- No v1.2 footprint moved; re-routed by Freerouting; DRC 0 [CAD].
- Gerbers, drills, BOM, CPL: `E-manufacturing/`. JLC assembly content unchanged from v1.2 (7 SMD parts). JLC preview, DFM and stock **NOT VERIFIED**.

Full validation: `F-validation/VALIDATION-REPORT-v1.3.md`. Connectors: `D-CONNECTOR-PINOUTS-v1.3.md`. BOM: `C-BOM-v1.3.csv`.

---

## 8. Change verification (v1.3 vs v1.2) [CAD]

- Footprints: same position, rotation, footprint and side for every v1.2 part; added F1, D3.
- Pad nets changed: F1.1 TP_OUTP, F1.2 TP_OUTF, D3.1 5V_RAW, D3.2 GND (new); J3.1 TP_OUTP → TP_OUTF; J8.6 PMS_RESET → no-connect. Nothing else.
- Schematic vs PCB: 177 pins, 0 differences. Gerbers: 177 + 151 pads, 166 holes, all match.

---

## 9. Supervised prototype evaluation plan (no dangerous fault tests)

**Who and where:** a teacher or other qualified adult present for every powered step; non-flammable bench; safety glasses; an **isolated, current-limited bench supply**; a multimeter with a µA range; a fine thermocouple. **No LiPo until steps 1–6 pass.** Never test with a reversed LiPo, an opened feedback, a short, or deliberate heating. **Do not use this plan to "prove" the fault protection: D3 and F1 are not to be exercised on purpose.**

1. **Unpowered inspection:** part markings, orientation (D1, D2, D3, C1, C2, U2, U3, Q1, Q4), bridges, the meter checks in D. Read the TP4056 module's IC markings; continuity B+↔OUT+ and B−↔OUT− on the loose module.
2. **Module checks on the bench supply (module alone, not on the board):** MT3608 set to 5.0 V at 3.7 V input, current limit ~300 mA, trimmer locked. TP4056 module: slowly lower a bench supply on B+/B− (current limit 100 mA) and note where OUT+ switches off; stop at 2.0 V.
3. **Board, no modules, no XIAO:** bench supply 5.0 V, limit 100 mA, into J4.3 (5V_RAW) / J4.4 (GND). Current should be a few mA. Check 5.0 V on the 5V rail (Q3 drain side, J6.1) and on the XIAO_5V side of D1 (slightly below 5 V). Do not raise the supply above 5.0 V: following your rule, no over-voltage test is included, so the cut-off trip point stays a calculation (§5) until you and your teacher decide otherwise.
4. **Reverse-battery screening** (bench supply, limit 10 mA, at J1, modules unplugged): reversed at 2.5, 3.7 and 4.2 V; ≤ 5 µA. Repeat with the TP4056 module wired and an isolated USB source: ≤ 20 µA and |VGS(Q2)| < 0.1 V. Never with a LiPo.
5. **Board + modules on the bench supply at J1** (correct polarity, 3.7 V, limit 1 A): switch on, check BAT, 5V_RAW ≈ 5.0 V, 5V, 3V3; then insert the XIAO and sensors one at a time. Measure supply current.
6. **Thermal and current profile** on the bench supply at 3.2 V and 3.7 V: log min/max current; thermocouple on Q2, Q3, F1, D3 (D3 should stay at room temperature), open and inside the case. Acceptance ≤ 40 °C rise, ≤ 70 °C absolute.
7. **Only then** a protected LiPo, in a LiPo-safe bag or metal tray, never unattended; charge only while watched.

---

## 10. Answers to your seven questions

1. **What changed:** D3 (P6KE7.5A TVS on 5V_RAW), F1 (2 A very fast fuse between TP4056 OUT+ and the switch), three PWR_FLAGs, J8.6 no-connect, v1.3 silk and schematic marks, relocated silk labels, A2 schematic sheet, corrected docs and BOM. No v1.2 footprint moved; SMD parts unchanged.
2. **Problems fixed (CAD + calculation, not tested):** the unbounded MT3608 open-feedback fault is now bounded to ~7–11 V on paper with a fuse to interrupt it; the cut-off's over-voltage-driven fail-on path is removed; ERC power-flag warnings and the single-pin net are removed; documentation inconsistencies corrected.
3. **Could not be verified:** KiCad 8/9 ERC; pin drawings of Q2, Q3, Q5; JLC preview, DFM and stock; F1 lead fit; TP4056 module identity and thresholds; MiCS breakout pin order; thermal behaviour; any hardware behaviour, including D3/F1 coordination.
4. **Bare PCB files ready?** **Conditionally.** The Gerbers and drills match the design exactly and DRC is clean. Order only after (a) you run KiCad 8/9 ERC with no unexplained errors, and (b) you check the Q2/Q3/Q5 pin drawings by eye (G-S-D).
5. **JLC assembly files ready?** **Not yet.** Content is consistent with the board, but rotations need JLC's placement preview, and stock/Extended fees must be checked on the day.
6. **Ready for supervised prototype evaluation?** **Yes, after items 4 and 5**, following §9 exactly, with an adult supervising, bench supply first.
7. **What prevents normal battery use:** no hardware testing of any protection; the TP4056 module and its thresholds are unknown; firmware 3.2 V shutdown not written; Q2/Q5 temperature at sustained high current undecided; charging behaviour with the device on unmeasured; F1/D3 coordination unproven; B+/B− swap at J2 unprotected. See G.
