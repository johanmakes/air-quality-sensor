# AQS v3.0-rc8 (same wiring as rc7): modules to buy and how they connect (look-up only, nothing bought)

From official pages checked on 2026-12-14: Seeed XIAO wiki, Waveshare wiki, and Adafruit pages 3199, 3686 and 5046. Items still marked **CHECK** were not stated on those pages.

## Shopping list (no-solder where possible)

| # | Module | Plugs into | Soldering? |
|---|---|---|---|
| 1 | Seeed XIAO ESP32-S3, **"Pre-Soldered" header option** (SKU 113991114 page) | U1 socket | None if you pick Pre-Soldered |
| 2 | Waveshare 3.5inch Capacitive Touch LCD (ST7796S display, FT6336U touch) | J9, with 11 female-female wires | None (it comes with a cable) |
| 3 | Adafruit PM2.5 kit with PMS5003 + 2.54 mm adapter (product 3686) | J8, with female-female wires | None. The adapter ships with straight headers |
| 4 | Adafruit BME688 (product 5046) **plus a STEMMA QT to female-socket cable** | J10, with 4 wires | None. The cable plugs into the BME688 breakout's own STEMMA QT socket |
| 5 | Adafruit MiCS5524 (product 3199) | J5 socket | **Yes: its 4-pin header comes loose.** Options: solderless press-fit header pins, or ask a maker shop/friend to solder 4 pins (about 2 minutes) |
| 6 | 1 jumper cap (2.54 mm) for JP1 + a pack of female-female Dupont wires | - | None |

## Wiring by name (the board labels match the module labels)

**Display, J9 → Waveshare:**
- 3V3 → VCC
- GND → GND
- SCK → SCLK
- MOSI → MOSI
- CS → LCD_CS
- DC → LCD_DC
- RST → LCD_RST
- BL → LCD_BL
- SDA → TP_SDA
- SCL → TP_SCL
- TRST → TP_RST

Leave MISO and TP_INT unconnected. Supply and logic are both 3.3 V, which Waveshare requires to match.

**BME688, J10 → Adafruit 5046 (STEMMA QT cable):**
- 3V3 → V+ (red)
- GND → GND (black)
- SDA → SDA (blue)
- SCL → SCL (yellow)

Leave ADR and CS unconnected. The breakout keeps itself in I2C mode, and the firmware tries both addresses, 0x77 and 0x76.

**PMS5003, J8 → adapter:**
- 5V → VCC/5V
- GND → GND
- TX → TX ("data out")
- RX → RX
- SET → SET (optional)
- RST → RESET (optional)

The adapter's pin order is **CHECK**, so wire by the printed names. The sensor runs on 5 V with 3.3 V logic at 9600 baud. Adafruit says power plus TX is enough.

**MiCS5524, J5 socket (5V, GND, AO, EN):**
- The board expects the module's pins in that order.
- The module's printed pin order is **CHECK**. Look at the board when it arrives. If the order differs, use 4 wires by name instead of plugging it straight in.
- EN high = heater off (Adafruit). The board already does this at boot.

## XIAO pins used (Seeed wiki confirms D0..D10 = GPIO1..9, 43, 44)

| Board signal | XIAO pin | GPIO |
|---|---|---|
| MiCS analog (through a ÷2 divider) | D0 | 1 |
| Display CS | D1 | 2 |
| Display DC | D2 | 3 |
| MiCS heater control (HIGH = off) | D3 | 4 |
| I2C SDA | D4 | 5 |
| I2C SCL | D5 | 6 |
| UART TX → PMS RX | D6 | 43 |
| UART RX ← PMS TX | D7 | 44 |
| SPI SCK | D8 | 7 |
| Buzzer (HIGH = on) | D9 | 8 |
| SPI MOSI | D10 | 9 |
