# USB power-bank architecture — proposal, rev 3 (9 Dec 2026)

**PROPOSAL ONLY — NOT A DESIGN. CAD BLOCKED. NOT APPROVED FOR MANUFACTURE, CHARGING OR POWER-UP.**

I chose direction 0: a portable, store-bought USB power bank. No CAD, BOM, firmware or case file was changed. v1.4 and the v2.1 candidate are unchanged, and v2.1's battery/charger/boost files are kept as historical evidence. Nothing is ordered or validated. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. No prices or stock were checked.

**Review notes:**
- An "unplug the bank first" rule is a temporary restriction, not protection.
- A specific certified bank stays an external dependency.
- X5 zero margin is **not** simply accepted.
- X6 is open.
- Fuse rating, resistance, breaking capacity and coordination are not established.
- The cable and resistance targets are **not frozen**.

## 0. New fact: the XIAO 5V pin is USB VBUS (MFR)

Source: Seeed XIAO ESP32-S3 schematic v1.4 (`202003751_XIAO ESP32S3_v1.4_SCH_260226.pdf`, p. 3–4). It was read on Seeed's site.
- **Header pin 14 "VBUS/5V" is the USB-C VBUS net**, with no part between it and the connector.
- VBUS → D2 LMBR4010BST5G (anode VBUS) → VIN → SGM6029CYG → 3V3.
- USB-C CC1/CC2 each have 5.1 kΩ.
- C10 1 µF sits on VBUS.
- No VBUS TVS is drawn. The D+/D− ESD array is shown as not fitted.
- **Our purchased XIAO's revision is UNKNOWN.**

**Consequence:** anything we put on pin 14 is on the XIAO's USB-C VBUS. So **X1 is CONFIRMED**: with the bank on pin 14 and a PC on the XIAO's USB-C, the bank drives the PC port. Our D1 (board → pin) does not block that direction.

## 1. X1: options compared (an operating rule does not close it)

| | (a) Single source: bank → XIAO USB-C; our board takes 5 V from pin 14 | (b) Dedicated USB-C on our board + a reverse-blocking ideal diode / load switch to pin 14 |
|---|---|---|
| Back-feed into a PC | **Removed by construction.** There is one USB-C, so the bank and a PC cannot both be connected. When programming, the PC powers everything. | **Not closed.** A reverse-current-blocking part (e.g. TI **LM66100**, SLVSEZ8A: switches off when VOUT > VIN by VOFF 0/35/80 mV, tOFF 2 µs with no min/max) blocks PC → board, but it **conducts board → pin whenever our input is the higher one** (CE tied to VOUT). Pin 14 *is* the PC's VBUS. Both sides sit anywhere in 4.75–5.5 V, so forward conduction into the PC is possible (CALC). The LM66100 ORing/priority circuits (§9.2.1–9.2.3) need two separate source nodes; here the PC node and our output are the same node. Closing X1 would need detection of a PC on a node we are driving. No DS-guaranteed method was found. |
| Current through XIAO parts | ≈ 0.68–0.74 A at M2 through the XIAO's USB-C, its VBUS copper and header pin 14 (CALC §6). **No Seeed rating found** for VBUS export through the header. Seeed DS Table 4-2 gives 3V3 1000 mA on USB. That implies roughly 0.85–0.9 A of VBUS for its own load (CALC inference, **not a rating**). The connector UBF31-0171 rating is **UNKNOWN** (connector DS not read). | Only the XIAO's own load (≈ 0.4 A) flows through the XIAO. |
| ESD / fuse | No VBUS TVS on the XIAO (MFR). Ours can sit on the pin-14 net on our board (same node, farther from the connector). A fuse can protect **our** loads after pin 14. It cannot protect the XIAO's connector or copper. | ESD and fuse sit at our own connector. |
| Mechanical | The cable plugs into the XIAO's connector on a socketed module. Wall-mount cable pull lands on the XIAO and its socket, so case strain relief is **required**. | The cable goes to our own connector (through-hole/posts possible). |
| Programming | The PC supplies the whole board, up to ≈ 0.74 A. A USB 2.0 port default of 500 mA (ASSUME, spec not read) may limit or trip. That is a functional issue for the PC port, not a back-feed. | The PC powers only the XIAO. The rule "bank unplugged" would still be needed: a restriction, not protection. |
| P9 | Closed by construction if the board loads are always powered from pin 14 (§5). | Still open (XIAO on its own USB, bank unplugged). |
| Voltage at the loads | Better: no D1 drop in the XIAO branch (§6). | D1 or ideal diode in the path. |

