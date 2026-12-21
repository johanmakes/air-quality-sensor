# Round 34 verification — v3.0 EXPLORATION (9 Dec 2026) — NOT FOR MANUFACTURE

Nothing has been built, powered or measured. Every number here is DS, MFR, CAD, CALC, ASSUME or UNKNOWN. There are **no TEST results**. DRC 0 is not proof of electrical correctness.

## 0. What changed in CAD (agreed in round 33, applied after the footprint check)
- U5 TPS22918 → **TI TPS259470A** eFuse, package RPW0010A (VQFN-HR 2 × 2 mm, 0.45 mm pitch). The orderable suffix (tape size) is not confirmed.
- New parts: R18 390k / R22 150k (EN/UVLO divider), R23 374k / R24 100k (OVLO divider), R25 1.65k (ILM), C16 3.3 nF C0G (dVdt).
- New snubber at J1: R26 1 Ω 0805 + C19 4.7 µF 25 V X7R 0805.
- JP5 bridged solder jumper replaces the inline fuse. F1 stays as a **DNP** footprint; "independent backup protection" is OPEN.
- J9 pin 8 = LCD_BL → JP6 **open** solder jumper to 3V3. **Do not bridge** until Waveshare docs confirm the BL behaviour.
- New DRC rule: 0.15 mm clearance inside the U5 courtyard (the pad gap is 0.20 mm by the TI drawing).
- Layout: the U5 area is hand-routed as locked copper. VBUS_F runs JP5 → between the F1 pads → 0.5–0.8 mm traces → U5 IN (adds a few mΩ, CALC; inside the X3 trace allowance only if re-run — see §6 note). EF_OV and EF_ILM drop to B.Cu through vias. JP5 moved to (23.3, 54.5) and R25 to (35.4, 57.2); R18/R22 swapped places.

## 0b. CAD checks (KiCad 7, this round)
- DRC: **0 violations, 0 unconnected** (`checks/DRC-kicad7.txt`). Two GND stitching vias were added to join F.Cu GND fill islands cut off by the hand-routed VBUS_F path (22.75, 62.7 and 15.8, 58.7).
- ERC-lite: **0 errors**, 48 nets, 169 pins, 53 parts, schematic = PCB (`checks/ERC-lite.txt`). ERC-lite is not KiCad ERC.
- DRC 0 is not proof of electrical correctness. KiCad 8/9 ERC, fab DFM and a fab preview were **not** run.

## 1. RPW0010A footprint, pad by pad (`checks/rpw_footprint_check.py`)
Source: TPS259470A datasheet SLVSFC9C (Rev C), page 73, land pattern drawing **4225163/A 08/2019**, read in the browser on ti.com (DS).

| Pad | Net (CAD) | DS function | Pad (mm) | Centre (mm) |
|---|---|---|---|---|
| 1 | EF_EN | EN/UVLO | L: 0.6×0.3 bar + 0.25-wide tab to the edge | bar (−0.9, −0.70); tab x −0.725 |
| 2 | EF_OV | OVLO | 0.6 × 0.25 | (−0.9, −0.225) |
| 3 | (none) | AUXOFF | 0.6 × 0.25 | (−0.9, +0.225) |
| 4 | (none) | FLT (open drain) | L, mirrored | bar (−0.9, +0.70) |
| 5 | VBUS_F | IN | 0.3 × 2.4 | (−0.25, 0) |
| 6 | 5V | OUT | 0.3 × 2.4 | (+0.25, 0) |
| 7 | EF_DVDT | DVDT | L | bar (+0.9, +0.70) |
| 8 | GND | GND | 0.6 × 0.25 | (+0.9, +0.225) |
| 9 | EF_ILM | ILM | 0.6 × 0.25 | (+0.9, −0.225) |
| 10 | (none) | ITIMER | L | bar (+0.9, −0.70) |

