# AQS v3.0-rc5 deep review (2026-12-14) - review only, NOT validation
Source: rc4 schematic netlist (kicad-cli, /home/user/aqs30r4) + rc5 delta (JP6/JP7/JP8 closed in copper; PC files C:\Users\johan\Projects\aqs-v3.0-rc5). 60 parts, every net listed and checked.
rc5 master files are on the owner's PC; this folder holds review notes only.

## Checked, no defect found (CAD + DS/MFR as cited earlier rounds)
- XIAO U1 pin map (1-7 D0-D6, 8-11 D7-D10, 12 3V3, 13 GND, 14 5V) vs Seeed pinout: matches.
- PMS5003 J8 1 VCC 2 GND 3 SET 4 RX 5 TX 6 RESET 7/8 NC (Plantower DS): matches; SET 10k to 3V3; RX via R11 1k, TX via R27 10k.
- BME68X J10: 3V3/GND, JP3/JP4 net-ties SDA/SCL, SDO 10k->3V3 (0x77), CS 10k->3V3 (I2C mode).
- MiCS5524 J5: AOUT -> 100k/100k + 100 nF -> GPIO1 (ADC1, max ~2.5 V); EN <- U2 ch2 (5 V push-pull) <- GPIO4 with 100k pull-up = heater OFF at boot.
- U2 SN74AHCT125N: ch2 used; ch1/3/4 OE tied 5V (Hi-Z), inputs tied GND; VIH 2.0 V OK from 3.3 V.
- Buzzer: GPIO8 -> 1k -> PN2222A (TO-92 E-B-C = pins 1-2-3), 10k base pull-down, 1N4148 K at 5V: correct flyback; Ib ~2.5 mA for ~30 mA buzzer.
- USB-C sink: CC1/CC2 5.1k each; eFuse U5 UVLO 390k/150k (4.20-4.47 V), OVLO 374k/100k (5.52-5.89 V), ILIM 1.65k, DVDT 3.3 nF; snubber 1R + 4.7 uF; U6 LM66100 CE=VOUT, ST=GND per TI DS.
- Display J9 (11 pins: 3V3 GND SCK MOSI CS DC RST BL TP_SDA TP_SCL TP_RST) vs Waveshare wiki pin names: all match by name; MISO and TP_INT not used (write-only display, touch polled).

## Findings (new or restated) - severity . confidence
1. [major . conditional] DISPLAY CABLE: Waveshare schematic shows the module's host connectors as an 18-pin 0.5 mm FPC (L2) and a GH1.25 15-pin (L4), NOT a 2.54 mm header. Our J9 is 2.54 mm. Needs a GH1.25-15P-to-Dupont cable (Waveshare usually bundles one; NOT verified for the listing bought). Without it the screen cannot be connected without soldering. Action: buy the listing that includes the GH1.25 15-pin cable; wire by NAME, not by pin number.
2. [minor . confirmed] DISPLAY RESETS are RC-only: LCD_RST = 100k to 3V3 + 100 nF; the module adds a 4.7k pull-up to VCC on the host side (schematic R8; TP_RST similarly via R5/R6 4.7k + NDC7002N), so the effective tau is ~0.45 ms. Firmware cannot hardware-reset the LCD or touch. Action: firmware sends ST7796S SWRESET (0x01); touch relies on its power-on reset (power-cycle if it hangs).
3. [minor . conditional] SHARED I2C via the module's TXS0108EPWR (rc5 hard-wires JP7/JP8): TXS0108E auto-direction one-shots on a bus with BME680 + 4.7k pull-ups. This is Waveshare's own design/hookup but untested with our bus. Action: firmware I2C scan at boot (expect 0x38 + 0x77); 100 kHz; if the bus misbehaves, cut JP7/JP8 (touch off, screen still works).
4. [minor . confirmed] PMS on UART0 (GPIO43/44): ESP32-S3 ROM boot log goes out GPIO43 into PMS RX at boot. Harmless (PMS ignores invalid frames). Action: firmware uses USB-CDC for debug, Serial0/Serial1 at 9600 for the PMS.
5. [info] GPIO3 (LCD_DC) is an ESP32-S3 strapping pin (JTAG source) - ignored unless that eFuse is burned. No action.
6. [restated OPEN] X3 low-voltage supply rule; X1/X1-D back-feed (procedural only); X11 no backup fuse; X6 plug-in ring; OVLO up to 5.89 V > PMS5003/LM66100 5.5 V recommended max (charger must stay <=5.5 V); R26 pulse rating; display max current (63 mA typ only); D3/D4 not fitted (no ESD/TVS on CC/VBUS).
7. [purchasing] Module pins: buy XIAO with pre-soldered headers; BME68X uses its PH2.0 cable to J10; PMS5003 needs a 1.25 mm 8-pin to 2.54 mm adapter cable; Adafruit 3199 ships with loose header pins (soldering or pre-soldered listing).