**Recommendation for review (not a decision):** pursue **(a)**. Evidence needed: the XIAO connector and VBUS copper/header current capability (Seeed statement or connector DS plus a copper estimate), the purchased board revision, and a strain-relief design.

## 2. X2: minimum evidence to rely on a specific bank (external dependency)

For an exact bank model, all of the following, from the maker's own documents (manual, datasheet or label), **not** from retailer text:
1. **Output voltage** at the USB port across load 0 to ≥ 1 A (or a stated "5 V ± x %" at rated current).
2. **Output current rating** per port (≥ 1 A continuous; M2 ≈ 0.74 A CALC).
3. **Over-current protection** behaviour (limit, shutdown or hiccup) and its threshold.
4. **Output over-voltage protection**: does it exist, and at what level?
5. **Low-current behaviour**: the auto-off threshold and delay, or a documented always-on/low-current mode, and whether that mode times out.
6. **Safety certification** traceable to a listing (e.g. a certification number that can be looked up).
7. Pass-through behaviour, if it will be used while charging.

If items 1, 4 or 6 cannot be found for a model, that model is **not** usable as the over-voltage dependency, and X2 falls back to (B) a board OVP with a guaranteed response (same evidence problem as P1b). **Status: OPEN.** No model has been chosen or read.

## 3. X5: tolerance at the top of the USB range (5.5 V) and transients, per part

USB range at the connector: 4.75–5.5 V. This is from TI SLVSE24C, which cites USB 2.0/3.1; the specs themselves were not read.

| Part | Max at 5.5 V | Margin at 5.5 V | Transient data | Status |
|---|---|---|---|---|
| SK6812 (Opsco) | abs max 5.5 V (DS, earlier read) | **0 V to abs max** | none | **Not acceptable as is.** Options: feed its VDD through a Schottky or a small series drop (keep DIN within its VIH at the lower VDD; needs the DS VIH re-read), or choose an LED with a higher abs max |
| PMS5003 | 5.5 V max (MFR manual V2.3, 3rd party) | **0 V** (it is the operating max; no abs max published) | none | Open. Same series-drop idea conflicts with the 4.5 V minimum (§6). Needs MFR evidence or a regulated 5 V |
| SN74AHCT125 | operating 5.5 V, abs 7 V (DS SCLS264R) | 0 V to the operating max, 1.5 V to abs | — | Abs-max margin OK; operating max at the limit |
| Buzzer AI-1223-TWT-5V-2-R | operating 3–7 V (MFR PUI page) | 1.5 V | — | OK on MFR data |
| MiCS5524 breakout | "Power it with 5 VDC" (Adafruit 3199), no range | UNKNOWN | — | Open (M-15) |
| XIAO VUSB | abs +6.0 V (Seeed DS Table 6-1) | 0.5 V | — | OK on MFR data |
| SGM6029 (behind LMBR4010) | VIN 5.5 V recommended, 6 V abs (SGM6029 REV.A.1) | ≈ 0.6 V (after the diode) | — | OK |
| TPS22918 (if used, §4) | VIN 5.5 V recommended, 6 V abs (SLVSD76C) | 0 V recommended, 0.5 V abs | — | At its limit |

**Transients:** bank load-step and plug-in overshoot are UNKNOWN (no data). Any overshoot above 5.5 V exceeds the SK6812 abs max and the PMS5003 max. **X5 is OPEN.** The candidate directions are a regulated 5 V rail on our board, or per-part derating (SK6812 via a series drop), plus documented bank regulation (X2 item 1).

## 4. X6: inrush and plug-in strategy (MFR specs)

