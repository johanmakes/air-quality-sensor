# Update log: air-quality sensor carrier PCB, v1.1 → v1.2 (Dec 8, 2026)

**Status:** design checks pass. No physical board has been built or tested, so every electrical result below is a datasheet figure or a calculation. The full report is in REVIEW-v1.2.md.

## Board basics (unchanged)
- 90 × 70 mm, 2 layers, KiCad 7.0.11.
- Carrier board for a XIAO ESP32-S3.
- Power path:
  1. 1-cell LiPo into J1.
  2. Q2 (P-FET, plus line) and Q5 (N-FET, minus line).
  3. TP4056 module (B+/B-), out through OUT+.
  4. NKK CWT12AAS1 switch on J3.
  5. MT3608 boost set to 5.0 V (net 5V_RAW).
  6. Q3 over-voltage switch (TL431B U3 + 2N3906 Q4, trips at 5.20–5.41 V) onto the 5 V rail.

## Change 1: reverse-battery interlock (new Q6, R24, R25)
- **Problem in v1.1:** Q2's gate was tied directly to J1 minus. With a reversed battery below about 3.1 V and USB plugged in, Q2 and Q5 could both turn partly on. That could mean about 1 A and 7 W of heat.
- **Fix:**
  - Q6 = onsemi BSS138LT1G (LCSC C82045). Gate goes to J1 plus via R25, source to J1 minus, drain to Q2's gate (net Q2_GATE).
  - R24 = 100 kΩ 0603 (C25803), from Q2_GATE to TP4056 B+ (Q2's source).
  - R25 = 1 kΩ 0603 (C21190), from J1 plus to the gates of Q5 and Q6 (net REV_SENSE). The original proposal had R25 on Q5 only; the DC behaviour is the same.
- **Battery correct:** Q6 turns on (Vgs = Vbat, threshold 0.8–1.5 V) and pulls Q2's gate to J1 minus. Q2 works exactly as in v1.1, so charging, discharging and the voltage drop are unchanged.
  - Q6 carries only 42 µA, which also means 42 µA of standby drain (about 8 years to empty 3000 mAh).
  - Q6 dissipation is at most 0.18 mW.
- **Battery reversed, with or without USB:** Q6 is off (Vgs = −Vbat), and R24 holds Q2 at Vgs ≈ 0, so Q2 is off. Q2 sits in the only loop through the battery, so no fault current can flow.
  - Gate voltages and drain–source voltages all stay inside their ratings: Q2 blocks at most about 8.5 V against 30 V; Q6 sees about 4.3 V against 50 V.
  - Q6 leakage puts at most 0.05 V on Q2's gate at 25 °C. Q2's minimum threshold is 0.5 V.
  - At 125 °C or above, leakage could reach 0.5 V, at the edge of turning Q2 on. That temperature isn't realistic for this indoor device.

## Change 2: Q3 swapped for a 40 V part
- **Old part:** AO3401A, rated 30 V. The boost can be turned up to 28 V, which left only 2 V of margin.
- **New part:** Vishay Si2319CDS-T1-GE3 (LCSC C146287, datasheet doc 66709 Rev. A).
  - Ratings: −40 V drain–source, ±20 V gate, Vth −1.2 to −2.5 V.
  - Rds(on) ≤ 0.108 Ω at −4.5 V.
  - Same SOT-23 footprint and pinout (1 G, 2 S, 3 D), so no copper change at Q3.
- **Actual gate voltage:** −4.78 V. The R22/R23 divider puts the gate at about 0.22 V instead of 0 V.
- **Drop and heat:** 70 mV and 46 mW at 0.65 A peak, about 8 °C rise.
- **Voltage margin:** 28 V is 70 % of the 40 V rating.
- The trip points don't depend on Q3, so they are unchanged.

## Layout
- Q6, R24 and R25 were placed left of the TP4056 pads, and the board was re-routed.
- No v1.1 footprint moved. The board outline and mounting holes are identical.
- Case v3.2 still fits: the new parts are SMD under 1.2 mm tall and at least 3.35 mm from the nearest screw boss.

## Checks done on the published v1.2 files
- DRC: 0 errors, 0 warnings, 0 unconnected.
- Schematic vs board: 173/173 pins on the same nets.
- Gerbers and drill files regenerated: 173 top pads, 147 bottom pads and 163 drill holes all match the board.
- BOM, JLC assembly BOM and CPL updated. The CPL rotations are Q6 180, R24 90 and R25 90, using the usual +180 SOT-23 correction for JLC.
- README and CHANGELOG updated. The v1.1 files are untouched.

## Not done or still open
- KiCad ERC has not been run (it needs KiCad 8/9).
- The Si2319CDS pin drawing on page 1 of the datasheet still needs a check by eye.
- JLC stock and the placement preview haven't been checked.
- Teacher review.

## Tests that need a real board
Use a current-limited bench supply in place of the battery for tests 1–3.
1. Correct polarity: the board runs, and Q2's gate is within 0.05 V of J1 minus.
2. Reversed, no USB: current is at µA level.
3. Reversed with USB plugged in, at 2.5, 3.0 and 3.7 V: current is at µA level and nothing gets warm.
4. Charging a real LiPo stops at about 4.2 V.
5. The over-voltage cut-off trips at about 5.2–5.4 V and recovers.
6. 30-minute heat check on Q2, Q3 and Q5.

## Questions for a reviewer
1. Is there any current loop through a reversed battery with USB connected while Q2 is held at Vgs ≈ 0?
2. Is R24 = 100 kΩ a good balance between standby drain and leakage when hot?
3. Is a gate drive of −4.78 V on Q3 enough margin above the −4.5 V Rds(on) test point?
