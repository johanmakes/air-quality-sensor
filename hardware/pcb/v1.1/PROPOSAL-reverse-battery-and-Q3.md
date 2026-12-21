# Proposal: reverse-battery hardware fix and a 40 V Q3

**Status:** PROPOSAL ONLY. **Nothing has been changed yet.** Dec 8, 2026.

**Labels used:**
- [DATASHEET] = read from the manufacturer's datasheet or product page
- [CALC] = my calculation
- [ASSUMPTION] = not verified

No hardware has been built or tested.

---

## 1. Reverse battery + USB

### 1.1 What's wrong with the current design

- Q2 (AO3401A, P, + line) has its gate on J1.1. Q5 (AO3400A, N, − line) has its gate on J1.2.
- With the battery reversed **and** the TP4056 powered from USB, the charger can lift Q2's source (B+) above its gate.
- Both FETs conduct if **4.263 − Vb > |Vth(Q2)| + Vth(Q5)**. With minimum thresholds (0.5 + 0.65 V) that means a reversed battery below **3.11 V** [CALC].
- The current is then limited only by the charger (≤ 1 A). Up to **about 7 W** lands in two SOT-23s, which destroys them [CALC].
- At root, the gate of Q2 is referenced to a battery pin, but its source is a node the charger can drive.

### 1.2 Options checked

| Option | Result |
|---|---|
| Dedicated ideal-diode / reverse-polarity ICs (TI LM66100, LM74610, LM74700 class) | **Rejected.** They block current flowing backwards [DATASHEET, LM66100: "reverse current blocking... switch off to stop the reverse current"]. The battery path must carry current **both ways** (discharging the battery, and charging it from the TP4056). An ideal diode in that path would stop charging. Using one would need separate charge and discharge paths, which the TP4056 module's shared B+/OUT+ node doesn't allow. |
| Higher-threshold FETs | **Rejected.** To close the gap, the minimum thresholds must add up to more than 1.9 V. But the guaranteed RDS(on) must still hold at Vgs = −2.5 V (the lowest battery). FETs with Vth(min) ≥ 1 V generally specify RDS(on) only at 4.5 V or 10 V, so the on-resistance at a low battery wouldn't be guaranteed. |
| Fuse or polyfuse | **Rejected.** The fault current (≤ 1 A, the charger limit) is the same size as normal charging, so a fuse can't tell them apart. |
| Series Schottky diode | **Rejected.** It can't carry charging current backwards, and it would lose about 0.35 V. |
| **Gate-control transistor for Q2 (recommended)** | Q2's gate is switched on by a small N-MOSFET whose gate and source sit **directly across the battery pins**. The charger can't influence that transistor, so with a reversed battery Q2's gate is held at its own source (Vgs = 0) whatever the charger does. |

### 1.3 Proposed circuit (recommended)

- **New Q6: onsemi BSS138LT1G**, SOT-23.
  - Gate = BATT_IN (J1.2, battery +). Source = BATT_NEG_IN (J1.1, battery −). Drain = new net Q2_GATE.
  - [DATASHEET, onsemi BSS138L] VDSS 50 V, VGS ±20 V, Vth 0.80–1.50 V at 1 mA, IDSS ≤ 0.5 µA at 25 °C.
- **New R24: 100 kΩ**, from Q2_GATE to BATT_POS (Q2 source). It holds Q2 off unless Q6 turns it on.
- **Q2 (AO3401A):** gate moves from BATT_NEG_IN to Q2_GATE. Its source and drain don't change.
- **Q5 (AO3400A):** unchanged, kept as a second barrier.
- Optional, recommended: **R25 1 kΩ** in series with Q5's gate, as ESD protection for the gate pin that faces the connector. It doesn't change DC behaviour.

### 1.4 How it behaves [CALC]

