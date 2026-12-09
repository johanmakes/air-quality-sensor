# Pre-checks before applying the #938 J9 notes + case v3.3

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP.** Nothing has been applied. This file records the checks the review asked for.

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | J9 mapping vs the Adafruit Eagle schematic | **PASS** | JP2: 1 SDA, 2 SCL, 3 DC/SA0, 4 RST, 5 CS, 6 3.3 V out, 7 VIN, 8 GND (CAD). Adafruit product photos show the silk "Data, Clk, SA0/DC, Rst, CS, 3v3/3Vo, Vin, Gnd" in the same order. Mapping J9.1 GND→8, J9.2 3V3→7, J9.3 SCL→2, J9.4 SDA→1 is unchanged. |
| 2 | Cut-out drawing orientation vs the real module | **PASS** | Adafruit photos (display face, header up) show Data at the left and Gnd at the right, the active area toward the header edge, and the FPC wrap at the bottom edge, as drawn. **New detail:** the bottom edge has two tabs with the lower holes and a notch where the FPC wraps. The rectangular frame still clears it. The FPC bend depth behind the face is UNKNOWN. |
| 3 | AP2112K-3.3 dropout at the OLED current, 3.3 V in | **PASS (CALC on DS)** | DS39724 Rev 2-2: VDROP 5 typ / 8 max mV at 10 mA, 125 / 200 mV at 300 mA, 25 °C; VIN 2.5–6.0 V. Linear interpolation (not a DS row) gives ≤ 28 mV at 40 mA and ≤ 41 mV at 60 mA. The panel rail is therefore 3V3 minus 8–41 mV. The XIAO 3V3 tolerance is UNKNOWN. |
| 4 | **SSD1306 VBAT (charge pump) minimum** | **NOT MET / MARGINAL** | SSD1306 Rev 1.1, charge-pump app note: "VBAT = 3.3 V to 4.2 V", and "VDD = 1.65 V to 3.3 V, < VBAT". On the #938, VBAT = VDD = the AP2112 output (CAD). From our 3V3 that is about 3.26–3.29 V at a 3.30 V input, which is **below 3.3 V**. **This is also true in Adafruit's own 5 V use:** AP2112 output is ±1.5 % (3.25–3.35 V), so VBAT ≥ 3.3 V is not guaranteed there either, and VDD = VBAT breaks "VDD < VBAT". It is a property of the module design, not of our wiring. Consequence if it matters: the charge pump may not reach its rated VCC, so the display may be dim or fail. This is a functional risk, not a safety one (logic VDD 3.26 V is inside 1.65–3.3 V). |
| 5 | Reset requirement vs APX803 | **PASS by design, threshold UNVERIFIED** | SSD1306: RES# low ≥ 3 µs after VDD is stable. The APX803 drives /RES (CAD). APX803 threshold and timeout were not read (UNVERIFIED). With RST left open, the module resets itself. |
| 6 | BS1 / DC / CS in I²C mode | **PASS (CS UNVERIFIED)** | SSD1306 Table 7-1: I²C = BS0 0, BS1 1, BS2 0. #938: BS0/BS2 = GND, BS1 = 3.3 V through SJ2 (CAD). In I²C mode D/C# = SA0 (DS); pulled up → 0x3D. CS#: DS gives no I²C instruction; the module pulls it up and Adafruit ships I²C as default (MFR). E and R/W# must be VSS in serial modes; they are not exposed on the module's nets (inside the panel FPC, UNVERIFIED). |
| 7 | Combined pull-up vs ESP32 levels and SSD1306 timing | **PASS with a condition** | The bus is pulled to 3V3 only (VIN = 3V3), so the ESP32 pins stay at 3V3. 4.7 k ‖ 10 k = 3.2 k → about 0.9 mA sink at VOL 0.4 V (CALC). SSD1306 I²C rise time ≤ 300 ns (DS Table 13-6): 0.847·3.2 k·C gives 136 ns at 50 pF, 271 ns at 100 pF, 407 ns at 150 pF. **Condition:** bus capacitance ≤ about 100 pF (short cable, about 10 cm; bus C UNKNOWN). Panel side through the BSS138: 10 k with about 20 pF gives about 170 ns (ASSUME C). |

## Outcome

- Checks 1, 2, 3, 5, 6 and 7 pass, with the labels shown.
- **Check 4 does not pass on the DS bound.** The SSD1306 VBAT minimum (3.3 V) is not guaranteed on this module, whether it is fed from 3V3 or 5 V.
- Because the review's approval was conditional on the checks passing, **the J9 notes and case v3.3 were NOT applied.** The decision went back to review, which chose (a):
  - (a) Accept check 4 as an UNVERIFIED functional risk. The module is sold for 3 V systems (MFR), and it is not a safety issue. Then apply.
  - (b) Look for a module whose datasheet covers a 3.3 V supply. Most charge-pump SSD1306/SH1106 modules have the same VBAT limit; an SH1106 module DS read in this pass gives VBAT 3.5–4.2 V, which is worse.
