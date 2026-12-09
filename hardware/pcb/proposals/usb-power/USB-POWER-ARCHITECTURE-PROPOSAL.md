# USB power-bank architecture — proposal, rev 5 (9 Dec 2026)

**PROPOSAL ONLY — NOT A DESIGN. CAD BLOCKED. NOT APPROVED FOR MANUFACTURE, CHARGING OR POWER-UP.**

This revision is docs and research only. No CAD, BOM, firmware or case file was changed. v1.4 and v2.1 are unchanged. Nothing is ordered, built, powered or tested. Labels: DS (datasheet read), MFR (maker page/listing), CALC, ASSUME, UNKNOWN. Nothing is labelled TEST. Earlier revisions are in the git history. Calculations: `calc/usb_round27_calc.py` (+ output), `calc/usb_round26_calc.py`.

**Review points carried in (agreed):**
- A1–A11 is a *screening checklist*, not proof of safety.
- TVS0500 = energy absorber only; hot-plug ringing stays OPEN.
- 1 m / 24 AWG is an assumption until the calculation passes.
- No "Type-C connectors are rated 3 A/5 A" claim until the USB-IF section has actually been read.

## 1. X1a — current through the XIAO USB-C, VBUS copper and pin 14

**Status: OPEN — UNKNOWN.**

**What was looked for and found:**

| Source | Result | Label |
|---|---|---|
| Web search "UBF31-0171" (two searches) | Marketplace listing only (Dongguan MTCONN, 16-pin 90° SMT Type-C). No maker datasheet, no current rating | MFR listing, no rating |
| Seeed wiki / XIAO ESP32-S3 DS v1.0 | No current rating for the USB-C, VBUS copper or the 5V pin found in the material read | UNKNOWN |
| Seeed forum "Max current from USB-C 5V?" (2021) | About the **older Seeeduino XIAO (SAMD21)**, answered by a user (not staff) citing that board's diode. **Not applicable** to the ESP32-S3 and not used as evidence | — |
| USB Type-C spec R2.0 (Aug 2019, usb.org PDF) | The text extract available here stops at §1.4; the relevant sections were located by the table of contents only: **§3.7.8 DC Electrical Requirements (p. 122)**, **Table 3-37 Maximum DC Resistance (p. 125)**, Table 3-36 / Fig 3-67 current-rating test (p. 124), **§4.4.2 VBUS / Table 4-3 VBUS Sink Characteristics (p. 141–142)**. **Not read.** The container cannot download usb.org PDFs (proxy 403). | NOT READ |

**Next:** open the usb.org PDF in a browser and read pp. 122–125 (connector current rating and its temperature-rise criterion, max DC resistance per contact) and pp. 141–142 (sink VBUS characteristics, any sink bulk-capacitance / inrush rule). Even then, a spec requirement says what a *compliant* receptacle must do; it does not prove that UBF31-0171 is compliant. X1a needs a maker rating or a Seeed statement.

**Closes when:** (i) a maker datasheet for the exact receptacle with a current rating ≥ 0.75 A per VBUS path at our temperature, **or** a Seeed statement that ≥ 0.75 A through the USB-C to the 5V pin is supported; **and** (ii) the shipping board revision is known.

**Final question to Seeed (not sent yet):**

> Subject: XIAO ESP32-S3 — current rating of USB-C connector, VBUS copper and 5V pin
>
> Hello. I plan to power a XIAO ESP32-S3 from a USB power bank through its own USB-C connector and draw up to 0.31 A from the 5V header pin for external 5 V loads, so about 0.75 A in total would flow through the USB-C connector (the module itself uses up to about 0.42 A from 3V3). Could you please tell me:
> 1. the manufacturer, part number and rated current of the USB-C receptacle (USB0, "UBF31-0171" on the v1.4 schematic), or its datasheet;
> 2. the rated current of the 5V header pin and of the VBUS copper between the connector and that pin;
> 3. whether drawing current from the 5V pin while the board is powered over USB-C is supported, and up to what current;
> 4. which board/schematic revision is currently shipping, and whether the 5V pin is still connected directly to USB-C VBUS on it.
> Thank you.

