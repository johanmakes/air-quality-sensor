# Remaining pre-manufacturing checks: AQS carrier PCB v1.2

**No physical prototype has been tested. Nothing here is hardware validation.**

Date: Dec 8, 2026. Only the outstanding items were checked, against the published v1.2 files in `/mnt/project-files/pcb/v1.2/`. **No project file was modified.**

## Evidence labels

| Label | Meaning |
|---|---|
| **CAD** | Read from the published v1.2 KiCad / BOM / CPL files |
| **KLIB** | Read from KiCad 9's official symbol and footprint libraries (downloaded this session from the official `kicad/kicad:9.0` image). KiCad's librarians check these against datasheets, but **they are not the manufacturer's document** |
| **DS-text** | Manufacturer datasheet, read as extracted text, not as an image |
| **WEB** | JLCPCB or LCSC part pages, or a third-party page; identity and stock only |
| **CALC** | Arithmetic on the values shown |
| **ASSUME** | Assumption or prediction |
| **UNVERIFIED** | Could not be checked; what is missing is stated |

## Access limits found this session

- **Datasheet PDFs:** the proxy refuses direct downloads from aosmd.com, vishay.com, onsemi.com, LCSC's datasheet servers (datasheet.lcsc.com, atta.szlcsc.com), chipdip, Digi-Key and Adafruit's image CDN. So **no package drawing could be opened as an image.** Text extraction loses the drawing layout.
- **ERC:** KiCad 9 was downloaded (the official Docker image, all layer checksums matched). But running its binaries was **blocked by this environment's safety controls** (both chroot and direct execution were refused), so ERC could not be run.
- **JLCPCB:** part pages are readable, but there is no account access. **No placement preview, DFM check or quote** was possible, and the pages show no assembly stock.
- **EasyEDA/LCSC footprint data** (the footprints JLC actually places): blocked (robots/proxy).

---

## 1. MOSFET pinouts vs footprints and board connections

**Board pads [CAD]:** all four use `Package_TO_SOT_SMD:SOT-23` with pad 1 → gate net, pad 2 → source net, pad 3 → drain net.

| Ref | Gate (pad 1) | Source (pad 2) | Drain (pad 3) |
|---|---|---|---|
| Q2 | Q2_GATE | BATT_POS | BATT_IN |
| Q3 | OVP_GATE | 5V_RAW | 5V |
| Q5 | REV_SENSE | BATT_NEG | BATT_NEG_IN |
| Q6 | REV_SENSE | BATT_NEG_IN | Q2_GATE |

**Footprint geometry [CAD + KLIB]:** the board's SOT-23 pads are identical to KiCad 9's library SOT-23 (JEDEC TO-236 AB): pads 1 and 2 at x −0.9375 mm, y ∓0.95 mm; pad 3 at x +0.9375 mm; each 1.475 × 0.6 mm. **PASS.**

**Pin evidence by part:**

| Part | Manufacturer document | Secondary evidence | Result |
|---|---|---|---|
| **BSS138LT1G (Q6)** | onsemi BSS138LT1/D Rev 12 **text**: "Case 318 Style 21: pin 1 gate, 2 source, 3 drain" | KLIB BSS138: G1, S2, D3 | **PASS** on manufacturer text; drawing not seen |
| **AO3401A (Q2)** | AOS Rev 3.1 text: "SOT23 … Top View Bottom View … D G G S S D G D S". No pin numbers recoverable | KLIB AO3401A: G1, S2, D3, footprint SOT-23, cites the AOS datasheet. components101 (third party): 1 G, 2 S, 3 D | **UNVERIFIED** against the manufacturer drawing |
| **AO3400A (Q5)** | AOS Rev 3.1 text: letters only, no pin numbers | KLIB AO3400A: G1, S2, D3 | **UNVERIFIED** |
| **Si2319CDS (Q3)** | Vishay 66709 text near the TO-236 top view: "G … S D … Top View 2 3 1". Order not recoverable. Marking "P7"; ordering code Si2319CDS-T1-GE3 confirmed | KLIB Si2319CDS: G1, S2, D3, cites Vishay 66709 | **UNVERIFIED** |

