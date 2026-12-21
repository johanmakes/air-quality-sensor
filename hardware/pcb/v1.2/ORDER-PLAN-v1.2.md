# AQS carrier PCB v1.2: compatibility checks and order plan

**No physical prototype has been tested. Nothing here is hardware validation.** No project file was modified.

Date: Dec 8, 2026.

## Evidence labels

| Label | Meaning |
|---|---|
| **CAD** | Published v1.2 design files |
| **MFR** | The module or chip maker's own page, wiki or datasheet, read as text |
| **3RD** | A third-party source (not the maker) |
| **KLIB** | KiCad 9 official library |
| **CALC** | Calculation |
| **ASSUME** | Assumption |
| **UNVERIFIED** | Not verified; what is missing is stated |

**Access limits this session:**
- All datasheet PDFs and maker image servers are blocked by the network proxy, so **no drawing or photo could be viewed**.
- Running KiCad 9 here is blocked by this environment's safety controls.
- There is no JLCPCB account access.

---

## 1. MiCS5524 (Adafruit #3199) vs J5

**J5 on the board [CAD]:** a 4-position 2.54 mm female socket. Pin 1 = 5V, 2 = GND, 3 = AO (→ R3/R4 100k/100k divider, C4 → XIAO GPIO1), 4 = EN (← U2 74AHCT125 on 5 V; R5 pull-up makes EN high, heater off, at boot).

| Item | Finding | Evidence |
|---|---|---|
| **The "6-pin header"** | Adafruit ships the board with a loose header strip: "comes with one assembled and tested MiCS-5524 breakout and a bit of header". The caption shows the board "next to a 6-pin header". The 6-pin item is very likely the loose strip, not the board's pin count | MFR (adafruit.com/product/3199) + interpretation |
| **Board pin count and order** | A third-party part library states "Header: 5V, GND, Ao, En" (4 pins), citing Adafruit's fab print and Fritzing part. **I could not open Adafruit's fab print image to confirm.** | 3RD (sparkbench part-mics-5524, via GitHub search) → **UNVERIFIED by the maker** |
| Supply | "Power it with 5 VDC". Heater "about 25–35 mA". J5.1 is the 5 V rail | MFR + CAD → **compatible** |
| Enable | "Pull it high to 5V to turn off". U2 drives EN to about 5 V (high = off) or about 0 V (on), so the levels match | MFR + CAD → **compatible** |
| Analog output | Rises with gas. The third-party source gives the Adafruit load resistor as 10 kΩ, so AO ≈ 5 V × 10k/(Rs + 10k), at most 5 V. The board halves it, so the ADC sees ≤ 2.5 V. The 200 kΩ divider loads a ≤ 10 kΩ source by ≤ ~5 % (CALC); calibrate in firmware | 3RD + CALC + ASSUME (ESP32-S3 ADC range ≈ 0–3.1 V at 12 dB attenuation, not re-read) → **compatible, needs calibration** |
| Physical fit | Board size 20.0 × 12.7 × 3.1 mm **[MFR]**. You solder the header yourself, so the pins can face either way. Which side the body overhangs from J5, and the case fit, are **UNVERIFIED** (the case was designed on the guess that it hangs toward the XIAO) | MFR + UNVERIFIED |

**Result: very likely compatible**, but **the physical pin order is UNVERIFIED by Adafruit's own drawing.**

**What you need (2 minutes):** open Adafruit's MiCS5524 guide and look at the board photo or fab print. Confirm the 4 labels read **5V, GND, Ao, En** in that order.
- If they do, solder the header so that 5V lands on J5 pin 1 (the J5 pin marked "5V" on the silk, nearest the top board edge).
- If the order differs, **no PCB change is needed.** Wire the module to J5 with 4 short wires, matching labels to the silk.

## 2. BME680 board for J10

**J10 on the board [CAD]:** a 6-position 2.54 mm female socket.
- Pin 1 = 3.3 V
- Pin 2 = GND
- Pins 3 and 4 = P3 and P4. Each goes through solder jumper JP3/JP4: C = SCL, D = SDA.
- Pin 5 = SDO, with a 10 k pull-up to 3.3 V.
- Pin 6 = CS, with a 10 k pull-up to 3.3 V.

**Candidates checked:**