- There is **no exposed pad** (DS drawing). Corner radius 0.05. Pin 1 is top-left; pins 1–4 run down the left side, 7–10 up the right.
- Mask: non-solder-mask-defined; the DS allows an opening up to 0.05 mm all round, and the CAD uses 0.03 mm. The smallest pad gap is 0.200 mm and the mask web 0.14 mm (CAD).
- Courtyard ±1.45 mm; silk pin-1 dot outside the body.
- Script result: **ALL PASS** against the values above.
- Not checked: the stencil drawing (page 74, not read). The drawing's "2X (1.75)" does not equal 2 × 0.85 (my reading); this is noted as a reading uncertainty, not resolved. Whether the fab can make 0.2 mm gaps / 0.14 mm mask webs is UNKNOWN until the fab's DFM rules are read.
- Pins 3 AUXOFF, 4 FLT and 10 ITIMER are **unconnected** in CAD. Pin table (DS §5, re-read this round): AUXOFF and FLT are open-drain outputs with no "do not leave floating" note; ITIMER: "Leave this pin open for fastest response to overcurrent events". EN/UVLO, OVLO and ILM say "Do not leave floating" and are all connected (R18/R22, R23/R24, R25). **R34-1 closed (DS).** Consequence: no overcurrent blanking, so a load step above ILIM is acted on at once; start-up inrush ≤ ~95 mA (CALC) is far below ILIM.

## 2. TPS259470A limits vs the ring waveform (`calc/x6_ring_r34.py`, CALC)
Model: source 5.25 or 5.5 V step; cable 0.5 m / 1 m, L 0.45–2.2 µH (ASSUME); C15 0.6–1.0 µF and C19 2.5–4.7 µF effective (ASSUME, DC bias); R26 1 Ω.

| Quantity | Model range | DS limit | Result |
|---|---|---|---|
| IN peak | 5.75–7.56 V | 28 V abs max | inside the abs max |
| IN rise slew | ≤ 5.7 V/µs | 100 V/µs abs max | inside |
| IN fall slew | ≥ −1.0 V/µs | 10 V/µs abs max | inside |
| EN/UVLO pin peak | ≤ 2.10 V | 6.5 V abs max | inside |
| OVLO pin peak | ≤ 1.59 V | 6.5 V abs max | inside |
| Ringing settled (2 %) | ≤ 25 µs | — | — |
| Time IN above 5.89 V (OVLO max, CALC) | ≤ 8 µs | — | OVLO may trip |

- **28 V abs max is not a transient-immunity rating.** The DS gives no surge or ESD-on-IN rating that this ring is compared against; the comparison above is only to absolute maximum ratings.
- OVLO response is 1.2 µs (DS), so the ring can trip OVLO. The eFuse output is still off at that time (turn-on delay ~1 ms, DS), so a trip only delays start-up. This is **not** a claim of transient protection.
- Repeated rings (contact bounce) are not modelled; each one is the same shape as the first if the cap has discharged.
- The 5V side is behind the eFuse, so the loads see only the controlled ramp (CALC; not measured).

## 3. Current limit and start-up over temperature (DS)
- ILIM with R25 1.65 kΩ: **1.80 / 2.03 / 2.20 A** (min/typ/max), over −40…125 °C TJ (DS table). Fast trip at 2 × ILIM in 500 ns; tLIM 400 µs, then auto-retry 110 ms; TSD 154 °C.
- R25 tolerance (1 %) is not included in the DS range: CALC adds ±1 % to ILIM (1.78–2.22 A).
- RON 45 mΩ max (−40…125 °C).
- Start-up: IdVdt 0.81–3.82 µA (DS). With C16 3.3 nF ±5 % (C0G), slew is about **0.18–0.86 V/ms** (CALC, scaled from the DS value 0.5 V/ms at 3300 pF, 2.7 V). Inrush into ~110 µF total output C is ≤ ~95 mA plus load, far below ILIM (CALC).
- Load current at the worst case X3 point: 855 mA (CALC) vs ILIM min 1.78 A → margin about 2×.

## 4. eFuse IN-to-OUT short (failure analysis, no protection claim)
If U5 fails short (or pins 5/6 are bridged by solder), the board loses: the current limit, OVLO, soft start, reverse blocking and the TSD. Consequences (CALC/ASSUME):
- Plug-in inrush goes straight into ~110 µF; peak set by the charger and cable only (UNKNOWN).
- A source overvoltage or the plug-in ring (5.75–7.56 V) reaches the 5V loads, U6 (abs 6 V), the PMS5003, the SK6812s and the AHCT125. Some of these have abs max ≤ 6 V (DS per part): **damage possible**.
- A short on the 5V side is limited only by the charger's OCP (UNKNOWN for the owner's chargers, A6).
- F1 is DNP and JP5 is bridged, so there is **no independent backup**.
- There is no detection: FLT is not connected to the XIAO (it is not useful in a shorted part anyway).
- **Status: OPEN.** Charger OCP must not be described as protection against this fault. A backup fuse that coordinates with ILIM 2.22 A max is the open design question (X11).

