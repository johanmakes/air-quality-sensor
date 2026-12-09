# USB power-bank architecture — proposal, rev 2 (9 Dec 2026)

**PROPOSAL ONLY — NOT A DESIGN. NOT READY FOR CAD. NOT APPROVED FOR MANUFACTURE, CHARGING OR POWER-UP.**

I chose direction 0: a portable, store-bought USB power bank. No CAD, BOM, firmware or case file was changed. v1.4 and the v2.1 candidate are unchanged, and **v2.1's battery/charger/boost files are kept as historical evidence**. Nothing is ordered or validated. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. No prices or stock checked.

**Rev 2 changes:** (a) bank over-voltage is an **external-product dependency to verify for the specific bank**, not assumed impossible; board-level OVP stays an **open decision** until the input fault requirements are defined (§3). (b) ESD and a fuse/PTC **do not replace OVP**. (c) Every resistance target is a **preliminary CALC target**, not a validated limit (§4). (d) v2.1 files kept. New: XIAO power path from Seeed's datasheet (§1), P9 re-analysed with primary DS (§2), input fault model (§3), resistance budget (§4), minimum voltages (§5), revised diagram and blockers (§7–8).

## 1. XIAO ESP32-S3 power path (Seeed primary document)

Source: **Seeed Studio XIAO ESP32-S3 Series Datasheet, Version 1.0, 2026/11/03** (files.seeedstudio.com, "…Datasheet-26.11.3.pdf"). The schematic PDF download was refused by this environment's proxy, so the schematic itself was **not** read.

| Question | What the datasheet says | Label |
|---|---|---|
| 5V pin function | Table 3-1 (§3.2): "5V Power Input / Output. Outputs 5V when the board is powered via USB"; it can serve as a 5 V input **when USB is disconnected** | MFR |
| Where the 5V pin sits | The header pin "mirrors the USB 5V rail". The USB path is VBUS → Schottky **LMBR4010BST5G** → SGM6029 input (and charger). Whether the 5V pin is **before or after** that Schottky is **not stated explicitly**. The "mirrors the USB 5V rail" wording and the reason given for the external diode (below) point to the VBUS side, but this is **not** taken as fact | MFR text; position **UNKNOWN** (schematic needed) |
| External 5 V on the pin | §4.3.1: "Connect the external supply through a series Schottky diode (anode to the supply, cathode to the 5V pin)", stated purpose: prevent back-feeding the USB host. Supported "when USB is disconnected"; **no statement** for external 5 V while USB is connected | MFR |
| Abs max | Table 6-1: VUSB −0.3 / +6.0 V "via Type-C port"; GPIO −0.3 / +3.6 V, "not 5V-tolerant". **No 5V-pin abs max row** was found in the text read | MFR / UNKNOWN |
| Regulator | Table 4-4: **SGM6029CYG/TR**, VIN 1.95–5.5 V, 1000 mA (SGM6029C, VIN ≥ 2.3 V). This **resolves the earlier 0.6 A/1 A variant question as 1 A** (MFR) | MFR |
| 3V3 capability | Table 4-2: 1000 mA on USB, 650 mA on battery, including board current | MFR |
| LMBR4010BST5G | LCSC listing: Vf 600 mV (test current not given), 40 V, 1 A, Ir 30 µA | MFR (distributor); conditions UNKNOWN |

**Back-feed into a PC when the XIAO's own USB-C is also plugged in (CALC + ASSUME).** Our D1 (anode at board 5V, cathode at the 5V pin) blocks current from the 5V pin into board 5V. It does **not** block current from board 5V into the 5V pin. If the 5V pin is on the host's VBUS (not confirmed), D1 conducts whenever board 5V > host VBUS + Vf(D1). Both can lie anywhere in 4.75–5.5 V (§3), and a Schottky's Vf at small current is a few hundred mV or less (1N5817 DS curve; not re-read), so **the bank could back-feed the PC**. Seeed only supports the external input "when USB is disconnected". Options (none chosen): (i) a power-path/priority-mux part that disconnects board 5V from the 5V pin when the XIAO's VBUS is present (part UNKNOWN, must be read); (ii) a rule to unplug the bank before programming — a **procedure, not protection**; (iii) confirm from the schematic that the pin is after the LMBR4010 (then this case changes). **Blocker X1.**

## 2. P9: back-powering of the 5 V domain (primary DS)

**When can 3V3 be up while board 5V is down?** In this architecture the XIAO and every 5 V part share one input (bank → board 5V → D1 → XIAO). They rise and fall together; during the input ramp the 5 V parts are under-voltage, not back-powered. **The only remaining case is the XIAO powered from its own USB-C (programming) with the bank unplugged** (CAD + ASSUME).

