# DESIGN DECISIONS — AQS v2.1

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026.
- **Status:** nothing here has been built, powered or measured.
- **Evidence labels:**
  - **DS**: datasheet.
  - **MFR**: manufacturer page or schematic.
  - **CAD**: candidate files.
  - **CALC**: `calc/aqs_v21_calc.py`.
  - **ASSUME**: assumption.
  - **UNKNOWN**: not specified by any source read.
- Source numbers [Sx] refer to REFERENCES.md.

---

## D1. Power architecture

### Candidates

| Arch. | Path after the #4755 OUT (all: pack → #4755 → OUT → F1 → switch) | Status |
|---|---|---|
| **A1** | TPS61023 adjustable boost (v1.4 part) + an external OV disconnect | Evaluated |
| **A2** | TPS61023 boost + TL431 cut-off (= v1.4) | Evaluated (baseline) |
| **B2** | TPS61023 at 5.135–5.42 V + LP38692MP-5.0 LDO (= v2.0 proposal) | Evaluated, **rejected** |
| **C1** | **TPS610333 fixed-5 V boost**, FB/MODE/EN tied to VIN, no divider | **Selected for the candidate** |
| **C2** | C1 + LTC4365 OV/UV disconnect after the boost + ≥ 100 µF effective bulk | Evaluated; **not implemented** (cannot be proven at 5 V) |
| **D** | Buck-boost (e.g. TPS63xxx class) to 5 V | Considered briefly. No part was qualified in this pass, and a buck-boost still has a feedback path. Not pursued. |
| **E** | Power the 5 V loads from USB only / mains adapter | Out of scope: the product is portable |

### Comparison

All entries come from the sources in REFERENCES.md. "UNKNOWN" means no source gives the value.

| Criterion | A2 (v1.4) | B2 (v2.0) | **C1 (v2.1)** | C2 |
|---|---|---|---|---|
| Normal 5V limits | 4.72–4.98 V. CALC from VFB 580–610 mV and a 0.1 % divider | Not guaranteed. The LDO ±5 % needs VIN ≥ 6.0 V [S5], so it does not apply. | **4.93–5.07 V, DS** [S1] (FB = VIN, VIN < VOUT, PWM) | Same as C1, minus the disconnect FET drop (UNKNOWN, FET not chosen) |
| Max boost current | **No DS maximum** (TPS61023) | No DS maximum | **Valley ILIM ≤ 2.25 A (DS, at VIN 3.6 V)**. Peak IL ≤ about 3.2 A (CALC) | Same as C1 |
| Single fault: regulation lost | Divider fault → up to OVP 6.0 V + overshoot. The TL431 race is unbounded. | LDO input ≤ 6.0 V. Output bound when VIN < VOUT + 1 V: UNKNOWN. | **FB joint open → behaviour UNKNOWN.** Worst case: OVP 5.5–6.0 V + about 0.03–0.07 V energy + delay term (CALC). **P1 not met.** | Bounded on paper to about 5.45–5.49 V **if** LTC4365 tFAULT max holds at 5 V. It is specified only at 12 V: **not proven**. |
| Single fault: pass element short | n/a | LDO short → 5V = boost 5.135–5.42 V (CALC) | n/a | Disconnect FET short → back to C1 |
| Double fault | Up to about 6.1 V | Up to about 6.1 V | Up to about 6.1 V (+ delay) | Up to about 6.1 V |
| Start-up | TPS61023 pre-charge 200–350 mA, SS 700 µs typ | Same, plus LDO following its input (no LDO soft start; transient UNKNOWN) | Pre-charge 330 mA typ, max 1.1 A (table) / 0.9 A typ (text: DS conflict); SS 0.86 ms typ | C1 + LTC4365 start-up timing (not analysed) |
| Transient | Plots only | Plots only (both parts) | Plot only (Fig 9-6, 1→2 A, no limits) | Plots only |
| Efficiency | about 0.88–0.92 (ASSUME, DS typical curves) | Boost × (5.0 / 5.28) ≈ 0.85 | about 0.85–0.92 (ASSUME, forced PWM costs light-load efficiency: UNKNOWN) | C1 minus FET loss |
| Battery current M2 at 3.0 V | Higher: Q2/Q5 in the path | Higher: 5.28 V boost output | **1.56–1.71 A (CALC)** | about the same |
| Thermal (IC) | RθJA 142.7 °C/W (DS) | + LDO 0.28 × 0.65 ≈ 0.18 W | RθJA 117.5 °C/W (DS 7.4; 65.8 on TI EVM). M1 +about 17 °C, M2 burst +about 55 °C (CALC, 70 % of loss in IC ASSUME) | + FET |
| Availability | LCSC C919459 | + LCSC C28191 | LCSC C22382287 (281 on the page, cached 25 Nov; **re-check**) | LTC4365 not checked at JLC |
| Area / parts | 15 parts in power | 13 + LDO + 2 caps | **9 parts** (U4, L1, C9, C14, C10–C13, F1) | +6–8 parts + bulk |
| Student practicality | THT TL431 parts | SMD | All SMD by JLC; THT unchanged | More SMD; needs a reviewed design |

