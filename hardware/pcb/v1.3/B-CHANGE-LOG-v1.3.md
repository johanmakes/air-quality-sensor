# B. Change log: AQS carrier PCB v1.2 → v1.3

**No physical prototype has been built or tested. "Verification" below means a check of the files (CAD), a calculation or a manufacturer document, never a hardware test.**

Date: Dec 8, 2026. Base: the published v1.2 project (`pcb/v1.2/aqs-pcb-v1.2.zip`). The v1.2 folder was not modified: see `BACKUP-v1.2/`.

Labels: **CAD** = read from the v1.3 KiCad files. **DS** = manufacturer datasheet text. **CALC** = arithmetic shown in the report. **ASSUME** = stated engineering assumption. **NOT VERIFIED** = not checked.

## Hardware changes (schematic + PCB + BOM + Gerbers)

| # | Issue | Original design (v1.2) | Correction (v1.3) | Reason | Verification |
|---|---|---|---|---|---|
| 1 | MT3608 open-feedback fault was **unbounded**. The output could exceed Q3's 40 V rating, and the cut-off "fails toward ON" if R20/U3/Q4 open (REV3.1 §4). | 5V_RAW had no clamp. Nothing limited the fault voltage or interrupted the battery current. | **D3 added: Littelfuse P6KE7.5A TVS (DO-15, THT)**, cathode on 5V_RAW (J4.3 / Q3 source), anode on GND. Placed at board (123.5, 138.5) mm. | Keeps 5V_RAW at about 7–11 V in that fault instead of up to 30 V or more. That keeps Q3, U3, Q4, R20 and the MT3608 SW pin inside their ratings, so the cut-off can no longer be pushed into the "fails-on" state by over-voltage. D3 does not conduct at 5.0 V (stand-off 6.4 V) or within the cut-off window (≤ 5.41 V). | **CAD:** D3.1 = 5V_RAW, D3.2 = GND, 0.6 mm track; schematic = PCB. **DS:** VR 6.4 V, IR ≤ 500 µA at 6.4 V, VBR ≥ 7.13 V at 10 mA, VC 11.3 V at 53 A, 5 W steady state at TL 75 °C (Littelfuse text via distributor mirror). **CALC:** report §3. **Not tested.** |
| 2 | No over-current element anywhere after the TP4056 module. The battery current in a boost fault was limited only by the module's own protection (unidentified module). | TP4056 OUT+ (J2.3) went straight to the switch (J3.1). | **F1 added: Littelfuse 0251002.MXL, 2 A very fast-acting PICO II axial fuse (THT)** between J2.3 (TP_OUTP) and J3.1 (new net TP_OUTF). Placed at board (114.0, 153.8) mm, 10.16 mm hole pitch. | Interrupts the battery current when D3 clamps and the boost draws above 2 A, or when D3 fails short. Also protects the switch wiring and BAT rail against a short. | **CAD:** F1.1 = TP_OUTP, F1.2 = TP_OUTF, J3.1 = TP_OUTF, 0.6 mm tracks. **DS:** 251 series, 125 V, 2 A: 200 % → 1 s max, 275 % → 300 ms max, 1000 % → 4 ms max, 100 % → 4 h min, I²t 0.405 A²s, 0.0473 Ω (Littelfuse 251/253 datasheet, rev. 09/26/24). **CALC:** report §3.3 (normal current 32–75 % of rating). Lead diameter and body length **NOT VERIFIED** against the 0.8 mm holes. |
| 3 | KiCad ERC would report "power input not driven" on GND, 5V and XIAO_5V (these are fed by off-board modules and D1). | No PWR_FLAG symbols. | **Three PWR_FLAG symbols** (#FLG01 GND, #FLG02 5V, #FLG03 XIAO_5V), schematic only, no copper. | Tells ERC where power enters. All three nets really are supplied (TP4056 OUT−, MT3608 via Q3, D1), so the flags state a true fact. | **CAD:** each flag's pin sits on a label of the right net (checked by script). **KiCad 8/9 ERC NOT RUN** (see F). |
| 4 | Single-pin net PMS_RESET on J8.6 (ERC "label not connected" warning). | J8.6 had a net label that went nowhere. | J8.6 is now an explicit **no-connect**. Silk label "RST" kept. | Same electrical result (the pin was already unconnected), but now intentional and ERC-clean. | **CAD:** J8.6 pad has no net; schematic = PCB. Plantower's statement that RESET has an internal pull-up was **not re-read** this session. |
| 5 | Version marking | "v1.2" on front and back silk and schematic | "v1.3" on front title, back footer, schematic title block and notes | Traceability | **CAD + Gerber:** text present in `aqs-F_Silkscreen.gto` / `.gbo` (seen in the Gerber renders). |
| 6 | Silk labels in the new F1 position | "POWER SWITCH", "TP4056", "MT3608 (set 5.0V first)" ran through the new fuse position | "SWITCH" (vertical, left of J3), "TP4056" (vertical, left of J2), "MT3608 SET 5.0V" (above J4). All 1.0 mm text. | Make room for F1 without silk overlaps | **CAD:** DRC 0 violations, including silk overlap. |
| 7 | Schematic text ran off the A3 sheet (design notes reached y = 399 mm on a 297 mm page; also true in v1.2) | A3 sheet | **A2 sheet** | All notes now print on the PDF | **CAD:** PDF re-rendered and checked by eye. |
| 8 | Schematic note said the cut-off trips "above about 5.34 V"; the design comment and calculation give 5.31 V typical | "5.34 V" | "5.31 V" | Internal consistency | **CALC:** report §2 (5.205–5.412 V window, 5.307 V typical). |

**Nothing else moved.** Every v1.2 footprint has the same position, rotation and footprint name in v1.3 (checked by script against the v1.2 board). All SMD parts are unchanged, so the JLC BOM and CPL content is unchanged. The board was re-routed by the autorouter; track geometry differs from v1.2 but all power nets are still 0.6 mm.

## Documentation corrections (no copper change)

| # | Issue | Original | Correction | Reason | Verification |
|---|---|---|---|---|---|
| 9 | BOM J1 note | "A reversed plug no longer damages the board, it just won't turn on, even with USB plugged in" | Reversed plug: protected by design (not tested). With USB connected the bound is conditional; check the device runs on battery alone after every battery change | REV3/REV3.1 found the USB case only conditionally bounded | Document review |
| 10 | BOM BME680 line | "generic 6-pin I2C breakout, set JP3/JP4" | Adafruit #3660 wired with 4 wires (D-CONNECTOR-PINOUTS); generic boards only after their order is checked | No 6-pin board was verified to plug into J10 (ORDER-PLAN) | Document review |
| 11 | Q3 temperature-rise lines ("about 8 °C") in older docs | 8 °C, based on a 1 in² copper figure this board does not have | 12–26 °C estimate at 0.65 A (θ 250–500 °C/W) | REV3.1 §3 | CALC |
| 12 | "Years to drain" lines in older docs | Presented as a property of the design | Removed from the v1.3 docs; reverse-leakage numbers are screening targets only | REV3.1 §2 | Document review |
| 13 | R24 | 100 kΩ; REV2 suggested 47 kΩ, later reversed | **Kept 100 kΩ** (no change). Your decision card is still open; a 47 kΩ change is BOM-only (C25819) | Latest analysis: 47 kΩ doubles the unswitched drain | No file change |

## Not changed, on purpose

- **J5 (MiCS5524) and J10 (BME680) connectors.** Changing them affects connector compatibility. Safe wiring is documented instead (D-CONNECTOR-PINOUTS). See the report, §6.
- **MT3608 and TP4056 modules** kept. Replacing them with on-board ICs is a large redesign; not needed to bound the fault after change 1–2.
- **SMD parts, values, footprints and positions** unchanged, so the JLC assembly files are unchanged.
- **Q2/Q5 copper area.** Thermal margin at sustained 1.5 A is still undecided (needs measurement); adding copper would need a re-layout around J1/J2. Listed in G.