Paths from the 3V3 domain into the unpowered 5 V domain (CAD, `scripts/design.py`):

| Path | Part | What the DS says with VCC = 0 | Bound |
|---|---|---|---|
| GPIO → U2 inputs (LED_DIN, MICS_HEAT_OFF) | **SN74AHCT125**, TI **SCLS264R** (Feb 2024) | II = ±1 µA max (±0.1 µA at 25 °C) with **VI = 5.5 V or GND, VCC = 0 V to 5.5 V**, §5.4. VI abs max −0.5 to 7 V (independent of VCC). **No Ioff row**; outputs: VO abs max VCC + 0.5 V, IOK ±20 mA | Input current ≤ 1 µA per input **at the test conditions** (DS). Our VI is 3.3 V, between the test points: ASSUME similar. Outputs drive only unpowered loads here |
| GPIO43 → R11 1 kΩ → PMS5003 RX; GPIO7 → R12 1 kΩ → PMS5003 SET | PMS5003 | Input structure and unpowered behaviour **not published** (UNKNOWN) | ≤ (3.3 − 0) / 1 kΩ = 3.3 mA per pin if fully clamped (CALC upper bound) |
| GPIO8 → R9 → Q1 base (buzzer) | PN2222A | B–E junction to GND | No path to 5V |
| MiCS5524 breakout output → GPIO1 | breakout | XIAO GPIO is the input; no drive into 5 V | — |

So the earlier "AHCT125 has no Ioff → back-powering" concern is **narrower than written**: the DS bounds the AHCT125 **input** current at VCC = 0 V (≤ 1 µA at its test voltages). What is **not** specified is Ioff/output behaviour, and the PMS5003 inputs are unknown. P9 stays **OPEN**, now mainly for the PMS5003 lines and the AHCT125 at VI = 3.3 V.

Alternatives with Ioff, from primary DS (comparison only):