## 5. X1 — every path (U6 LM66100, DS SLVSEZ8A)
| Case | What happens (CALC from DS) | Risk |
|---|---|---|
| A. JP1 fitted, charger on J1, PC on XIAO USB-C | U6 (IN = board 5V, OUT = pin 14) conducts forward, so the board 5V reaches XIAO VBUS (pin 14 = VBUS, MFR schematic) and the **charger back-feeds the PC port**. If the PC side is higher, U6 blocks only after VOFF 0–80 mV, with up to IRCB 1 A max (DS) flowing first | **OPEN** (procedure: remove JP1 before using the XIAO USB) |
| B. PC only, JP1 fitted | PC VBUS on pin 14 → U6 OUT higher than IN → U6 off; leakage ≤ 0.5 µA (25 °C), 8 µA (105 °C) into the 5V net. Board 5V loads unpowered. XIAO runs from the PC | Low (DS leakage) |
| C. JP1 removed, PC only | XIAO + 3V3 loads powered from the PC; 5V loads off. PMS5003/AHCT125/SK6812 data lines see 3.3 V signals while their VCC = 0 (AHCT125 has 1 µA II at VCC 0, DS; PMS5003 line behaviour UNKNOWN) | OPEN (P9-like) |
| D. JP1 removed, charger only | 5V loads on, XIAO off. PMS TX drives the XIAO RX pin. **Corrected in round 35:** there was NO series resistor on this line (R11 is on XIAO TX → PMS RX); R27 10 k added in round 35 | **OPEN** (needs a series R check or firmware cannot fix it) |
| E. JP6 bridged by mistake | BL always on: base current ~2.6 mA (CALC) from 3V3; LED current set by the module (no resistor seen, UNKNOWN) | Low; silk says "do not bridge" |
| F. JP5 cut with F1 not fitted | Board unpowered (open path) | Safe, non-functional |
| G. U6 shorted | Becomes a plain wire: charger ↔ PC both ways, no blocking | OPEN; same as A without U6 |
- **X1 stays OPEN.** The case v4.0 draft covers the XIAO USB-C; that is a mechanical mitigation, not isolation.

## 6. X3 — budget with tolerances (`calc/x3_budget_r34.py`, CALC)
Inputs: eFuse RON 45 mΩ max; JP5 (no fuse); traces from `trace_resistance.py`; contacts 0.04 or 0.11 Ω total (ASSUME); copper 25 or 60 °C; load ×1.0 or ×1.1.
- Worst case at a 4.75 V source (0.5 m 24 AWG, 0.11 Ω contacts, 60 °C, load ×1.1): **4.507 V at the 5V loads, +7 mV** over the 4.50 V need (PMS5003/AHCT125, DS). Thin margin; any error in the ASSUME inputs can remove it.
- 1 m 20 AWG worst: +24 mV. A 5.0 V source: ≥ +266 mV in every row.
- **Cable resistance limit** (VBUS + GND loop, contacts 0.11 Ω, 60 °C, load ×1.1): ≤ 91 mΩ at 25 °C for a 4.75 V source, ≤ 245 mΩ for 4.90 V, ≤ 347 mΩ for 5.00 V. A 0.5 m 24 AWG cable is 84 mΩ (CALC from wire tables).
- Cable rule (≤ 0.5 m, 3 A, so ≥ 24 AWG VBUS/GND) stays a **candidate**: the documented requirement is the loop-resistance number above, which most cable listings do not state (UNKNOWN per cable).
- Note: the round-34 hand-routed VBUS_F path (≈ 3 mm at 0.5 mm wide, ≈ 3 mΩ CALC) is not separately in `x3_budget_r34.py`; it is well under the +7 mV worst margin (0.86 A × 3 mΩ ≈ 2.6 mV) but it eats into it, leaving ≈ +4 mV.
- **X3 status:** passes by CALC at 4.75 V with the cable rule; OPEN until A2 (charger min voltage under 0.85 A) is known.