| Board | Header order | Plugs into J10? | Evidence |
|---|---|---|---|
| Generic "GY-BME680" / CJMCU 6-pin | Commonly sold as VCC, GND, SCL, SDA, SDO, CS | Would match if the seller's board really has that order | No maker or datasheet; **cannot be verified** |
| **Waveshare BME68X Environmental Sensor** (BME680 version, SKU 24245) | **CS, ADDR, SCL, SDA, GND, VCC** on a **PH2.0 (2.0 mm)** socket with a cable | **No.** Order reversed and pitch 2.0 mm. Electrically usable with wires; 3.3/5 V with level translator; ADDR high = 0x77 | MFR (waveshare.com product page and wiki) |
| **DFRobot SEN0375** (Fermion BME680) | Wiki table: +, −, C, D. **But** the schematic text suggests J1 = VIN, SCL, SDA, GND | **Conflicting maker sources → UNVERIFIED** | MFR (wiki + schematic text) |
| **Adafruit BME680 #3660** | 7 pins: Vin, 3Vo, GND, SCK, SDO, SDI, CS (order as listed on Adafruit's page; physical order not confirmed from a drawing) | **No** (7 pins, different order) | MFR (Adafruit guide) |

**Result: no board was verified to plug directly into J10.** I am not inventing a match.

**Verified-by-maker option that works electrically, using 4 wires instead of plugging in:** **Adafruit BME680, product #3660** (adafruit.com/product/3660; guide: learn.adafruit.com/adafruit-bme680-humidity-temperature-barometic-pressure-voc-gas; chip: Bosch BME680).

| Adafruit pin | Wire to J10 | Notes [MFR, Adafruit] |
|---|---|---|
| Vin | Pin 1 (3.3 V) | Vin accepts 3–5 V; on-board regulator and level shifting |
| GND | Pin 2 | |
| SCK | Pin 3 (P3), **JP3 bridged to C (SCL)** | SCK is the I2C clock |
| SDI | Pin 4 (P4), **JP4 bridged to D (SDA)** | SDI is the I2C data line |
| SDO, CS, 3Vo | Leave unconnected (J10 pins 5–6 unused) | Adafruit: "leave the other pins disconnected". Default I2C address 0x77; SDO to GND gives 0x76 |

**Not verified:**
- the physical fit of this module in the case;
- the Bosch datasheet's own CSB and SDO wording (the full Bosch datasheet could not be opened; only Adafruit's and SparkFun's descriptions were read).

**What you need:** choose one.
- **(a) Adafruit #3660, wired as above.** Recommended: it is the only fully documented option.
- **(b) A generic 6-pin board.** On arrival, check its printed labels read VCC, GND, SCL, SDA, SDO, CS **before** plugging in. A swapped VCC/GND would short the XIAO's 3.3 V.

**Neither needs a PCB change.**

## 3. MOSFET package drawings

| Part | Maker evidence obtained | KiCad library | Board pads | Result |
|---|---|---|---|---|
| BSS138LT1G (Q6) | onsemi BSS138LT1/D Rev 12 text: "Case 318 Style 21: pin 1 gate, 2 source, 3 drain" | G1 S2 D3 | 1 REV_SENSE (G), 2 BATT_NEG_IN (S), 3 Q2_GATE (D) | **PASS (maker text)**; drawing not seen |
| AO3401A (Q2) | AOS Rev 3.1 text: letters only ("D G G S S D G D S"), no pin numbers | G1 S2 D3 | 1 G, 2 S (BATT_POS), 3 D (BATT_IN) | **UNVERIFIED** |
| AO3400A (Q5) | AOS Rev 3.1 text: letters only | G1 S2 D3 | 1 G, 2 S (BATT_NEG), 3 D (BATT_NEG_IN) | **UNVERIFIED** |
| Si2319CDS (Q3) | Vishay 66709 text: "G … S D … Top View 2 3 1", order lost | G1 S2 D3 | 1 G (OVP_GATE), 2 S (5V_RAW), 3 D (5V) | **UNVERIFIED** |

**The KiCad library and one third-party page agree on G1/S2/D3,** and that is the usual SOT-23 MOSFET order. **That is not maker confirmation.**

**What you need:** take a screenshot of the package drawing on page 1 of each of the three datasheets (AO3401A, AO3400A, Si2319CDS) and send it to me. I can read images you upload and will confirm or reject each one. Or check it yourself: on the top-view drawing, pin 1 must be G, pin 2 S, pin 3 D, with pin 3 alone on one side.

## 4. ERC

**Result: UNVERIFIED (not run).**
- KiCad 7, the only version that runs here, has no command-line ERC.
- I obtained the official KiCad 9 build (checksums verified), but this environment refused to execute it.

**Working ways to run it:**
- **(a) You run it:** KiCad 8 or 9 → open `aqs.kicad_sch` → Inspect → Electrical Rules Checker → Run → Save report. Upload the report file; I will classify every line.
- **(b) I run it on your computer** in a Remote Control session, if KiCad 8/9 is installed there.

**Expected items [ASSUME, prediction from the schematic]:**

