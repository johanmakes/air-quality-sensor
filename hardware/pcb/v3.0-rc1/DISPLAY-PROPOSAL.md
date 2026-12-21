# Display for v3.0: Waveshare 3.5" Capacitive Touch LCD (SKU 29318)

**Status (round 32):** conditionally agreed in round 31 and drawn in CAD (J9, 11 pins, wired by name). Not "approved": the budgets are redone in `ENGINEERING-STATUS.md` §2 and some facts below are still UNKNOWN.

## Facts found (round 32)

| Item | Finding | Label |
|---|---|---|
| Exact product / revision | "3.5inch Capacitive Touch LCD", SKU 29318. **Board revision is not stated** on the wiki or product page | MFR / UNKNOWN |
| Controllers | ST7796S display (4-wire SPI), FT6336U touch (I2C) | MFR |
| Touch I2C address | Not stated; 0x38 is common for FT6336U | ASSUME (no clash with BME680 0x77 if true) |
| Supply | VCC 3.3 V or 5 V; the wiki says the supply voltage and the logic level must match → **fed from 3V3** (XIAO logic is 3.3 V) | MFR |
| Operating current | "About 63 mA" (wiki FAQ); no maximum published. Budget also run at 120 mA | MFR / ASSUME |
| Backlight | LCD_BL pin exists; **PWM capability and active level not stated**. Tied to 3V3 (always on; BL high = on is ASSUME) | UNKNOWN |
| Size | Module 92.44 × 61.00 mm; active area 73.44 × 48.96 mm | MFR |
| Interface levels | 3.3 V logic when VCC = 3.3 V (per the match rule above) | MFR |

**Effect on power:** the display now loads the XIAO's 3V3 regulator (SGM6029, 1 A DS), not the board 5V. 3V3 total 443–500 mA (CALC). It also passes through pin 14 and U6, which is why X3 was re-run.

**To confirm before any build:** BL active level and whether it can be PWM'd (would need a free GPIO; none is free now); touch address; board revision.

## Round 33 additions (Waveshare wiki + schematic PDF, read 9 Dec)

| Item | Finding | Label |
|---|---|---|
| Revision | Not on the wiki, product page or schematic title block (title "3.5inch Capacitive Touch LCD") | UNKNOWN |
| Max current | Only "about 63 mA" at 3.3 V (FAQ). No maximum | MFR (typ only) / max UNKNOWN |
| On-module parts | A 3.3 V LDO marked ME6217C33M5G, a level translator marked TXS0108EPWR, an NPN marked SS8050 (read from a low-resolution render of the schematic) | MFR, part markings ASSUME until zoomed |
| Backlight | LED anode from the module's 3V3 through a resistor; cathode switched by the NPN; LCD_BL drives the NPN base through ~1 kΩ → **active high**, a plain transistor switch, so PWM is possible by topology; max PWM frequency and whether BL has a pull-down are **UNKNOWN** | MFR schematic (low-res) / UNKNOWN |
| Supply | VCC feeds the on-module LDO; with VCC = 3.3 V the module's internal 3V3 is VCC minus the LDO dropout (dropout UNKNOWN). The wiki's rule is that GPIO level must match the supply | MFR |
| Touch address | Not stated on the wiki; FT6336U datasheet PDF could not be text-searched here | UNKNOWN (firmware I2C scan will show it; BME680 is 0x77) |
| Example wiring | Waveshare's own ESP32-S3 example drives LCD_BL from a GPIO | MFR |

**Decision asked of the loop:** keep LCD_BL on 3V3 (J9 pin 8) and flag it **UNVERIFIED**, or move it to a net that can be changed later (e.g. a 0 Ω/solder-jumper choice between 3V3 and a GPIO, none free today). No CAD change made.

---

# Original proposal (round 31, kept for the record; the power section is superseded: VCC is 3V3, not 5V)


**What the owner asked for (9 Dec):**
- No physical buttons. Everything is controlled "on the screen and on the app".
- "I want the screen to cover most of the case front." The case front is about 98 × 78 mm.
- The 1.3" Adafruit #938 OLED (about 30 × 16 mm window) cannot do this, so it is dropped in this proposal.

**Labels:** DS / MFR / CALC / ASSUME / UNKNOWN. No prices were checked and nothing was ordered.

## Candidates