### Decision

**C1 is implemented in the candidate.** It is the best-supported option, because it is the only one whose normal-operation output and fault current both rest on DS guaranteed numbers. It also removes the external divider, which was the most likely single-fault path.

**It does not meet P1 (single-fault over-voltage).** If the FB–VIN connection opens, the part's behaviour is not stated by TI. The defensible worst case is the OVP ceiling of up to 6.0 V, which is above the SK6812 (5.5 V abs max) and PMS5003 (5.5 V max).

C2 would close that gap only if the LTC4365's response time were guaranteed at 5 V. It is not (DS: timing given at 12 V only), so C2 is **UNRESOLVED** (FAULT-ANALYSIS F-1). **Update (9 Dec):** P1b is NOT MET and is mandatory v2.2 requirement V22-1; it is not accepted as a residual risk, and no reviewer is available (AQS-STATUS-AND-REQUIREMENTS.md).

### What a reviewer might reasonably decide differently
- Keep B2 with a different LDO that has a guaranteed dropout and accuracy at a 0.3–0.4 V headroom. No such part was qualified here.
- Keep board reverse-polarity protection (option B of v2.0). C1 does not need it to work, and it can be re-added if E-1 is decided that way.

---

## D2. LP38692 — answers to the 10 questions

Source: TI LP38692, SNVS322M [S5]. The v2.0 proposal's numbers are in its `calc/`. The re-calculation is in section 6 of `calc-output-v2.1.txt`.

| # | Question | Answer | Basis |
|---|---|---|---|
| 1 | Max 5.25 V guaranteed at VIN 5.135–5.42 V? | **No.** The ±5 % accuracy row is specified for VIN ≥ VOUT + 1 V (6.0 V). At 5.135–5.42 V the condition is never met, and no other row bounds VOUT. | DS |
| 2 | Required minimum output at the actual load? | **No.** Below the accuracy condition, VOUT ≈ VIN − dropout. The dropout max is given at only two currents (100 mV at 0.1 A, 800 mV at 1 A). At 650 mA, the modelled 5V min is 4.48–4.62 V (CALC), against 4.5 V needed by the PMS5003 and AHCT125. | DS + CALC |
| 3 | Dropout calculations valid? | **Not as a bound.** v2.0 used them to claim ≥ 4.6 V. Two DS points do not define the curve between them. | DS |
| 4 | Linear interpolation justified? | **No.** Nothing in the DS says dropout is linear in current. A resistive model through the 1 A max (0.8 Ω) or 1 Ω gives lower results. | CALC |
| 5 | Typical transient establishes a guaranteed limit? | **No.** The line and load transients are plots, typical, with no limits. | DS |
| 6 | Boost feedback fault? | The boost goes to OVP 5.5–6.0 V. LDO VIN is then 5.5–6.0 V, still below VOUT + 1 V, so the output is **not bounded by any DS row**. The previous "≤ 5.25 V" claim is withdrawn. | DS |
| 7 | LDO pass-element short? | 5V = boost output 5.135–5.42 V (CALC from the 787k/100k divider). Below 5.5 V, but it removes the only regulation margin. | CALC |
| 8 | Start-up / shutdown? | No soft start or sequencing is specified. The output tracks the input during the boost soft start; the overshoot at start: UNKNOWN. At shutdown, the PMS and loads see a slow collapse with no defined order. | DS (absence) |
| 9 | Output capacitor and ESR? | COUT ≥ 1 µF ceramic with ESR 5–500 mΩ (per the v2.0 reading). The proposed 22 µF X5R would meet the minimum. The ESR window at the board's real capacitors: **UNKNOWN**, as MLCC ESR is often below 5 mΩ at high frequency. | DS |
| 10 | Thermal on the real PCB? | At 0.65 A × about 0.28 V headroom ≈ 0.18 W. With 68.5 °C/W (DS, JEDEC board) that is +12 °C: acceptable on paper. But the proposed board copper is not the JEDEC board: UNKNOWN. | DS + CALC |

