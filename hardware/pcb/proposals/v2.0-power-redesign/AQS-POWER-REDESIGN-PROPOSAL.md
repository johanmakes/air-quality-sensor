# AQS v2.0 Power Redesign Proposal

Date: 9 Dec 2026.

**Status: PROPOSAL, READY FOR INDEPENDENT ENGINEERING REVIEW.**

- This is not a design release. No schematic, PCB or Gerber has been changed or created. v1.4 is untouched (26/26 checksums).
- Nothing has been built or tested. All performance numbers are DS or CALC.
- Evidence labels and sources: see `AQS-v1.4-FINAL-ENGINEERING-AUDIT.md` and `REFERENCES.md`.

No new battery-protection or over-voltage circuit is implemented here. The architecture below is documented in full so that a qualified reviewer can judge it before anyone draws it.

---

## 1. Requirements the power system must meet

| # | Requirement | Source |
|---|---|---|
| P1 | The 5V rail must stay ≤ 5.5 V in normal operation and after any **single** fault. | SK6812 VDD max 5.5 V [S8]; PMS5003 5.5 V max [S12]; AHCT125 VCC 5.5 V [S16] |
| P2 | The 5V rail must be ≥ 4.5 V at the worst load. | PMS5003 4.5 V min; AHCT125 4.5 V min |
| P3 | The XIAO's 3V3 must be ≥ 3.0 V at the TX peak. | ESP32-S3 VDD 3.0 V min [S11] |
| P4 | The pack's PCM must never be bypassed. There must be a defined path to recharge a tripped pack. | User rule 7; H5 |
| P5 | No current from the pack may bypass a fuse or the PCM. | User rule 7 |
| P6 | Charging only inside the pack's 0–45 °C window. | [S18]; H14 |
| P7 | Everything can be assembled by JLC (SMD) plus a student (THT). | Project constraint |
| P8 | Firmware is not protection. | User rule |

---

## 2. Architectures compared

| | **A** | **B** | **B2 (recommended)** | **C** |
|---|---|---|---|---|
| Summary | v1.4 + eFuse OVLO + 2 × 22 µF + layout fix + Q2 copper; TL431 cut-off kept | v1.4 battery path kept; boost 5.28 V + LP38692 LDO; TL431 cut-off removed | Pack plugs into #4755; J1/Q2/Q5/Q6/R24/R25 removed; boost 5.28 V + LDO; cut-off removed; NTC to TS (review) | B2 + TPS259470 eFuse after the LDO |
| P1 single fault | **Not establishable**: detect-and-disconnect race, no TPS61023 max current (X8) | ≤ 5.25 V steady state (LDO DS); LDO short → ≤ 5.43 V (CALC) | Same as B | Same as B; eFuse adds a third barrier |
| P1 transient | UNKNOWN | UNKNOWN (LDO plots only) | UNKNOWN (LDO plots only) | UNKNOWN |
| Double fault | 6.0–6.2 V | 6.0–6.2 V | 6.0–6.2 V | eFuse OVLO might act; time not guaranteed (tOVLO 1.2 µs typ only) |
| P2 worst 5V | 4.62 V (earlier CALC) | 4.61 V at 650 mA (dropout interpolation, CALC) | 4.61 V | 4.58 V (eFuse RON ≤ 45 mΩ, CALC) |
| P4 tripped pack | **No defined path** (H5) | **No defined path** (H5) | Defined: BQ24074 sees the pack directly (MFR intended use) | Defined |
| Reverse pack | Protected (Q2/Q5/Q6) | Protected | **Not protected on the board.** Relies on the keyed JST PH and the Adafruit-matched pack | Not protected |
| Q2 SOA in a short (H8) | Not within margin | Not within margin | Removed | Removed |
| Standby drain (R24 path) | 42 µA | 42 µA | 0 (path removed) | eFuse IQ 428–610 µA when on |
| Part count change | +8–10 | +4, −10 | +4, −16 | about +11, −16 |
| Hand-solder difficulty | eFuse 0.2 mm gaps (RPW0010A): JLC only | Easy | Easy | eFuse JLC only |
| Battery current at M1 (3.0 V cell) | ≈ 0.52 A | ≈ 0.55 A | 0.53–0.55 A | ≈ 0.55 A |

