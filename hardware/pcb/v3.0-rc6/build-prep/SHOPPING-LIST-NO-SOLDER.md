# Module shopping list for rc6 (checked Dec 14, 2026) - buy, don't solder
Board headers are labelled BY SIGNAL NAME on the silkscreen. Wire each module pin to the header pin with the SAME NAME. Never trust wire colours.

| # | Item | Exact product | Connects to | Pin check vs board | Solder? |
|---|---|---|---|---|---|
| 1 | Microcontroller | Seeed Studio XIAO ESP32S3, the version WITH pre-soldered headers (not the "Sense" camera version needed) | U1 sockets (JLC fits them) | XIAO pinout D0-D10/5V/GND/3V3 = footprint (checked) | No, if pre-soldered |
| 2 | Display | Waveshare "3.5inch Capacitive Touch LCD" (ST7796S + FT6336U), waveshare.com/3.5inch-capacitive-touch-lcd.htm, $18.39. Package content lists "GH1.25 15Pin cable x1" and "FPC cable x1" | J9 via the GH1.25 15-pin cable (Dupont ends) | Wire map: ../../v3.0-rc5-candidate/J9-DISPLAY-WIRE-MAP.md. Names match the Waveshare wiki table | No |
| 3 | Temp/humidity/gas | Waveshare BME68X Environmental Sensor (has the PH2.0 6-pin socket + cable) | J10 (BME68X cable header) | Order VCC GND SDA SCL ADDR CS = J10 3V3 GND SDA SCL SDO CS (round 37). Use the supplied PH2.0-to-Dupont cable; do NOT use a flat 4-pin plug (reversed power) | No |
| 4 | Gas (CO/VOC) | Adafruit MiCS5524 breakout, product 3199 ($14.95) | J5: 5V GND AO EN | Module labels 5V, GND, A0/OUT, EN; match by name | YES: Adafruit ships it with loose header pins ("light soldering"). Ask a friend/school/makerspace to solder 4 pins, or a store that sells it pre-soldered |
| 5 | Dust/smoke | Plantower PMS5003 that INCLUDES a 1.25 mm 8-pin to 2.54 mm Dupont cable (many listings do; check the photo) | J8: 5V GND SET RX TX RST nc nc | Cable keeps PMS pin order 1-8 = J8 1-8 (Plantower DS v2.3 p.4). Check pin 1 = VCC on the cable | No |
| 6 | Jumper cap | One 2.54 mm jumper cap (shunt) | JP1 | - | No |
| 7 | Wires | Female-to-female Dupont jumper wires, 10-20 cm | spare | - | No |
| 8 | Power | Brand-name USB-C wall charger (5 V >= 1.5 A; e.g. any 20 W+ USB-C charger) + USB-C to USB-C cable rated 3 A, <= 1 m (0.5 m best). NO USB-A-to-C cable | J1 | Rules: ../../v3.0-rc4-candidate/CHARGER-AND-USE-RULES-rc4.md | No |
| 9 | Meter (optional) | Basic multimeter for the unpowered checks | - | - | No |

Only item 4 needs soldering (4 header pins) unless a pre-soldered MiCS5524 is found.
