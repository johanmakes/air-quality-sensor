# AQS v1.4: Final Engineering Audit

Date: 9 Dec 2026. Scope: the v1.4 carrier board and its power system. This is an analysis of files and datasheets. **Nothing in this document has been built or tested.**

- v1.4 files were read only. Their checksums were checked before and after this work: 26 of 26 match `pcb/v1.4/SHA256SUMS-v1.4.txt`.
- No v1.5 exists. A scratch copy started earlier was stopped and is not in the project files.
- Proposed changes are in `AQS-POWER-REDESIGN-PROPOSAL.md`. They are proposals, not a design.

## Evidence labels

| Label | Meaning |
|---|---|
| **DS** | Manufacturer datasheet value, with its printed conditions |
| **MFR** | Other manufacturer material: product page, module schematic, application note |
| **CAD** | Read from the v1.4 KiCad files, netlist dump, Gerbers, BOM or CPL |
| **CALC** | Calculated from DS/CAD inputs. The script is `calc/aqs_power_calc.py`, its output `calc/calc-output.txt` |
| **ASSUME** | An engineering assumption, stated with its value |
| **UNKNOWN** | Not found in any source available here |
| **TEST** | Measured on hardware. **There are no TEST results in this project.** |

Sources are numbered [S1]–[S19] in `REFERENCES.md`.

---

## 1. What was inspected

| Input | Location | What was used |
|---|---|---|
| v1.4 design release | `pcb/v1.4/` | BOM, CPL, JLC BOM, schematic PDF, reports 01–07, VERDICT, F-validation records |
| v1.4 source | `/home/user/aqs14` (identical working copy) | `scripts/design.py` netlist (nets, pins, positions), `kicad/aqs.kicad_pcb` (zones, keep-outs, pads) |
| Earlier reviews | `pcb/reviews/v1.4-engineering-resolution/`, `pcb/reviews/v1.4-human-review-package/` | K1–K19, H1–H13, calculations C1–C12 |
| #4755 charger schematic | Adafruit Eagle file `Adafruit_BQ24074.sch` [S6] | Battery connector pins, ISET, ILIM, TMR, TS, EN1/EN2, CE |
| Datasheets | [S1]–[S19] | Values quoted below with their conditions |

---

## 2. Corrections to earlier conclusions (including my own)

| # | Earlier statement | Where | Correction | Evidence |
|---|---|---|---|---|
| X1 | "F1 runs at 95–97 % of its derated rating" | H6, K6 | Valid only for a **sustained** peak. In realistic continuous use (M1) F1 carries 0.49–0.52 A, which is 35 % of 1.5 A. Peaks are millisecond bursts; a 1.6 A, 10 ms burst uses 6 % of the melting I²t. A 500 ms burst would use 316 %, so long peaks still matter. | CALC [S10] |
| X2 | "Q2 rises +56 to +89 °C at peak" | H7, K7 | Valid only for a sustained peak. At M1 the rise is +7 to +12 °C. The SOT-23 thermal time constant is seconds, so ms bursts add little; the ZθJA curve was not applied numerically. | CALC [S9] |
| X3 | "XIAO margin is only 90 mV" | K15 | That margin was measured to 3.3 V. The ESP32-S3 minimum supply is 3.0 V [S11 Table 5-2]. Against 3.0 V the margin is +0.39 V at a 440 mA 3V3 peak and +0.62 V typical. | CALC [S11] |
| X4 | "SK6812: 1 VDD, 2 DOUT, 3 VSS, 4 DIN" | H11, v1.4 notes | The Opsco SK6812-012 Version B/1 sheet (11 Aug 2025) numbers **1 GND, 2 DIN, 3 VDD, 4 DOUT**. The physical corners still match the v1.4 footprint: VDD top-left, DIN top-right, GND bottom-right (chamfer), DOUT bottom-left. Only the numbering differs. The JLC preview must put the LED's GND/chamfer corner on board pad 3. | DS [S8] + CAD |
| X5 | "The BQ24074 safety timer bounds the charge time" | earlier charger notes | **Wrong.** On the #4755, TMR is tied to GND, which disables all BQ24074 safety timers. | MFR [S6] + DS [S7] |
| X6 | "The module's LIPO− is board GND" was **NOT ESTABLISHED** | H13 | Now confirmed: the BATT JST pin 1 is GND and pin 2 is VLIPO; VSS is GND. | MFR [S6] |
| X7 | "TS monitors the pack temperature" (implied by the charger choice) | — | **Not on this module as shipped.** TS goes through the closed THERM jumper to a fixed 10 kΩ, so the battery temperature is not monitored. | MFR [S6] + DS [S7] |
| X8 | "A faster detector (eFuse, LTC4365) can bound the 5V peak" | engineering-resolution report | Even the LTC4365's guaranteed 2 µs detection plus 2–4 µs gate turn-off cannot bound the peak, because the TPS61023 has **no maximum current** in its datasheet. dV/dt = I/C is therefore unbounded. A detect-and-disconnect scheme cannot give a defensible number. | DS [S1][S4] + CALC |
| X9 | Verdict "ENGINEERING HOLD" (waiting for information) | VERDICT, Dec 9 reports | Too mild. Three issues need design changes, not just information: H1 (architecture cannot bound the peak), H3 (layout), H5 (no charging path to a tripped pack). Revised verdict: see section 6. | This audit |