**Result:** the LP38692 cannot provide the guarantees B2 relied on, so it is removed from the candidate (B2 rejected). C1 makes the LDO unnecessary because the boost itself has a guaranteed fixed output.

---

## D3. Over-voltage protection, from first principles

**Downstream limits:**

| Part | Limit | Source |
|---|---|---|
| SK6812 VDD | abs max 5.5 V | DS [S8] |
| PMS5003 | 4.5–5.5 V; no abs max given | DS [S12] |
| SN74AHCT125 | 4.5–5.5 V recommended, 7 V abs | DS [S16] |
| XIAO via D1 (SGM6029) | 5.5 V operating, 6 V abs | Peer review notes; SGM DS not re-read here: re-check |
| MiCS5524 breakout | UNKNOWN | — |
| OLED module | UNKNOWN | — |

**So the target is: 5V ≤ 5.5 V in normal operation and after any single fault.**

| Concept | Normal V | Tolerance | Trip | Guaranteed response | Max fault current | Effective C | Energy | Overshoot (CALC) | Disconnect | Downstream max | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| TL431 + P-FET cut-off (v1.4) | 4.72–4.98 | 0.1 % divider, TL431B 0.5 % | 5.200–5.335 V | **none in DS** | **unbounded** (TPS61023) | 15–32 µF | — | cannot compute | gate RC (not guaranteed) | — | **Unresolved → removed** |
| LDO after boost (v2.0 B2) | not guaranteed | — | n/a | n/a | — | — | — | — | — | 5.5–6.0 V into the LDO, output not bounded | **Unresolved → removed** |
| TPS610333 internal OVP (C1) | 4.93–5.07 | DS | 5.5/5.75/6.0 V | **none in DS** | valley ≤ 2.25 A, peak ≤ about 3.2 A | 15–40 µF | ½·L·I² ≈ 6 µJ | 5.53–6.07 V + 0.03–0.09 V per µs of delay | stops switching | **up to about 6.1 V +** | **Does not meet P1** |
| TPS25947 eFuse OVLO | — | OVLO 1.183–1.223 V ref | set by divider | tOVLO 1.2 µs **typ only** | as C1 | — | — | not boundable | — | — | **Unresolved** |
| TPS25200 clamp (5.25–5.55 V) | — | clamp 5.25/5.4/5.55 V | clamp, not a trip | 0.6 µs "for reference only" | — | — | — | clamp max 5.55 V > 5.5 V | — | 5.55 V | **Fails by 50 mV at its DS max** |
| LTC4365 after boost (C2) | — | VOV 492.5–507.5 mV ref | set by divider, e.g. 5.25–5.35 V | tFAULT 2 µs max **at 12 V only**, gate off 4 µs max | ≤ about 1.3 A into C (CALC from the valley limit) | ≥ 100 µF | — | +16–78 mV in 6 µs (100–500 µF) → about 5.37–5.43 V | about 6 µs | ≤ 5.5 V **on paper** | **Unresolved** (5 V timing not specified) |
| Crowbar SCR/TVS on 5V | — | — | — | — | the boost limits at 2.25 A valley; F1 does not see it (boost side) | — | — | holding at ≤ 5.5 V for an indefinite time needs a dissipating part | — | — | **Not pursued**: sustained dissipation, no suitable DS-qualified part found |
| Zener/TVS clamp only | — | — | — | — | up to 2.25 A × 5.5 V ≈ 12 W continuous | — | — | — | — | — | **Rejected** (same failure as the v1.3 P6KE TVS) |

