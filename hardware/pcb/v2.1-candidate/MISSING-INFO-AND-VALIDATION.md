# MISSING INFORMATION AND REQUIRED PHYSICAL VALIDATION — AQS v2.1

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

I don't have a teacher or engineer available to review this design. That does not change what is missing. It means these items stay open, and the risk of each one must be accepted knowingly by whoever decides to build, or the item must be closed by a design change that removes the dependency.

## A. Missing information (desk work: can be closed without hardware)

| ID | Item | Why it matters | How to close |
|---|---|---|---|
| M-1 | TPS610333 behaviour with the FB pin open | Decides whether F-1 drives 5V to OVP (P1b) | Ask TI (E2E forum); or add an independent OV disconnect (C2) so it no longer matters SLVSGI6D re-read; FB-open, FB-to-GND and OVP delay are **not stated** (`P1B-TPS610333-FB-OVP.md`); E2E draft unposted |
| M-2 | TPS610333 valley current limit at VIN 3.0–4.2 V | M2/M2b headroom (+1–20 %) rests on it | TI E2E; or raise the low-battery cut-off; or cut the peak load |
| M-3 | SK6812 Opsco B/1 corner mapping, independently re-read from the drawing | A wrong corner swaps GND and VDD | A second person reads the drawing image and compares it with `aqs.pretty/LED_SK6812_OPSCO_B1_PLCC4_5.0x5.0mm.kicad_mod` |
| M-4 | TI Fig 9-12 (TPS61033 layout example), compared with `boost_layout.py` (L-1) | Layout quality of the hot loop | View the figure; compare |
| M-5 | TI DRL (SOT-583-8) land drawing vs KiCad `SOT-583-8` (L-2) | Footprint fit | **Dimensions closed (9 Dec):** TI DRL0008A example board layout gives 8 × 0.67 × 0.3 mm pads, 0.5 mm pitch, 1.48 mm row spacing; the KiCad pads are 0.67 × 0.3 at 0.5 pitch, rows 1.48 apart (CAD). Still open: pin-1 corner and numbering direction, checked visually on the drawing. TI also suggests larger copper on each pin for heat (§9.4.1); our pin stubs are 0.3 mm. |
| M-6 | Littelfuse 251 interrupting rating, pulse-cycling and temperature derating; alternatives (2.5 A, 3 A, PTC) | F1 rating vs M2b bursts (140 % of the derated rating) | Littelfuse DS and app notes |
| M-7 | Pack PCM (R5402N101KD code-101) thresholds and delays; SME8205 DS | Battery-side protection boundary B1 | Ricoh R5402N DS code table; or choose a pack with a published protection spec |
| M-8 | OLED module identity and current | M2b raises the 5V peak to 881 mA | Buy a documented module (e.g. one with a published current spec), or limit the pixels lit |
| M-9 | SN74AHCT125 Ioff / unpowered input behaviour | Back-powering via USB-only operation (P9) | TI DS has no Ioff row → select an Ioff-rated buffer and qualify it |
| M-10 | LTC4365 response at VIN about 5 V | Needed if C2 is added | ADI support / DS curves |
| M-11 | Real KiCad ERC (KiCad 8/9) | ERC-lite is a subset | Open the project in KiCad 8 or 9 and run ERC |
| M-12 | JLC DFM check and assembly preview (U4 pin 1, LED1 mark, rotations) | Assembly errors | Upload to JLC **for preview only**; do not order |
| M-13 | LCSC stock for U4, L1, LED1 | Availability | Re-check at order time |
| M-14 | BQ24074 BAT-FET resistance; #4755 OUT capacitance | Path resistance and start-up | **BAT-FET partly closed (9 Dec):** SLUS810K VDO(BAT-OUT) 50 typ / 100 max mV at 1 A, VBAT > 3 V, TJ 0–125 °C, giving 50 / 100 mΩ (CALC). There is no MIN, and below VBAT 3 V it is UNKNOWN. #4755 OUT capacitance is still open (Adafruit schematic). |
| M-15 | MiCS5524 breakout supply limit | P1b list incomplete | Adafruit schematic |
| M-16 | Path-resistance elements still ASSUME: pack PCM FETs and leads, JST-PH contacts, J2/J3 header contacts, wire gauges and lengths, F1 hot resistance, GND return | R_path spans 235–531 mΩ, and the M2/M2b margins and the low-battery thresholds depend on it (`PATH-RESISTANCE.md`) | Identify the PCM FET and the connector series (read their DS); fix the wire gauge and length in the build drawing; read the Littelfuse temperature/resistance data |
| M-17 | ESP32-S3 ADC error over 0–45 °C, supply and with Wi-Fi on (±50 mV ATTEN3 total error after HW+SW calibration is DS, chip datasheet v2.2 Table 5-6; temperature/Wi-Fi conditions not stated); MFR-25 TCR; pin leakage | The 3.6/3.7 V gate carries ±50 mV of ASSUME error | Current ESP32-S3 chip datasheet; Yageo MFR DS; then a supervised bench calibration |
| M-18 | Wi-Fi TX burst and PMS fan-start durations | Decide whether a during-peak reading is meaningful (5 ms filter) | Espressif/Plantower DS; measurement on a future reviewed design (not v2.1) |
| M-19 | Soldered #4755 → board wiring drawing (gauge, length, strain relief, polarity, case bay) | Conditions for the conditionally agreed J2 change (`PATH-RESISTANCE.md` §7) | Wiring drawing + case v3.3 |
| M-20 | Open-R2 sense failure. Analysis in `M20-R2-OPEN-ANALYSIS.md`. **Decisions:** firmware range check A is **mandatory** and fails safe on invalid or saturated readings; it is **fault DETECTION, not protection**. An independent measurement (F) with its own path and failure analysis is on the **v2.2 requirements list**. **GPIO2 tolerance of R2-open is UNRESOLVED**: the pin sees up to 4.5 V through 100 k, above VIH max VDD+0.3 V, and the DS has no injection rating; the ≤ 12 µA CALC does not show it is acceptable. Residual: drift, firmware failure | Load-management gate; possible pin stress | **OPEN** |
| M-21 | Smaller OLED: **Adafruit #938 chosen** over the Waveshare 1.3 (B); J9 wiring by name, case window, firmware driver | Would remove M2b only if full-on ≤ 60 mA (`proposals/PROPOSAL-OLED-938-J9-CASE.md`) | Proposal written; apply only after agreement |
| M-22 | #938 full-on/maximum current (MFR gives only ~40 mA average / ~25 mA); AP2112 dropout and minimum VIN; SSD1306 VBAT range at about 3.25 V; mirror check of the cut-out drawing; STEMMA QT cable part | Budget and whether M2b goes away; whether the panel runs to spec from 3V3 | Panel (UG-2864HSWEG01) and AP2112 DS; Adafruit support; supervised measurement |