| | A. Waveshare 3.5" Capacitive Touch LCD (SKU 29318) — **recommended** | B. Adafruit 3.5" 320×480 TFT breakout (#2050, HX8357D) | C. Adafruit 3.5" capacitive TFT FeatherWing (#5872) |
|---|---|---|---|
| Panel | 3.5" IPS 320×480, ST7796S (MFR) | 3.5" TFT 480×320, HX8357D (MFR) | 3.5" 480×320, capacitive (MFR listing) |
| Touch | **Capacitive** FT6336U, I2C, 2 points (MFR) | Resistive 4-wire (needs 2 analog + 2 GPIO); a capacitive FT5336 variant is mentioned on the Learn page (MFR) | Capacitive (I2C) |
| Interface | 4-wire SPI + I2C touch (MFR) | SPI or 8-bit parallel (MFR) | Feather form factor (made for a Feather, not a XIAO) |
| Supply | VCC 3.3 V / 5 V (onboard level translator) (MFR) | Vin 3–5 V, logic 3–5 V (MFR) | Feather 3.3 V |
| Size | Module **92.44 × 61.00 mm**, active area **73.44 × 48.96 mm** (MFR) | Not given on the page read (UNKNOWN) | Not read |
| Current | **Not published (UNKNOWN)** | Not published on the page read (UNKNOWN) | Not read |
| Connector | GH1.25 15-pin cable or 18-pin FPC (MFR) | 0.1" header | Feather headers |

**Why A:**
- It has capacitive touch over I2C, which shares our existing I2C bus and needs no analog pins.
- Its size is documented.
- Landscape, it fills ≈ 94 % of the 98 mm width and ≈ 78 % of the 78 mm height. The active area is ≈ 47 % of the front.
- It accepts 5 V, so the backlight can come from the board 5V rail instead of the XIAO's 3V3 regulator.
- **Open point:** the module is 92.44 mm wide, which leaves ≈ 2.8 mm per side inside a 98 mm front. The case may have to grow by a few mm (case thread).

## Pin plan (XIAO ESP32-S3 has 11 I/O; all were in use before)

| XIAO pin | Before (v2.1) | After (proposal) | Note |
|---|---|---|---|
| D0 GPIO1 | MiCS ADC | MiCS ADC | unchanged |
| D1 GPIO2 | VBAT ADC | **LCD_CS** | freed by removing the battery |
| D2 GPIO3 | MUTE button | **LCD_DC** | freed by removing the button |
| D3 GPIO4 | MiCS heater | MiCS heater | unchanged |
| D4/D5 | SDA/SCL | SDA/SCL **+ touch TP_SDA/TP_SCL** | FT6336U on the same I2C bus; its address must not clash with the BME680 (0x77) — UNKNOWN until read (FT6336U is commonly 0x38, ASSUME) |
| D6/D7 | PMS UART | PMS UART | unchanged |
| D8 GPIO7 | PMS SET | **SPI SCK** | PMS sleep via its UART sleep command instead of SET (PMS5003 manual V2.3 lists sleep/wake commands, MFR third-party copy; to confirm). PMS SET tied high (always on unless commanded) |
| D9 GPIO8 | Buzzer | Buzzer | unchanged (alarm) |
| D10 GPIO9 | SK6812 LED data | **SPI MOSI** | the status LED is removed; status goes on the screen (owner: "just the screen") |

- **Tied off, no XIAO pin:**
  - LCD_RST: to 3V3 through an RC; the ST7796 also has a software reset (ASSUME).
  - TP_RST: to 3V3 through an RC.
  - TP_INT: not connected; touch is polled.
  - LCD_BL: to VCC, so the backlight is always on and there is no dimming without a free pin (ASSUME that BL high = on).
  - MISO and SD_CS: unused.
- **Removed parts:**
  - LED1, C6, R7 and J6 (status LED);
  - the LED gate of U2, which becomes unused (input grounded, OE high);
  - R12, if PMS SET is tied high (to decide).

## Power (CALC; the display current is UNKNOWN)

- The backlight of a 3.5" TFT is typically 4–6 white LEDs at 15–20 mA each, so ≈ 60–120 mA (ASSUME, no maker number).
- Proposed: feed the module VCC from the board **5V** (after U5).
  - Board 5V at M2 becomes ≈ 305 − 37 (LED removed) + 120 (display, ASSUME high) ≈ **390 mA**.
  - The 3V3 rail loses the #938 (25–40 mA).
- The total from the charger rises by ≈ 50–80 mA over the current b' figures. This makes X3 (already failing at a 4.75 V source) **worse**, by ≈ 10–20 mV at the loads (CALC from the CAD trace resistance).

## What changes in CAD once agreed
1. Replace J9 (7-pin OLED header) with a display header: VCC (5V), GND, SCK, MOSI, LCD_CS, LCD_DC, LCD_RST (RC), LCD_BL (to VCC), TP_SDA, TP_SCL, TP_RST (RC).
2. Remove LED1, C6, R7 and J6. Tie off U2's LED gate.
3. Re-route, then re-run DRC and ERC-lite.
4. The case front gets a window of ≈ 74 × 49 mm plus a bezel for the 92.4 × 61 mm module.

## Questions for review
1. Agree candidate A, and that the status LED is removed (screen only)?
2. Agree that PMS SET is replaced by UART sleep commands (tie SET high)?
3. Agree the backlight is always on from 5V (no dimming), or should a pin be freed for BL PWM (e.g. by dropping the buzzer's pin, which is not recommended)?

## Round 34 (9 Dec)
- CAD: J9.8 LCD_BL goes to **JP6, an open solder jumper** to 3V3. Leave it open; BL is undriven until the Waveshare docs confirm the BL behaviour (no base pull-down was seen, so floating BL is undefined).
- BL circuit (MFR schematic): LCD_BL → 1 kΩ → NPN base; LEDA from the module 3V3 via 0 Ω; no LED current resistor seen. Base drive ≈ 2.6 mA (CALC). LED current UNKNOWN.
- Module revision: not stated. Max current: UNKNOWN (wiki gives ~63 mA, not a max). Touch FT6336U I²C address: UNKNOWN (no address assumed).

## Round 35 (9 Dec)
- Touch I²C (J9.9/10) is now behind **JP7/JP8, open**, because the FT6336U address is UNKNOWN and may clash on the shared bus.
- Waveshare SKU 29318 product page: there is no revision marking, no current figure and no I²C address. The wiki gives "about 63 mA" (typical wording). TP_INT, SD_CS and MISO are not wired.