| Expected item | Cause | Genuine problem? |
|---|---|---|
| "Input Power pin not driven by any Output Power pins" on **5V**, **GND**, **XIAO_5V** | There are no PWR_FLAG symbols. These nets are powered by off-board modules through passive connector pins | **Expected.** Clear it by adding PWR_FLAG symbols, a schematic-only change needing your approval; it does not affect the PCB or Gerbers |
| Possible warning on PMS_RESET (single pin) | Only J8.6 is on that net | **Expected** (left floating by design) |
| Possible library/symbol-mismatch warnings | KiCad 7 symbols cached in the schematic | Usually **expected**; still check each one |

**Anything else must be treated as a possible genuine problem until explained.**

## 5. JLCPCB assembly parts

| Ref | LCSC | Maker part number | Footprint | Pin orientation | CPL rot | Class [MFR, JLC page] |
|---|---|---|---|---|---|---|
| Q2 | C15127 | AO3401A (AOS) | SOT-23 | G1/S2/D3 per KLIB, maker drawing UNVERIFIED | 270 | Basic |
| Q3 | C146287 | SI2319CDS-T1-GE3 (Vishay) | SOT-23 | same, UNVERIFIED | 180 | **Extended** |
| Q5 | C20917 | AO3400A (AOS) | SOT-23 | same, UNVERIFIED | 270 | unclear on page |
| Q6 | C82045 | BSS138LT1G (onsemi) | SOT-23 | G1/S2/D3, maker text | 180 | **Extended** |
| R24 | C25803 | 0603WAF1003T5E (UNI-ROYAL) 100k 1 % | 0603 | non-polar | 90 | Basic |
| R25 | C21190 | 0603WAF1001T5E (UNI-ROYAL) 1k 1 % | 0603 | non-polar | 90 | Basic |
| LED1 | C114586 | WS2812B-B/W (Worldsemi) | PLCC4 5050 | Worldsemi WS2812B text: 1 VDD, 2 DOUT, 3 VSS, 4 DIN = board pads | 180 | **Extended** |

- **Rotations: UNVERIFIED.** They are community offsets. Only JLC's preview can verify them.
- **Fees** **[MFR, jlcpcb.com/help/article/pcb-assembly-price]:** Economic PCBA lists a **$3.07 feeder loading fee per Extended part type**. With Q3, Q6 and LED1 (and Q5 if it is Extended) that is about **$9.21–$12.28**. Basic parts have no such fee in Economic assembly. The page also lists the Economic setup fee **$8.18** and stencil **$1.53**. The quote screen is the final word.

**JLC preview requirements (check every one; stop if any is wrong):**

| Part | What it must look like |
|---|---|
| Q2, Q5 | The single lead (pin 3, drain) on the single pad, which points **toward the top of the board** |
| Q3, Q6 | The single lead on the single pad, which points **right** |
| **LED1** | The LED's marked corner sits on the **bottom-right pad** (pad 3, GND, where the silk corner mark is). **If the mark is on the top-left pad, 5 V and GND are swapped. Do not order;** rotate it 180° in the preview or tell me |
| R24, R25 | Vertical, each centred on its two pads |
| All parts | On the top side, centred on their pads, none missing |
| Stock | JLC shows stock in the parts list. Any part out of stock is a stop |

## 6. R24 decision (rechecked)

| Calculation | Check |
|---|---|
| Battery drain via R24 → Q6 (correct battery): 3.2 / 3.7 / 4.2 V ÷ 100 k = 32 / 37 / 42 µA; ÷ 47 k = 68 / 79 / 89 µA | ✓ CALC |
| Path: J1+ → Q2 → B+ → R24 → Q6 → J1−. It never passes the module or the switch, so neither stops it | ✓ CAD |
| 100 mAh left at 3.2 V lasts 3,125 h (130 days) with 100 k; 1,470 h (61 days) with 47 k | ✓ CALC (100 mAh ASSUME) |
| Reverse + USB gate bias, (IDSS6 + IGSS2) × R24: 0.6 µA → 0.06 / 0.03 V at 25 °C; 5.1 µA → 0.51 / 0.24 V at 125 °C | ✓ DS + CALC |
| Normal turn-on: Q6 ≤ 10 Ω vs R24 → gate error < 1 mV either value | ✓ DS + CALC |
| Consequence if Q2 ever reached its threshold in that fault: sub-mA (Vth is defined at 250 µA), a few mW at ≤ 9.2 V | ASSUME (behaviour at higher VDS not specified) |

**Assumptions that matter:**
1. The device never operates near 125 °C. Realistic is ≤ 60 °C, where 100 k gives ≤ 0.12 V of gate bias.
2. The reversed-battery-plus-USB case is rare and gives milliwatts, not a hazard. The v1.1 amp-level fault is gone for either value.

**Result: 100 kΩ remains the better choice. No file change.** The cost is less margin in a rare hot compound fault; the benefit is half the constant drain that bypasses all switching and protection.

