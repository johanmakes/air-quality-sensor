# USB power-bank architecture — proposal, rev 4 (9 Dec 2026)

**PROPOSAL ONLY — NOT A DESIGN. CAD BLOCKED. NOT APPROVED FOR MANUFACTURE, CHARGING OR POWER-UP.**

No CAD, BOM, firmware or case file was changed. v1.4 and the v2.1 candidate are unchanged. Nothing is ordered, built, powered or tested; every number below is DS / MFR / CALC / ASSUME / UNKNOWN, never TEST. Earlier revisions are in the git history. Sections of rev 3 that this revision does not change (P9 analysis §5, part ranges §7) still apply as written there (commit 468ed5b).

## 0. Decisions recorded in this revision (decided)

| Item | Decision | Still open |
|---|---|---|
| X1 | **Option (a) is the chosen direction**: the bank plugs into the XIAO's own USB-C; the board's 5 V is taken from header pin 14 (= XIAO VBUS, MFR schematic v1.4). Option (b) is dropped. | X1a (current through the XIAO connector, VBUS copper and pin 14) |
| X5 | **Agreed requirement:** a bank is acceptable only if its maker documents a steady-state output maximum **≤ 5.25 V** and its transient overshoot is documented and verified (§2). | Per-model evidence; transient verification method (needs a reviewed prototype; not done) |
| X6 | **Agreed with conditions:** TPS22918 soft-start, controlled inrush, capacitor placement rule, and a TVS — with no protection claim made for the TVS. The < 10 µF limit applies **at the XIAO receptacle**. | Hot-plug ringing; TVS VRWM confirmation; sink-attach rule not read |

## 1. X1a — current through the XIAO USB-C, VBUS copper and pin 14

**What was searched:** the schematic part USB0 = **UBF31-0171**. Web searches found only a marketplace listing (Dongguan MTCONN, "16 pin 90° SMT L8.3 mm Type-C") and schematic mentions. **No maker datasheet and no current rating was found.** The header pin rating and the XIAO VBUS copper width/weight are not published by Seeed in anything read so far. Per the review rule, nothing is inferred from the XIAO's 3V3 rating.

**Status: UNKNOWN → X1a OPEN.**

Required current through that path (CALC, `calc/usb_round26_calc.py`): **649–743 mA** depending on case and firmware limits (§4). For reference only: the USB Type-C receptacle class as a whole is specified by the USB-IF for higher currents, but that is a spec claim about compliant parts, not a rating for this specific, undocumented part — it is **not** used as evidence here.

**Firmware limits (ASSUME, not protection):** capping SK6812 brightness to ≤ 1/3 and never sounding the buzzer with the LED or a Wi-Fi TX burst reduces the pin-14 peak by only **24–55 mA** (≈ 3–8 %). It does not close X1a or X3 (§4).

**Draft question to Seeed (not sent yet):**

> Subject: XIAO ESP32-S3 — current rating of the USB-C connector, VBUS copper and the 5V header pin
>
> Hello, I am planning to power a XIAO ESP32-S3 from a USB power bank through its own USB-C connector and to take about 0.3 A for external 5 V loads from the 5V header pin, so about 0.75 A total would flow through the connector. Could you tell me: (1) the maker part number and rated current of the USB-C receptacle (schematic USB0, UBF31-0171) or its datasheet; (2) the rated current of the 5V header pin and of the VBUS copper between the connector and that pin; (3) whether Seeed supports drawing current from the 5V pin while the board is powered over USB, and any limit; (4) which board revision is currently shipping. Thank you.

## 2. Bank acceptance specification (X2 / X5 / X9)

A specific bank model is **acceptable** only if **every** item below is backed by the **maker's own** documents (manual, datasheet, label, or a certification record that can be looked up). Retailer text, reviews and marketing claims do not count. If any item is missing, that model is **rejected**; nothing is assumed.

