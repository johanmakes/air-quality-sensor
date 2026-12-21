# AQS Engineering Handoff v2: Questions, Verdict and Final Answers

Date: 9 Dec 2026. For an independent electrical or power-electronics engineer.

## What this folder contains

`pcb/proposals/aqs-v2.0-power-redesign/` holds:

- an audit of the v1.4 design;
- a proposed v2.0 power architecture;
- calculations;
- a risk register;
- a manufacturing review;
- a power-state analysis;
- a noise and grounding review;
- a firmware architecture.

## What this folder is not

- **Not** a design release: no schematic, PCB or Gerbers were created or changed.
- **Not** tested: there are no TEST results anywhere in the project.
- **Not** a claim of safety, certification or approval.

The v1.4 files are unchanged: 26/26 SHA-256 checksums were re-checked.

## Read in this order

1. This file
2. `AQS-POWER-REDESIGN-PROPOSAL.md`
3. `AQS-v1.4-FINAL-ENGINEERING-AUDIT.md`
4. `AQS-POWER-CALCULATIONS.md` (+ `calc/`)
5. `AQS-POWER-STATE-ANALYSIS.md`
6. `AQS-RISK-REGISTER.md`
7. The rest

---

## 1. Final verdict

| Item | Verdict |
|---|---|
| **v1.4 as released** | **MAJOR REDESIGN REQUIRED** (power section) |
| **v2.0 power proposal (B2)** | **READY FOR INDEPENDENT ENGINEERING REVIEW** |
| Manufacturing review | **Not yet.** No v2.0 design exists. |

### Why v1.4 needs a redesign

Three problems need design changes, not just more information:

- **H1:** a detect-and-disconnect over-voltage cut-off cannot be bounded, because the boost fault current is unbounded.
- **H3:** the boost layout does not follow TI's reference layout.
- **H5:** there is no defined path to recharge a tripped pack.

### Earlier verdict withdrawn

The earlier verdict "ENGINEERING HOLD" is withdrawn as too mild (audit X9).

### Why the proposal is only "ready for review"

The proposal still depends on:

- unknown PCM data (H4);
- the LDO's transient behaviour;
- a qualified decision on the reverse-polarity trade-off;
- a qualified decision on the NTC module modification.

---

## 2. Questions for the engineer

Each question has five parts: **Question**, **Why it matters**, **What we know**, **What would answer it** and **Decision it unblocks**.

### E-1. B2 or B: give up board-level reverse-polarity protection?

- **Question:** Is plugging the Adafruit 2011 pack straight into the #4755 BATT JST (no board-level reverse protection) acceptable for this product, or should the J1/Q2/Q5/Q6 path be kept (option B)?
- **Why it matters:**
  - B2 fixes the tripped-pack recharge path (H5) and the Q2 short-pulse problem (H8).
  - It loses protection against a reversed third-party pack (R06).
- **What we know:**
  - #4755 BATT: pin 1 GND, pin 2 + (MFR [S6]).
  - The pack's polarity matches (MFR).
  - The JST PH connector is keyed.
  - In the earlier design, Q2 in a short dissipates 4–11 W for ≤ 30 ms against a curve of about 9 W at 30 ms (CALC/DS).
- **What would answer it:** the engineer's judgement of misuse risk for a student-built device.
- **Decision it unblocks:** the v2.0 schematic topology.

### E-2. Is the LP38692 bound valid at about 0.28 V headroom?

- **Question:** The ±5 % accuracy is specified with VIN ≥ VOUT + 1 V. At a 5.28 V input the headroom is about 0.28 V. Is the 5.25 V upper bound still valid?
- **Why it matters:** it is the core over-voltage argument (H1).
- **What we know:**
  - Dropout is 45/100 mV at 0.1 A and 450/800 mV at 1 A (DS [S5]).
  - In a boost fault the input rises to 5.5–6.2 V, so the headroom then grows to about 0.5–1.2 V. That is the case that matters for over-voltage.
  - The line-transient behaviour is typical plots only.
- **What would answer it:**
  - the engineer's reading of SNVS322M;
  - optionally, a supervised bench check by a qualified person with the boost feedback opened on a bench supply. **Not by the student, and not on the battery.**
