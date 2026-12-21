# J9 display wire map (rc5) - connect by SIGNAL NAME
Waveshare 3.5inch Capacitive Touch LCD host cable (GH1.25 15-pin to Dupont; names per Waveshare wiki "15PIN connector" table) -> our J9 (2.54 mm, 11 pins, silk pin 1 marked).

| Waveshare wire | J9 pin | Board net | XIAO pin |
|---|---|---|---|
| VCC | 1 | 3V3 | 3V3 |
| GND | 2 | GND | GND |
| SCLK | 3 | LCD_SCK | D8 / GPIO7 |
| MOSI | 4 | LCD_MOSI | D10 / GPIO9 |
| LCD_CS | 5 | LCD_CS | D1 / GPIO2 |
| LCD_DC | 6 | LCD_DC | D2 / GPIO3 |
| LCD_RST | 7 | LCD_RST (RC reset 100k/100nF) | - |
| LCD_BL | 8 | LCD_BL -> JP6 closed -> 3V3 (backlight always on) | - |
| TP_SDA | 9 | TP_SDA -> JP7 closed -> SDA | D4 / GPIO5 |
| TP_SCL | 10 | TP_SCL -> JP8 closed -> SCL | D5 / GPIO6 |
| TP_RST | 11 | TP_RST (RC reset 100k/100nF) | - |
| MISO | not connected | - | leave the wire unplugged/insulated |
| TP_INT | not connected | - | leave unplugged (touch is polled) |
| (any extra GND/VCC wires) | not connected | - | insulate the bare ends |

Rules: VCC goes to 3V3 only, NEVER 5 V. Check the cable's own labels against this table before plugging; wire colours vary between batches (UNKNOWN). Check that the received module matches the Waveshare schematic (review round 55 condition) before connecting it.