| # | Requirement | Pass criterion | Why |
|---|---|---|---|
| A1 | Steady-state output voltage | Documented **max ≤ 5.25 V** over 0 to ≥ 1 A at the USB-A/C port used (agreed X5) | SK6812 abs max 5.5 V and PMS5003 max 5.5 V have 0 V margin at the USB 5.5 V limit |
| A2 | Steady-state minimum | Documented **min ≥ 4.75 V** at ≥ 0.8 A | X3 budget (§4) assumes 4.75 V |
| A3 | Transients | Load-step and plug-in **overshoot documented** by the maker **and verified** on a reviewed prototype before use (method not defined yet) | Any overshoot above 5.5 V exceeds the SK6812/PMS5003 limits |
| A4 | Continuous current | Port rated **≥ 1 A** continuous at 5 V | M2 peak ≈ 0.74 A (CALC) |
| A5 | Peak current | Documented behaviour for ms-long peaks to ≥ 1 A (or a rating ≥ 1 A with no time limit) | Wi-Fi TX + PMS fan start |
| A6 | Over-current protection | Documented behaviour (limit / shutdown / hiccup) and threshold | Board has no current limit (TPS22918 has none, §3) |
| A7 | Over-voltage protection | Documented existence and level | Board has no OVP that meets a guarantee (P1b lesson) |
| A8 | Certification | Traceable safety certification (number that can be looked up) | Bank's own cell protection is the battery safety case |
| A9 | Low-current auto-off | Documented threshold/delay, or a documented always-on mode and whether it times out | Light-load sleep may drop below the threshold |
| A10 | Fast-charge protocols | Default output 5 V; no PD/QC negotiation with a sink that does not request it (the XIAO presents 5.1 k Rd only) | Higher-voltage modes must never appear |
| A11 | Pass-through | Documented if the bank will be charged while in use; otherwise not used that way | Voltage dips/bumps during source switch-over are UNKNOWN |

**Status:** no model has been chosen or read. X2/X9 OPEN.

## 3. X6 — inrush, hot-plug and TVS (DS evidence; CALC)

**Topology (proposal only):** XIAO USB-C → XIAO VBUS → pin 14 → header → [our input node: small ceramic CIN + TVS] → fuse → TPS22918 (ON tied to VIN through a resistor; CT sets the ramp) → our bulk capacitance → board 5V loads.

**Capacitance rule (agreed):** the < 10 µF limit applies at the XIAO receptacle (TI SLVSDJ5D §8.1.1, secondary source; the USB sink rule itself was **not read**). Everything ahead of the TPS22918 counts: XIAO C10 1 µF (MFR schematic) + other XIAO VBUS/VIN capacitance (**UNKNOWN**, not all values read) + our CIN + the TVS (~155 pF typ). **Proposal: our CIN ≤ 1 µF**, so the total stays below 10 µF unless the XIAO has > 8 µF hidden on VBUS/VIN (UNKNOWN; to confirm from the schematic).

**TPS22918 (TI SLVSD76C Rev C, read for this revision):**
- VIN recommended 0–5.5 V, **abs max 6 V**; IMAX 2 A continuous (TA 70 °C); IPLS 2.5 A (< 300 µs, 2 % duty); TJ max 125 °C; RθJA 183.2 °C/W (DBV, JEDEC board, not ours).
- RON at VIN 5 V, 200 mA: 52 typ / 59 max (25 °C), 71 max (−40…85 °C), **79 mΩ max (−40…105 °C)** — the high case now uses 79 mΩ DS instead of the 80 mΩ ASSUME.
- **No current limit and no thermal shutdown** are described in the datasheet. A downstream short is limited only by the bank's OCP (A6) and the fuse (X11). This is stated, not mitigated.
- QOD 24 typ / 30 Ω max. Body diode: no reverse blocking.
- tON 1950 µs and tR 2540 µs typ at VIN 5 V, CT 1000 pF (DS table). Other CT values are estimated from the DS slew-rate formula only.

**Inrush into bulk behind the switch (CALC):**

