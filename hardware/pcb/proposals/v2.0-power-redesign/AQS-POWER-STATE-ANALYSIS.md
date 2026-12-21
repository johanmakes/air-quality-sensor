# AQS Power-State Analysis (v1.4 and proposed v2.0 "B2")

Date: 9 Dec 2026. This is CAD reasoning plus DS values. **Nothing has been tested.** Sources [S#] are in `REFERENCES.md`.

## Sources of power

There are three sources:

- the pack;
- USB-C into the #4755 charger;
- USB-C into the XIAO (the programming cable).

## Switches

- **J3 rocker:** the only power switch.
- **The pack PCM:** can open on its own (thresholds UNKNOWN, H4).

## Paths that matter (CAD)

- The #4755 OUT goes to J2.3 [CHG_OUT], then to J3, then to [BAT], then to U4. In B2 it also passes F1 before J3.
- 5V goes through D1 1N5817 (anode 5V, cathode XIAO_5V) to the XIAO 5V pin.
  - The XIAO 5V pin is its USB VBUS (MFR [S15]).
  - From there: the XIAO's internal LMBR4010 → SGM6029 buck → 3V3.
- The XIAO GPIOs reach 5V-domain parts in four places:
  - GPIO43 TX → R11 1 kΩ → PMS RX.
  - GPIO7 → R12 1 kΩ → PMS SET.
  - GPIO9 → U2 input (LED path).
  - GPIO4 → U2 input (MiCS heater path), with R5 100 kΩ pull-up to 3V3.

---

## 1. Steady states

| # | Pack | #4755 USB | XIAO USB | J3 | v1.4 behaviour | B2 behaviour | Concern |
|---|---|---|---|---|---|---|---|
| S1 | Present | — | — | OFF | Board unpowered. The pack drains through R24/Q6 (42 µA) plus the #4755 and PCM quiescent current | Board unpowered. The R24 path is gone; #4755 + PCM quiescent UNKNOWN | Storage drain (R22) |
| S2 | Present | — | — | ON | Pack → J1/F1/Q2 → #4755 BAT FET → OUT → boost 4.85 V → Q3 → 5V | Pack → #4755 BAT FET → OUT → F1 → boost 5.28 V → LDO → 5V | Normal. Path R 330 / 177 mΩ |
| S3 | Present | Yes | — | OFF | Charges at 0.80–0.97 A; board off | Same | Timers off, TS fixed (H14) |
| S4 | Present | Yes | — | ON | OUT ≈ 4.4 V (VO(REG) 4.3–4.5 V) feeds the boost; the charge current is reduced by DPPM when the system needs it | Same | ILIM 1.50–1.72 A; a weak USB port droops |
| S5 | Absent | Yes | — | ON | Runs from USB only | Same | Peaks above the port's limit: VBUS droops, BQ24074 DPPM |
| S6 | Absent | — | — | any | Off | Off | — |
| S7 | any | any | Yes | OFF | XIAO powered from its USB. D1 is reverse-biased, so it does not feed 5V | Same | **Back-feed into the unpowered 5V domain through signal pins** (section 3) |
| S8 | any | any | Yes | ON | Board 5V − D1 drop (≈ 4.4–4.6 V) vs USB VBUS (≈ 5 V): USB normally wins | Same (5V ≈ 5.0 V) | If the host is **unpowered**, the board drives its VBUS through D1 (section 3) |
| S9 | Tripped (PCM open) | — | — | ON | No output; device dead | Same | — |
| S10 | Tripped | Yes | — | any | **No defined charging path**: Q5/Q6 gates undefined when BATT_NEG_IN floats (H5) | The BQ24074 sees the pack directly and pre-charges it. Recovery depends on the PCM releasing on charger connection: standard behaviour (ASSUME), code-101 UNKNOWN | B2 fixes H5, subject to H4 |
| S11 | Reversed | — | — | any | Q2/Q5/Q6 block it (CALC) | **Not blocked on the board.** BQ24074 BAT below its abs min; the PCM is the only current limit | R06: a decision for the student and the engineer |

---

## 2. Transitions

### T1. Switch ON (S1 → S2)

1. J3 connects OUT to [BAT] with C2 100 µF + C9 10 µF.
   - In-rush: an ideal ≈ 11 A for τ ≈ 33 µs in v1.4. ESR-limited ≈ 3–10 A (CALC).
   - The BQ24074 OUT short detection has a 250 µs deglitch, so it is not reached on paper (DS [S7]).
   - The **PCM short-circuit delay is UNKNOWN** (H18).
2. U4 starts.
   - Pre-charge 200–350 mA while VOUT < 0.4 V, then a 700 µs typical soft start (DS [S1]).
   - EN is tied to VIN (CAD), so the boost starts once BAT exceeds its UVLO (value: see [S1]).
3. **v1.4:** Q3 is held on by R22 (default on), so 5V follows 5V_RAW. The cut-off is only active above its trip point.
   **B2:** the LDO follows its input, minus dropout. The 5V rise is about as fast as the boost soft start.
4. The XIAO starts when its 3V3 rises. Its reset and brown-out are internal.
   - The GPIOs are inputs or default until the firmware runs.
   - R5 pulls MICS_HEAT_OFF high, so the heater is off by design intent (UNVERIFIED against the Adafruit 3199 EN polarity).
   - R6 pulls LED_CTRL low, so the LED gets no data.
5. The PMS5003 fan starts as soon as 5V is present: +100 mA in-rush (ASSUME).
   - The firmware cannot prevent this: PMS SET floats high through R12 until the GPIO is driven, and the PMS's internal pull-up is ASSUME.
   - This is the M2 overlap risk at boot. A Wi-Fi start straight after boot adds the TX peak, so the firmware should wait about 1 s before starting Wi-Fi (stress reduction).
6. **ESP32-S3 boot log:** the ROM prints on U0TXD = GPIO43 = PMS RX. The PMS receives bytes at power-up. The PMS is expected to ignore invalid frames (ASSUME). Harmless, but noted.

### T2. Switch OFF (S2 → S1)

1. [BAT] decays through the loads.
2. The boost stops at its UVLO. The LDO drops out, and 5V falls.
3. The XIAO brown-out resets the ESP32.
4. **Risk:** a flash (NVS) write in progress can be corrupted.
   - Firmware: write the NVS only when VBAT_ADC is above the low threshold, and keep writes short.
   - This is a data-integrity matter, not a safety one.

### T3. USB into the #4755 while running (S2 → S4)

- OUT switches from battery-supplied to input-supplied, at ≈ 4.4 V.
- A brief OUT dip during the changeover is UNKNOWN (DS transient plots not read).
- The boost input range covers both, so no reset is expected (ASSUME).

### T4. USB out of the #4755 while running (S4 → S2)

- OUT falls to the battery voltage minus the FET drop.
- The BQ24074 supplement mode covers this (DS).

### T5. The PCM trips while running (S2 → S9), from over-discharge or over-current

- The pack output opens and the board dies.
- **v1.4:** S10 problem (H5).
- **B2:** plugging in USB recovers it, subject to H4.

### T6. The pack is unplugged while running on USB (S4 → S5)

- The BQ24074 continues from USB.
- The BQ24074 battery-detection behaviour is not analysed here.

---

## 3. Back-feed analysis

| Path | When | Magnitude | Evidence | Effect | Proposed handling |
|---|---|---|---|---|---|
| BF1: board 5V → D1 → XIAO 5V pin = VBUS → USB host | S8 with the host's port unpowered (laptop off) | Host VBUS held at ≈ 4.4–4.6 V; current set by the host's VBUS load (UNKNOWN) | CAD + MFR [S15] | USB devices are not supposed to drive VBUS. Small risk to the host; no risk to the battery | Procedure: switch the board off before plugging the XIAO into a computer, or accept it. Engineer judgement (E-9) |
| BF2: XIAO TX (idle high 3.3 V) → R11 1 kΩ → PMS RX → PMS internal clamp → 5V rail | S7 | ≈ 2.6 mA (CALC, (3.3 − 0.6 V)/1 kΩ, clamp assumed) | CALC + ASSUME | The 5V rail is partly powered through the PMS's input structure. Latch-up behaviour UNKNOWN | Firmware drives TX low (or sets it as an input) when VBAT_ADC ≈ 0 V. Stress reduction only |
| BF3: GPIO7 → R12 1 kΩ → PMS SET | S7 | ≤ 2.6 mA | As BF2 | As BF2 | As BF2 |
| BF4: GPIO9 / GPIO4 / R5 → U2 inputs | S7 | R5: ≤ 33 µA. GPIO driven high: UNKNOWN (no Ioff spec [S16]) | DS | Unknown | Firmware keeps these low in S7 |
| BF5: 5V → XIAO → 3V3 → OLED/BME | S2 | Normal path | — | — | — |
| BF6: USB VBUS of the XIAO → D1 → 5V | S7 | Blocked by D1 (reverse-biased) | CAD | None | — |
| BF7: #4755 OUT → J2.1 LIPO (v1.4 only, if the wires are swapped) | Wiring error | Up to the charger and USB limits | CAD | Bypasses the charge limits | B2 removes the LIPO wire (D-7) |

**Firmware handling (BF2–BF4):**

- It needs a reliable "board off" detection. VBAT_ADC reads [BAT], after the switch, so it is 0 V when J3 is off. That is a suitable signal (CAD).
- It is stress reduction, not protection.

---

## 4. Start-up sequence summary (B2)

The times are from DS typicals. The order is CALC reasoning.

| Time from J3 closing | Event |
|---|---|
| 0–50 µs | C2/C9 in-rush (H18) |
| ≈ 0.1–1 ms | Boost pre-charge, then soft start (700 µs typical) |
| ≈ 1 ms | 5V_RAW ≈ 5.28 V; LDO output ≈ 5.0 V. PMS fan in-rush. MiCS heater state set by U2 / R5 |
| ≈ 1–2 ms | XIAO 3V3 rises; ESP32 power-on reset |
| ≈ 50–300 ms | Boot ROM log on GPIO43 → PMS RX; app starts |
| App start | Firmware: set all 5V-domain outputs to a known state; MiCS heater per the schedule; PMS SET; read VBAT_ADC; wait about 1 s; then Wi-Fi |

---

## 5. Shutdown and low battery (B2)

- **Firmware low-battery state machine** (see the firmware architecture):
  - Estimate the cell voltage as VBAT_ADC + I_est × 0.177 Ω.
  - Below 3.4 V: warn, dim the LED and the display, and stop the buzzer.
  - Below 3.3 V: stop the PMS (SET low), switch the MiCS heater off, Wi-Fi off, show "charge me", then ESP32 deep sleep.
  - **Not protection.**
- In deep sleep the boost and LDO keep running and the 5V loads sit in standby:
  - PMS standby ≤ 200 µA [S12];
  - MiCS heater off;
  - LDO Iq 55–100 µA [S5];
  - boost Iq and the AHCT ICC as in their DS.
- The device cannot switch itself fully off. **The pack PCM's over-discharge cut-off is the final protection.** The user must switch J3 off.
