# FINAL PRE-MANUFACTURING AUDIT: AQS carrier PCB v1.2

**No physical prototype has been tested. This report is an engineering review of design files, not hardware validation.**

Date: Dec 8, 2026.

**Files inspected:** the published `/mnt/project-files/pcb/v1.2/` set, extracted fresh for this audit:
- `aqs-pcb-v1.2.zip` (KiCad project);
- `aqs-v1.2-gerbers-jlcpcb.zip`;
- `BOM.csv`, `jlc-assembly-bom.csv`, `jlc-assembly-cpl.csv`.

**No project file was modified.** Every check below was re-run on those copies with KiCad 7.0.11 (pcbnew Python + kicad-cli), not taken from earlier reports.

## Evidence labels

| Label | Meaning |
|---|---|
| **CAD** | Read directly from the published KiCad, Gerber, drill, BOM or CPL files in this audit |
| **DS** | Stated in a manufacturer datasheet (document named) |
| **WEB** | Read this session from a supplier or vendor web page as text (JLCPCB part pages, Seeed wiki, Adafruit product page). Identification only, not a datasheet specification |
| **CALC** | Arithmetic on the values shown |
| **ASSUME** | Engineering assumption or common practice, not guaranteed |
| **UNKNOWN** | Not verified; cannot be verified from what is available |

## What this audit could and could not do

- **Done (CAD):**
  - full pad-to-net dump of all 52 footprints;
  - DRC with zones refilled;
  - schematic netlist vs PCB comparison;
  - Gerber pad-flash and drill-hit comparison against the board;
  - Gerber layer functions and coordinate frame;
  - CPL position check against footprint positions;
  - silkscreen labels and polarity marks;
  - copper widths;
  - zone settings.
- **Done (WEB):** JLCPCB part pages for all seven assembled LCSC numbers, giving the manufacturer part number, package and Basic/Extended label. The Seeed XIAO ESP32-S3 pin map. Adafruit's MiCS5524 product page.
- **Not possible here:**
  - Viewing any datasheet **pin drawing** as an image. AOS and Vishay pages return only text, in which the pin letters are scattered.
  - Running **ERC** (KiCad 7 CLI has no ERC).
  - Logging into JLCPCB for a **DFM / placement preview** or **quote**.
  - Seeing **stock** quantities: the JLC pages showed none.
- **Not done:** any physical test.

---

# PART 1: Will the board power on? Power-path trace [CAD]

## 1.1 Complete path