Qualified electrical review: NOT done (owner has no reviewer). Not validated, not release-approved.

## Round 56-57 additions 
8. [major . conditional] USB-C CURRENT ADVERTISEMENT : J1 has Rd only; nothing reads the source's Rp advertisement. Type-C: a sink drawing above Default USB Power (500 mA USB 2.0) must check the advertised level.
   CALC board worst-case 5 V draw: PMS5003 <=100 mA (Plantower DS v2.3 p.3 "Active Current <=100 mA") + MiCS heater ~32 mA (ASSUME, Adafruit) + buzzer ~30 mA (ASSUME) + XIAO path (ESP32-S3 Wi-Fi TX peak ~340 mA ASSUME + display 63 mA typ MFR + BME ~12 mA) through the XIAO LDO = same current at 5 V -> ~0.58 A peak, ~0.27 A average (M1 1.33 W). Peaks exceed 500 mA Default; far below 1.5 A.
   A native USB-C charger + C-to-C cable advertises its own Rp; USB-C chargers commonly advertise 1.5 A or 3 A (ASSUME, not verified per charger). A USB-A charger with an A-to-C cable has a 56k Rp (Default) in the cable -> NOT allowed by the rule.
   No free XIAO GPIO/ADC (D0-D10 all used) to sense CC. Disposition proposed: supply rule (USB-C charger, C-to-C cable, never USB-A-to-C, never a PC port), documented as a Type-C compliance gap; firmware can spread Wi-Fi TX and buzzer to lower peaks. Not a damage mechanism (source OCP or brownout).
9. [medium . confirmed] PMS5003 RESET (J8.6) floating. Plantower DS v2.3 p.4: RESET "TTL level@3.3V, low reset"; p.5 Figure 3 typical circuit has R2 10k pull-up to 3.3 V on RESET (and R1 10k on SET). Our SET has R12 10k (matches). RESET floating is a deviation from the maker circuit; internal bias UNKNOWN. Common hobby practice leaves it open (ASSUME). Risk: noise-induced resets -> missed readings, not damage. Fix = add 10k 0603 J8.6 -> 3V3 (new part, rc6) OR accept as risk with firmware watchdog on PMS frames.
10. [low] Q1 = LCSC C896866 = onsemi PN2222ABU (LCSC title, read 14 Dec); onsemi TO-92 pinout 1 E, 2 B, 3 C = footprint; JLC preview it2 checked orientation by eye.
11. [low] MiCS control with XIAO absent: R5 pulls to 3V3 which only exists with the XIAO -> U2 2A floats if the board is powered with the XIAO removed. Rule: never power the board without the XIAO fitted.
12. [low] I2C pull-ups: board 4.7k || BME module pull-ups (value UNKNOWN, often 4.7-10k) || TXS0108E internal -> worst ~2.2 k -> ~1.5 mA sink, under the 3 mA I2C standard-mode limit (CALC, module values ASSUME).
13. [low] MiCS ADC source ~50 k with 100 nF at the pin (charge reservoir) -> fine for slow sampling; firmware averages, ATTEN 11 dB.
14. [high, docs] J9 wire map: must be written wire by wire (Waveshare 15-pin names -> J9 pins; MISO, TP_INT, SD_CS left unconnected).

## Round 57 verdict  and disposition
- (a) PMS5003 RESET pull-up: FIX in copper -> rc6 = rc5 + R28 10k 1% 0603 (C25804) J8.6 -> 3V3. Agreed (design review). Being made on the owner's PC (aqs-v3.0-rc6).
- (b) USB-C current advertisement: NOT closed by the supply rule. Recorded as an OPEN electrical design issue needing qualified review (no free GPIO/ADC to read CC; a fix needs a CC-detect circuit/controller = architecture change). Practical exposure: ~0.58 A peak vs 500 mA Default; supply rule (native USB-C charger + C-to-C cable) reduces but does not remove it.
- RC/PC note claiming "the charger is not a problem" is NOT accepted: X3 (low voltage) and (b) remain open.