**Why the secondary evidence does not count as a pass:** G1/S2/D3 is the usual SOT-23 MOSFET order, and three independent secondary sources agree. But the rule here is manufacturer evidence. **A wrong pinout on Q2, Q3 or Q5 would be soldered in by JLC** and would leave the board dead or unprotected.

**What you need:** open page 1 of each datasheet in a browser and confirm, on the drawing, pin 1 = G, 2 = S, 3 = D:
- AO3401A and AO3400A (aosmd.com);
- Si2319CDS (vishay.com/docs/66709);
- BSS138LT1G (onsemi.com).

This takes about five minutes.

## 2. Electrical rules check (ERC)

**Result: UNVERIFIED (not run).**

- **KiCad 7.0.11** is the only version I can run here, and its CLI has no ERC.
- **KiCad 9** was obtained (official image, checksums verified) but could not be executed in this environment.

**What a KiCad 9 ERC is expected to report** [ASSUME, a prediction from the schematic contents, CAD]:

| Expected item | Why | Real problem? |
|---|---|---|
| "Input Power pin not driven by any Output Power pins" on **5V**, **GND** and **XIAO_5V** | The schematic has **no PWR_FLAG symbols** (0 found). Those nets are fed only through connector pins (passive) from the off-board modules | **No.** Fix by adding PWR_FLAG symbols (schematic-only; Gerbers unchanged) or by excluding them with a note |
| Possible "single-pin net" / label warning on **PMS_RESET** | Only J8.6 is on that net (the module has its own pull-up, ASSUME) | **No**, by design |
| Possible library/symbol-mismatch warnings | The schematic embeds symbols saved by KiCad 7 and a project library `aqs` | Usually **no**; review each one |
| 5 no-connect flags | Already placed on the 5 intended unconnected pins (LED1 DOUT, U2 pins 8/11, J8 pins 7/8) | — |

**Already done in CAD (not a substitute for ERC):** schematic netlist vs PCB 173/173 pins, 0 differences. My own net check finds only the power-flag items above.

**What you need:** open `aqs.kicad_sch` in KiCad 8 or 9 → Inspect → Electrical Rules Checker → Run. Send me the report, or a screenshot of the list. Anything besides the predicted items above must be looked at before ordering.

## 3. The seven JLC-assembled parts

| Ref | LCSC # | JLC/LCSC page says [WEB] | Board footprint [CAD] | Package match | CPL X, Y, rot [CAD] |
|---|---|---|---|---|---|
| Q2 | C15127 | AO3401A, Alpha & Omega, SOT-23, **Basic** | SOT-23 | ✓ | 116.8, −166.6, **270** |
| Q3 | C146287 | SI2319CDS-T1-GE3, Vishay, SOT-23, **Extended** | SOT-23 | ✓ | 135.5, −152.3, **180** |
| Q5 | C20917 | AO3400A, Alpha & Omega, SOT-23, class unclear on page | SOT-23 | ✓ | 120.4, −166.6, **270** |
| Q6 | C82045 | BSS138LT1G, onsemi, SOT-23, **Extended** | SOT-23 | ✓ | 105.5, −158.2, **180** |
| R24 | C25803 | 0603WAF1003T5E, UNI-ROYAL, 100 kΩ ±1 %, 0603, **Basic** | R_0603 | ✓ | 108.6, −158.2, 90 |
| R25 | C21190 | 0603WAF1001T5E, UNI-ROYAL, 1 kΩ ±1 %, 0603, **Basic** | R_0603 | ✓ | 102.4, −158.2, 90 |
| LED1 | C114586 | WS2812B-B/W, Worldsemi, SMD5050-4P, **Extended** | LED_WS2812B_PLCC4 5.0×5.0 | ✓ (5050, 4 pads) | 179.0, −128.0, **180** |