## 7. Manufacturing plan

### A. Before ordering bare PCBs

1. Q2/Q3/Q5 pin drawings confirmed from maker datasheets (screenshots to me, or your own check).
2. ERC run in KiCad 8/9; every item explained (expected: power-not-driven on 5V/GND/XIAO_5V).
3. MiCS5524 pin order confirmed from Adafruit's photo or fab print. If it doesn't match, plan to wire it.
4. BME680 module chosen (Adafruit #3660 wired, or a generic board checked on arrival); JP3/JP4 setting noted.
5. R24 decision confirmed (recommended: keep 100 kΩ).

**Known and accepted, not blockers for a bare board:** the TP4056 module is unidentified; the MT3608 open-feedback limitation; the thermal limits. These do not change the copper.

### B. Before ordering JLCPCB assembly

Everything in A, plus:

1. JLC placement preview checked for all 7 parts (§5 table), **LED1 above all**.
2. JLC stock confirmed for all 7 in the quote; Extended fees accepted.
3. Economic vs Standard assembly chosen. All parts are top-side SMD, so Economic is likely fine **[ASSUME; JLC decides eligibility]**.

### C. Before first supervised power-on

1. Visual check of JLC parts against the preview; diode-test the Q2/Q5/Q3 body diodes unpowered; no shorts on BAT, 5V_RAW, 5V, 3V3.
2. Through-hole parts checked against **their own** datasheets before soldering: U3 TL431 (TO-92 pinouts vary by maker), Q4 2N3906, Q1 PN2222A, D1 band toward the XIAO, C1/C2 polarity.
3. **TP4056 module identified:**
   - chip markings (charger, protection IC, MOSFETs);
   - RPROG value;
   - B+↔OUT+ ≈ 0 Ω;
   - B−↔OUT− not shorted.

   Use a module **with** a protection stage (DW01-type).
4. All 4 J2 wires (B+, B−, OUT+, **OUT−**) and J4 wires continuity-checked against module labels; switch terminals checked.
5. MT3608 preset to 5.00 V on its own before wiring.
6. Battery plug polarity metered against J1 silk ("−" = pin 1).
7. **First power from a current-limited isolated bench supply** at J1 (3.7 V, 200 mA), with the XIAO and all modules out, and a teacher present.
8. Then: XIAO in (USB-C toward the silk), then modules one at a time.
9. Then REV3/REV3.1 tests:
   - Group 2 (rails);
   - Group 3 (reverse current ≤ 5 µA without USB; ≤ 20 µA and |VGS2| < 0.1 V with USB);
   - Group 5 (cut-off trips 5.20–5.45 V; never above 6.0 V).

   **No deliberate fault tests.**
10. Remember LED1 stays dark until firmware drives it. It is not a power light.

### D. Before normal battery-powered operation

1. All C tests passed with recorded values.
2. **Battery protection:** the module's protection thresholds known (from its IC datasheet or a bench-supply cut-off test). A battery pack with its own protection circuit is preferred.
3. **Charging (REV3 Group 4, supervised, LiPo-safe container):** charge current matches RPROG; termination voltage 4.15–4.25 V; no swelling or heat. Rule: **no unattended charging**. The TP4056 has no timer and does not terminate while the device runs on USB.
4. **Q2/Q5 thermal:** measured with a thermocouple inside the closed case under the real current profile (≤ 40 °C rise, ≤ 70 °C). A copper change on v2 if it fails.
5. **Firmware 3.2 V low-battery shutdown** written, calibrated against a meter and bench-tested.
6. **MT3608 open-feedback limitation:** trimmer locked **and** the risk accepted in writing by you and your teacher, **or** a reviewed fixed-output converter, **or** a hardware bound on v2. **Never test it deliberately.**
7. **Operating rules in the README:**
   - battery only in J1;
   - run on battery alone before plugging USB after any battery change;
   - unplug the battery for storage (R24 drain);
   - if the device goes dark unexpectedly, switch off and don't retry.
8. **Sensor compatibility** confirmed on the real modules (MiCS order, BME680 wiring, PMS adapter, OLED cable).
9. Documentation errors (REV3 Part 8, items 28–31) corrected.

---

## Final verdicts

1. **READY TO ORDER BARE PCBs: CONDITIONAL.** The design files are consistent (DRC clean, schematic = PCB, Gerbers and drills match). Order once A1–A5 are done. The two sensor modules do not block the PCB, because both can be wired if needed.
2. **READY TO ORDER JLCPCB ASSEMBLY: NO, not yet.** It needs A plus the JLC preview (especially LED1) and stock. JLC solders these parts, so a pinout or rotation mistake is hard to undo.
3. **READY FOR BATTERY-POWERED OPERATION: NO.** No board exists. Everything in C and D is open.