| Step | Connection (pad → net) | Check |
|---|---|---|
| Battery | **J1** (JST-PH B2B-PH-K): pin 1 = `BATT_NEG_IN`, pin 2 = `BATT_IN`. Silk "−" at pin 1, "+" at pin 2 | ✓ consistent. The real battery plug's polarity is **UNKNOWN**; vendors differ |
| Plus line | **Q2** AO3401A (P-FET): 1 G = `Q2_GATE`, 2 S = `BATT_POS`, 3 D = `BATT_IN` | ✓ body diode drain → source = J1+ → module B+, forward in normal use |
| Gate pull | **R24** 100 k: `Q2_GATE`–`BATT_POS`. **Q6** BSS138 (N): 1 G = `REV_SENSE`, 2 S = `BATT_NEG_IN`, 3 D = `Q2_GATE` | ✓ |
| Sense | **R25** 1 k: `BATT_IN` → `REV_SENSE`, which drives the gates of Q5 and Q6 | ✓ |
| Minus line | **Q5** AO3400A (N): 1 G = `REV_SENSE`, 2 S = `BATT_NEG`, 3 D = `BATT_NEG_IN` | ✓ body diode source → drain = module B− → J1−, forward for the return current |
| Charger module | **J2**: 1 = `BATT_POS` (silk B+), 2 = `BATT_NEG` (B−), 3 = `TP_OUTP` (OUT+), 4 = `GND` (OUT−) | ✓ silk matches the nets |
| Switch | **J3**: 1 = `TP_OUTP`, 2 = `BAT` (silk "SW" ×2, "POWER SWITCH") | ✓ |
| Battery rail | `BAT`: J3.2, J4.1, C2+ (100 µF 16 V), R1 (ADC divider top) | ✓ C2 pad 1 (+) = BAT |
| Boost | **J4**: 1 = `BAT` (IN+), 2 = `GND` (IN−), 3 = `5V_RAW` (OUT+), 4 = `GND` (OUT−) | ✓ silk matches |
| Cut-off | **Q3** Si2319CDS (P): 1 G = `OVP_GATE`, 2 S = `5V_RAW`, 3 D = `5V`. R22 100 k gate → GND (on by default). Q4 2N3906: 1 E = `5V_RAW`, 2 B = `OVP_B`, 3 C = `OVP_GATE`. U3 TL431: 1 REF, 2 anode = GND, 3 cathode = `OVP_K`. R18/R19 divider, R20, R21, R23, C8 | ✓ topology as designed; body diode drain → source = 5 V → 5V_RAW, blocks the forward path when off |
| 5 V rail | `5V`: C1+ (100 µF 16 V), C5, C6, U2 VCC (pin 14) and OE pins 10/13, LED1 pin 1, BZ1+, D2 cathode, J5.1, J6.1, J8.1, D1 anode | ✓ |
| XIAO | **D1** 1N5817: pad 1 (cathode, band) = `XIAO_5V` → U1 pin 14; pad 2 (anode) = `5V`. U1 pin 13 = GND, pin 12 = 3V3 | ✓ band silk at pad 1 |
| 3.3 V | XIAO 3V3 out → J9.2 (OLED "VCC"), J10.1 (BME680), R5, R8, R13–R17 | ✓ |
| Ground | `GND`: pours on F.Cu and B.Cu (0.5 mm thermal spokes, 0.4 mm gap); J2.4 and J4.2/J4.4 connect to them. **Battery minus is not GND.** It returns through module OUT− → module MOSFETs → B− → Q5 → J1.1 (back silk "GND = TP4056 OUT−") | ✓ DRC: 0 unconnected pads |

**XIAO pin map [CAD + WEB, Seeed wiki]:**
- The footprint puts pins 1–7 down the left column (D0…D6) and pins 14…8 down the right column (5V, GND, 3V3, D10, D9, D8, D7).
- Silk "USB-C" is at the top edge. That matches the Seeed pin map, viewed from the top with USB-C up.
- The Seeed wiki says the 5V pin can be used as an input only with a diode between the source and the pin. **D1 is that diode.**

## 1.2 DC operating check at power-on (correct battery, Vb = 3.0–4.2 V) [CAD + DS + CALC]

1. **Q6 turns on.** R25 carries only gate leakage, so VGS6 ≈ Vb. That is above BSS138's 1.5 V maximum threshold **[DS, onsemi BSS138L/D]**. Q6 then pulls `Q2_GATE` to J1−.
2. **Q2 turns on.** Its body diode first lifts B+ to about Vb − 0.7 V, so VGS2 ≈ −(Vb − 0.7) to −Vb. That is beyond AO3401A's −1.3 V maximum threshold **[DS]**, so Q2 is fully on.
3. **Q5 turns on.** VGS5 ≈ Vb, above AO3400A's 1.45 V maximum threshold **[DS]**.
4. **Through the module.** Battery voltage reaches module B+/B−. Module OUT+ → J3 → BAT. **The module's behaviour is UNKNOWN**: it has not been identified.
5. **Q3 turns on.** The MT3608 raises 5V_RAW. R22 holds Q3's gate low, so Q3 conducts once |VGS| passes its −2.5 V maximum threshold **[DS, Vishay 66709]**. At 5.0 V, VGS3 ≈ −4.79 V **[CALC]**.
6. **The cut-off stays off at 5.0 V.** The trip is 5.20–5.41 V **[CALC, REV3]**.
7. **The XIAO gets about 4.5–4.7 V.** That is 5 V minus D1's drop **[ASSUME: 1N5817 forward drop at ~0.1–0.3 A; datasheet not re-read]**.

**Result:** **no missing connection, wrong net or wrong orientation was found in the CAD** that would stop start-up. Every power pin and return path is connected as intended.

