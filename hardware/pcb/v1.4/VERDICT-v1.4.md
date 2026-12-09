# v1.4 verdict (Phase 9)

Dec 8, 2026. **This is a paper verdict.** No board exists and **physical testing has not been performed.**

## Verdict table

| Item | Result | Basis |
|---|---|---|
| Schematic | **Incomplete** | Generated and consistent with the PCB. Real KiCad ERC not run; Q2/Q3/Q5 and SK6812 pin drawings not checked by eye |
| PCB layout | **Incomplete** | DRC clean. Boost follows TI guidance except the output-capacitor return goes through vias (≈ 10 mm² loop); needs professional review |
| Power calculations | **Pass** (on paper) | REPORT-04: 4.719–4.980 V output; trip 5.200–5.335 V; ≥ 2.25× current margin. Several inputs ASSUMED (overshoot delay, capacitor DC bias, efficiency) |
| Component compatibility | **Incomplete** | All loads within ratings on paper, but the XIAO regulator input, the MiCS breakout maximum and the pack PCM values are unknown |
| BOM | **Pass** | Every placed part has an MPN; BOM refs = design refs. Stock and prices change |
| ERC | **Not run** | KiCad 8/9 needed. Netlist pre-check: no errors; four power-flag warnings expected |
| DRC | **Pass** | KiCad 7.0.11: 0 violations, 0 unconnected. Four inherited ignore categories and one 0.18 mm area rule, all listed in REPORT-05 §3 |
| Gerbers | **Pass** | 189/189 top pads, 141/141 bottom pads, 165/165 drill hits match the board |
| JLC assembly | **Not verified** | No JLC DFM or preview done. U4 and LED1 rotations unverified |
| Professional review | **Pending** | — |
| Physical testing | **Not performed** | — |

## The four readiness questions

| Question | Answer |
|---|---|
| Ready to order bare PCBs? | **Not yet.** First: ERC in KiCad 8/9, pin drawings checked by eye (Q2, Q3, Q5, SK6812, L1 land), and a professional look at the boost layout (REPORT-06 A1, A3–A5, A7) |
| Ready to order JLC assembly? | **Not yet.** Also needs the U4/LED1 rotations confirmed in JLC's preview and stock checked (A2, A6) |
| Ready for supervised bench evaluation? | **Only after** the order conditions are met and a qualified professional runs REPORT-07 steps 0–4 |
| Ready for normal battery use? | **No.** Not reachable on paper |

## Plain-English summary

1. **What changed:** the risky add-on boost module and the overheating clamp diode are gone. A TI boost chip on the board now makes a fixed 4.85 V and has its own over-voltage stop. The generic charger is replaced by Adafruit's #4755, and the battery is Adafruit's protected 2000 mAh pack. The fuse now sits right after the battery, and the status LED is a type rated to 5.5 V.
2. **What the numbers say:** on paper, the 5 V rail stays between 4.62 and 4.98 V in normal use. A boost fault is cut off at 5.20–5.34 V, before any part's 5.5 V limit. The boost can supply more than twice the worst-case load.
3. **What is still unknown:**
   - how fast the cut-off really acts
   - the battery's own protection settings
   - whether the XIAO runs happily at about 4.2 V
   - a few part drawings that must be checked by eye
4. **What you need to do before ordering:**
   - run ERC in KiCad 8 or 9
   - check five drawings by eye
   - check the two rotations in JLC's preview
   - have a qualified electronics professional look at the boost layout and the schematic
5. **The case needs one change:** a bay and USB-C opening for the #4755 charger instead of the TP4056.
6. **Nothing has been ordered and nothing has been tested.** Do not use the board on a battery unsupervised until a professional has tested a real board.