---

## 3. Component audit

"Stress" values are CALC at the worst mode unless marked. The B2 column refers to the recommended architecture in the proposal.

| Ref | Part | Function | Key limit (DS) | Worst stress in v1.4 | Verdict v1.4 | B2 proposal |
|---|---|---|---|---|---|---|
| U4 | TI TPS61023DRLR | Boost | VOUT/SW abs max 7 V; rec VOUT 2.2–5.5 V; OVP 5.5/5.7/6.0 V; ILIM max not given [S1] | VOUT 4.72–4.98 V | Keep part; layout must change (H3) | Keep. Set point 5.28 V, re-placed per TI Fig 10-1 |
| L1 | Coilcraft XEL4020-102MEC | Boost inductor | L in the 0.37–2.9 µH window [S1]; Isat 9.0 A typ only [S19] | Peak inductor current ≈ 2.3 A at M2, 3.0 V cell (CALC, fsw 1 MHz ASSUME) | Keep | Keep. Land pattern vs Coilcraft drawing: UNKNOWN |
| C9 | CL21A106KAYNNNE 10 µF 25 V | Boost input | — | ≤ 4.5 V | Keep | Keep, move left of U4 per Fig 10-1 |
| C10, C11 | CL31A226KAHNNNE 22 µF 25 V | Boost output | COUT effective 4–1000 µF [S1] | Effective 15–32 µF (CALC with DC bias) | Keep; add capacitance | Keep + C12, C13 (same part) |
| R26/R27 | 715k/100k 0.1 % | Feedback | VFB 580/595/610 mV [S1] | 4.719–4.980 V | Keep | R26 → 787k 0.1 %: 5.135–5.420 V |
| Q3, U3, Q4, R18–R23, C8 | Si2319CDS + TL431B + 2N3906 | 5V over-voltage cut-off | TL431 has no response time; TL431B 0–70 °C | Race cannot be bounded (H1) | Function not defensible | Remove (replaced by LDO) |
| J1 | JST B2B-PH-K | Battery socket | 2 A (AWG 24) [S17] | 1.69 A burst | Keep | Remove (pack plugs into #4755) |
| F1 | Littelfuse 0251002.MXL | Wiring fuse | 25 % derating → 1.5 A; 400 % ≤ 30 ms; no clearing I²t [S10] | 35 % continuous; 113 % in a sustained M2 | Keep with caveats (H6) | Keep, moved to CHG_OUT |
| Q2 | AO3401A | Reverse-battery P-FET | Rds 85 mΩ max at −2.5 V; single pulse ≈ 9 W at 30 ms by eye [S9] | 4–11 W for ≤ 30 ms in a BATT_POS short | **Not within margin** (H8) | Remove |
| Q5 | AO3400A | Reverse-battery N-FET | — | 17 mW at M1 | Keep | Remove |
| Q6, R24, R25 | BSS138 + 100k + 1k | Polarity interlock | — | 42 µA standby drain | Keep | Remove (drain goes away) |
| #4755 | Adafruit BQ24074 module | Charger + load sharing | KISET 797/890/975; TJ(REG) 125 °C [S7] | Timers disabled, TS fixed (X5, X7); ILIM R1 1 kΩ below the 1.1 kΩ minimum | Keep; findings H14 | Keep; NTC to TS proposed (needs review) |
| Pack | Adafruit 2011 (PKCELL LP-803860) | Cell + PCM | 1C = 2 A continuous; charge 0–45 °C [S18]; PCM thresholds UNKNOWN | 0.83 A charge; 1.69 A burst | Keep | Keep, plugged into #4755 |
| J3 switch | NKK CWT12AAS1 | Power switch | 4 A at 30 V DC (MFR) | 1.69 A | Keep | Keep, in CHG_OUT after F1 |
| C1, C2 | EEU-FR1C101 100 µF | Bulk | ESR 0.30 Ω (100 kHz), up to 1.0 Ω cold (DS) | — | Keep | Keep C2. C1: engineer to decide (LDO ESR window) |
| D1 | 1N5817 | Feed into XIAO 5V pin | VF ≤ 0.45 V at 1 A (DS) | Back-feed to USB host (H17) | Keep | Keep |
| LED1 | Opsco SK6812 (C5378720) | RGB LED | VDD 3.7–5.5 V, op −40 to +80 °C [S8] | ≤ 4.98 V normal; 6.0–6.2 V in fault | Keep part; numbering (X4) | Keep; ≤ 5.25 V steady state |
| U2 | SN74AHCT125N | 3.3 → 5 V buffer | VCC 4.5–5.5 V; no Ioff spec [S16] | Unpowered with XIAO on USB (H17) | Keep | Keep |
| PMS5003 | Plantower | Particle sensor | 4.5/5.0/5.5 V; ≤ 100 mA [S12] | 6.0–6.2 V in fault | Keep | Keep |
| MiCS5524 | Adafruit 3199 | Gas sensor | 25–35 mA heater (MFR) [S13] | — | Keep | Keep |
| XIAO | Seeed XIAO ESP32-S3 | MCU | ESP32-S3 VDD 3.0/3.3/3.6 V; ≥ 500 mA supply [S11] | +0.39 V margin to 3.0 V at peak | Keep | Keep |
| BME680 | Adafruit 3660 (recommended) | T/RH/P/gas | Heater 12–18 mA [S14] | Self-heating from board | Keep | Keep |
| — (new) | TI LP38692MP-5.0/NOPB (LCSC C28191) | 5V post-regulator | VIN 2.7–10 V, abs 12 V; ±5 % over temperature; ≥ 1 µF ceramic out, ESR 5–500 mΩ [S5] | 0.44 W worst normal, 0.94 W burst in fault (CALC) | — | Add |

---

## 4. Issues H1–H18

Each issue uses the same 12 fields:

1. **Status**
2. **Severity**
3. **Location**
4. **Known (with evidence)**
5. **Assumed**
6. **Missing**
7. **Why it matters**
8. **Root cause**
9. **Proposed solution**
10. **Consequences of the solution**
11. **Evidence that would close it**
12. **Decision owner**

The status values are OPEN, INVESTIGATING, PROPOSED SOLUTION, READY FOR INDEPENDENT REVIEW, RESOLVED WITH EVIDENCE, and BLOCKED BY MISSING INFORMATION.

### Status summary

| ID | Issue | Severity | Status |
|---|---|---|---|
| H1 | 5V over-voltage in a boost feedback fault | Critical | PROPOSED SOLUTION |
| H2 | Double fault | Critical | READY FOR INDEPENDENT REVIEW (residual to accept) |
| H3 | Boost layout vs TI Fig 10-1 | Major | PROPOSED SOLUTION |
| H4 | Pack PCM data unknown | Major | BLOCKED BY MISSING INFORMATION |
| H5 | No charging path to a tripped pack | Major | PROPOSED SOLUTION |
| H6 | F1 rating at peak | Major (reduced) | PROPOSED SOLUTION |
| H7 | Q2 temperature | Minor (reduced) | PROPOSED SOLUTION (Q2 removed) |
| H8 | Q2 short-pulse energy | Major | PROPOSED SOLUTION (Q2 removed) |
| H9 | Load budget assumed | Major | INVESTIGATING |
| H10 | ERC not run | Major | BLOCKED BY MISSING INFORMATION |
| H11 | Pin and land drawings | Major | Part RESOLVED WITH EVIDENCE (LED1 corners), rest OPEN |
| H12 | JLC rotations | Major | BLOCKED BY MISSING INFORMATION |
| H13 | #4755 wiring | Major | Part RESOLVED WITH EVIDENCE (LIPO− = GND); see H14 |
| H14 | Charger timers off, TS not monitored (new) | Major | PROPOSED SOLUTION (needs qualified review) |
| H15 | SK6812 numbering differs from footprint (new) | Major (assembly) | READY FOR INDEPENDENT REVIEW |
| H16 | VBAT_ADC reads the switched OUT, not the cell (new) | Minor | PROPOSED SOLUTION (firmware) |
| H17 | Back-feed into a USB host and into unpowered 5V parts (new) | Minor | OPEN |
| H18 | Switch-on in-rush vs pack PCM short detection (new) | Major | BLOCKED BY MISSING INFORMATION |

---

### H1. 5V over-voltage in a boost feedback fault (K2)

1. **Status:** PROPOSED SOLUTION
2. **Severity:** Critical
3. **Location:** U4 FB (R26/R27), 5V_RAW, Q3 cut-off, 5V rail.
4. **Known:**
   - If FB opens or R27 fails, U4 regulates to its internal OVP: 5.5/5.7/6.0 V [S1 DS].
   - The SK6812 and PMS5003 limit is 5.5 V [S8][S12 DS].
   - The TL431 has no specified response time. The TPS61023 has no maximum current, so the peak cannot be bounded (X8, CALC section 7).
   - The time from the cut-off's trip to 5.5 V is 0.42–7 µs over 15–64 µF and 1.5–5 A (CALC).
5. **Assumed:** a stored-energy overshoot of about 0.2 V above OVP (typical-based).
6. **Missing:** a guaranteed TPS61023 current limit, and a guaranteed detector response at 5 V.
7. **Why it matters:** the LED, the PMS5003, U2 and the MiCS module sit on 5V. Exceeding their 5.5 V limits can destroy them.
8. **Root cause:** one regulator sets the voltage, and the protection must win a race against it.
9. **Proposed solution (B2):**
   - Raise the boost to 5.28 V (R26 787k).
   - Add an LP38692MP-5.0 LDO post-regulator.
   - Remove the TL431 cut-off.
   - The LDO's own reference then bounds the 5V rail at ≤ 5.25 V steady state, even with the boost at OVP (DS).
   - A single LDO short gives 5V = boost ≤ 5.43 V incl. ripple (CALC).
10. **Consequences:**
    - The LDO transient bound is UNKNOWN: its datasheet shows typical plots only.
    - Battery current rises about 6 % (CALC).
    - 5V minimum is 4.61 V at a 650 mA peak (dropout interpolation, CALC).
11. **Evidence that would close it:**
    - An engineer accepts the LDO line-transient behaviour, or a supervised bench measurement with the boost FB deliberately opened, done by a qualified person and not by the student.
12. **Decision owner:** independent engineer.

### H2. Double fault (K3)

1. **Status:** READY FOR INDEPENDENT REVIEW (a residual to accept)
2. **Severity:** Critical (low probability)
3. **Location:** v1.4: U4 FB fault plus Q3 failed on. B2: U4 FB fault plus LDO pass element shorted.
4. **Known:** in both architectures the double fault gives about 6.0–6.2 V on 5V (DS OVP max plus overshoot).
5. **Assumed:** the two faults are independent.
6. **Missing:** failure-rate data for either part (UNKNOWN).
7. **Why it matters:** in a double fault the 5V parts would be damaged. This is not a fire or battery risk in itself: the boost OVP still limits the voltage to below the 7 V abs max of U4.
8. **Root cause:** no third independent barrier.
9. **Proposed solution:** accept it as a residual. An eFuse with OVLO (option C) would add a barrier but cannot bound the transient (X8).
10. **Consequences:** none added.
11. **Evidence that would close it:** the engineer's written acceptance.
12. **Decision owner:** independent engineer, then the student.

### H3. Boost layout differs from TI Figure 10-1 (K1)

1. **Status:** PROPOSED SOLUTION
2. **Severity:** Major
3. **Location:** U4 (31, 58), L1 (34.6, 59), C9 (28.6, 59.6), C10 (33.3, 55.4), C11 (33.3, 53.0) (CAD, mm).
4. **Known:**
   - In TI Fig 10-1 the inductor sits below the IC and SW runs under the package. COUT bridges a VOUT/GND split right at the pins [S1 DS].
   - The U4 inner pad gap is 0.81 mm, so SW can run under the package (CAD).
   - The B.Cu GND pour covers the board with a track keep-out ("BOOST_GND_KEEP") under the boost (CAD).
5. **Assumed:** none.
6. **Missing:** the parasitic loop inductance of the present layout (not extracted).
7. **Why it matters:** a large high-di/dt output loop (SW → diode-side FET → COUT → GND → IC GND) raises switch-node ringing, EMI and FB noise. Ringing adds to the SW abs max 7 V margin.
8. **Root cause:** the parts were placed in a line rather than in TI's arrangement.
9. **Proposed solution:** the placement plan in `AQS-POWER-REDESIGN-PROPOSAL.md` section 5.
10. **Consequences:** a re-route of the boost area. The freed Q3/U3 area holds the LDO.
11. **Evidence that would close it:** an engineer's layout review against Fig 10-1.
12. **Decision owner:** independent engineer.

### H4. Pack PCM data unknown (K5)

1. **Status:** BLOCKED BY MISSING INFORMATION
2. **Severity:** Major
3. **Location:** Adafruit 2011 pack: Ricoh R5402N101KD + SME8205.
4. **Known:** the R5402N series exists with code-dependent thresholds (MFR). The code-101 table and the SME8205 datasheet were not found.
5. **Assumed:** typical single-cell PCM behaviour (over-charge about 4.25–4.35 V, over-discharge about 2.3–3.0 V, a short-circuit delay in the hundreds of µs). **ASSUME, not to be relied on.**
6. **Missing:** the code-101 thresholds and delays; the SME8205 Rds and SOA.
7. **Why it matters:**
   - The PCM is the last protection for the cell: over-charge, over-discharge and short.
   - Firmware cannot replace it.
   - H18 (in-rush) depends on its short-circuit delay.
8. **Root cause:** a hobby pack sold without a PCM specification.
9. **Proposed solution:** ask Adafruit or PKCELL for the PCM specification. Otherwise choose a pack with a published PCM specification and an integrated 10 kΩ NTC.
10. **Consequences:** a pack change may change the connector or the polarity. Check against the #4755 BATT JST (pin 1 GND, pin 2 +).
11. **Evidence that would close it:** the manufacturer's PCM specification.
12. **Decision owner:** the student requests it; the engineer evaluates it.

### H5. No defined charging path to a tripped pack (K4)

1. **Status:** PROPOSED SOLUTION
2. **Severity:** Major
3. **Location:** J1 → F1 → Q2/Q5/Q6 → J2 → #4755.
4. **Known:**
   - When the PCM opens the negative side, BATT_NEG_IN floats. Q5/Q6 then have no defined gate drive, so there is no defined path for the charger to reset the pack (CAD reasoning).
   - Earlier procedure: a standalone charger.
5. **Assumed:** none.
6. **Missing:** none for B2. For v1.4, a guaranteed path would need an analysis of Q5 body diode conduction.
7. **Why it matters:** a pack that trips on over-discharge may never recover in the device. The student might then improvise.
8. **Root cause:** the reverse-polarity FETs sit between the pack and the charger.
9. **Proposed solution:** B2. The pack plugs straight into the #4755 BATT JST, which is Adafruit's intended use, so the BQ24074 sees the pack directly.
10. **Consequences:** board-level reverse-polarity protection is lost (see proposal section 3).
11. **Evidence that would close it:**
    - The PCM's recovery condition from H4.
    - Adafruit's documentation of this module with this pack (MFR: matching JST polarity).
12. **Decision owner:** the student and the engineer, together with the reverse-polarity trade-off.

### H6. F1 at peak (K6), corrected by X1

1. **Status:** PROPOSED SOLUTION
2. **Severity:** Major → reduced to Minor if peaks stay short
3. **Location:** F1. In B2 it moves to CHG_OUT, between the #4755 OUT and J3.
4. **Known:**
   - Continuous 0.52–0.55 A = 35–37 % of 1.5 A.
   - Sustained M2 1.66–1.69 A = 111–113 %.
   - Burst I²t is 6 % (10 ms) and 32 % (50 ms) of the melting I²t (CALC, DS [S10]).
5. **Assumed:** the M2 peak lasts no longer than about 50 ms (the PMS fan start, ASSUME).
6. **Missing:**
   - The fuse's pulse-cycling derating, temperature re-rating and clearing I²t (not published, UNKNOWN).
   - The PMS5003 in-rush (UNKNOWN).
7. **Why it matters:**
   - Nuisance blowing would leave the device dead.
   - A fuse that is too large would not protect the wiring.
8. **Root cause:** peak currents were assumed rather than bounded.
9. **Proposed solution:**
   - Keep the 2 A fuse.
   - Firmware staggers peak loads: no LED white plus buzzer while Wi-Fi is transmitting and during the PMS start. This is stress reduction only, not protection.
   - Re-check after any measurement.
10. **Consequences:** none to the hardware.
11. **Evidence that would close it:** an engineer reviews it with the fuse curve. A current measurement by a supervised person would help.
12. **Decision owner:** independent engineer.

### H7. Q2 temperature (K7), corrected by X2

1. **Status:** PROPOSED SOLUTION (Q2 is removed in B2)
2. **Severity:** Minor in v1.4 at M1
3. **Location:** Q2 (16.8, 66.6).
4. **Known:** +7 to +12 °C at M1, +55 to +88 °C at sustained M3 (CALC, RθJA 250–400 °C/W ASSUME).
5. **Assumed:** RθJA 250–400 °C/W on the board's small copper.
6. **Missing:** RθJA on this copper (UNKNOWN).
7. **Why it matters:** heat near the pack and the BME680.
8. **Root cause:** a SOT-23 FET on little copper.
9. **Proposed solution:** B2 removes Q2. If B is chosen instead, D-4 (copper for Q2/Q5) stays in the proposal.
10. **Consequences:** none for B2.
11. **Evidence that would close it:** not needed for B2.
12. **Decision owner:** follows the architecture decision.

### H8. Q2 short-pulse energy (K8)

1. **Status:** PROPOSED SOLUTION (Q2 removed)
2. **Severity:** Major in v1.4
3. **Location:** a BATT_POS short downstream of Q2.
4. **Known:**
   - 6–10 A until F1 opens: 400 % ≤ 30 ms, 1000 % ≤ 4 ms (DS [S10]).
   - Q2 dissipates 2.8–11.1 W (CALC).
   - The AO3401A single-pulse curve reads about 17 W at 10 ms and about 9 W at 30 ms (by eye, 25 °C, 1 in² 2 oz) [S9].
5. **Assumed:** the short current is limited by the cell, the PCM and the wiring (6–10 A, ASSUME).
6. **Missing:** the PCM short-circuit delay (H4).
7. **Why it matters:** Q2 can fail short or open.
8. **Root cause:** a series FET in the battery path.
9. **Proposed solution:** B2 removes Q2.
10. **Consequences:** none for B2.
11. **Evidence that would close it:** not needed for B2.
12. **Decision owner:** follows the architecture decision.

### H9. Load budget assumed (K14)

1. **Status:** INVESTIGATING
2. **Severity:** Major
3. **Location:** the 5V and 3V3 rails.
4. **Known (CALC from DS):**
   - Load at 5V: M1 266 mA continuous; M2 749 mA peak (with fan start); M3 649 mA; M4 88 mA low power.
   - Into the XIAO 5V pin: 125 mA typical, 444 mA peak.
   - The ESP32-S3 TX peak is 340 mA (11b, 21 dBm) [S11 Table 5-7].
5. **Assumed:**
   - Buzzer 30 mA.
   - PMS start +100 mA.
   - OLED and LED shares.
   - XIAO buck efficiency 0.85–0.88.
6. **Missing:**
   - The PUI buzzer sheet (fetch failed).
   - The OLED panel current.
   - The PMS5003 in-rush.
7. **Why it matters:** F1, J2, the boost and the LDO dropout all scale with it.
8. **Root cause:** the module and sensor sheets are incomplete.
9. **Proposed solution:**
   - Use the CALC budget, flagged.
   - A supervised current measurement with a bench supply and current limit, no battery, by or with the teacher.
10. **Consequences:** none to the hardware.
11. **Evidence that would close it:** the missing sheets, or a measurement.
12. **Decision owner:** the student with the teacher.

### H10. ERC not run (K11, K18)

1. **Status:** BLOCKED BY MISSING INFORMATION
2. **Severity:** Major
3. **Location:** the whole schematic.
4. **Known:**
   - DRC 0 errors, re-run 9 Dec in KiCad 7.0.11 (CAD).
   - The ERC pre-check showed 4 power-not-driven warnings before the PWR_FLAGs were added.
   - KiCad 8/9 ERC was not run here (the container could not run KiCad 9).
5. **Assumed:** none.
6. **Missing:** a KiCad 8 or 9 ERC report.
7. **Why it matters:** ERC finds unconnected pins and conflicting outputs that DRC does not. **A clean DRC/ERC does not make a circuit correct.**
8. **Root cause:** a tool limitation in this environment.
9. **Proposed solution:** the student runs ERC in KiCad 8/9 on their computer and sends the report.
10. **Consequences:** none.
11. **Evidence that would close it:** the ERC report with every item explained.
12. **Decision owner:** the student runs it; the engineer reviews it.

### H11. Pin and land drawings (K12)

1. **Status:**
   - LED1 corner mapping: RESOLVED WITH EVIDENCE (X4).
   - U4, L1, LP38692: OPEN.
   - Q2/Q3/Q5/Q6: moot in B2.
2. **Severity:** Major
3. **Location:** LED1, U4, L1, and the new LDO footprint.
4. **Known:**
   - SK6812 top view: VDD top-left, DIN top-right, GND bottom-right (chamfer), DOUT bottom-left [S8].
   - The v1.4 footprint: pad 1 = 5V top-left, pad 4 = DIN top-right, pad 3 = GND bottom-right (Fab chamfer and silk marker), pad 2 = NC bottom-left (CAD).
5. **Assumed:** none.
6. **Missing:**
   - The SK6812 pad dimensions (unreadable at the resolution available).
   - The XEL4020 land pattern compared with Coilcraft's drawing.
   - The LP38692 pin table: not recorded in this review, to be read before any schematic.
7. **Why it matters:** a mirrored or rotated part fails at first power.
8. **Root cause:** a library footprint for a different LED, and a pin map taken from text.
9. **Proposed solution:** compare by eye with the manufacturer drawings (checklist in `AQS-MANUFACTURING-REVIEW.md`).
10. **Consequences:** none.
11. **Evidence that would close it:** the comparisons, signed off.
12. **Decision owner:** the engineer, or the student with the teacher.

### H12. JLC rotations (K13)

1. **Status:** BLOCKED BY MISSING INFORMATION
2. **Severity:** Major
3. **Location:** CPL: U4 0°, L1 0°, C9 270°, R26 270°, R27 180°, Q2 270°, Q3 180°, Q5 270°, Q6 180°, LED1 180° (CAD).
4. **Known:** U4 at 0° breaks the "+180° for SOT" pattern used for the other SOT parts (CAD).
5. **Assumed:** none.
6. **Missing:** the JLC placement preview.
7. **Why it matters:** a wrong rotation puts pin 1 in the wrong place.
8. **Root cause:** JLC's rotation convention differs from KiCad's.
9. **Proposed solution:** check every SMD part in the JLC preview before paying.
10. **Consequences:** none.
11. **Evidence that would close it:** screenshots of the preview.
12. **Decision owner:** the student.

### H13. #4755 wiring (K16)

1. **Status:** Part RESOLVED WITH EVIDENCE (LIPO− = GND, X6). Wiring mistakes: OPEN.
2. **Severity:** Major
3. **Location:** J2 (1 LIPO, 2 GND, 3 OUT, 4 GND) (CAD).
4. **Known:**
   - #4755 BATT JST pin 1 GND, pin 2 VLIPO.
   - JP3 header: 1 GND, 2 VLIPO, 3 GND, 4 OUT, 5 !CHG, 6 !PGOOD, 7 !CE, 8 ISET, 9 THERM, 10 GND, 11 VBUS [S6].
5. **Assumed:** the wires are soldered to the JP3 header holes.
6. **Missing:** the EN1/EN2 solder jumper defaults (SJ1/SJ2, UNKNOWN).
7. **Why it matters:**
   - Swapping LIPO and OUT bypasses the charger's limits.
   - EN1/EN2 set the input current mode (100 mA / 500 mA / ILIM / suspend).
8. **Root cause:** a wire harness with no keying.
9. **Proposed solution:**
   - B2 reduces J2 to two functions: OUT and GND.
   - Use coloured wires and a continuity check before power.
   - Read SJ1/SJ2 on the module by eye.
10. **Consequences:** fewer wires.
11. **Evidence that would close it:** photos of the module jumpers; the continuity check.
12. **Decision owner:** the student.

### H14. Charger safety timers disabled, battery temperature not monitored (new)

1. **Status:** PROPOSED SOLUTION (needs qualified review; nothing implemented)
2. **Severity:** Major
3. **Location:** #4755: TMR to GND; TS → THERM jumper → 10 kΩ fixed [S6].
4. **Known:**
   - With TMR grounded, the BQ24074 disables its safety timers [S7].
   - With a fixed 10 kΩ on TS, the charger always sees "in range" (DS TS window 270–330 mV hot, 2.0–2.2 V cold).
   - The charge current is 0.80–0.97 A (KISET with R9 1k) and the charger dissipates about 1.04 W (CALC).
   - Pack charging range 0–45 °C [S18].
5. **Assumed:** the module and pack share the closed case.
6. **Missing:**
   - The case's internal temperature while charging (no measurement).
   - The thermal resistance of the module (UNKNOWN).
7. **Why it matters:** charging outside 0–45 °C is not prevented by anything except the PCM, which does not measure temperature.
8. **Root cause:** Adafruit's default module configuration.
9. **Proposed solution (two options, both need review):**
   - (a) Cut the THERM jumper and wire a 10 kΩ NTC (Semitec 103AT-2 type) taped to the pack into TS.
   - (b) Choose a pack with an integrated 10 kΩ NTC.
   - Also keep the pack away from the charger and the boost, and never charge in direct sun or a hot car.
10. **Consequences:**
    - (a) modifies a purchased module, so the engineer must review the TS window with the actual NTC curve.
    - (b) may change the connector.
11. **Evidence that would close it:** the engineer's review of the TS divider and the NTC curve.
12. **Decision owner:** independent engineer.

### H15. SK6812 numbering differs from the footprint (new)

1. **Status:** READY FOR INDEPENDENT REVIEW
2. **Severity:** Major for assembly
3. **Location:** LED1 at (79, 28), CPL 180°.
4. **Known:** see X4. The physical corners match.
5. **Assumed:** JLC aligns the part by its chamfer and pin-1 mark (ASSUME).
6. **Missing:** JLC's preview.
7. **Why it matters:** if JLC aligns by pin number (pin 1 = GND on Opsco), the LED would be placed one corner off. 5V would then sit on its GND.
8. **Root cause:** a WS2812B footprint is used for an SK6812 whose datasheet numbers the pins differently.
9. **Proposed solution:**
   - In the preview, confirm the LED's GND/chamfer corner sits on board pad 3 (bottom-right, chamfer mark).
   - A cleaner fix is a dedicated SK6812 footprint numbered as Opsco does. This is a CAD change for the next revision, proposed only.
10. **Consequences:** none until the next revision.
11. **Evidence that would close it:** a preview screenshot.
12. **Decision owner:** the student, then the engineer.

### H16. VBAT_ADC reads the switched OUT, not the cell (new)

1. **Status:** PROPOSED SOLUTION (firmware)
2. **Severity:** Minor
3. **Location:** R1/R2 100k/100k from the BAT net (after J3) to GPIO2 (CAD).
4. **Known:**
   - On USB, BAT = the BQ24074 OUT ≈ 4.3–4.5 V (VO(REG)) [S7].
   - On battery, BAT = cell − I × path R (177 mΩ in B2, 330 mΩ in v1.4, CALC).
   - No !PGOOD/!CHG signal reaches the XIAO; all 11 header GPIOs are used (CAD).
5. **Assumed:** the ADC uses 11–12 dB attenuation (ASSUME).
6. **Missing:** none.
7. **Why it matters:** a firmware low-battery cut-off that ignores the path drop or the USB state would act wrongly.
8. **Root cause:** no spare GPIO.
9. **Proposed solution:** firmware corrects for the load current and treats a reading above about 4.25 V as "USB present" (heuristic, ASSUME). See the firmware architecture.
10. **Consequences:** none.
11. **Evidence that would close it:** a calibration against a meter.
12. **Decision owner:** the student.

### H17. Back-feed paths (new)

1. **Status:** OPEN
2. **Severity:** Minor
3. **Location:** D1 → XIAO 5V pin (= its VBUS). R11/R12 1 kΩ to the PMS. U2 inputs.
4. **Known:**
   - The XIAO 5V pin is its USB VBUS (MFR [S15], earlier review). With the board on and the XIAO's USB in an unpowered host, the board drives the host's VBUS through D1.
   - With the board off and the XIAO on USB, the XIAO's idle-high UART TX drives the unpowered PMS RX through R11 1 kΩ: ≈ 2.6 mA (CALC, clamp assumed).
   - The SN74AHCT125 has no Ioff specification [S16].
5. **Assumed:** the PMS input has a clamp diode to its VCC.
6. **Missing:** the PMS and AHCT behaviour when unpowered.
7. **Why it matters:** small currents, but they partly power a rail, which can latch or confuse parts.
8. **Root cause:** two power sources: the XIAO's USB and the board.
9. **Proposed solution:**
   - Firmware sets the UART TX, PMS_SET, LED and heater pins low or high-impedance when VBAT_ADC shows the board is off.
   - Procedure: switch the board off before plugging the XIAO into a computer, or accept the back-feed.
10. **Consequences:** none to the hardware.
11. **Evidence that would close it:** an engineer's judgement.
12. **Decision owner:** independent engineer.

### H18. Switch-on in-rush vs pack PCM short detection (new)

1. **Status:** BLOCKED BY MISSING INFORMATION (H4)
2. **Severity:** Major (could leave the device unable to start)
3. **Location:** J3 closing into C2 100 µF + C9 10 µF.
4. **Known:**
   - v1.4: τ ≈ 33 µs; the ideal peak is about 11 A, ignoring C2's ESR (CALC).
   - C2's ESR of 0.30–1.0 Ω will dominate in reality, giving about 3–10 A (CALC).
   - The BQ24074 OUT short detection has a 250 µs deglitch, which is not reached on paper [S7].
5. **Assumed:** the ESR values.
6. **Missing:**
   - The PCM short-circuit current and delay (H4).
   - The BQ24074 battery-to-OUT FET current limit (not read: UNKNOWN).
7. **Why it matters:** a PCM trip at switch-on would look like a dead device. In B2, plugging in USB resets the PCM; in v1.4, H5 applies.
8. **Root cause:** a large bulk capacitor switched onto a stiff source.
9. **Proposed solution:** the engineer decides whether C2 is needed. C9 is the boost's required input capacitor.
10. **Consequences:** less input bulk for the boost if C2 is reduced.
11. **Evidence that would close it:** the PCM data, plus the engineer's judgement.
12. **Decision owner:** independent engineer.

---

## 5. What passes, what does not

| Area | Result | Basis |
|---|---|---|
| DRC (KiCad 7.0.11) | 0 errors | CAD. **This does not show the circuit works.** |
| Schematic ↔ PCB | 189/0 | CAD |
| Gerber/drill match | F.Cu 189 / B.Cu 141 pads, 165 drills | CAD |
| ERC (KiCad 8/9) | **Not run** | — |
| 5V over-voltage bound in a single fault | **Not established (v1.4)**; ≤ 5.25 V steady state (B2) | DS + CALC |
| Boost layout per TI | **Does not follow Fig 10-1** | DS + CAD |
| Charging a tripped pack | **No defined path (v1.4)** | CAD reasoning |
| Pack PCM limits | **Unknown** | — |
| Charger temperature protection | **Disabled on the module** | MFR + DS |
| XIAO supply margin | +0.39 V to 3.0 V at peak | CALC |
| Continuous fuse and FET loading | 35 % and +7–12 °C | CALC |

## 6. Verdict on v1.4

**MAJOR REDESIGN REQUIRED (power section).**

- This replaces the earlier "ENGINEERING HOLD" (X9).
- The rest of the board (sensors, MCU, display, buffer) is not the blocker.
- v1.4 must not be ordered.
- The proposed v2.0 power architecture is at **READY FOR INDEPENDENT ENGINEERING REVIEW**. It is a proposal, not a release.