- **Positions:** all 7 equal the footprint centres in the Gerbers' absolute frame (x, −y). **PASS [CAD].**
- **JLC file formats:** BOM header `Comment,Designator,Footprint,LCSC Part #` and CPL header `Designator,Mid X,Mid Y,Layer,Rotation` follow JLC's format **[CAD]**.

**LED1 pin functions:** the Worldsemi WS2812B datasheet text (Digi-Key copies) gives pin 1 VDD, 2 DOUT, 3 VSS, 4 DIN **[DS-text, base WS2812B, not the -B/W variant]**. The board has pad 1 = 5V, pad 2 = no connect, pad 3 = GND, pad 4 = LED_DIN **[CAD]**. **PASS for pin functions.**

**DIN logic level:** that datasheet text gives DIN VIH as 0.7 × VDD in one copy and 2.7 V in another. The 5 V AHCT drive exceeds both.

**Orientation marks:** the board's silk corner mark is at pad 3, matching KiCad 9's library footprint chamfer at pad 3 **[KLIB]**. Which corner Worldsemi marks on the actual -B/W part was **not readable** from the text **[UNVERIFIED]**.

**CPL rotations: UNVERIFIED.**
- The values are KiCad rotation + 180° for SOT-23 and the WS2812B, and + 0° for 0603. This is the community KiCad-to-JLC correction, not JLC's own data.
- I could not see JLC's footprint orientation (EasyEDA blocked) or its placement preview.

**In JLC's preview, after upload, check:**

| Part | What it must look like |
|---|---|
| Q2 and Q5 | The single lead (drain, pin 3) on the single pad, which points **toward the top of the board**. The two-lead side (gate, source) faces down |
| Q3 and Q6 | The single lead on the single pad, which points **right** |
| LED1 | The part's marked corner on the **bottom-right pad (pad 3, GND)**. **A 180° error swaps 5 V and GND on the LED**, so treat a mismatch as a stop |
| R24 and R25 | Vertical, centred on their pads |

If any is wrong, change that part's rotation in the preview (JLC allows this) or tell me and I will prepare a corrected CPL. That is a file change, so only with your go-ahead.

## 4. Stock and Extended parts

**LCSC distributor stock** [WEB, LCSC pages, cached Dec 4–8 2026]:

| LCSC # | Stock shown |
|---|---|
| C15127 | 331,335 (a second figure on the page says 1,831,820) |
| C146287 | **8,628** |
| C20917 | 396,125 |
| C82045 | 18,260 |
| C25803 | 6,164,000 |
| C21190 | 13,320,300 |
| C25819 | 2,333,300 |
| C114586 | 160,560 |

**JLCPCB assembly stock** is a separate inventory. **UNVERIFIED:** JLC's pages showed no stock figure, and checking needs the quote screen.

**Extended parts** [WEB, JLC pages]:
- Extended: **Q3 (C146287), Q6 (C82045), LED1 (C114586)**.
- Basic: Q2, R24, R25 (and C25819).
- Q5: unclear.

Extended parts usually carry a per-part loading fee **[ASSUME; the amount will show in the quote]**.

## 5. R24: 100 kΩ vs 47 kΩ

**Recommendation: keep 100 kΩ.** This **reverses** the 47 kΩ recommendation in REV2 and REV3, for the reasons below.