## 2. X2 — bank acceptance checklist as pass/fail checks

Each check passes only on the evidence named. Anything else = FAIL. Passing all checks is **screening, not proof of safety**.

| # | Check | PASS only if | Evidence required | Realistic for consumer banks? |
|---|---|---|---|---|
| A1 | Steady-state max | Maker states output ≤ 5.25 V (e.g. "5 V ± 5 %") over its load range | Maker datasheet/manual | **Rare.** Most state only "5V⎓3A" with no tolerance |
| A2 | Steady-state min | Maker states ≥ 4.81 V at ≥ 0.75 A (X3, §3) | Maker datasheet | **Rare.** Same reason |
| A3 | Transient overshoot | Maker documents load-step and plug-in overshoot, **and** it is verified on a reviewed prototype (method TBD) | Maker data + future verification | **Unrealistic.** No consumer bank found publishes this |
| A4 | Continuous current | Port rated ≥ 1 A at 5 V | Maker label/manual | Realistic |
| A5 | Peak behaviour | Rated ≥ 1 A with no time limit | Maker label/manual | Realistic |
| A6 | OCP | Behaviour **and threshold** documented; threshold ≤ 2.0 A needed (X11) | Maker datasheet | **Unrealistic as stated.** Banks list "over-current protection" with no level; 5 V ports are usually 2.1–3 A |
| A7 | OVP | Existence **and level** documented | Maker datasheet | **Rare.** Usually only the word "over-voltage" |
| A8 | Certification | A certification number that can be looked up (e.g. UL file) | Maker label + listing database | Realistic for some brands |
| A9 | Low-current auto-off | Threshold/delay documented, or an always-on mode documented | Maker manual | Some IoT-oriented banks |
| A10 | No PD/QC raise | Port used is fixed 5 V or documented to stay at 5 V with a 5.1 k Rd sink | Maker manual | Realistic (use a USB-A 5 V-only port) |
| A11 | Pass-through | Documented if used; else not used | Maker manual | Realistic (simply don't use it) |

**Closest real products found (research only — no prices, nothing ordered or chosen):**

| Product | What the maker documents | Gaps (FAIL) |
|---|---|---|
| Voltaic Systems V25/V50/V75 (instructions 2025, voltaicsystems.com) | USB-A "5V/3A max"; USB-A **"Always On"** when a cable is connected (A9 partly); protections "short circuit, over charge, over discharge, over/under temperature"; charging while in use allowed | No tolerance (A1, A2), no overshoot (A3), no OCP threshold or OVP listed (A6, A7), no certification listed in the doc read (A8) |
| Tripp Lite (Eaton) UPBW-05K0-1A1C (spec sheet © 2022) | 5 V 3 A / 2.4 A ports; "Overvoltage protection: Yes", "Over current: Yes"; **"UL Listed"**; automatic shut-off "Yes" | No tolerance (A1, A2), no overshoot (A3), no OCP/OVP levels (A6, A7), UL file number not given (A8 partial), auto-off threshold not given (A9) |
| TP-Link TL-PB10000 (spec sheet) | "5V 2.1A"; lists short-circuit/over-voltage/over-current/over-heat protection; pass-through | No tolerance, levels, certification or auto-off data |

**Conclusion:** **no consumer bank found can pass A1, A2, A3, A6 and A7 from maker documents.** A1–A11 cannot realistically be met by a power bank. The options are:
- **(i)** keep the bank and add a board-side protected input whose limits are guaranteed by *our* parts' datasheets (an eFuse with current limit and OV cut-off, see §6/§7), so A1/A3/A6/A7 move from the bank to our board;
- **(ii)** the no-CAD fallback: a **wall adapter with a real datasheet**. Example found: **Mean Well GS05U-USB** (spec 2022-04-15): 5 V, 1 A, **tolerance ±5.0 % (4.75–5.25 V)**, load regulation ±1 %, ripple 90 mVp-p, overload 105–135 % hiccup, **OVP 105–160 %** of rated voltage, UL62368-1 / CSA. This passes A1, A4, A6 (1.05–1.35 A ≤ 2 A), A8 (listing to look up), A10, A11; it **fails A2** (4.75 V < 4.81 V) and its OVP can allow up to 8.0 V, so A7 does not protect the 5.5 V parts. It is not portable;
- **(iii)** accept A1/A3/A7 as documented residual risks (not recommended; same logic that made P1b mandatory).

**Status: OPEN.** Choosing (i), (ii) or (iii) and any product is the **my** decision (X9).

## 3. X3 — worst-case drop, 1 m 24 AWG (CALC, no requirement relaxed)

**Inputs:**
- Cable: 24 AWG, 0.0842 Ω/m per conductor, 2 m loop (copper table). Gauge and length are an ASSUME until frozen.
- Contacts and copper (ASSUME; no DS): bank USB-A pair 0.02/0.03/0.05 Ω; XIAO USB-C pair + VBUS copper 0.03/0.06/0.10 Ω; header + socket 0.01/0.02/0.03 Ω; board traces 0.01/0.02/0.03 Ω (best/mid/worst).
- Fuse cold resistance (Littelfuse 251, MFR, text extract): 2 A 0.0473 Ω, 1 A 0.128 Ω, 0.75 A 0.175 Ω.
- TPS22918 RON: 79 mΩ (DS max, −40…105 °C).
- LMBR4010 Vf: 0.6 V (MFR).
- SGM6029 η: 0.85 (ASSUME).
- Loads at M2: board 5V 305 mA; 3V3 420 mA.

**Equations:**
- VBUS = Vbank − (I_XIAO + I5)·R_common
- I_XIAO = 3.3·I3 / (η·(VBUS − Vf))
- V5 = VBUS − I5·R_board

R_common = cable + bank and XIAO contacts. R_board = header + traces + fuse + RON.

| Bank | Contacts | Fuse 2 A | Fuse 1 A | Fuse 0.75 A |
|---|---|---|---|---|
| 4.75 V | best | 4.550 V (+50 mV) | 4.525 V (+25) | 4.511 V (+11) |
| 4.75 V | mid | 4.514 V (+14) | **4.490 V (−10)** | **4.475 V (−25)** |
| 4.75 V | worst | **4.464 V (−36)** | **4.439 V (−61)** | **4.425 V (−75)** |
| 5.00 V | worst | 4.722 V (+222) | 4.697 V (+197) | 4.683 V (+183) |

Current through pin 14: 0.69–0.72 A.

**Result:** **1 m / 24 AWG does NOT pass** at the USB-minimum bank voltage (4.75 V) with mid/worst contact assumptions. It passes **only if** the source stays ≥ **4.785 V** (2 A fuse) or ≥ **4.809 V** (1 A fuse) at ~0.72 A. That is why A2 = 4.81 V. **Status: OPEN.** It closes only with (a) a source documented ≥ 4.81 V at 0.75 A, or (b) measured/datasheet contact resistances that are lower than the worst case, or (c) a shorter/thicker cable that is then frozen — with the calculation re-run. **No requirement was relaxed.**

## 4. X5 — 5.25 V (documented max) against every part

| Part | Limit | Margin at 5.25 V | Source | Status |
|---|---|---|---|---|
| SK6812 (Opsco) | abs max 5.5 V | 0.25 V to abs max | DS (read earlier) | Steady state OK; transients (§5) exceed it |
| PMS5003 | operating 4.5–5.5 V (no abs max published) | 0.25 V | MFR manual V2.3 (third party copy) | Steady state OK; transients exceed |
| SN74AHCT125 | operating 5.5 V, abs 7 V | 0.25 V / 1.75 V | DS SCLS264R | OK |
| Buzzer AI-1223-TWT-5V-2-R | operating 3–7 V | 1.75 V | MFR (PUI page) | OK |
| MiCS5524 breakout (Adafruit 3199) | "5 VDC", no range | UNKNOWN | MFR | OPEN (X7) |
| XIAO VUSB | abs 6.0 V | 0.75 V | Seeed DS v1.0 Tbl 6-1 | OK steady state |
| SGM6029 (behind LMBR4010) | rec 5.5 V, abs 6 V | ≈ 0.85 V rec (after ~0.6 V diode) | DS REV.A.1 | OK |
| TPS22918 | rec 5.5 V, abs 6 V | 0.25 V / 0.75 V | DS SLVSD76C | OK steady state |
| TVS0500 | VRWM not read; VBR min 7.5 V | Does not conduct at 5.25 V (VBR ≥ 7.5 V); leakage at 5.25 V UNKNOWN until VRWM read | DS SLVSED2C §7.6 | OPEN (minor) |
| #938 OLED, ADC parts | on 3V3 | n/a | — | n/a |

**Status:** steady state at 5.25 V passes every part with a known limit. **X5 stays OPEN** because (1) no bank documents A1 (§2), (2) MiCS is UNKNOWN, (3) transients are not bounded (§5).

## 5. X6 — hot-plug ringing, TVS0500, TPS22918 start-up

**Ringing (CALC, second-order step model; L and the XIAO's capacitance are ASSUME):**
- R = cable 0.168 + contacts 0.11 = 0.28 Ω.
- L = 0.5–2 µH (1 m cable loop: ASSUME).
- C ahead of the switch = 2–5 µF (XIAO C10 1 µF MFR + unknown XIAO caps + our CIN 1 µF).
- ζ = (R/2)·√(C/L).
- Overshoot = exp(−πζ/√(1−ζ²)).

| L | C | ζ | Overshoot | Peak from 5.25 V |
|---|---|---|---|---|
| 0.5 µH | 2 µF | 0.28 | 40 % | 7.4 V |
| 1 µH | 2 µF | 0.20 | 53 % | 8.0 V |
| 2 µH | 2 µF | 0.14 | 64 % | 8.6 V |
| 1 µH | 5 µF | 0.31 | 36 % | 7.1 V |

The lossless bound is 2 × 5.25 = 10.5 V. Every modelled case is **above the 6 V abs max of the XIAO VUSB and the TPS22918**. This affects the XIAO on *any* USB source (it has no VBUS TVS), but that does not make it acceptable.

- **RC snubber for ζ ≈ 0.7:** needs R ≈ √(L/C) = 0.5–1 Ω in series with C ≥ 4·C = 8–20 µF. With C = 5 µF that **breaks the < 10 µF rule** at the receptacle; with C = 2 µF it just fits (8 µF + 2 µF = 10 µF — no margin).
- **Result:** no passive network found that both damps the ring and keeps < 10 µF with margin. **OPEN.**

**TVS0500 (DS SLVSED2C §7.6):**
- VBR is 7.5–8.4 V and the clamp is ≤ 9.5 V at 43 A, so it starts conducting at or above **7.5 V**, i.e. above the 6 V parts. It does not limit the modelled 7–8.6 V ringing to a safe level.
- VRWM and the slew-rate (2.5 V/µs typ) behaviour are **not read**. Role: energy absorber only, **no protection claim**.

**TPS22918 start-up (CALC):**
- Values: CT 2200 pF ±5 % (C0G, ASSUME); bulk 100 µF ±20 % (part not chosen; DC-bias derating ignored, so this is an upper bound); load current up to 305 mA during the ramp.
- The SR formula is typical only, so a ±30 % spread was ASSUMED.
- Result: tR **4.1–8.5 ms**; inrush **47–145 mA plus the load current** (≤ 0.45 A total). This is within IMAX 2 A.
- tON 1.95 ms typ (DS, CT 1000 pF; the 2200 pF value is not in the DS).
- The switch is still off during the first ring (~µs), but its own VIN sees it.

**What would close X6:**
1. An input part whose datasheet *guarantees* that VIN-side over-voltage is blocked below the lowest downstream limit **and** whose own abs max is above the ring. Candidate family read so far: **TI TPS2595x (SLVSE57C)**:
   - IN abs max **20 V** (DS §7.1); "4 A, 34 mΩ" (DS title); current limit and thermal limiting internal.
   - The 5.7 V-clamp variants (TPS25953x) clamp at 5.7 V typ, which is above the 5.5 V SK6812/PMS limit, so they do not fit.
   - **TPS259573** has a programmable OV *lockout*. Its threshold accuracy, response time tOVC/tOVLO and RON at 5 V were **NOT read** (the extracts available here contain only §7.1 and the comparison table). SLVSE57C §7.5/7.6 still to be read.
   - Note: an eFuse on our board protects only our board's 5 V loads. The XIAO's own VUSB still sees the ring.
2. Alternatively, a measured ring on a reviewed prototype. That is a future step and needs a qualified person; it is not planned here.

## 6. X11 — fuse and coordination with the bank OCP

- **Fuse data (Littelfuse 251 Pico II, MFR, text extract — re-check on the PDF image):**
  - 100 % of rating: 4 h minimum. 200 %: ≤ 1 s.
  - Interrupting rating appears as 300 A at rated DC (garbled extract).
  - Melting I²t: 1 A 0.256 A²s; 2 A 0.405 A²s. The 2 A value is lower than the 1.5 A value (0.587), "as printed".
- **TPS22918 limits (DS):** IMAX 2 A continuous; IPLS 2.5 A for < 300 µs. **No current limit and no thermal shutdown.**
- **Pre-arc time (adiabatic lower bound, CALC):**

| Fuse | At 2 A | At 3 A | At 5 A |
|---|---|---|---|
| 1 A | ≈ 64 ms | ≈ 28 ms | ≈ 10 ms |
| 2 A | ≈ 101 ms | ≈ 45 ms | ≈ 16 ms |

  All of these are far longer than the 0.3 ms IPLS window. **No Pico fuse keeps the TPS22918 inside its ratings for a fault above 2.5 A.**
- **Coordination with the bank:**
  - **Bank OCP unknown or ≥ 2.5 A** (typical 5 V 2.1–3 A ports): a downstream short can push > 2.5 A through the TPS22918 and the XIAO connector (X1a) until the fuse or the bank acts. **Not coordinated.**
  - **Bank OCP documented ≤ 2.0 A:** the TPS22918 stays within IMAX. A 1 A fuse would then clear a hard short only if the bank delivers > 1 A long enough; the bank hiccup may act first. Acceptable only with A6 documented.
  - **Mean Well GS05U-USB** (OCP 1.05–1.35 A hiccup): coordinated with the TPS22918's IMAX. A 1 A fuse may never blow; the adapter protects.
- **Fuse choice:**
  - Normal current is 305 mA. A 1 A fuse runs at 31 % of rating but costs 25 mV of X3 margin compared with 2 A (§3).
  - A 0.75 A fuse costs 39 mV.
  - The fuse's practical role is a last-resort open circuit when the source does not limit. It is **not** what protects the TPS22918.
- **Better direction:** an input part with its own current limit (the eFuse in §5 item 1). This would make the fuse a backup only.
- **Status: OPEN.** Closes with a documented source OCP ≤ 2 A, or a current-limited input part read from its datasheet, plus the fuse I²t/time curve read from the PDF.

## 7. X12 — strain relief (definition and closure)

- **Definition:**
  - The power cable plugs into the XIAO's SMD USB-C receptacle, which sits on a module socketed into our board.
  - Any cable pull or bend acts on the receptacle's solder joints, the module headers and the socket.
  - A cracked VBUS or GND joint gives intermittent power. A loose pin-14 contact adds resistance (X3).
- **Requirements (proposed):**
  1. The case clamps the cable within 15 mm of the plug (ASSUME distance), so that no axial or side load reaches the plug.
  2. A right-angle or short-body USB-C plug is used, so that the plug does not stick out past the case wall.
  3. The case supports the XIAO module so it cannot lift off its sockets (rib or clip over the module edge).
  4. The case opening allows full plug insertion (the mating depth needs checking against the plug drawing).
- **Closes when:** (1)–(4) are in a case revision, checked in CAD, plus an **unpowered** mechanical pull/bend check on a printed case with no power connected.

## 8. X7, X9, X10 — definitions and closure criteria

| ID | Definition | Closes when | Who |
|---|---|---|---|
| X7 | MiCS5524 breakout supply range unknown ("5 VDC" only, Adafruit 3199); 5 V-side limits vs 4.5–5.25 V not established | Adafruit or SGX datasheet gives a min/max for the breakout or the sensor heater supply covering 4.43–5.25 V | research |
| X9 | No source chosen; §2 shows banks cannot pass A1–A3/A6/A7 from documents | I pick (i) bank + board eFuse, (ii) documented wall adapter, or (iii) accept risks; then a named model passes the checks it must pass | **Me** |
| X10 | #938 full-on current unknown (25 mA typ MFR, 40 mA ASSUME); SSD1306 VBAT min 3.3 V vs ~3.27 V NOT VERIFIED | Adafruit/SSD1306 DS figures for full-on current and the VBAT/charge-pump minimum at 3V3, or the display choice changed | research |

## 9. Blocker table (evidence needed before CAD)

| ID | Status | Closing evidence | Only I can close? |
|---|---|---|---|
| X1 | CLOSED (option (a) decided) | — | — |
| X1a | OPEN — UNKNOWN | Maker rating for UBF31-0171 or Seeed statement ≥ 0.75 A; shipping revision. USB-IF §3.7.8 read (context only) | **Sending the Seeed question: me** |
| X2 | OPEN — banks cannot pass A1–A3, A6, A7 from documents | My route choice (§2 i/ii/iii) + evidence for that route | **Me (route)** |
| X3 | OPEN — 1 m 24 AWG fails at 4.75 V (−10 to −75 mV) | Source documented ≥ 4.81 V at 0.75 A, or lower R from data, or frozen shorter/thicker cable + re-run | Partly (source choice) |
| X4 | Closed by construction (ramp-window ASSUME) | Espressif reset GPIO state citation | — |
| X5 | OPEN — steady state OK at 5.25 V; no bank documents it; transients unbounded; MiCS UNKNOWN | A1 evidence + X6 + X7 | Partly (source) |
| X6 | OPEN — ring model 7–8.6 V > 6 V abs; no passive fix within < 10 µF; TVS no protection | Input part with guaranteed OV block and abs max above the ring (TPS259573 numbers to read), USB-IF sink section read | — |
| X7 | OPEN | MiCS breakout supply range | — |
| X8 | Closed on DS | — | — |
| X9 | OPEN | Route + model | **Me** |
| X10 | OPEN | #938 / SSD1306 data | — |
| X11 | OPEN — not coordinated unless source OCP ≤ 2 A is documented | Source OCP ≤ 2 A documented, or current-limited input part; fuse curve from the PDF | Partly (source) |
| X12 | OPEN — requirements defined | Case revision + unpowered pull/bend check | — |

**CAD stays blocked.** The two items only I can decide are the **power-source route/model (X2/X9)** and **whether to send the Seeed question (X1a)**.

## Sources read for this revision
- Voltaic Systems "USB Battery Pack & Solar Charger Instructions" V25/V50/V75 (2025 PDF).
- Tripp Lite UPBW-05K0-1A1C spec sheet (© 2022).
- TP-Link TL-PB10000 spec sheet.
- Mean Well GS05U-USB spec (2022-04-15).
- Littelfuse 251/253 Pico II datasheet (Farnell copy; text extract, values to confirm on the PDF image).
- TI TPS2595 SLVSE57C (device comparison table, §7.1 abs max, OVC description only).
- USB Type-C spec R2.0 table of contents (sections not read).
- Seeed forum thread 257146 (older XIAO; not applicable).