- **Decision it unblocks:** whether to use the LDO as the bound (or choose a different regulator).

### E-3. Accept the double-fault residual?

- **Question:** Is about 6.0–6.2 V on 5V after a boost feedback fault **and** an LDO short acceptable as a residual?
- **Why it matters:** in that case the 5V parts would be damaged, but there is no battery hazard (boost OVP < 7 V abs max).
- **What we know:** DS boost OVP 5.5–6.0 V, plus an assumed 0.2 V overshoot.
- **What would answer it:** a written acceptance, or a request for option C (adding an eFuse).
- **Decision it unblocks:** the final architecture.

### E-4. Charge-temperature protection (H14)

- **Question:** On the #4755, TMR is grounded (timers off) and TS goes to a fixed 10 kΩ (no temperature sensing). Should we cut the THERM jumper and add an NTC on the pack, buy a pack with an integrated NTC, or accept room-temperature-only charging by procedure?
- **Why it matters:** nothing prevents charging outside 0–45 °C.
- **What we know:**
  - TS window: hot 270–330 mV, cold 2.0–2.2 V (DS [S7]).
  - Charge current 0.80–0.97 A (CALC).
- **What would answer it:** the engineer chooses an option and reviews the TS circuit with the real NTC curve.
- **Decision it unblocks:** D-8.

### E-5. Pack PCM (H4)

- **Question:** Without the Ricoh R5402N code-101 values and the SME8205 data, is the Adafruit 2011 pack acceptable? Or should the project use a pack with a published PCM specification?
- **Why it matters:** the PCM is the cell's last protection, and the switch-on in-rush interacts with its short-circuit delay (H18).
- **What we know:** the part numbers only.
- **What would answer it:** the PCM specification from Adafruit or PKCELL, or a different pack.
- **Decision it unblocks:** battery operation.

### E-6. Boost current headroom

- **Question:** At M2 with a 3.0 V cell, the inductor peak is about 2.3 A (CALC, fsw 1 MHz assumed). Is this within the TPS61023's minimum current limit and its thermal limits?
- **Why it matters:** if the limit is lower, the boost limits the current and 5V sags at peaks.
- **What we know:**
  - L1 Isat 9.0 A typical.
  - TPS61023 RθJA 142.7 °C/W; about +33 °C at peak (CALC).
  - The minimum current limit was not recorded in this review.
- **What would answer it:** a reading of the TPS61023 datasheet.
- **Decision it unblocks:** keeping U4 for v2.0.

### E-7. Capacitors: C1 at the LDO output and C2 at switch-on

- **Question:**
  - Does C1 (100 µF electrolytic, ESR 0.3–1.0 Ω) in parallel with a 10 µF ceramic at the LDO output keep the LP38692 stable?
  - Should C2 (100 µF on [BAT]) be reduced because of switch-on in-rush?
- **Why it matters:** LDO oscillation (R30), and a possible PCM trip at switch-on (H18).
- **What we know:**
  - The DS stability window is ≥ 1 µF ceramic, ESR 5–500 mΩ.
  - The in-rush is about 3–10 A for tens of µs (CALC).
- **What would answer it:** the engineer's judgement.
- **Decision it unblocks:** D-3a, and C2.

### E-8. Boost layout plan

- **Question:** Is the placement plan (proposal section 5) acceptable?
  - L1 below U4, with SW under the package.
  - COUT bridging the VOUT/GND split.
  - A via field.
  - C9 on the left.
- **Why it matters:** H3.
- **What we know:** TI Fig 10-1 [S1] and the v1.4 pad positions (CAD).
- **What would answer it:** a review of the plan now, and of the routed v2.0 later.
- **Decision it unblocks:** D-1.

### E-9. Back-feed through D1 into a USB host

- **Question:** With the board on and the XIAO plugged into a powered-off computer, the board drives the host's VBUS at about 4.4–4.6 V. Is a procedure (switch off before connecting USB) acceptable, or is a hardware change needed?
- **Why it matters:** this is a USB compliance point and a small risk to the host.
- **What we know:** the XIAO 5V pin is its VBUS (MFR [S15]).
- **What would answer it:** the engineer's judgement.
- **Decision it unblocks:** keeping D1 as it is.