**What the CAD cannot show:** the physical pin order of the parts, how JLC places them, and the hand wiring. These are Parts 3 and 5.

## 1.3 Conditions that would prevent start-up but are invisible in CAD

The following are expanded in Part 5:
- the battery plugged reversed (the board stays off **by design**);
- the MT3608 trimmer not set to 5.0 V (the cut-off trips and the 5 V rail stays off);
- a module wired wrongly at J2 or J4, especially **OUT− (J2.4) not wired**, which leaves no ground return;
- the switch wired to the wrong terminals;
- the module's protection IC not enabling its output.

---

# PART 2: LED1 start-up behaviour [CAD]

| Question | Answer |
|---|---|
| **Part** | WS2812B-B/W, Worldsemi, LCSC C114586 **[WEB, JLC page]**. An addressable RGB LED with a built-in controller. |
| **Power** | Pin 1 = **5 V rail** (after Q3), pin 3 = GND, pin 2 (DOUT) unconnected. Decoupling: C6 100 nF, about 6 mm away. |
| **Control** | Pin 4 (DIN) ← R7 330 Ω ← U2 (74AHCT125, 5 V) channel 1 output (pin 3) ← input pin 2 = `LED_CTRL` ← **XIAO pin 11 = D10 = GPIO9** **[CAD + WEB]**. R6 100 k pulls `LED_CTRL` to GND. J6 (external LED header) shares `LED_DIN`. |
| **Lights immediately at switch-on?** | **No.** A WS2812B only shows a colour after it receives a serial colour frame. With the XIAO not yet running, R6 holds `LED_CTRL` low, so U2 holds DIN low and no frame is sent. The LED is expected to stay **dark** **[ASSUME: WS2812B default state with no data; datasheet not read this session]**. Some WS2812B batches are reported to flash briefly at power-up **[ASSUME, UNKNOWN for this lot]**. |
| **Firmware needed?** | **Yes.** The LED lights only when firmware sends WS2812 data on GPIO9 (for example with the Adafruit NeoPixel or FastLED library). |
| **Is it a power indicator?** | **No.** A dark LED does **not** mean the board is unpowered. At first power-on, judge the rails with a meter. The PMS5003 fan should also spin: its SET pin floats high until firmware drives it **[ASSUME: PMS5003 SET internal pull-up; datasheet not re-read]**. |
| **R7 330 Ω** | A **series data-line resistor**, not a current-limiting resistor. The WS2812B drives its own LED currents **[ASSUME, general WS2812B knowledge]**. 300–500 Ω is the commonly used range **[ASSUME, practice]**, so 330 Ω is appropriate. |
| **Logic level** | U2 is an AHCT part on 5 V, so DIN swings to about 5 V. That meets the commonly quoted 0.7 × VDD threshold **[ASSUME; datasheet not re-read]**. U2's TTL inputs accept the XIAO's 3.3 V **[ASSUME; TI datasheet not re-read]**. |
| **Polarity / footprint** | KiCad `LED_WS2812B_PLCC4_5.0x5.0mm_P3.2mm`: pad 1 top-left = 5 V, pad 2 bottom-left = DOUT, pad 3 bottom-right = GND, pad 4 top-right = DIN. The silk corner mark is beside **pad 3** **[CAD]**. That matches the WS2812B convention of the marked corner at pin 3 (VSS) **[ASSUME; Worldsemi drawing not seen]**. CPL rotation 180° comes from the community KiCad→JLC offset table, **not** a JLC preview. **Polarity as placed is UNKNOWN until the JLC preview is checked.** A 180° error swaps 5 V and GND on the LED. |

**Expected behaviour:** switch on → 5 V rail up → LED1 **stays dark** → it lights only after the firmware starts and sends a colour.

---

# PART 3: Component and footprint verification

## 3.1 SOT-23 MOSFETs (JLC-assembled) [CAD + WEB + DS-text]

All four use KiCad `Package_TO_SOT_SMD:SOT-23` with pad 1 = gate, 2 = source, 3 = drain.