| Part | Doc | Ioff / power-off | Supply | Fit |
|---|---|---|---|---|
| SN74LVC1T45 | TI **SCES515N** (Jun 2024) | "Ioff supports partial-power-down"; **VCC isolation**: if either VCC is at GND both ports go Hi-Z; Ioff ±1 µA (25 °C) / ±2 µA (−40–85 °C) | VCCA, VCCB 1.65–5.5 V; VI abs max 6.5 V; VIH 2 V at VCCA 3.0–3.6 V; ±32 mA at VCCB 4.5–5.5 V | Dual-supply translator (A = 3V3, B = 5 V). One channel per part; we need 2 (LED, MiCS heater). The 2-bit SN74LVC2T45 was **not read** (UNKNOWN) |
| SN74LV1T125 | TI **SCLS745D** (Mar 2024) | **No Ioff row** found; "5.0V tolerance on input pins"; II ±1 µA at VI = 0 V or VCC | VCC 1.6–5.5 V; VIH ≈ 2.0–2.1 V at VCC 4.5–5.5 V; VOH 4.5 V min at −8 mA, 5 V | Single-supply level shift; Ioff **not shown** |
| SN74AHCT1G125 | TI **SCLS378P** (Mar 2024) | **No Ioff**; II ±1 µA at VI = 5.5 V or GND, VCC 0–5.5 V (same as the '125) | VCC 4.5–5.5 V | Same as now |

Only the LVC1T45 family has a stated Ioff and supply isolation. The PMS5003 lines would still need their own treatment (e.g., series R already limits current; a buffer with Ioff; or accept with a PMS-side evidence check).

## 3. USB input fault model (decision still open)

**Normal range.** USB VBUS at the connector **4.75–5.5 V**, per TI **SLVSE24C** (TPS25820/21) §power-supply recommendations: "USB Specification Revision 2.0 and 3.1 requires VBUS voltage at the connector be between 4.75 V to 5.5 V." **The USB specifications themselves were not read**; this is a secondary citation. (Rev 1's 5.25 V upper figure is withdrawn.) A sink without PD negotiation receives the default 5 V; PD negotiation behaviour was not read (ASSUME).

Consequence: 5.5 V at the connector equals the **maximum** of the PMS5003 (5.5 V MFR), the AHCT125 operating range (5.5 V DS) and the SK6812 abs max (5.5 V DS). Normal USB operation already reaches **zero margin** at the top (CALC from the cited range).

**Capacitance at attach.** TI **SLVSDJ5D** (TPS25741) §8.1.1: "The USB Type-C specification requires that the capacitance on the VBUS pin of an empty receptacle be below 10 µF" (secondary citation, aimed at source receptacles). For a sink, the inrush/attach limit in the USB spec was **not read** (UNKNOWN). v2.1 has C1/C2 100 µF electrolytics on 5V; carrying them over would need an inrush limiter or a justified exemption.

**Credible bank faults (external product, to verify per bank):**

| Fault | Effect on our board | Status |
|---|---|---|
| Bank output over-voltage (regulator fault) | Board 5V above 5.5 V on every 5 V part and the XIAO (VUSB abs 6.0 V) | **External dependency — verify for the specific bank** (documented OVP? certification?). Not assumed impossible |
| Bank output collapse / auto-shutoff | Brown-out, reset | Functional; B3 |
| Bank current limit / hiccup at M2 peak | Repeated brown-out | Functional; B2 |
| Cable damage / intermittent contact | Brown-out, arcing at contacts | Strain relief required |
| Hot-plug ringing: cable inductance with ceramic bulk | Overshoot at plug-in; for a low-ESR ceramic input it can approach twice the source voltage (general app-note result, **not read here: ASSUME**) | Needs a damped input (ESR, TVS, soft-start), decided at CAD with evidence |
| ESD on the connector | Transient on VBUS/CC | ESD part required |

**ESD parts and a fuse/PTC do not replace OVP.** A TVS cannot clamp a sustained bank over-voltage below 5.5 V without dissipating the bank's current. A fuse/PTC does not respond to voltage.

**Board-level OVP — open decision.** Either (A) define the bank's over-voltage behaviour as an external dependency with **evidence** (the bank's documented output OVP and its certification), with no board OVP; or (B) add an input OVP whose **trip and timing are guaranteed** (the same evidence problem as P1b: typical-only timing). **What would let us rely on the bank:** a named product with (1) a published output voltage range under load, (2) documented output OVP behaviour, (3) safety certification marks with a traceable listing, and (4) a manual covering low-current operation. Consumer banks rarely publish (1)–(2): **UNKNOWN until a specific bank is read.**

## 4. Input resistance budget (CALC; preliminary targets only)

Script: `calc/usb_rbudget_calc.py` (output beside it).

| Element | Low | Nominal | High | Label |
|---|---|---|---|---|
| Board USB-C contacts (VBUS + GND) | 0.020 | 0.040 | 0.080 Ω | ASSUME (connector DS not read) |
| Bank-side connector contacts | 0.020 | 0.030 | 0.050 Ω | ASSUME |
| Cable, 2 conductors | 20 AWG 0.5 m: 0.033 | 24 AWG 1 m: 0.168 | 28 AWG 1 m: 0.426 Ω | CALC from copper AWG tables; gauge and length ASSUME (cheap cables are often thin: ASSUME) |
| Protection | fuse 0251002: 0.047 (DS S11, cold) | PTC 0.100 | PTC 0.250 Ω | DS / ASSUME (no PTC chosen) |
| Board traces | 0.010 | 0.020 | 0.030 Ω | ASSUME |
| **Total** | **0.131** | **0.358** | **0.836 Ω** | CALC |
| D1 (XIAO branch only) | 1N5817 ≤ 0.45 V at 1 A | | | DS |
| LMBR4010 inside the XIAO | 0.6 V | | | MFR listing, If not given |

Board 5V at M2 (≈ 0.73–0.85 A; the XIAO branch current rises as the voltage falls):

| Bank at connector | Low | Nominal | High |
|---|---|---|---|
| 4.75 V | 4.65 V | **4.47 V** | **4.04 V** |
| 5.00 V | 4.90 V | 4.73 V | **4.33 V** |

**Preliminary CALC targets** for board 5V ≥ 4.50 V at M2 (≈ 0.78 A): R_total ≤ 0.32 Ω at a 4.75 V bank, ≤ 0.51 Ω at 4.90 V, ≤ 0.64 Ω at 5.00 V. The nominal case already fails at 4.75 V. These are targets for the design, **not validated limits**.

## 5. Minimum (and maximum) operating voltage of each part at peak load

| Part | Supply | Min | Max | Source | Binding? |
|---|---|---|---|---|---|
| PMS5003 | board 5V | **4.5 V** | 5.5 V | MFR manual V2.3 (3rd party) | **Yes (min)** |
| SN74AHCT125 | board 5V | **4.5 V** | 5.5 V (abs 7 V) | DS SCLS264R §5.2 | **Yes (min)** |
| SK6812 (Opsco) | board 5V | 3.7 V | 5.5 V abs | DS per earlier reads (not re-read now) | Max only |
| Buzzer AI-1223-TWT-5V | board 5V | **UNKNOWN** | UNKNOWN | MFR page gives ≤ 30 mA at 5 V only | Open |
| MiCS5524 breakout (heater) | board 5V | **UNKNOWN** (M-15) | UNKNOWN | — | Open (heater power, and so sensitivity, changes with voltage: functional) |
| XIAO (via D1 → LMBR4010 → SGM6029) | board 5V − ≈ 1.05 V | SGM6029 VIN ≥ 1.95 V, but 3V3 needs VIN ≥ 3.3 V + dropout at 0.42 A (**dropout UNKNOWN**); ESP32-S3 VDD ≥ 3.0 V (DS) | SGM6029 5.5 V; VUSB abs 6.0 V | MFR / DS | Board 5V ≥ ≈ 4.05 V + dropout term |
| #938 OLED | 3V3 | 3 V (MFR "3–5 V") | 5 V | MFR | Via 3V3; SSD1306 VBAT NOT VERIFIED (M-22) |
| BME680 | 3V3 | 1.71 V | 3.6 V | DS (S20) | No |

**Binding minimum: 4.5 V on board 5V at M2** (PMS5003, AHCT125). **Binding maximum: 5.5 V**, equal to the top of the USB range.

## 6. Bank requirements and power budget

Unchanged from rev 1, with these corrections:
- **B1:** output at the connector stays within 4.75–5.5 V under load (USB range, secondary citation), **and** the bank's voltage at 0.8 A is high enough for the §4 target with the actual cable.
- **B5:** bank OVP and certification must be **documented for the specific bank** (external dependency).
- Budget (rev 1 §4, CALC): M1 266 mA, M2 718 mA at 5.00 V with the #938 (40 mA peak is ASSUME). Runtime at M1 1.33 W: 5,000 mAh ≈ 11–12.5 h; 10,000 ≈ 22–25 h; 20,000 ≈ 44–50 h (80–90 % ASSUME).
- Bank vs adapter and the list of parts that may be removed: rev 1 §5–6, unchanged. Nothing is removed.

## 7. Revised block diagram

```
 [Certified USB power bank]  -- external dependency: OVP, load regulation, auto-off, certification (verify per bank)
          │  USB cable: gauge/length set by the §4 target; strain relief in the case
          ▼
 J_USB (USB-C sink) ── CC1/CC2: 5.1 kΩ each to GND
   VBUS ── ESD ── fuse (preferred over PTC for drop) ── [input OVP? OPEN] ── [inrush/damping? OPEN] ── board 5V
                                                                                 │
     PMS5003 (4.5–5.5)  MiCS5524 (?)  SK6812 (3.7–5.5)  buzzer (?)  level shifter (AHCT125 now; LVC1T45-type with Ioff = option)
                                                                                 │
                     D1 (Schottky)  ── or ──  [power-mux / VBUS-sensing switch: option for X1]
                                                                                 ▼
                         XIAO 5V pin ── (LMBR4010 position UNKNOWN) ── SGM6029C 1 A ── 3V3 → ESP32-S3, #938, BME680
                                                                                 ▲
                         XIAO USB-C (programming): may back-feed or be back-fed → X1
```

## 8. Blockers before CAD

| ID | Blocker | Evidence that would close it |
|---|---|---|
| X1 | Board 5V vs XIAO USB-C when both are connected (back-feed into a PC) | Seeed schematic showing the 5V pin's position vs LMBR4010; then either a power-mux/blocking part with DS behaviour, or a documented rule (procedure, not protection) |
| X2 | Input OVP decision (A rely on a verified bank vs B board OVP with guaranteed timing) | Input fault requirements written and agreed; for A, the specific bank's documents |
| X3 | Resistance budget: board 5V ≥ 4.5 V at M2 | Connector DS, chosen fuse DS, cable spec (gauge, length), trace calc; bank output at 0.8 A |
| X4 | P9 (PMS5003 lines; AHCT125 at VI = 3.3 V; outputs) | PMS5003 input data, or an Ioff/isolation translator (LVC1T45/2T45 DS), or a series-R bound accepted with evidence |
| X5 | Top-of-range margin: 5.5 V USB = 5.5 V part limits | Decision: accept zero margin per USB spec, or add regulation/OVP |
| X6 | Hot-plug overshoot and attach capacitance | USB sink capacitance rule (spec section read), damping design with ESR/TVS evidence |
| X7 | Buzzer and MiCS5524 voltage ranges | MFR documents |
| X8 | SGM6029 dropout at 0.42 A | SGM6029 DS (100 % duty behaviour, PMOS RDS(on)) |
| X9 | Bank selection documenting B1–B6 | Owner chooses; documents read |
| X10 | #938 full-on current; SSD1306 VBAT NOT VERIFIED | Unchanged (M-22) |

**Not ready for CAD** until X1–X3 and X5 are decided, and the evidence for X4, X6–X8 is read or the item is explicitly carried as a documented risk.