## 7. Display (Waveshare 3.5" capacitive touch LCD)
- Backlight (MFR schematic, read zoomed): LCD_BL → R3 1 kΩ → NPN base (T1); emitter GND; collector → LEDK via R1 0 Ω; LEDA from the module 3V3 via R2 0 Ω. **No LED current resistor was seen** on the module; LED current is UNKNOWN.
- BL is active high. Base drive ≈ (3.3 − 0.7)/1 k ≈ 2.6 mA (CALC). No base pull-down was seen, so a floating BL is undefined → JP6 stays open, BL undriven, and the BL GPIO question is open.
- Module supply: on-module LDO (marking read as ME6217C33M5G, low-resolution) and a TXS0108EPWR level translator (MFR schematic).
- Current: wiki says "about 63 mA" at 3.3 V; **max current UNKNOWN**. Revision: **not stated** anywhere found.
- Touch controller FT6336U: **I²C address UNKNOWN** (the datasheet PDF is not text-readable; no address assumed).

## 8. Case v4.0 — still a draft (`/case/v4.0`, not changed this round)
Assumed (ASSUME/UNKNOWN), from the case README:
- Display active area centred on the module (the Waveshare 2D/3D drawing was not read).
- Module thickness 5.0 mm including the touch glass.
- Display underside 17.5 mm above the board (tallest part + 1 mm).
- Display cable: module has a 15-pin GH1.25; J9 is 1 × 11 2.54 mm → an adapter cable is needed; length and plug height UNKNOWN.
- J1 receptacle 8.94 × 7.3 × 3.26 mm, mouth centre 1.63 mm above the board (GCT drawing not read).
- Plug overmold recess 12.6 × 7.0 mm, 1.2 mm deep.
- XIAO, MiCS and BME680 module heights copied from v3.3.
Verified: board outline/holes/J1 x (CAD), display module 92.44 × 61.00 mm and active 73.44 × 48.96 mm (MFR wiki), PMS5003 50 × 38 × 21 mm (DS).
Round-34 parts (R26, C19, JP5, JP6, dividers) are 0603/0805/jumper pads, lower than parts the case already clears (ASSUME; not re-run in the fit check).

## 9. Blocker table (round 34)
| ID | Status | What closes it |
|---|---|---|
| X1 back-feed | OPEN | Hardware isolation, or owner accepts the JP1 procedure + case cover |
| X1-D PMS TX into unpowered XIAO | OPEN (new detail) | Series R check vs ESP32 pin injection limit |
| X2 charger docs (A1–A11) | OPEN | Owner reads labels; maker items stay UNKNOWN |
| X3 voltage budget | CALC pass at 4.75 V by +7 mV with cable rule; OPEN | Charger min voltage (A2) known |
| X5 5.25 V margins | OPEN | A1 |
| X6 ringing | CALC inside eFuse abs max with snubber; OPEN (no immunity rating, model only) | Agreement that abs-max comparison is enough for exploration |
| X11 backup protection | OPEN (F1 DNP) | A fuse that coordinates with ILIM 2.22 A, or a documented decision |
| X12 strain relief | OPEN | J1 drawing, test print |
| X13 3V3 load | Watch | Display max current |
| R34-1 AUXOFF/FLT/ITIMER unused pins | **Closed (DS pin table)** | — |
| R34-2 RPW stencil + fab DFM | OPEN (new) | Stencil page 74, fab rules |
| Display BL / revision / touch address | OPEN | Waveshare docs |

## 10. Evidence log (this round)
| Source | What it gave |
|---|---|
| TI SLVSFC9C Rev C (ti.com, read in browser) | Abs max, ILIM, RON, OVLO/UVLO thresholds, IdVdt, tD,ON, RCB, TSD; RPW land pattern p.73 (4225163/A) |
| TI SLVSEZ8A (LM66100) | VON/VOFF/IRCB, leakage, tOFF |
| Waveshare 3.5" schematic PDF (browser, zoomed) | BL circuit, LDO, TXS0108 |
| Waveshare wiki | ~63 mA (typical, not max) |
| CAD (this repo) | DRC/ERC results, netlist |
| CALC | x3_budget_r34, x6_ring_r34, rpw_footprint_check |