**Conclusion:** no concept that can be proven from DS numbers alone was found. The candidate does the following:
- It removes the divider fault paths (C1).
- It bounds the fault current (C1).
- It keeps the FB–VIN connection as a direct trace between adjacent pins 5 and 3 of U4 (CAD: 0.3 mm F.Cu track through the pad rows, no via).
- It leaves P1b **NOT MET**. Update (9 Dec): P1b is mandatory v2.2 requirement V22-1, not a residual risk; the FB strap routing is V22-3.

---

## D4. Battery and charger connection

| Decision | Choice | Why | Trade-off |
|---|---|---|---|
| Where the pack connects | #4755 BATT JST (Adafruit's intended use) | BQ24074 sees the pack directly, so a PCM-tripped pack has a defined recharge/wake path through the charger (DS BQ24074 pre-charge) | Board reverse-polarity protection removed (E-1). Pack and module are keyed JST-PH; Adafruit states the polarity matches. |
| Charge current | Leave the module as supplied (1 A jumper, 0.80–0.97 A DS). **Recommend** the engineer considers Adafruit's documented 0.5 A setting. | 0.5 C is gentler on the cell and halves charger heat | Not changed by us. It is a module jumper: qualified review required. |
| TS / temperature | **Not changed.** Module ties TS to a fixed 10 k (no sensing). The pack's 0–45 °C charge window (MFR) is **not enforced**. | Fitting an NTC needs a pack that has one (the #2011 does not expose one: UNKNOWN), and the BQ24074 hot threshold with a 10 k NTC is about 47–55 °C (CALC from DS), above 45 °C | **P6 not met.** Open item for qualified review. |
| Timers | **Not changed.** TMR grounded on the module (timers off). | — | No safety timer backs up termination. Open item. |

---

## D5. Fuse F1

- **Kept:** Littelfuse 0251002.MXL (2 A very fast).
- **Moved:** into the #4755 OUT line.
- **Why kept:**
  - It is the only fuse whose DS we have read (47.3 mΩ, melting I²t 0.405 A²s, 400 % ≤ 30 ms).
  - Its continuous use in M1 is 37 % of the 75 %-derated rating (CALC).

**Concerns found:**
1. The M2 burst at a 3.0 V cell reaches 1.56–1.71 A, which is 104–114 % of 1.5 A (CALC). It is a ms-scale burst, so heating follows I²t. The pulse-cycling derating, however, is UNKNOWN.
2. Temperature re-rating is UNKNOWN.
3. The DC interrupting rating must be re-read from the 251 DS before release. The value is not recorded in this pass.

**Alternatives** (2.5 A or 3 A in the same 251 series, or a PTC) were **not** evaluated with manufacturer curves in this pass. That is open item M-6.

A larger fuse also raises the current that the J3 switch wiring and the BQ24074 must survive. So the choice depends on:
- the BQ24074 battery-path short protection (DS VO(SC2), 250 µs deglitch);
- the pack PCM short-circuit delay (UNKNOWN).

---

## D6. LED1 footprint

Opsco B/1 numbers pins 1 GND, 2 DIN, 3 VDD, 4 DOUT, unlike WS2812B. A dedicated footprint numbered as the B/1 sheet was made. Pad size is 1.8 × 1.2 mm (recommended land). Pin-1 marks (Fab chamfer, silk triangle) are at pad 1 (GND, bottom-right in the top view).

The physical net per corner is the same as v1.4, so the routing is unchanged. The corner mapping relies on the 9 Dec reading of the drawing; it must be confirmed independently (M-3).

## D7. What was deliberately not changed

- The XIAO, sensors, AHCT125, D1 and the buzzer circuits. No supported correction was identified that could be made without a new part qualification.
- AHCT125 Ioff behaviour is UNKNOWN (DS has no Ioff row). An Ioff-rated buffer such as the SN74LV1T125 class was not qualified here (M-9).