**Battery correct, 2.5 to 4.2 V:**
- Q6 has Vgs = Vbat ≥ 2.5 V, above its 1.5 V maximum threshold, so it turns on. It only has to sink R24's current: ≤ 4.2 V / 100 kΩ = 42 µA.
- The voltage across Q6 is ≤ 42 µA × 10 Ω (worst RDS(on), specified at 2.75 V) = 0.4 mV. At 2.5 V the datasheet gives no RDS(on), but Q6 is still 1 V above its maximum threshold and only needs µA, so the drop stays in the millivolts [CALC].
- So Q2's Vgs = −Vbat + 0.4 mV, effectively the same drive as today.
- **Q2's guaranteed RDS(on) holds:**
  - AO3401A ≤ 85 mΩ at Vgs = −2.5 V [DATASHEET, AOS].
  - At the lowest protected battery (2.5 V) the boost draws up to about 1.5 A [CALC: 3.8 W / 2.5 V].
  - Q2 loses 1.5² × 0.085 = **0.19 W**, a 24 °C rise at 125 °C/W. Q5 (≤ 48 mΩ at 2.5 V) loses 0.11 W.
- [ASSUMPTION] The TP4056 module's DW01A cuts off at about 2.4 V, just below the 2.5 V point where RDS(on) is guaranteed. The battery pack's own protection usually cuts off at 2.5–3.0 V first.
- Charging works as now: the channel conducts both ways.
- New standby drain: 42 µA, even with the rocker off. 3000 mAh / 42 µA ≈ 8 years, so negligible.

**Battery reversed, with or without USB, at any battery voltage:**
- Q6 has Vgs = −Vb, so it's off (−4.2 V is within its ±20 V rating).
- R24 holds Q2 at Vgs = 0, so Q2 is off. Its body diode (drain J1.2 → source B+) is reverse-biased, and the charger pushing B+ upward only reverse-biases it harder.
- **The loop can't close, whatever the FET thresholds.**
- Worst-case leakage:
  - Q6 IDSS ≤ 0.5 µA through R24 puts 0.05 V on Q2's gate, 10× below Q2's 0.5 V minimum threshold.
  - Q2 IDSS ≤ about 1 µA [ASSUMPTION, AOS figure not re-read].
  - Total ≲ 2 µA at ≤ 9 V, so **under 20 µW**, with no measurable temperature rise.
- Highest stress:
  - Q2 Vds ≤ Vb + 4.96 V ≈ 9.2 V (rated 30 V).
  - Q6 Vds ≤ 5 V (rated 50 V) [CALC; the TP4056-side voltage is clamped by the Q2/Q5 body diodes].
- At high temperature: Q6 IDSS rises to ≤ 5 µA at 125 °C [DATASHEET], giving 0.5 V on Q2's gate. But Q6 dissipates nothing in this state, so it only reaches 125 °C if the room does. Using **R24 = 47 kΩ** would halve this margin loss, at 89 µA standby drain. I'd keep 100 kΩ.

**Battery unplugged:** Q6's gate floats with J1 open. R24 holds Q2 off, which is harmless because no battery is connected.

### 1.5 Board impact

- **Copper and routing must change:** 2 new parts (Q6, R24), plus R25 if you want it, one new net (Q2_GATE), and Q2's gate trace moves. The area near J1/J2 is tight, so Q2/Q5 may need to shift a few mm.
- This is a real revision, so I'd call it **v1.2**.
- Everything is re-run: routing, DRC, schematic-vs-PCB, Gerbers, drill, CPL/BOM.
- New JLC-assembled parts: Q6 (BSS138), and R24/R25 as 0603 SMD. LCSC numbers are to be confirmed at order time.
- No case impact: the parts are under 1.2 mm tall.

---

## 2. Q3 voltage margin

### 2.1 Current limits