## B. Measurements a future reviewed design would need (not for v2.1)

These are **not instructions and not a plan**, and the v2.1 candidate is NOT APPROVED for manufacture, charging or power-up. Rows V-3 to V-7 apply only to a future design after V22-1 to V22-4 are closed and a qualified reviewer is available. No qualified reviewer is available and no power-up is recommended (P1b NOT MET). They list the measurements a design like this would eventually need on a reviewed prototype, with a current-limited bench supply in place of the battery and with no fault injection.

| ID | What | Why |
|---|---|---|
| V-1 | Visual and continuity check of the bare board against the schematic (no power) | Fabrication errors |
| V-2 | After assembly, with no power: resistance BAT–GND and 5V–GND; inspect U4 pins 3, 5 and LED1 orientation under magnification | Solder bridges, orientation |
| V-3 | *(Future design only; not for v2.1.)* First power from a current-limited bench supply at 3.7 V into BAT (TP1/TP3), with no pack and no modules fitted | 5V level and stability with no loads at risk |
| V-4 | *(Future design only; not for v2.1.)* 5V at TP2 with the modules fitted, at M1 and at a firmware-generated M2/M2b, with the bench supply at 3.0 V | P2 and U4 headroom (M-2) |
| V-5 | *(Future design only; not for v2.1.)* 5V ripple and load-step overshoot with an oscilloscope | Transient behaviour (DS: plots only) |
| V-6 | *(Future design only; not for v2.1.)* U4, L1 and F1 temperature at M1 for 30 min | Thermal estimates |
| V-7 | *(Future design only; not for v2.1.)* Only after V-1 to V-6: battery operation under supervision, in a fire-safe place, never unattended while charging | Battery side |

**Never:**
- open or modify the pack;
- bypass its PCM;
- short anything on purpose;
- test over-voltage by forcing a fault;
- charge unattended.