| Factor | 100 kΩ | 47 kΩ | Label |
|---|---|---|---|
| Normal turn-on of Q2 | Q6 (≤ 10 Ω at VGS 2.75 V) pulls the gate to J1−; error ≤ 1 mV | Same | DS + CALC |
| **Constant battery drain**, switch on or off, **bypassing the switch and the module's low-battery cut-off** | 32 µA at 3.2 V; 37 µA at 3.7 V; 42 µA at 4.2 V | **68 / 79 / 89 µA** | CALC |
| Time for that drain to remove 100 mAh left in a "flat" cell | ≈ 3,100 h ≈ **130 days** (at 3.2 V) | ≈ 1,470 h ≈ **61 days** | CALC (remaining capacity ASSUME) |
| Reversed battery **with USB**: Q2 gate bias from Q6 leakage | 0.06 V (25 °C), 0.12 V (60 °C), 0.21 V (85 °C), 0.51 V (125 °C) | 0.03 / 0.06 / 0.10 / 0.24 V | DS at 25/125 °C; EXTRAP between |
| What that bias can cause | Even if Q2 reaches its threshold (defined at 250 µA), current stays in the sub-mA range, ≈ 0.25–1 mA at ≤ 9.2 V, i.e. a few mW | Smaller | CALC + ASSUME |
| R24 dissipation | 0.18 mW | 0.38 mW | CALC |
| Files and checks | Already in every file | BOM + JLC BOM change and re-verification | CAD |

**Reasoning:**
- **v1.2 already removed the dangerous reverse-battery fault.** v1.1 could pass about 1 A. In v1.2 Q2's gate is driven only by leakage.
- **The R24 value only changes µA-level leakage in a rare compound fault:** reversed battery + USB connected + a hot board.
- **The 47 kΩ case for change rested on the 125 °C datasheet leakage limit.** That is far above any realistic temperature for this device, and even there the result is milliwatts, not a hazard.
- **47 kΩ doubles a drain that happens every day** whenever a battery sits in J1, and that drain bypasses both the power switch and the module's cut-off. Over-discharging a LiPo is the more realistic safety concern.

**Required with either value:**
- unplug the battery from J1 for storage;
- prefer a battery pack with its own protection circuit (pack identity UNVERIFIED);
- the "run on battery before plugging USB" rule (REV3.1).

The open decision card recommending 47 kΩ is superseded by this analysis.

## 6. MiCS5524 and BME680 breakout pinouts

**What the PCB requires [CAD]:**

| Header | Pin 1 | Pin 2 | Pin 3 | Pin 4 | Pin 5 | Pin 6 |
|---|---|---|---|---|---|---|
| **J5** (4-pin socket, MiCS5524) | 5V | GND | AO → R3/R4 → ADC | EN ← U2 (5 V; high = heater off) | — | — |
| **J10** (6-pin socket, BME680) | VCC = **3.3 V** | GND | P3 | P4 | SDO (R15 10 k pull-up → I2C address 0x77, ASSUME from BME680 convention) | CS (R16 10 k pull-up → I2C mode) |

On J10, P3 and P4 are routed to SCL or SDA by solder jumpers JP3/JP4 (C = SCL, D = SDA).

**MiCS5524: module known, pinout UNVERIFIED.**
- The BOM names **Adafruit 3199**. Adafruit's pages confirm: 5 V supply, an EN pin where "high to 5V" turns it off, and an analog output **[WEB]**. That matches J5's functions.
- The **header pin order and count could not be read**: the pinout is only in images, and the image server is blocked.
- Adafruit's product page caption mentions a **"6-pin header"**, but J5 has 4 positions.
- **What you need:** a photo of the module's printed pin labels (or the module in hand) compared with J5's silk (5V, GND, AO, EN from the top). If it doesn't match, J5 needs a footprint change before ordering, or the module must be wired with jumper wires instead of plugged in.

**BME680: module not identified, pinout UNVERIFIED.**
- The project uses a generic BME680 breakout; no seller or model is recorded. J10 assumes the common 6-pin order VCC, GND, SCL, SDA, SDO, CS **[ASSUME]**, with jumpers to cover sellers that swap SCL and SDA.
- **What you need:**
  - the exact product (link or photo of the printed labels);
  - confirmation that pins 1–2 are VCC and GND in that order;
  - confirmation that the board runs from 3.3 V.

  A reversed VCC/GND would short the XIAO's 3.3 V output.

---

## Summary table