- Q3 = AO3401A, rated −30 V. The MT3608's maximum specified output is 28 V [DATASHEET].
- **Load-dump overshoot:** when Q3 trips while 0.65 A flows, the boost's inductor energy lands on its output capacitor. ΔV ≈ I·√(L/C) = 0.65 × √(22 µH / 22 µF) ≈ **0.65 V** [CALC; ASSUMPTION: the typical module's 22 µH and 22 µF]. A mis-set boost at 28 V could therefore reach **about 28.7 V**, leaving 1.3 V of margin.
- **A broken trimmer wiper (open feedback)** is a known failure of cheap MT3608 modules. The output then climbs until the chip's own switch limit. The MT3608 switch-pin maximum isn't stated on the datasheet pages I could read, so the voltage reached is **not established**, and it may exceed 30 V.
- Q3's trace parasitics at turn-off: about 50 nH × 0.65 A / 100 ns ≈ 0.3 V [CALC, estimate].

### 2.2 Proposed part: **Vishay Si2319CDS-T1-GE3** (LCSC C146287)

[DATASHEET, Vishay Si2319CDS]

| | AO3401A (now) | **Si2319CDS** (proposed) |
|---|---|---|
| VDS | −30 V | **−40 V** |
| VGS max | ±12 V | **±20 V** |
| Vth | −0.5 to −1.3 V | −1.2 to −2.5 V |
| RDS(on) max at −4.5 V | 60 mΩ | **108 mΩ** |
| IDSS max | — | −1 µA at −40 V |
| RθJA | 125 °C/W | 166 °C/W (steady state, max) |
| Package / pinout | SOT-23, G1 S2 D3 | SOT-23 (TO-236); KiCad's own Si2319CDS symbol extends TP0610T, so G1 S2 D3 too |

**Calculations [CALC]:**
- **Normal use:** gate at 0.21 V, so Vgs = −4.8 V, beyond the −4.5 V where the 108 mΩ is guaranteed and well past the −2.5 V maximum threshold.
  - Loss at 0.65 A: 0.65² × 0.108 = **46 mW**, a +7.6 °C rise.
  - Voltage drop: 70 mV, so the 5 V rail sits at about 4.93 V, still inside the PMS5003's 4.5–5.5 V range.
- **Tripped:** Vgs about −0.05 V against a 1.2 V minimum threshold, so it's off with a wider margin than today's 0.5 V.
- **Margin:**
  - Against 28 V + 0.65 V overshoot: **11.3 V** (today 1.3 V).
  - For the open-feedback case, Q3 now survives up to 40 V.
  - In that case the weakest parts become U3 (TL431, 37 V max) and R20. At 37 V: R20 dissipates (37 − 2.4) / 3267 = 10.6 mA → 0.37 W, within the Vishay MBB0207's 0.6 W rating but near its 0.4 W (125 °C film) figure. U3's REF current is ≈ 3 mA (max 10 mA).
- **Turn-on:** through R22 100 kΩ with Qg ≈ 7 nC, about 140 µs. That's a soft start for C1. Turn-off is fast (Q4 saturates).
- **Trip point:** unchanged at 5.20–5.41 V. The sense network is upstream of Q3.

### 2.3 Board impact

**No copper or routing change:** same SOT-23 footprint and same pin order. Only the schematic symbol and value, the BOM and the JLC CPL/BOM (C146287) change. Rotation stays the same (SOT-23, +180° JLC correction).

---

## 3. Recommendation

1. **Do both** as board revision **v1.2**: Q6 + R24 (+ optional R25) and the Si2319CDS for Q3.
2. Re-run everything: DRC, schematic-vs-PCB, Gerbers, drill, BOM, CPL.
3. Have it checked again before ordering.

If you want to keep the routing exactly as it is, the Q3 swap alone needs no copper change. The reverse-battery problem would then stay covered only by the "battery before USB" rule.

**Sources:**
- onsemi BSS138L datasheet
- Vishay Si2319CDS datasheet (vishay.com/docs/66709) and LCSC C146287
- TI LM66100 datasheet
- AOS AO3401A / AO3400A datasheets
- MT3608 datasheet (Aerosemi)
- UMW TP4056 datasheet