| CT | tR (5 V) | 47 µF | 100 µF | 200 µF |
|---|---|---|---|---|
| 1000 pF | 2.54 ms (DS table; formula gives 2.90 ms) | 81–93 mA | 172–197 mA | 345–394 mA |
| 2200 pF | ≈ 6.2 ms (formula) | 38 mA | 81 mA | 161 mA |
| 4700 pF | ≈ 13 ms (formula) | 18 mA | 38 mA | 76 mA |

Loads that start drawing during the ramp add to this (PMS5003 fan start: UNKNOWN in-rush). **Proposal:** bulk ≤ 100 µF behind the switch with CT 2200 pF → ≈ 80 mA inrush (CALC). The bulk value itself is not justified yet (PMS fan start and Wi-Fi bursts are UNKNOWN loads).

**Thermal (CALC):** at 305 mA and 79 mΩ, P ≈ 7 mW → ΔT ≈ 1.3 °C (with RθJA 183 °C/W). Not a concern at these currents. Start-up: ON follows VIN, so the switch ramps after every plug-in (not firmware-dependent). Shutdown/unplug: QOD discharges the output through 24–30 Ω only while VIN is present; after unplug, the bulk discharges into the loads and back through the body diode into the input node (harmless at these energies: ASSUME).

**Hot-plug ringing — OPEN.** At plug-in, cable inductance and the small CIN can ring above the bank voltage. The ringing amplitude is **UNKNOWN** (no data, no measurement). The TPS22918 is still OFF during the first ~2 ms after plug-in (tON 1.95 ms typ), so the downstream loads do not see the first ringing edge — but **the TPS22918 VIN (abs 6 V) and the XIAO VUSB (abs 6.0 V) do**.

**TVS choice and placement (MFR datasheet, no protection claim):**
- **Placement:** on our board at the pin-14 entry, ahead of the fuse and TPS22918, with its ground returned directly to the header GND pin (shortest loop).
- **Voltage:** the TVS must not conduct at the USB maximum (5.5 V) and must not leak significantly at 5.25 V. Candidate read: **TI TVS0500 (SLVSED2C)**: VBR 7.5 / 7.9 / 8.4 V (1 mA); VCLAMP 8.8 V max at 24 A and 9.5 V max at 43 A (8/20 µs); leakage at VRWM 5.5 nA max (27 °C), 220 nA max (85 °C); C ≈ 155 pF typ; DRV 6-pin. **VRWM itself was not on the page read** (the part name suggests 5 V — UNKNOWN until read). If VRWM < 5.5 V, the part may conduct at the top of the USB range → reject or re-select.
- The TVS0500 datasheet gives a **max slew-rate parameter (2.5 V/µs typ at 27 °C)**; a fast hot-plug edge may exceed it. What the part does then was not read → UNKNOWN; to read before it is chosen.
- **What the TVS does not do:** its clamp (≥ 7.5 V breakdown, up to 9.5 V at surge current) is **above** the 6 V abs max of the TPS22918 and the XIAO VUSB, and above the 5.5 V limit of the SK6812/PMS5003. It therefore **does not protect** any of these parts from over-voltage. Its role is limited to absorbing ESD/surge energy on the input node. **No protection claim is made.**
- A clamp below 6 V with no conduction at 5.5 V is not offered by a standard TVS (the gap between VRWM and VCLAMP is too large). Closing the hot-plug question therefore needs either a documented-safe input network (damping, evidence-backed) or an active OVP part with a guaranteed response — the same evidence problem as P1b. Candidates (e.g. eFuse parts with adjustable OVP) were **not read** for this revision.

## 4. Peak current and voltage drop, recalculated (CALC, `calc/usb_round26_calc.py`)

Inputs as rev 3, except TPS22918 high-case RON = 79 mΩ (DS). Firmware scenarios are ASSUME and are **not** protection.

