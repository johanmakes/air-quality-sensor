# v3.0 (option b') engineering status — round 33 (9 Dec 2026)

> **Round 35 (9 Dec):** current blockers are in `ROUND-35-VERIFICATION.md` §7 (X3 FAILS at USB spec limits; X11 OPEN). R27 and JP7/JP8 added.
>
> **Round 34 (9 Dec):** CAD now has the TPS259470A eFuse, J1 snubber, F1 DNP + JP5, and JP6 (BL, open). The current blocker table, X1 cases, X3 tolerances and evidence log are in `ROUND-34-VERIFICATION.md`; it supersedes §3–§5 below where they differ.

Round 33 (docs + calc + case draft; **no board CAD change**): eFuse input proposal (`EFUSE-INPUT-PROPOSAL-R33.md`), X1 against exact LM66100 thresholds, X3 path-R options, X6 snubber maths, display docs, case v4.0 draft (`/case/v4.0`).

EXPLORATION ONLY. NOT APPROVED. NOT FOR MANUFACTURE. DO NOT BUILD OR POWER.
Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. Nothing here is TEST: nothing has been built, powered or measured.

Round 32 changes (CHANGELOG E-6): D1 1N5817 replaced by **U6 TI LM66100DCKR** ideal diode; 5V power class widened to **1.0 mm**; J9 is now an 11-pin header for the **Waveshare 3.5" capacitive touch LCD**; status LED (LED1, C6, R7, J6) removed; PMS SET tied high (R12 to 3V3). DRC 0 / ERC-lite 0.

## 1. Power path as drawn (CAD)

J1 (USB-C, power only) → VBUS_IN (C15 1 µF, D3 placeholder) → F1 placeholder → VBUS_F → U5 TPS22918 → **5V** (C17 10 µF, C1 100 µF; PMS5003, MiCS, AHCT125, buzzer) → U6 LM66100 (CE = VOUT, ST = GND) → XIAO_D → JP1 shunt → XIAO_5V = **XIAO pin 14 = XIAO USB-C VBUS** (MFR schematic v1.4) → LMBR4010 (inside the XIAO) → SGM6029 → 3V3 (XIAO, BME680, display, I2C pull-ups, MiCS ADC divider).

## 2. Load and voltage budget (`calc/x3_budget_r32.py`)

**Loads (M2 = worst steady case):**

| Rail | Load | Value | Label |
|---|---|---|---|
| 5V | PMS5003 + MiCS heater + AHCT125 + buzzer | 268 mA | DS/MFR per part, as in rev 5 |
| 3V3 | XIAO (Wi-Fi TX) + BME680 + pull-ups + display | 443 mA with display **63 mA** | Display: MFR FAQ ("about 63 mA") |
| 3V3 | same, display high case | 500 mA with display **120 mA** | ASSUME (no maker maximum) |
| From J1 | total | **686–788 mA** | CALC (depends on source V, cable, contacts, fuse) |

The display is fed from **3V3**, not 5V: the Waveshare wiki says the supply and logic levels must match, and the XIAO logic is 3.3 V (MFR). This moves its load onto the XIAO's SGM6029 (rated 1 A, DS REV.A.1). 3V3 at 500 mA is 50 % of that rating (CALC).

**Path resistances (CAD, 1 oz copper ASSUME):** J1→F1 5.4–7.1 mΩ; F1→U5 4.2 mΩ; U5 RON 79 mΩ (DS max); U5→PMS 47.2, →MiCS 53.9, →buzzer 24.5, →AHCT 29.0, →C1 5.7 mΩ; U5→U6 ≈ 30 mΩ (hand estimate: the script does not model T-junctions); U6 RON 120 mΩ (DS max −40…125 °C at VIN 5 V); U6→JP1 3.3 mΩ; JP1 contact 20 mΩ (ASSUME); JP1→pin 14 13.9 mΩ; XIAO internal copper 30 mΩ (ASSUME); LMBR4010 0.60 V (MFR, current not stated).
**Off-board:** cable 0.5 m 24 AWG, 1 m 24 AWG, 1 m 20 AWG (copper table, both conductors); contacts 0.04 / 0.07 / 0.11 Ω total (ASSUME); fuse stand-ins 2 A Pico 47.3 mΩ and 1 A Pico 128 mΩ (MFR cold R; F1 is still NOT SELECTED).

**Minimum voltage at each part (worst of 36 combinations per source; limits from DS):**