| Ref | LCSC page says [WEB] | Pinout evidence | Visually confirmed? |
|---|---|---|---|
| Q2 | AO3401A, Alpha & Omega, SOT-23, "Basic" | AOS Rev 3.1 text gives only scattered "G D S" letters; no pin numbers readable. G1/S2/D3 is the standard SOT-23 MOSFET convention **[ASSUME]** | **NO** |
| Q3 | SI2319CDS-T1-GE3, Vishay, SOT-23, **Extended** | Vishay 66709 text order "S G 1 3 D G S 2 Top View" is consistent with G1/S2/D3, but not conclusive | **NO** |
| Q5 | AO3400A, Alpha & Omega, SOT-23 (Basic/Extended unclear) | As Q2 | **NO** |
| Q6 | BSS138LT1G, onsemi, SOT-23, **Extended** | onsemi BSS138LT1/D Rev 12 text: "Case 318 Style 21: pin 1 gate, 2 source, 3 drain" **[DS text]** | Text only; drawing **NO** |

**Consequence of a wrong pinout:**
- **Q2, Q5 or Q6 wrong:** no battery path, or no reverse protection.
- **Q3 wrong:** 5 V rail dead, or the cut-off bypassed.

All four are soldered by JLC and are hard to rework.

## 3.2 Other parts

| Ref | Part | Pinout used in the CAD | Evidence | Visually confirmed? |
|---|---|---|---|---|
| R24, R25 | 0603WAF1003T5E / 0603WAF1001T5E (C25803 / C21190), UNI-ROYAL, 100 k / 1 k, ±1 % | Non-polar | **WEB** | n/a |
| R24 option | 0603WAF4702T5E (C25819), 47 k ±1 % | Non-polar | **WEB** | n/a |
| LED1 | WS2812B-B/W, Worldsemi (C114586), Extended | §2 | WEB + CAD | **NO** |
| U3 | TL431B, TO-92 (hand-soldered) | 1 REF, 2 anode, 3 cathode; flat side toward board +y | BOM note: TI TL431BCLP. **TO-92 TL431 pinouts differ between makers** | **NO** |
| Q4 | 2N3906, TO-92 | 1 E, 2 B, 3 C | BOM: onsemi 2N3906BU, "check if another maker" | **NO** |
| Q1 | PN2222A, TO-92 | 1 E, 2 B, 3 C | BOM: onsemi PN2222ABU | **NO** |
| D1, D2 | 1N5817 DO-41, 1N4148 DO-35 | Pad 1 = cathode, band silk at pad 1 | CAD | Part markings: user checks |
| C1, C2 | 100 µF 16 V electrolytic | Pad 1 = +, "+" silk; hatched half = − | CAD | User checks |
| J1 | JST B2B-PH-K, 2-pin | Pin 1 = minus | CAD; **battery lead order UNKNOWN** | **NO** |
| U1 | XIAO ESP32-S3 on sockets | §1.1 | CAD + WEB (Seeed pin map) | Pin map from text; socket orientation is the user's job |
| J5 | MiCS5524 breakout (Adafruit 3199), 4-pin socket: 5V, GND, AO, EN | CAD silk | **The Adafruit page did not give the pin order. Its image caption mentions a "6-pin header"**, so the board may have more pins than J5's 4 positions **[WEB]**. Adafruit confirms EN high (5 V) = off and a 5 VDC supply **[WEB]** | **NO: pin count and order UNKNOWN** |
| J10 | BME680 breakout: VCC(3V3), GND, P3, P4, SDO, CS; P3/P4 via JP3/JP4 | CAD | VCC/GND order is a guess from an earlier session; sellers differ | **NO** |
| J8 | PMS5003 adapter: 5V, GND, SET, RX, TX, RESET, NC, NC | CAD | Earlier session web search; not re-read | **NO** |
| J9 | OLED cable: GND, VCC(3V3), SCL, SDA, RES, DC(GND), CS(GND) | CAD; wire by name | Module not identified | **NO** |
| TP4056 module | Unknown | J2 by pad label | **UNKNOWN** | **NO** |
| MT3608 module | Unknown | J4 by pad label | **UNKNOWN** | **NO** |
| J3 switch | NKK CWT12AAS1, SPDT used as on-off | Common + one throw to J3 | Terminal identity on the real switch **UNKNOWN** | **NO** |