- **Limit:** TI SLVSDJ5D §8.1.1 (secondary source): the Type-C spec requires < 10 µF on the VBUS pin of an *empty receptacle*. That wording is aimed at sources. The sink attach and inrush rule in the USB spec was **not read** (UNKNOWN). In option (a) the XIAO already has C10 1 µF plus whatever is on VIN (MFR schematic).
- **Strategy 1 — soft-start load switch (TI TPS22918, SLVSD76C Rev C):**
  - VIN 1–5.5 V, 2 A continuous, RON 52 mΩ typ / 59 mΩ max (25 °C, 5 V).
  - Rise time set by CT: SR = 0.55·CT + 30 µs/V. CT 1000 pF gives 2540 µs at 5 V.
  - Inrush = C·dV/dt. For 200 µF and 2.54 ms that is ≈ 0.39 A (CALC).
  - Quick output discharge 24/30 Ω.
  - No reverse blocking: there is a body diode, and the DS recommends CIN > CL.
  - EN (ON) can be tied to VIN, so it does not depend on firmware.
  - Our bulk would then sit **behind** the switch, leaving only small ceramic C on pin 14.
- **Strategy 2 — keep total C on pin 14 < 10 µF.** No large bulk; PMS fan start and Wi-Fi bursts are then served by the bank and cable only. With the §6 drops this is worse for brown-out.
- **Hot-plug ringing:** the TPS22918 does not damp the ringing on its input node (the cable plus small ceramic). Damping (ESR or RC, or a TVS) still has to be designed with evidence. **X6 OPEN.** Direction: Strategy 1 plus an input damping network, both to be justified.

## 5. P9: back-powering of the 5 V domain — finished analysis

- **Option (a), switch EN tied to VIN (or no switch):** the board 5 V loads and the XIAO are fed from the same VBUS. The XIAO cannot run while board 5V is off.
  - The only window is the soft-start ramp: ≈ 2.5 ms at CT 1000 pF, during which 3V3 may already be up.
  - ESP32-S3 GPIOs are inputs at reset (ASSUME, Espressif not re-read here), so no drive is expected in that window.
  - **P9 is closed by construction**, with that ramp window as a documented ASSUME. The AHCT125 can stay: its II is ±1 µA at VCC 0–5.5 V (SCLS264R §5.4) even in the window.
- **Option (b):** P9 stays.
  - Pick **SN74LVC1T45** (TI SCES515N: Ioff ±2 µA; VCC isolation puts both ports Hi-Z if either VCC is 0 V; VI abs 6.5 V; VIH 2 V at VCCA 3.0–3.6 V; ±32 mA at VCCB 4.5–5.5 V), one per signal (LED, MiCS heater).
  - The PMS5003 RX/SET lines still need a part with Ioff, or evidence about the PMS inputs.
  - The 2-bit SN74LVC2T45 was not read.

## 6. Worst-case budget for option (a) (CALC; `calc/usb_option_a_calc.py`)

Path labels:
- Cable: CALC from copper AWG tables; gauge and length ASSUME.
- Bank and XIAO connectors, XIAO VBUS copper, header/socket, traces: ASSUME.
- Fuse 0251002: 47.3 mΩ cold (DS S11). This is used only as a resistance; its rating, breaking capacity and coordination at this point are **NOT established**.
- TPS22918 RON: DS 52/59 mΩ at 25 °C; 80 mΩ for heat is ASSUME.
- LMBR4010 0.6 V (MFR listing).
- SGM6029 efficiency 0.85 (ASSUME).