| # | Check | Evidence | Result | What you need to do next |
|---|---|---|---|---|
| 1 | Q6 BSS138LT1G pinout | onsemi text: Case 318 Style 21 G1/S2/D3; board pads match; KLIB agrees | **PASS** (text; drawing not seen) | Optional: glance at the onsemi drawing |
| 2 | Q2 AO3401A pinout | KLIB G1/S2/D3; board pads match; AOS text unreadable | **UNVERIFIED** | Check AOS page-1 drawing: 1 G, 2 S, 3 D |
| 3 | Q5 AO3400A pinout | Same as Q2 | **UNVERIFIED** | Same |
| 4 | Q3 Si2319CDS pinout | KLIB G1/S2/D3; Vishay text order ambiguous | **UNVERIFIED** | Check Vishay 66709 page-1 drawing |
| 5 | SOT-23 footprint geometry | Board = KiCad 9 library TO-236 AB | **PASS** | — |
| 6 | ERC | KiCad 7 has no ERC; KiCad 9 obtained but blocked from running | **UNVERIFIED** | Run ERC in KiCad 8/9 and send the report. Expected: power-pin-not-driven on 5V/GND/XIAO_5V (no PWR_FLAG) |
| 7 | LCSC numbers ↔ part numbers (7 parts) | JLC and LCSC pages | **PASS** | — |
| 8 | Package ↔ footprint (7 parts) | LCSC packages SOT-23 / 0603 / SMD5050-4P vs board | **PASS** | — |
| 9 | LED1 pin functions | Worldsemi WS2812B text: 1 VDD, 2 DOUT, 3 VSS, 4 DIN = board | **PASS** (base WS2812B text) | — |
| 10 | CPL positions | Equal footprint centres, Gerber frame | **PASS** | — |
| 11 | CPL rotations (Q2, Q3, Q5, Q6, LED1, R24, R25) | Community offsets only; no JLC preview | **UNVERIFIED** | Upload to JLC and check the preview per §3. LED1 is critical |
| 12 | JLC assembly stock | JLC pages show none | **UNVERIFIED** | Read it on the JLC quote screen. LCSC stock is listed (Q3 lowest, 8,628) |
| 13 | Extended parts | JLC pages | **PASS** (identified): Q3, Q6, LED1 Extended; Q5 unclear | Accept Extended fees in the quote |
| 14 | R24 value | Leakage, drain and fault-current calculations | **Recommend keep 100 kΩ** (no file change) | Confirm on the new decision card |
| 15 | MiCS5524 (J5) pinout | Adafruit text confirms functions; pin order not readable; caption says 6-pin | **UNVERIFIED** | Compare the module's labels with J5 silk **before ordering** |
| 16 | BME680 (J10) pinout | Module not identified | **UNVERIFIED** | Identify the module; confirm VCC, GND order and 3.3 V |

**No check FAILED.** Eight of the sixteen are UNVERIFIED.

## Verdicts

1. **READY TO ORDER BARE PCBs?** **CONDITIONAL.** The copper, nets, footprints and fabrication files are consistent (CAD). Order after:
   - the three AOS/Vishay pin drawings are confirmed;
   - ERC has been run with nothing beyond the expected power-flag items;
   - the MiCS module's pins have been compared with J5.
2. **READY TO ORDER JLCPCB ASSEMBLY?** **NO, not yet.** In addition to item 1, the JLC placement preview must show correct orientation for all seven parts, LED1 above all, and JLC stock must be confirmed on the quote. JLC solders these parts, so a rotation or pinout error cannot easily be reworked.
3. **READY FOR BATTERY-POWERED OPERATION?** **NO.** No board exists. Supervised bench testing comes first (REV3.1 levels B and C). The TP4056 module is unidentified, the thermal and charging behaviour is unmeasured, and the MT3608 open-feedback limitation is unresolved.

This report does not call the board safe or production-ready. It records which design files agree with which documents, and what is still unchecked.