### Why B2

1. It is the only option that meets **both** P1 (single-fault bound from a datasheet number) **and** P4 (a defined recharge path for a tripped pack).
2. It removes the two parts whose stress was outside margin (Q2 SOA, H8) or not defensible (the TL431 race, H1).
3. It uses the charger module the way the manufacturer intends: the pack on the module's own JST.

### What B2 gives up (an honest trade-off for the student and the engineer to decide)

**Board-level reverse-polarity protection.**

- v1.2 added it at the student's request.
- In B2, protection against a reversed pack depends on:
  - the keyed JST PH connector;
  - using only the Adafruit 2011 pack, whose polarity matches the #4755 (pin 1 GND, pin 2 + [S6]);
  - a written rule: never use a pack from another vendor without checking its polarity with a meter.
- If a reversed pack is connected, the BQ24074 BAT pin sees a negative voltage beyond its abs max, and the pack's PCM is the only current limit (thresholds UNKNOWN, H4). **This is a real residual risk.**
- If the student or the engineer requires board-level reverse protection, choose **B**. B keeps J1/Q2/Q5/Q6 and solves P1, but leaves H5 and H8 open.

### Alternatives considered and not pursued

- **A fixed-output boost** (internal feedback divider): removes the most likely FB fault (an open resistor or a bad solder joint). No part was researched for this proposal, so none is named.
- **Lowering the boost set point only:** does not help the fault case.
- **An eFuse alone** (A or C): cannot bound the transient, for the same reason as X8. Its 0.2 mm land gaps also need JLC assembly. Option C remains possible if the engineer wants a third barrier.

---

## 3. Recommended architecture B2: block diagram

```
Adafruit 2011 pack (PCM inside)
   │ JST-PH, pin 1 GND, pin 2 +   (plugs straight into the #4755 BATT socket)
   ▼
#4755 (BQ24074): USB-C in, charge 0.80–0.97 A, load sharing
   │ OUT ──(wire)── J2.3 [CHG_OUT]        GND ──(wire)── J2.2 and J2.4 [GND]
   ▼
F1 2 A very fast (moved here from the battery side)
   ▼
J3 → panel rocker switch → [BAT] ── C2 100 µF, R1/R2 divider to GPIO2
   ▼
U4 TPS61023 boost, R26 787k / R27 100k 0.1 % → 5.135–5.420 V [5V_RAW]
   C10, C11, C12, C13 22 µF (C12/C13 new)
   ▼
U5 LP38692MP-5.0 LDO (new) → [5V] 4.75–5.25 V in regulation (DS ±5 %)
   C14 10 µF ceramic at U5 OUT (new); C1 bulk: engineer to decide
   ▼
PMS5003, MiCS, LED1, U2, buzzer;  D1 → XIAO 5V pin → XIAO 3V3
```

Optional, needs qualified review: a 10 kΩ NTC on the pack wired to the #4755 TS pin (THERM jumper cut), or a pack with an integrated NTC (H14).

---

## 4. Change table

Each change is **proposed only** and recorded here (user rule 10).