| Source at J1 | Lowest 5V at PMS5003 / AHCT125 (needs ≥ 4.50 V) | Lowest SGM6029 VIN (needs ≥ 3.41 V) | Cases failing |
|---|---|---|---|
| 4.75 V (USB minimum) | **4.34 V, FAIL (−160 mV)** worst; best 4.56 V | 3.64 V, PASS (+227 mV) | **26 of 36** fail at the 5V loads |
| 4.90 V | 4.50 V, **+1 mV** (1 m 24 AWG, worst contacts, 1 A fuse, display 120 mA) | 3.80 V, PASS | 0 of 36, but the margin is **not meaningful** |
| 5.00 V | 4.61 V, PASS (+108 mV) | 3.91 V, PASS (+503 mV) | 0 of 36 |

- MiCS (MFR "5 VDC" only) and the buzzer have no documented minimum: X7 stays OPEN.
- **What the LM66100 fixed:** with D1 1N5817 the XIAO's regulator failed at 4.75 V (SGM6029 VIN 3.25–3.38 V). With U6 it passes in every modelled case.
- **What it did not fix:** the 5V loads still fail at a 4.75 V source unless the cable is short or thick and the contacts and fuse are at their best. 4.9 V is marginal. **Only 5.0 V passes with margin.** No charger maker publishes a minimum, so A2 stays UNKNOWN.
- The 1.0 mm copper saved about 10–30 mV compared with 0.6 mm (CALC). The largest remaining terms are the cable, the contacts, the fuse and U5 RON.

## 3. X1 — back-feed between the board and a PC (still OPEN)

**Setup:** JP1 fitted, charger on J1, a PC plugged into the XIAO's own USB-C. Pin 14 = PC VBUS (MFR schematic). U6 LM66100 with CE = VOUT (DS SLVSEZ8A §6.5, §6.6, §8.3.2):

| ΔV = V(pin 14, PC) – V(board 5V) | U6 state (DS) | Current |
|---|---|---|
| ΔV < –VON, i.e. board above PC by 80–250 mV or more | ON (turn-on threshold VON = VCE–VIN –250 / –150 / –80 mV) | **Board → PC**, limited only by the path R (≈ 0.17–0.2 Ω) and the PC port. Unbounded by U6 |
| –VON … +VOFF | stays in its last state; if ON it conducts **both ways** | |ΔV| / RON: up to ≈ 80 mV / 79 mΩ ≈ 1 A either way |
| ΔV > VOFF (0 / 35 / 80 mV) | turns OFF within tOFF ≈ 2 µs (typ, CL 100 nF, RL 1 kΩ; no max given) | reverse current reaches IRCB (0.5 typ, 1 A max) before it trips; then blocked to ≤ 0.5 µA (25 °C), 8 µA (105 °C) |

- Board → PC is the dominant problem and is **not limited by any part**. PC → board is limited to ≈ 1 A for ≈ µs, then blocked, but it can restart each time ΔV crosses back (hysteresis VOFF to VON; oscillation is possible, not analysed).
- With the proposed eFuse, PC current that reaches the board 5V cannot continue into the **charger** (eFuse RCB, VREVTH –22…–36 mV, 1 µs, DS SLVSFC9C). It does not change the table above.
- **Isolation that works with JP1 fitted: none found.** Pin 14 is the PC's VBUS node, so any part between board 5V and pin 14 sees our own feed and the PC as the same node. Ideas only: feed the XIAO through its 3V3 pin (Seeed does not document it with USB attached: UNKNOWN; two regulators would meet), or the mechanical route.
- **Mechanical mitigation (now drawn):** case v4.0 closes the XIAO USB-C; it is reachable only with the lid off, and the back silk says to remove JP1 first. Procedure + case, not hardware isolation. **X1 stays OPEN.**

## 4. X6 — plug-in ringing (`calc/x6_ring_r32.py`)

- Ring C at J1: C15 1 µF X7R, 0.6–1.0 µF effective at 5 V bias (ASSUME); D3 not fitted. Cable L 0.45–2.2 µH (ASSUME); R from the cable table.
- Damping ζ = 0.04–0.14: **peaks 8.2–9.5 V from a 5.0 V source, 8.6–9.9 V from 5.25 V** (CALC; no measurement).
- **Pins exposed on the first edge:** U5 VIN (abs max 6 V, DS) — **exceeded in every case**; U5 ON through R18 10 k (abs max not re-read; rec. max 5.5 V); C15 (25 V); J1 (rating from distributor only).
- **Shielded on the first edge:** U5 stays off for its turn-on delay (≈ 1.95 ms typ at CT 1 nF, DS; C16 2.2 nF makes it longer), so the 5V loads, U6 (abs 6 V) and the XIAO are behind an open switch. Repeated rings after turn-on (contact bounce) are not modelled.
- The XIAO's own USB-C input (if used directly) rings 5.8–7.9 V (`calc/x6_ring_xiao_c.py`).
- **Idea, not in CAD:** an RC snubber at J1 (≈ 1 Ω in series with ≈ 4.7 µF). Total C ≈ 5.7 µF stays < 10 µF. Not modelled in detail; needs agreement.
- **Status: OPEN.** No clamp below 6 V without conducting at 5.25–5.5 V was found.