| Scenario | Bank | Low | Nominal | High |
|---|---|---|---|---|
| M2 (305 mA board 5V + 3V3 420 mA) | 4.75 V | 704 mA / 4.66 V | 716 mA / **4.52 V** | 743 mA / **4.27 V** |
| M2, SK6812 ≤ 1/3 (281 mA) | 4.75 V | 679 mA / 4.66 V | 692 mA / 4.53 V | 717 mA / **4.28 V** |
| + buzzer never with LED/TX (251 mA) | 4.75 V | 649 mA / 4.67 V | 661 mA / 4.54 V | 685 mA / **4.31 V** |
| M2 | 5.00 V | 680 mA / 4.91 V | 691 mA / 4.78 V | 714 mA / 4.53 V |

(Each cell: current through pin 14 / board 5V at the loads.) SGM6029 VIN ≥ 3.72 V in every case (needs ≥ 3.41 V) → X8 still closed on DS.

**Finding:** the drop is dominated by the **common path** (cable + bank and XIAO connectors + XIAO VBUS copper), which carries the XIAO's own ~0.4 A as well. Firmware load limits change board 5V by ≤ 0.04 V. **The 28 AWG / 1 m / high-contact case fails the 4.5 V minimum by ≈ 0.2 V in every scenario.** X3 can only close through a cable specification (gauge, length), a documented bank minimum (A2), or connector/copper data (X1a) — not through firmware.

## 5. Blocker table (evidence needed before CAD)

| ID | Blocker | Status | Evidence that closes it |
|---|---|---|---|
| X1 | PC back-feed | **CLOSED by decision**: option (a) agreed; removes the path by construction | — |
| X1a | ≈ 0.65–0.74 A through the XIAO USB-C, VBUS copper and pin 14 | **OPEN — UNKNOWN** (no maker rating found for UBF31-0171) | Maker DS for the receptacle or a Seeed statement (draft question §1); pin and copper rating; shipping board revision |
| X2 | Bank output / OV dependency | OPEN | A named model passing §2 A1–A11 |
| X3 | Board 5V ≥ 4.5 V at M2 | OPEN (nominal +0.02 V; high −0.23 V) | Frozen cable spec (gauge, length); A2 from the bank maker; X1a data |
| X4 | P9 | Closed by construction in (a) (ramp window ASSUME) | Espressif reset GPIO state (to cite) |
| X5 | 5.5 V margin and transients | **Requirement agreed** (A1 ≤ 5.25 V, A3 overshoot); OPEN until a model meets it | §2 A1 + A3 evidence |
| X6 | Inrush and hot-plug | **Partly agreed**: TPS22918 soft-start, CIN ≤ 1 µF, bulk behind switch, TVS at pin-14 entry with no protection claim. Hot-plug ringing **OPEN** | TVS0500 VRWM + slew-rate behaviour read; ringing evidence or an evidence-backed damping/OVP part; USB sink attach rule read; XIAO VBUS/VIN capacitance |
| X7 | MiCS5524 supply range | OPEN (buzzer closed, MFR 3–7 V) | Adafruit/SGX data |
| X8 | SGM6029 headroom | Closed on DS (≥ 3.72 V vs ≥ 3.41 V) | Re-check if loads change |
| X9 | Bank selection | OPEN | Owner picks a model; §2 |
| X10 | #938 full-on current; SSD1306 VBAT | OPEN | Unchanged (M-22) |
| X11 | Fuse rating, resistance, breaking capacity, coordination | OPEN — now more important: the TPS22918 has **no current limit** | Fuse DS + coordination with the bank OCP (A6) |
| X12 | Cable strain on the XIAO connector | OPEN | Case strain-relief design |

**CAD stays blocked** until X1a, X2, X3, X5, X6 and X11 are closed or explicitly carried as documented risks with agreement.

## Sources read for this revision
- TI TPS22918 datasheet SLVSD76C (Feb 2016, rev. Jul 2017), Specifications section (ti.com document viewer).
- TI TVS0500 datasheet SLVSED2C (Dec 2017, rev. Nov 2019), §7.6 Electrical Characteristics only (ti.com document viewer).
- Web search for UBF31-0171: marketplace listing only (no maker document).