| Ref | Current design (v1.4) | Proposed design (v2.0) | Reason | Evidence | Consequences |
|---|---|---|---|---|---|
| D-1 | U4/L1/C9–C11 in a row; the output loop runs through the board | Re-place per TI Fig 10-1 (section 5) | H3 | DS [S1] Fig 10-1 + CAD | Re-route of the boost area (about 12 × 10 mm) |
| D-2 | No LDO; Q3/U3/Q4 cut-off after the boost | Add U5 LP38692MP-5.0 (C28191) between 5V_RAW and 5V | H1: DS-bounded steady state | DS [S5]: ±5 % over −40 to 125 °C with VIN ≥ VOUT + 1 V | 5V min 4.61 V at 650 mA; about 6 % more battery current; the transient bound is UNKNOWN |
| D-2a | R26 715k | R26 787k 0.1 % (LCSC part number **not found**: UNKNOWN) | Give the LDO headroom | DS VFB [S1]: 5.135/5.278/5.420 V | Boost max 5.43 V incl. ripple. It still stays < 5.5 V if the LDO fails short |
| D-2b | Q3, U3, Q4, R18–R23, C8 | Remove | Function replaced; it was not defensible (H1) | CALC section 7 | 10 parts fewer; frees space at (39.5, 53.5) |
| D-3 | C10 + C11 (effective 15–32 µF) | Add C12, C13: CL31A226KAHNNNE (C12891) | Lower ripple and output impedance; LDO input capacitance | DS [S1]: COUT 4–1000 µF effective | Effective 30–64 µF (CALC, DC bias) |
| D-3a | — | C14 10 µF X7R ceramic at U5 OUT; ≥ 1 µF ceramic at U5 IN (C12/C13 count if within about 5 mm) | LDO stability: ≥ 1 µF ceramic, ESR 5–500 mΩ | DS [S5] | The C1 electrolytic (ESR 0.3–1.0 Ω) in parallel: its effect on the ESR window is **not specified**, so the engineer decides |
| D-4 | Q2/Q5 on small copper | **Obsolete in B2** (Q2/Q5 removed). Keep only if B is chosen | H7 | — | — |
| D-5 | F1 on the battery side (J1 → F1) | F1 in CHG_OUT, between J2.3 and J3 | J1 is removed; F1 still protects all board wiring | DS [S10] | The wiring from the pack to the #4755 is protected by the PCM only (as in Adafruit's intended use) |
| D-6 | J1, Q2, Q5, Q6, R24, R25 | Remove; the pack plugs into the #4755 BATT JST | H5, H8 | MFR [S6] | Reverse protection lost (section 2) |
| D-7 | J2: 1 LIPO, 2 GND, 3 OUT, 4 GND | J2: 1 NC (or a second OUT pad), 2 GND, 3 OUT, 4 GND | Fewer wires; no LIPO wire to swap | CAD | Harness change |
| D-8 | TS fixed 10 kΩ on the module | NTC on TS (cut the THERM jumper), **or** a pack with an NTC | H14 | DS [S7] TS window | **Module modification: needs qualified review** |
| D-9 | WS2812B footprint for the SK6812 | Dedicated SK6812 footprint numbered per Opsco (1 GND, 2 DIN, 3 VDD, 4 DOUT) | H15 | DS [S8] | CPL/BOM regenerated |
| D-10 | Firmware: none for low battery | Low-battery stress reduction ≥ 3.3 V (estimated cell), load staggering | H6, H16 | — | **Not protection** (P8) |

---

## 5. Boost placement plan (D-1)

This follows TI Figure 10-1 [S1], adapted to the DRL footprint (CAD pad positions).

1. **U4 stays at about (31, 58).** Its VOUT (pin 6) and GND (pin 4) are on the right-hand side. FB (pin 1) is top-left. BAT is pins 2 and 3.
2. **L1 moves directly below U4**, so that SW (pin 5) runs **under the package** through the 0.81 mm inner gap to L1's nearest pad. The SW copper area should be as small as possible. No SW vias.
3. **C10–C13 sit at the VOUT and GND pins**, bridging a short VOUT/GND split on F.Cu. The first 22 µF goes within about 1 mm of pins 6 and 4.
4. **The GND return:**
   - A via field (≥ 6 vias, 0.3 mm drill) next to the C10–C13 GND pads and U4 pin 4 into the B.Cu GND pour.
   - Keep the existing BOOST_GND_KEEP track keep-out so that B.Cu stays a solid plane under the loop.