### E-10. F1 position and rating

- **Question:** Is a 2 A very-fast fuse in CHG_OUT (between the #4755 OUT and the switch) the right fuse, given 0.55 A continuous, 1.66 A bursts and no published clearing I²t?
- **Why it matters:** nuisance opening, or under-protection (R09).
- **What we know:** the DS opening points, and the CALC burst I²t of 6–32 % of melting.
- **What would answer it:** the engineer's review of the fuse curve.
- **Decision it unblocks:** D-5.

### E-11. ESD

- **Question:** Do the button (GPIO3) and the J6 external-LED header need ESD parts?
- **Why it matters:** R24.
- **What we know:** there are no TVS parts on the board.
- **What would answer it:** the engineer's judgement and the enclosure design.
- **Decision it unblocks:** optional v2.0 parts.

### E-12. #4755 configuration

- **Question:** Are the ILIM 1 kΩ (below TI's 1.1 kΩ minimum) and the EN1/EN2 jumpers (defaults UNKNOWN) acceptable as shipped?
- **Why it matters:** the input current limit, and the behaviour with a weak USB source.
- **What we know:** KILIM 1500–1720 gives 1.50–1.72 A (CALC). The jumpers have not been read.
- **What would answer it:** photos of the module and the engineer's judgement.
- **Decision it unblocks:** the charger configuration.

---

## 3. Answers to the 13 final questions

### 1. What are the five most serious problems?

1. **The pack PCM thresholds and delays are unknown (H4, R04).** The cell's last protection cannot be verified.
2. **The charger has its safety timers disabled and does not sense the battery temperature (H14, R07).** This is new in this audit.
3. **The 5V over-voltage in a boost feedback fault has no defensible bound (H1, R01).** The cut-off is a race against an unbounded current.
4. **There is no defined path to recharge a tripped pack (H5, R05).**
5. **The boost layout does not follow TI's reference layout (H3, R03).**

Close behind: H18 (switch-on in-rush vs the PCM) and H15 (LED pin numbering at assembly).

### 2. What solutions are justified?

| Solution | Problems it addresses | Justification |
|---|---|---|
| LDO post-regulator, boost raised to 5.28 V | H1 | The 5V rail is bounded by a datasheet number from an independent reference: ≤ 5.25 V steady state, and ≤ 5.43 V if the LDO fails short. A race cannot give this. |
| Pack on the #4755's own socket | H5, H8 | This is the manufacturer's intended use. It gives a defined recharge path and removes the Q2 short-pulse problem. |
| Boost re-placed per TI Fig 10-1 | H3 | The manufacturer's layout guidance. |
| NTC to TS, or a pack with an NTC | H14 | Only after qualified review. |
| SK6812 dedicated footprint and preview check | H15 | Avoids a misplaced LED at assembly. |
| Firmware load staggering and low-battery handling | H6, H16 | **Stress reduction only.** |

### 3. Which components should be kept?

- U4 TPS61023, L1 XEL4020, C9, C10, C11, R27.
- F1 (moved to CHG_OUT).
- The #4755 charger module.
- The Adafruit 2011 pack, pending H4.
- The J3 switch, D1, LED1 SK6812, U2 AHCT125.
- The XIAO ESP32-S3, PMS5003, MiCS5524 module, BME680 module and OLED.
- All signal-level parts.

### 4. Which components should be changed?

| Change | Parts |
|---|---|
| Change value | R26: 715k → 787k 0.1 % (LCSC number UNKNOWN) |
| Add | U5 LP38692MP-5.0 (C28191); C12, C13 22 µF (C12891); C14 10 µF ceramic (part not selected) |
| Remove (B2) | J1, Q2, Q5, Q6, R24, R25, Q3, U3, Q4, R18–R23, C8 |
| Move | F1 |
| Change footprint | LED1 |
| Optional, after review | NTC thermistor RT1 |

### 5. What is the final power architecture?

**B2 (proposed):**

```
pack (PCM)
  → #4755 BQ24074 (charge, load sharing)
  → OUT
  → F1 2 A
  → switch
  → TPS61023 boost 5.28 V
  → LP38692 LDO 5.0 V
  → 5V loads, and D1 → XIAO → 3V3
```

Full diagram: proposal section 3. **It is not final until E-1 to E-4 are answered.**

### 6. What is the over-voltage protection architecture?

Bound the voltage at its source; do not race it with a detector.

| Layer | Bound | Status |
|---|---|---|
| 1. Boost internal OVP | 5.5–6.0 V, below the 7 V abs max | DS |
| 2. LDO reference | ≤ 5.25 V steady state | DS, transient UNKNOWN |
| 3. Optional eFuse (option C) | A third barrier, without a guaranteed time | Not recommended now |
| TL431 cut-off | — | Removed |
| Firmware | — | Plays no part |

### 7. What is the battery protection architecture?

1. **Pack PCM:** over-charge, over-discharge, over-current, short. This is the primary protection. Its thresholds are UNKNOWN (H4).
2. **BQ24074:** charge-voltage regulation (4.16–4.23 V), charge current (0.80–0.97 A), thermal regulation of the chip (125 °C).
3. **Proposed NTC on TS:** charge temperature window (D-8, needs review).
4. **F1:** protects the board wiring from shorts downstream of the #4755.
5. **Firmware low-battery shutdown at ≥ 3.3 V:** stress reduction only, never protection.

**Nothing bypasses the PCM.**

### 8. What is the BOM cost?

**Not verified. No prices or stock were checked in this review, and none are invented.**

- B2 removes 16 BOM lines (2 Extended types: Q3, Q6) and adds 4. U5 and the new R26 may be Extended.
- The earlier JLC page (8 Dec, not re-checked) showed about $3.07 per Extended part type.
- The project's earlier overall estimate of about $115–135 (project notes) was not re-verified. The net change from B2 is likely small, because 16 parts are removed and 4 added. **This is a judgement, not a quote.**

### 9. What manufacturing issues remain?

- ERC in KiCad 8/9 not run (M1).
- LED numbering vs footprint (M2).
- U4 rotation (M3).
- SK6812 and XEL4020 land patterns not compared with the manufacturers' drawings (M4, M5).
- DRC re-run with libraries (M10).
- Fabrication notes missing (M11).
- Silkscreen text (M9).
- For v2.0: every SMD part to be checked in the JLC preview.

See `AQS-MANUFACTURING-REVIEW.md`.

### 10. What information is still missing?

- The PCM code-101 values and the SME8205 data.
- The LP38692 guaranteed transient behaviour, and its pin table (to be read from SNVS322M).
- The TPS61023 minimum current limit.
- The F1 clearing I²t and re-rating.
- The currents of the PMS in-rush, the buzzer and the OLED.
- The #4755 EN1/EN2 defaults and its quiescent current.
- The AHCT125 behaviour when unpowered.
- An LCSC part for R26 787k 0.1 %.
- The SK6812 pad dimensions.
- The XEL4020 land pattern.
- All prices and stock.

### 11. What must an engineer approve?

E-1 to E-12, specifically:

- the architecture (B2 or B);
- the LDO as the over-voltage bound;
- acceptance of the double-fault residual;
- the charge-temperature solution;
- the pack;
- the boost headroom;
- the capacitor choices;
- the layout plan;
- the back-feed procedure;
- the fuse;
- ESD;
- the charger configuration.

After v2.0 is drawn, the engineer must also review its schematic, layout, ERC/DRC and JLC preview.

### 12. Is it ready for manufacturing review?

**No.**

- v1.4 needs a power-section redesign.
- v2.0 does not exist yet: only the proposal does, and it is ready for independent engineering review only.

### 13. What is the single next action?

Give `AQS-ENGINEERING-HANDOFF-v2.md` (this file) and `AQS-POWER-REDESIGN-PROPOSAL.md` to a qualified engineer (a mentor engineer), and get written answers to **E-1 (B2 or B)** and **E-4 (charge temperature)** first. The v2.0 topology depends on them.