**Every component whose physical pinout has not been visually confirmed:** Q2, Q3, Q5, Q6, LED1, U3, Q4, Q1, J1 (battery lead order), J5 (MiCS), J10 (BME680), J8 (PMS adapter), J9 (OLED), the TP4056 module, the MT3608 module and the J3 switch.

---

# PART 4: Manufacturing readiness

| Check | Result | Label |
|---|---|---|
| **DRC** (zones refilled, KiCad 7.0.11) | **0 unconnected pads; 0 clearance, track, hole, edge, courtyard-overlap or silk violations.** 61 *warnings*, all `lib_footprint_issues` ("footprint not found in library"). These come from library paths in this audit environment, not from the copper. | CAD |
| DRC settings | Rules: clearance 0.2 mm, track ≥ 0.2 mm, hole ≥ 0.3 mm, copper-to-edge 0.4 mm. **Set to *ignore*:** `missing_courtyard`, `pth_inside_courtyard`, `npth_inside_courtyard`, `footprint_type_mismatch`. Silk checks are warnings and none fired. Custom rule allows GND pads with one thermal spoke. | CAD |
| Schematic vs PCB | Schematic netlist (kicad-cli) vs PCB pads: **173 pins, 0 differences** | CAD |
| Unconnected pins / nets | Only intentional no-connects: LED1 DOUT; U2 outputs 8 and 11 (channels disabled, OE tied to 5 V); J8 pins 7–8; PMS_RESET single-pin (module's internal pull-up, ASSUME). The homemade net check finds nothing else. | CAD |
| **ERC** | **Not run.** KiCad 7 CLI has no ERC. | **UNKNOWN** |
| Copper | Power nets ≥ 0.6 mm; signals ≥ 0.3 mm; vias 0.8/0.4 and 1.0/0.5 mm; GND by pours on both layers with 0.5 mm spokes | CAD |
| Silkscreen | No overlap warnings. Polarity marks present for J1, C1, C2, D1, D2 and LED1. Labels on J2/J4/J5/J8/J9/J10 match nets. | CAD |
| Board outline | 90 × 70 mm (Gerber job 90.1 × 70.1 including line width), 2 layers, 1.6 mm. 4 NPTH M3 mounting holes. | CAD |
| Gerbers | 9 layers with correct FileFunction attributes: F/B Cu, Mask, Paste, Silk, Edge_Cuts profile. Absolute mm coordinates. F.Cu 173/173 pad flashes, B.Cu 147/147 match the board. | CAD |
| Drills | PTH 159 hits + NPTH 4, metric. **163/163 holes match** the board within 2 µm. | CAD |
| BOM ↔ JLC BOM | The 7 JLC lines (Q2, Q3, Q5, Q6, R24, R25, LED1) match the board references, values and footprints. LCSC numbers match the manufacturer part numbers on JLC's pages. | CAD + WEB |
| CPL positions | All 7 equal the footprint positions (x, −y) in the same absolute frame as the Gerbers. | CAD |
| **CPL rotations** | Q2/Q5 270, Q3/Q6 180, LED1 180, R24/R25 90, from the community offset table. **Not confirmed in JLC's preview.** | **UNKNOWN** |
| JLC compatibility | All SMD parts are top-side SOT-23, 0603 or 5050. Everything else is through-hole, soldered by the user. | CAD |
| **Stock** | **Not verifiable.** The JLC pages loaded but showed no stock figure. | **UNKNOWN** |
| Part class | Q3, Q6 and LED1 show "Extended"; Q2, R24, R25 (and C25819) show "Basic"; Q5 unclear. Extended parts usually add a per-part loading fee **[ASSUME; check in the quote]**. | WEB |

**No JLCPCB DFM, preview or quote was performed in this audit.**

---

# PART 5: The 10 most likely reasons the first board fails to power on

Order is by engineering judgement of likelihood × impact **[ASSUME]**. "Verify" means steps for a qualified adult on a current-limited bench supply, with modules unplugged unless stated.

| # | Affected part / connection | Why it could prevent start-up | Visible in CAD? | Safe verification |
|---|---|---|---|---|
| 1 | **MT3608 trimmer not set to 5.0 V** before connection | Modules often arrive at another voltage **[ASSUME]**. Above about 5.2 V the cut-off holds the 5 V rail off and the board looks dead. Too low and the XIAO browns out. | No (silk says "set 5.0V first") | Power the MT3608 alone from the bench supply at 3.7 V, set 5.00 V with a meter, **then** wire it to J4 |
| 2 | **TP4056 module wiring at J2**: OUT− (J2.4) missing, B+/B− swapped, or B− used as ground | J2.4 is the **only** path from board GND back to the battery. Without it nothing powers. A B+/B− swap is not covered by the reverse protection (REV3.1 §1.4). | No (pads and silk are correct) | Before any power: continuity from each J2 pad to the matching module pad. B− to GND must **not** be 0 Ω |
| 3 | **Module protection output off** after first battery connection | DW01-type modules are commonly reported to keep their output off until a charger is connected once **[ASSUME, UNKNOWN for this module]** | No | Bench supply at J1 (correct polarity): measure module OUT+ to OUT−. If it reads 0 V, briefly connect USB to the module and re-measure |
| 4 | **JLC rotation of Q2, Q5, Q6 or Q3** | A wrong rotation puts gate, source and drain on the wrong pads. The battery path or 5 V rail stays off, or the protection is bypassed. | Partly: positions yes, rotation offsets unconfirmed | **Before ordering:** JLC placement preview. **On arrival:** loupe check of orientation and marking; diode-test each FET's body diode unpowered (Q2: J1+ to B+ ≈ 0.5–0.8 V forward) |
| 5 | **MOSFET pinout** (any of the four) differs from G1/S2/D3 | Same effect as #4, but on every board | No | **Before ordering:** look at the pin drawing on datasheet page 1 for AO3401A, AO3400A, Si2319CDS and BSS138LT1G |
| 6 | **Battery plug polarity** opposite to J1 (pin 1 = −) | The reverse protection keeps the board off, so it looks dead | No (silk +/− correct) | Meter the battery plug's red/black against J1's "+"/"−" silk before inserting. Never swap pins inside a LiPo plug while it is connected |
| 7 | **Power switch wired** to the wrong terminals | Never closes (or is always on) | No | Ohmmeter on the switch in both positions before wiring; then continuity J3.1–J3.2 only in "on" |
| 8 | **Hand-soldered through-hole parts** around the 5 V rail: U3 (TL431 pinouts differ by maker), Q4 (2N3906 maker-dependent), R18–R23 values swapped, **D1 reversed** | Q3 held off (5 V rail dead) or cut-off missing. A reversed D1 blocks the XIAO's 5 V. | Partly: footprints correct, purchased parts unknown | Check each part's own datasheet pin drawing before soldering. REV3 Group 2: modules unplugged, 5V_RAW 5.0 V → 5 V rail within 0.1 V, Q3 gate ≈ 0.2 V, D1 band toward XIAO |
| 9 | **XIAO inserted rotated** or with header pins mis-soldered | 5 V on a GPIO; the XIAO may be damaged | Silk "USB-C" marks the orientation | First power with the XIAO **out**: socket pin 14 ≈ 4.5–4.7 V, pin 13 = GND, pin 12 ≈ 0 V. Then insert with USB-C toward the silk |
| 10 | **A short from a plug-in module** (MiCS J5 order/count UNKNOWN, BME680 VCC/GND order, PMS adapter, OLED cable) | A short on 3V3 or 5V browns out the XIAO or overloads the boost | No | Bring up with **all modules unplugged**, then add one at a time while watching the bench supply current. Compare each module's printed pin labels with the board silk before plugging in |

Also likely to be **mistaken** for a failure: **LED1 stays dark and the OLED stays blank until firmware runs.** Judge first power-on by the rails, not the LED.

---

# PART 6: Unresolved engineering risks (none removed or downgraded)

| Risk (from REV3/REV3.1) | Status now | Evidence |
|---|---|---|
| **Unknown TP4056 module** | **Still unresolved.** Identity, protection IC, RPROG, topology, float voltage and cut-off are all unknown. This audit adds start-up risk #3 (protection output may start off). | UNKNOWN |
| **Reverse battery with USB connected** | **Still no guaranteed bound.** At 25 °C, Q2 gate bias ≤ 0.06 V (DS + ASSUME). Above 25 °C Q2's threshold is unspecified. The reversed-plus-USB case can go unnoticed because the device runs from USB. | DS + ASSUME; UNKNOWN hot |
| **R24 selection** | **Still undecided.** 100 k is what is in the files; 47 k (C25819, confirmed on JLC's page as 0603WAF4702T5E ±1 %, "Basic") halves the gate bias. Value-only BOM change. | CAD + WEB |
| **Q2/Q5 thermal** | **Still unresolved.** Average load is estimated as fine. A sustained 1.5 A could not be decided: estimates run from 88 °C to beyond the 150 °C maximum. About 12 mm² of copper per Q2 pin. Needs measurement. | CALC + ASSUME |
| **MT3608 open feedback** | **Still a design limitation with no guaranteed protection.** The cut-off fails toward ON: R22 turns Q3 on if R20, U3 or Q4 opens. Do not test it deliberately. | CAD + DS + CALC |
| **Q3 voltage rating** | −40 V absolute maximum **[DS]**. Fine for 5 V and for the intended range up to 28 V (12 V margin, CALC). **Exceeded in the open-feedback fault**; not a clamp. | DS + CALC |
| **Firmware low-battery cut-off (3.2 V)** | **Not implemented or reviewed** in this audit. It is an operating restriction only; it fails if the firmware crashes. | UNKNOWN |
| **Charging** | **Not validated.** TP4056 has no safety timer **[DS, earlier session]**. The board load on OUT+ = B+ is expected to prevent termination while on USB **[ASSUME on module topology]**. Charger heat about 1–1.5 W **[CALC on assumed RPROG]**. | DS + ASSUME |
| **New in this audit** | J5 MiCS pin count and order UNKNOWN (product caption mentions 6 pins). ERC still not run. Courtyard-missing checks set to ignore. Stock not visible. | WEB + CAD |

---

# PART 7: Scores and verdicts

These are **engineering judgements**, not probabilities.

## 7.1 Scores

| Score | Value | Evidence behind it |
|---|---|---|
| **1. PCB manufacturing readiness** | **70 / 100** | **For:** the CAD set is internally consistent. DRC is clean, schematic matches PCB 173/173, Gerbers and drills match the board, the CPL frame matches the Gerbers, the BOM-to-LCSC identities are confirmed on JLC pages, and the outline and holes are standard. **Against:** ERC not run; no MOSFET or LED pin drawing seen by eye; CPL rotations and stock unconfirmed in JLC's preview; three Extended parts; the R24 decision is open. |
| **2. Likelihood of successful first power-on** | **60 / 100** | **For:** the power path is correct in CAD with comfortable gate-drive margins at 3.0–4.2 V (DS + CALC), and no wrong net was found. **Against:** start-up depends on about 15 hand-made wire joints and hand-soldered through-hole parts; two unidentified modules (one possibly starting with its output off); a trimmer that must be preset; four JLC-placed FETs whose rotation is unconfirmed; and module pin orders that are guesses. A staged bring-up (Part 5) would catch most of these **before** damage, but each can make the first attempt look dead. |
| **3. Overall engineering validation** | **15 / 100** | No hardware has been built or measured. Leakage, thermal, cut-off trip, charging and module behaviour are all calculation or assumption. Residual design limitations remain open (MT3608 fault, hot reverse-battery with USB). |

## 7.2 Verdicts

| Question | Verdict | Why |
|---|---|---|
| **READY TO ORDER?** | **CONDITIONAL** | Order only after list A below. No design fix is needed on current evidence. |
| **READY TO POWER ON?** | **CONDITIONAL** | Only once assembled, with list B completed, on a current-limited bench supply, supervised, modules added one at a time. |
| **READY FOR NORMAL BATTERY USE?** | **NO** | List C is entirely open. |

---

# Prioritised checklist of everything remaining

## A. Must fix before ordering

**No design fix is required on current evidence.** These verifications gate the order; any one could turn into a required fix.

1. **Check MOSFET pin drawings by eye** (datasheet page 1) for AO3401A, AO3400A, Si2319CDS-T1-GE3 and BSS138LT1G: pin 1 G, 2 S, 3 D. *A mismatch is a footprint/CPL fix.*
2. **Run ERC in KiCad 8 or 9.** Resolve or explain every error.
3. **Upload to JLCPCB and check the placement preview:**
   - Q2, Q3, Q5 and Q6: pin 3 on the single-pad side;
   - LED1: marked corner on the silk-marked pad 3;
   - R24 and R25.
   - *A wrong rotation is a CPL fix.*
4. **Confirm stock and price** for C15127, C146287, C20917, C82045, C21190, C114586, and C25803 or C25819. Note the Extended-part fees in the quote.
5. **Decide R24:** 100 k as published, or 47 k (C25819), recommended for margin. A value-only BOM/JLC-BOM change that must be re-checked if made.
6. **Strongly recommended:**
   - Check the **MiCS5524 breakout's pin count and order** against J5 (5V, GND, AO, EN); a mismatch needs a footprint change or a wired adapter.
   - Check the **BME680 module's VCC/GND order** against J10.

## B. Must verify before first power-on

1. Visual inspection under magnification: JLC parts oriented as in the preview, markings match, no bridges.
2. Diode-test Q2, Q5 and Q3 body diodes unpowered. Resistance checks: 5V, 5V_RAW, BAT and 3V3 not shorted to GND.
3. Check each hand-soldered part against **its own** datasheet before soldering: U3, Q4, Q1 pin drawings; D1 band toward XIAO; C1/C2 polarity.
4. **Identify the TP4056 module** (REV3.1 §1.5): chip markings, RPROG, B+↔OUT+ continuity, B−↔OUT− not shorted.
5. Wire J2 (all **four** wires, including OUT−), J3 and J4, and continuity-check each against the module pad labels.
6. **Preset the MT3608 to 5.00 V** on its own before connecting.
7. Check the switch terminals with an ohmmeter.
8. Meter the battery plug polarity against J1's silk.
9. **First power:** current-limited isolated bench supply at J1 (3.7 V, 200 mA), **XIAO and all modules out**, teacher present.
   - Measure BAT, 5V_RAW, the 5 V rail and the XIAO socket pins 14/13/12.
   - Expect the LED dark, and the fan only once the PMS is fitted.
10. Then insert the XIAO (USB-C toward silk), then add modules one at a time, watching the supply current.
11. Then run REV3/REV3.1 Groups 2, 3 and 5 (low-voltage checks, reverse checks, cut-off trip by slowly turning the trimmer up to 6.0 V maximum). **No deliberate fault tests.**

## C. Must complete before normal battery use

1. All REV3.1 acceptance tests passed with recorded values:
   - reverse current ≤ 5 µA without USB;
   - ≤ 20 µA plus |VGS2| < 0.1 V with USB;
   - cut-off trip 5.20–5.45 V;
   - charging within limits.
2. Module protection thresholds known from its own IC datasheet or measured on the bench. A protected battery pack if the module has no protection stage.
3. Thermal test inside the closed case with the measured current profile. A copper change (v2) if Q2 or Q5 exceeds the limit.
4. 3.2 V firmware low-battery shutdown written, calibrated and bench-tested.
5. MT3608 open-feedback risk handled in one of these ways:
   - trimmer locked **and** the risk accepted in writing by the student and teacher;
   - a reviewed fixed-output converter;
   - a hardware bound on v2.
6. Operating rules in the README:
   - battery only in J1;
   - run on battery alone before plugging USB after any battery change;
   - if the device goes dark unexpectedly, switch off and don't retry;
   - no unattended charging.
7. Documentation defects from REV3 (Part 8, items 28–31) corrected.

---

*This audit found no CAD defect. It does not show that the board will work. Only a supervised prototype test can do that.*
