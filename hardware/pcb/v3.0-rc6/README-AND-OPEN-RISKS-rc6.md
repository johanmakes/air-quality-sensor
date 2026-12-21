# AQS v3.0-rc6: owner-decision candidate (FROZEN Dec 14, 2026)
NOT electrically validated. NOT approved for manufacture or power-up. No qualified electrical review has been done (the owner has no reviewer available).
Master files are on the owner's PC: C:\Users\johan\Projects\aqs-v3.0-rc6 (CHANGES-rc6.md, jlc-preview, checks). rc4 and rc5 are frozen and unchanged.

## What rc6 is
- rc4 (all checks) + rc5 (JP6 BL->3V3, JP7/JP8 touch I2C closed in copper; Waveshare maker evidence R55) + rc6 (R28 10k 1% 0603, C25804, PMS5003 RESET J8.6 -> 3V3 per Plantower DS v2.3 Fig.3).
- GND refill removed small unconnected copper islands (~30 mm2 BME corner, small piece near J9).
- Hashes (PC): Gerber zip cbc20b8ed56445a756eae3a165f120a649f872e148c6548e3cd6b981d301fe53; pcb 55167620...; sch 699838f0...; BOM 43ffd60f...; CPL 8ba439ca...

## Documentation / DFM completion (done) - this is NOT electrical validation
- KiCad 10 ERC: 1 intended U6 ST error only. DRC: 0 errors.
- JLC DFM: 0 red; warnings identical to rc4/rc5.
- JLC assembly preview: all placements OK incl. R28 on pads. J1 and U1A/U1B need the 2 manual part confirmations at order time.
- LCSC stock and TI lifecycle checked Dec 14 (rc4 set + C25804).
- review round 58: no objection to rc6 as the owner's candidate, with open risks explicit.

## Open-risk register (all OPEN, none closed by rules or documents)
| ID | Risk | Present mitigation (procedural only) |
|---|---|---|
| USB-CC | Board does not read the USB-C source current advertisement; ~0.58 A peak > 500 mA Default (CALC) | USB-C charger + C-to-C cable; never USB-A-to-C or a PC port. Needs qualified review |
| X3 | Low source voltage + cable drop -> PMS5003/AHCT125 below 4.5 V (worst Type-C case -36 mV) | Charger/cable rule (CHARGER-AND-USE-RULES-rc4.md) |
| X1 / X1-D | Back-feed into a PC via XIAO USB; PMS TX into an unpowered XIAO | JP1 off for XIAO USB; OTA-only updates; first flash with XIAO out of the socket |
| X11 | No backup fuse; eFuse is the only over-current protection; charger OCP unverified | Branded listed charger |
| X6 | Plug-in ring above 6 V abs on some parts (model) | Snubber R26/C19 + eFuse 28 V IN; no TVS fitted (D3/D4 not selected) |
| OVLO | Cut-off 5.52-5.89 V > 5.5 V rec max of PMS5003/LM66100 | Charger must stay <= 5.5 V |
| R26 | Snubber resistor pulse rating unverified | none |
| DISP | Display max current not published (63 mA typ); received module revision must match the Waveshare schematic; touch shares I2C via TXS0108E | Check module before connecting; cut JP7/JP8 if the I2C bus misbehaves |
| RST | LCD/touch resets RC-only | Firmware SWRESET |
| ESD | No ESD/TVS on VBUS/CC (D3/D4 DNP) | Handle with care |

## Before connecting anything (owner's own decision)
- Buy: XIAO ESP32-S3 with pre-soldered headers; Waveshare 3.5in with GH1.25 15-pin-to-Dupont cable (wire map: v3.0-rc5-candidate/J9-DISPLAY-WIRE-MAP.md); PMS5003 1.25 mm 8-pin to 2.54 mm cable; Waveshare BME68X PH2.0 cable; Adafruit 3199 (loose header pins).