5. **C9 moves to the left of U4**, at the BAT pins, with its own GND vias.
6. **The FB network** (R26/R27) sits next to pin 1, away from SW and L1. Its sense point is at C10's VOUT pad, and its GND at the quiet side of the via field.
7. **U5 (LDO)** goes in the freed Q3/U3 area around (39.5, 53.5):
   - The input is short-tracked from the C10–C13 bank.
   - C14 is at the OUT pin.
   - The tab/GND copper is for heat: about 0.44 W worst normal, 0.94 W burst in a fault (CALC).
8. **Keep U5 and U4 away from the BME680 corner** (the keep-out strips at x > 60 mm, y > 49 mm, CAD).
9. **J2/F1/J3 wiring area:** the CHG_OUT copper must be wide enough for 1.7 A bursts. The width is for the engineer and the KiCad calculator; it was not calculated here.

**Not established:** parasitic inductance, ripple measured on a real layout, EMI. These need the engineer's layout review and, later, measurement by a qualified person.

---

## 6. Expected performance (CALC, not tested)

| Quantity | v1.4 | B2 | Basis |
|---|---|---|---|
| 5V normal range | 4.72–4.98 V | 4.75–5.25 V (LDO ±5 %) | DS |
| 5V min at 650 mA peak | 4.62 V | 4.61 V | CALC (dropout interpolation, max curve) |
| 5V after a boost FB fault | 5.5–6.0 V + overshoot, cut-off race unbounded | ≤ 5.25 V steady state; transient UNKNOWN | DS + CALC |
| 5V after an LDO short | — | ≤ 5.43 V | CALC |
| 5V double fault | 6.0–6.2 V | 6.0–6.2 V | DS + ASSUME overshoot |
| Battery current at M1, 3.0 V cell | 0.49–0.52 A | 0.53–0.55 A | CALC |
| Battery current at M2, 3.0 V cell | 1.60–1.69 A | 1.58–1.66 A | CALC |
| F1 continuous loading | 35 % | 37 % | CALC |
| XIAO margin to 3.0 V at peak | +0.39 V | +0.37 to +0.52 V | CALC |
| LDO dissipation | — | 76 mW typ (M1), 0.44 W worst (M3), 0.94 W burst in fault | CALC, RθJA 68.5 °C/W (DS) → +5 / +30 / +65 °C |
| Standby drain from the board (switch off) | 42 µA (R24) | ≈ 0 from the board; #4755 and PCM quiescent UNKNOWN | CAD + UNKNOWN |
| Run time, M1, 2000 mAh × 85 % usable (ASSUME), 3.7 V average cell | ≈ 4.2 h (0.40 A) | ≈ 3.9 h (0.43 A) | CALC |
| Run time, M4 | ≈ 13 h (0.13 A) | ≈ 12 h (0.14 A) | CALC |

---

## 7. What the proposal does **not** establish

1. The transient bound of the LDO output during a boost runaway (only typical plots exist).
2. The PCM thresholds and delays (H4), including whether switch-on in-rush trips it (H18).
3. The LP38692 pin table and EN handling. This must be read from SNVS322M before any schematic; it was not recorded in this review.
4. An LCSC part number and stock for R26 787k 0.1 %; prices and stock for every new part (not checked).
5. The NTC and TS divider values for D-8 (this needs the actual NTC curve and the review).
6. The layout itself: section 5 is a plan, not a routed board.
7. Anything measured.

## 8. Path from here

1. An independent engineer reviews this proposal and `AQS-ENGINEERING-HANDOFF-v2.md`.
2. The student and the engineer decide B2 vs B (reverse polarity), and D-8.
3. Only after that: create `pcb/v2.0/` as a new folder (v1.4 untouched), implement the approved changes, and run DRC + ERC (KiCad 8/9) + a JLC preview.
4. The engineer does a manufacturing review. Then the student orders, if approved.