Currents:
- Board 5V loads at M2 = 305 mA (v2.1 load list).
- XIAO 3V3 at M2 = 420 mA (#938 40 mA ASSUME).

| Bank | Case | Through pin 14 | VBUS at XIAO | Board 5V at loads | SGM6029 VIN |
|---|---|---|---|---|---|
| 4.75 V | low | 704 mA | 4.69 V | 4.66 V | 4.09 V |
| 4.75 V | nominal | 716 mA | 4.56 V | **4.52 V** | 3.96 V |
| 4.75 V | high (28 AWG 1 m) | 743 mA | 4.32 V | **4.26 V** | 3.72 V |
| 5.00 V | nominal | 691 mA | 4.82 V | 4.78 V | 4.22 V |
| 5.00 V | high | 714 mA | 4.59 V | 4.53 V | 3.99 V |

**SGM6029 headroom (DS REV.A.1):**
- High-side RDS(on) is 185 / 310 mΩ (typ / max at VIN 3.6 V).
- In near-100 % duty the switch stays on.
- For 3V3 at −2 % (3.234 V) at 0.42 A, VIN must be ≥ 3.234 + 0.42 × (0.31 + 0.10 inductor DCR, ASSUME) ≈ **3.41 V**. All cases above meet this.
- The binding limit is the **4.5 V minimum of the PMS5003/AHCT125**: the nominal case passes by 0.02 V and the high case fails.
- Targets stay **preliminary and not frozen**. Option (a) is better than (b) mainly because the XIAO branch has no D1.

## 7. Buzzer, MiCS5524, SGM6029 (item 6)

| Part | V range | I | Source |
|---|---|---|---|
| Buzzer AI-1223-TWT-5V-2-R | 3–7 V operating, 5 V rated | ≤ 30 mA | MFR (PUI product page; the PDF was not read) |
| MiCS5524 breakout (Adafruit 3199) | "5 VDC", no min/max | heater 25–35 mA | MFR. EN pulled high to 5 V turns the heater off; the breakout's supply limit is UNKNOWN (M-15) |
| SGM6029CYG (C) | VIN 1.95–5.5 V, abs 6 V; 1 A at VIN ≥ 2.3 V (0.7 A below 2.3 V) | 3V3 M2 ≈ 0.42 A | DS SGM6029 REV.A.1 (Nov 2022) |

## 8. Blocker table

| ID | Blocker | Status | Evidence that closes it |
|---|---|---|---|
| X1 | PC back-feed | **CONFIRMED path (MFR)**; (b) cannot close it with the parts read; (a) removes it by construction | Agreement on (a), plus X1a |
| X1a | (a) current via the XIAO USB-C, VBUS copper and header pin 14 (≈ 0.74 A) | OPEN | Seeed statement or connector (UBF31-0171) DS plus a VBUS copper estimate; purchased board revision |
| X2 | Bank over-voltage / output dependency | OPEN | §2 items 1–7 for a named model; otherwise a board OVP with guaranteed timing |
| X3 | Board 5V ≥ 4.5 V at M2 | OPEN (nominal passes by 0.02 V in (a)) | Cable spec, connector DS, fuse DS and coordination, bank voltage at 0.8 A; targets not frozen |
| X4 | P9 | Closed by construction in (a), with the ramp window as ASSUME; OPEN in (b) | (a) agreed; ESP32-S3 reset GPIO state from Espressif |
| X5 | 5.5 V top margin and transients | OPEN | Regulated 5 V or per-part derating (SK6812, PMS5003); bank regulation data |
| X6 | Inrush and hot-plug | OPEN | USB sink attach rule (spec read); soft-start switch plus damping design with DS evidence |
| X7 | Buzzer / MiCS5524 ranges | Buzzer closed on MFR data (3–7 V); MiCS OPEN | Adafruit/SGX data for the MiCS breakout |
| X8 | SGM6029 headroom | Closed on DS for the computed cases (≥ 3.41 V needed, ≥ 3.72 V computed) | — (re-check if the inductor DCR or the load changes) |
| X9 | Bank selection | OPEN | I choose a model; §2 documents |
| X10 | #938 full-on current; SSD1306 VBAT NOT VERIFIED | OPEN | Unchanged (M-22) |
| X11 | Fuse/PTC rating, resistance, breaking capacity, coordination | OPEN | Fuse DS plus coordination calc at the chosen position |
| X12 | Mechanical: cable strain on the XIAO connector (a) | OPEN | Case strain-relief design |

**CAD stays blocked** until X1 (option agreed), X1a, X2, X3, X5 and X6 are closed or explicitly carried as documented risks with agreement.