## 5. Blocker table X1–X12

| ID | Evidence | Status | Closure |
|---|---|---|---|
| X1 back-feed (both directions with U6) | MFR schematic + DS SLVSEZ8A VON/VOFF/IRCB/tOFF (§3) | **OPEN**; case v4.0 closes the XIAO USB-C | Hardware isolation found, or the owner accepts the JP1 procedure + case cover |
| X1a pin 14 / XIAO copper current | CALC 418–520 mA through pin 14; no rating | OPEN (UNKNOWN) | Seeed rating (owner won't ask) |
| X2 charger documentation | Checklist A1–A11 (§6) | OPEN | Label items by owner; maker items stay UNKNOWN |
| X3 voltage budget | CALC §2 + `calc/x3_budget_r33.py` | **OPEN**. Today: fails at 4.75 V. With the eFuse proposal, no separate fuse and a ≤ 0.5 m cable: +44 mV at 4.75 V (CALC, ASSUME contacts). Not applied | A documented ≥ 5.0 V source, or less path R (fuse, cable, contacts) |
| X5 5.25 V margins | DS per part | OPEN | A1 + X6 |
| X6 ringing | CALC §4 + `calc/x6_snubber_r33.py` | **OPEN**. Snubber alone still exceeds 6 V (5.3–6.4 V). eFuse (IN 28 V abs) survives; eFuse + 1 Ω/4.7 µF gives slope margin. Proposal, not CAD | Damping or OVLO part read from its DS and agreed |
| X7 MiCS supply range | MFR "5 VDC" only | OPEN | SGX/Adafruit data |
| X9 source choice | Owner's branded USB-C chargers | Decided (exploration) | — |
| X10 display | Waveshare 3.5" in CAD; schematic read (BL = NPN low-side switch) | **Conditionally agreed**; BL flagged UNVERIFIED | BL PWM/active level and revision confirmed; case window |
| X11 fuse coordination | DS: U5 no current limit; fuse too slow | OPEN. eFuse proposal: ILIM 1.80–2.20 A + TSD 154 °C (DS). Input-side short stays on the charger's OCP | Source OCP ≤ 2 A documented, or a current-limited input part |
| X12 strain relief | Case v4.0 draft: wall recess + rib 0.3 mm above J1 | OPEN (draft; J1 size ASSUME) | J1 drawing read, test print |
| (new) X13 SGM6029 load | 3V3 443–500 mA vs 1 A (DS) | Watch | Display current confirmed by maker data |

## 6. Charger acceptance A1–A11 (owner's USB-C chargers)

| # | Requirement | Status |
|---|---|---|
| A1 | Max steady output ≤ 5.25 V | UNKNOWN (no maker publishes it) |
| A2 | Min under 0.8 A: **≥ 5.0 V needed** with today's CAD (4.9 V not accepted). With the eFuse proposal + no fuse + ≤ 0.5 m cable, 4.75 V passes by +44 mV (CALC) | UNKNOWN |
| A3 | Plug-in / load-step overshoot documented | UNKNOWN |
| A4 | 5 V port ≥ 1.5 A (2 A+ preferred) | Owner checks label |
| A5 | No time limit on ≥ 1 A | UNKNOWN unless stated |
| A6 | OCP threshold ≤ 2 A | UNKNOWN |
| A7 | OVP level | UNKNOWN |
| A8 | Safety mark (UL/ETL/CSA) | Owner checks label |
| A9 | Low-current auto-off | Not expected for wall chargers (ASSUME) |
| A10 | Stays at 5 V with Rd only (no PD controller, no D+/D-) | Met by design (AN5225 §6.2, MFR app note) |
| A11 | Pass-through | Not applicable (wall charger) |

## 7. DRC / ERC / DFM status

| Check | Result |
|---|---|
| KiCad 7 DRC | 0 violations, 0 unconnected (`checks/DRC-kicad7.txt`) |
| ERC-lite (not KiCad ERC) | 0 errors; 41 nets, 149 pins, 45 symbols = 45 footprints (`checks/ERC-lite.txt`) |
| KiCad 8/9 ERC | NOT RUN |
| DFM / fab preview | NOT RUN (no fab files exist, on purpose) |

Zero DRC errors are not proof of electrical correctness.
