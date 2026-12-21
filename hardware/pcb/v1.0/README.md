# Air Quality Sensor Carrier Board v1

A 90 x 70 mm, 2-layer carrier board. The XIAO ESP32-S3, the sensor breakouts and the OLED plug into headers. Everything is through-hole except one 5 x 5 mm LED.


## Files

| File | What it is |
|---|---|
| `kicad/aqs.kicad_pro` | KiCad project. Open it in KiCad 7, 8 or 9: newer versions convert it when you save |
| `kicad/aqs.kicad_sch`, `schematic.pdf` | Schematic. Wires are made with net labels: pins with the same label are connected |
| `kicad/aqs.kicad_pcb` | Board layout, routed, with a ground pour on both layers |
| `aqs-v1-gerbers-jlcpcb.zip` | Manufacturing files: upload this zip to JLCPCB or PCBWay |
| `aqs-v1-board.step` | 3D model of the board, for designing the case in Fusion or Tinkercad |
| `BOM.csv` | Parts list with part numbers, where stock was checked, and prices |
| `scripts/` | Python that generates the schematic and board from `design.py` (one list of every part and connection) |

## Checks

- Design rule check: 0 errors, 0 unconnected pads (KiCad 7.0.11).
- The schematic netlist and the board match on all 32 nets.
- I rendered the Gerbers back with gerbv and they look correct.

## Ordering at JLCPCB

Upload `aqs-v1-gerbers-jlcpcb.zip`. Use these settings:
- 2 layers, 1.6 mm, FR-4, HASL, quantity 5, any color.
- The board has two milled slots around the BME680 corner. JLC handles them from the outline file automatically.
- Choose express (DHL/FedEx) shipping to arrive before Jan 7.

## Pin map for the code

| XIAO pin | GPIO | Use | Notes |
|---|---|---|---|
| D0 | 1 | MiCS5524 gas (analog) | Divided by 2 (R3/R4 100k/100k), so volts at the sensor = ADC volts x 2 |
| D1 | 2 | Battery voltage (analog) | Divided by 2, so battery volts = ADC volts x 2 |
| D2 | 3 | Button | Pressed = LOW. Use `INPUT_PULLUP` (10 k pull-up on the board too). Short press = mute the buzzer. Hold 10 s = show the setup QR code again (hidden reset) |
| D3 | 4 | MiCS heater | **HIGH = heater OFF**, LOW = heater ON (goes through the 5 V buffer U2). R5 pulls it HIGH, so the heater stays off while the ESP32 boots or sleeps until code drives D3 LOW |
| D4 / D5 | 5 / 6 | I2C SDA / SCL | 2.42 in SSD1309 OLED (0x3C; U8g2 `U8G2_SSD1309_128X64_NONAME0_F_HW_I2C`) and BME680 (0x77 with this board; try 0x76 if not found) |
| D6 | 43 | UART TX to PMS5003 RX | `Serial1.begin(9600, SERIAL_8N1, 44, 43)` |
| D7 | 44 | UART RX from PMS5003 TX | |
| D8 | 7 | PMS5003 SET | HIGH = run, LOW = sleep (fan and laser off) |
| D9 | 8 | Buzzer | HIGH = beep (through transistor Q1) |
| D10 | 9 | WS2812 LED data | Through buffer U2; works with the Adafruit NeoPixel library |

## Power

LiPo → J1 → TP4056 B+/B- (charging and protection) → TP4056 OUT+ → power switch → BAT → MT3608 → 5 V. Then 5 V → D1 → XIAO 5V pin → XIAO's own 3.3 V regulator → OLED and BME680.

- **GND is the TP4056 OUT- pad.** The battery minus (BATT_NEG) only goes to the TP4056's B- pad. It is not ground, because the protection switch sits between them.
- The PMS5003, the MiCS5524 heater and the buzzer run on 5 V. They save power by turning off in code (PMS SET low, MiCS heater off), not by cutting the 5 V rail.
- You can plug USB into the XIAO for programming with the board powered or unpowered. D1 stops the boost converter from feeding back into the computer.

## Setup QR code

Show the login QR code only on first start: save a "setup done" flag in flash (`Preferences`) once a phone has connected, and skip the QR after that. Holding the button for 10 s clears the flag and shows the QR again.

## Code rules for sleep (from the design review)

- **Before deep sleep, hold PMS SET low:** `digitalWrite(7, LOW); gpio_hold_en(GPIO_NUM_7); gpio_deep_sleep_hold_en();`. Otherwise the pin floats, the PMS5003's own pull-up wakes it and the fan keeps running (about 100 mA). Call `gpio_hold_dis(GPIO_NUM_7)` after waking.
- **Heater:** nothing needed. R5 keeps it off while the ESP32 sleeps. Drive D3 LOW to heat. The MiCS5524 needs a few minutes of heating before readings settle, so compare against a baseline taken after warm-up.
- **LED:** a WS2812 keeps its last color when the data line stops. Send "off" (`strip.clear(); strip.show();`) before sleeping.
- **Current and the power switch:** at full load (Wi-Fi burst 0.35 A through the XIAO's regulator, PMS fan 0.1 A, heater 35 mA, LED 60 mA, buzzer 30 mA) the 5 V rail draws about 0.65 A. That is about 1.1 A peak and 0.45 A average from the battery. SW1 is rated 0.3 A at 6 V (C&K JS datasheet), and two poles in parallel don't share current evenly, so it is overloaded even at the average current, not only at peaks. **Do not fit SW1.** Wire the 3 A KCD11 rocker (in the case lid) to J3 and use it as the only power switch. J3 is wired in parallel with SW1, so if SW1 were fitted and switched on, the J3 switch could never turn the device off.
- **USB plugged in with the power switch off:** the XIAO runs from USB but the PMS has no 5 V. Read VBAT_ADC; if it is near 0 V, drive GPIO43 (TX) and GPIO7 (SET) LOW so they don't push current into the unpowered sensor.
- **OLED start-up:** R17/C7 hold the screen in reset for about 15 ms after power-on. Wait at least 50 ms before starting I2C.

## Design review (Dec 8)

Checked and OK:
- XIAO ESP32-S3 pin order and 15.24 mm row spacing; analog pins D0/D1 are on ADC1, which still works while Wi-Fi is on; no strapping pins are used for outputs that could stop it booting.
- D1 (1N5817) stops 5 V from the boost and USB from fighting each other; USB can be plugged in with the switch on or off.
- 3.3 V to 5 V level shifting for MiCS EN and LED data through U2 (74AHCT125, which reads 3.3 V as high); unused gates are tied off.
- I2C pull-ups go to 3.3 V, so the ESP32 never sees 5 V. OLED 0x3C and BME680 0x76/0x77 don't clash.
- PMS5003 TX/RX are 3.3 V logic per the Plantower datasheet, so they connect directly.
- Buzzer driven through Q1 with a flyback diode; buzzer pin spacing 7.6 mm matches the datasheet.
- Every net matches between schematic and board; DRC 0 errors, 0 unconnected pads.

Fixed in this review:
- R5 now pulls the heater control HIGH (heater off) instead of LOW. Before, the heater ran during boot and deep sleep, about 35 mA wasted.

Known limits (fine for a prototype):
- The ground copper runs across the bridge next to the BME680 slots (it has to, to ground the sensor), so the slots reduce heat flow but don't stop it. Keep the BME680 module on its socket, above the board.
- The TP4056 may not stop charging cleanly while the device is running, because the load shares the battery. Switch the device off while charging for a full, clean charge.
- No reverse-battery protection. Check J1 polarity with a meter.
- The gas divider (R3/R4, 100k/100k) lightly loads the MiCS output, so readings are relative. Use a baseline.

Guesses to check when parts arrive:
- PMS adapter pin order and battery plug polarity (see below). The BME680 SCL/SDA order is now set with JP3/JP4.
- MiCS5524 module fit: the board is 20 x 12.7 mm. It must hang toward the XIAO (left), not off the edge. It should just clear the XIAO, but check the fit before soldering the socket.

## Manufacturing check (Dec 8, against JLCPCB rules and datasheets)

Trace widths (IPC-2221, outer layer, 1 oz copper, 10 C rise): a 0.3 mm trace carries about 1.0 A and a 0.6 mm trace about 1.6 A.
- Battery, switch, TP4056 and boost input (BATT_POS/NEG, TP_OUTP, BAT): 0.6 mm. The worst case is about 1 A, either while charging (TP4056 default) or at Wi-Fi peaks.
- 5 V rail and XIAO 5V: 0.6 mm, carrying about 0.6 A peak (PMS fan 0.1 A, heater 35 mA, ESP32 0.35 A, LED 60 mA, buzzer 30 mA).
- 3V3 (OLED + BME680 only; a 2.42 in OLED can draw up to about 50-80 mA with many pixels lit) and all signals: 0.3 mm.
- Ground is a copper pour on both layers.

JLCPCB 2-layer rules (jlcpcb.com/capabilities/pcb-capabilities):
- Narrowest trace 0.3 mm (their minimum is 0.10 mm).
- Clearance 0.2 mm or more (their minimum is 0.10 mm).
- Vias 0.8 mm with a 0.4 mm hole (their minimum hole is 0.15 mm).
- Copper to board edge 0.4 mm (their minimum is 0.2 mm).
- Milled slots 1.6 mm (their minimum is 1.0 mm).
- Plated hole rings: 0.225 mm minimum, on the JST battery socket, which uses JST's own layout. Their minimum is 0.18 mm.
- Silkscreen text is at least 1.0 mm tall with 0.15 mm lines, JLC's minimum.

Footprints checked against manufacturer drawings:
- Yageo MFR-25 resistors: body 6.3 +/- 0.5 mm, leads 0.55 mm. Hole spacing was widened from 7.62 to 10.16 mm so the leads aren't bent right at the body.
- TDK FG18 100 nF: 2.5 mm lead spacing, matches.
- Panasonic EEU-FR1C101: 5 mm body, 2.0 mm lead spacing, matches.
- C&K JS202011AQN: six 0.9 mm holes, 2.5 mm pitch, rows 3.3 mm apart (C&K JS drawing). The newer Littelfuse copy of the drawing shows 8 holes. If your switch has two extra legs, clip them.
- TI SN74AHCT125N DIP-14: pins 1/4/10/13 OE, 7 GND, 14 VCC, as wired.
- onsemi PN2222A TO-92: E-B-C. Worldsemi WS2812B: 1 VDD, 2 DOUT, 3 VSS, 4 DIN.
- PUI AI-1223 buzzer: 7.6 mm. XIAO ESP32-S3: 2.54 mm pitch, rows 15.24 mm apart.
- Removed: the optional 1.25 mm PicoBlade J7. Its pad rings (0.15 mm) were below JLC's minimum, and the part was out of stock. Use J8 with the sensor's adapter board.

## Changes from the build plan, and why

1. **New part U2 (SN74AHCT125N buffer).** The Adafruit MiCS5524 schematic shows its EN pin driving a P-MOSFET from 5 V with a 10 k pull-down. Adafruit says to pull EN "high to 5V" to turn the heater off. A 3.3 V pin would leave the heater partly on. The buffer turns 3.3 V into 5 V for EN. It also drives the LED data line, because a WS2812 on 5 V needs about 3.5 V to read a "high" reliably.
2. **The LED runs on 5 V, not BAT.** The through-hole NeoPixels are rated 4.5 to 6 V and Adafruit's 5 mm pack was out of stock, so the board uses a WS2812B 5 x 5 mm chip (big pads, easy to hand-solder). J6 also lets you wire an LED off the board, for example behind a light pipe.
3. **The XIAO is powered from 5 V through D1, not from its battery pads.** The XIAO's battery pads are on the underside, which a plug-in board can't reach. The XIAO wiki allows feeding its 5V pin through a diode.
4. **Bigger 2.42 in OLED on a cable (J9, 7 pins: GND VCC SCL SDA RES DC CS).** The 1.3 in screen was too small to read. The 61.5 x 39.5 mm module can't plug in on the board, so it mounts in the case lid and connects to J9 with 7 jumper wires. On the board, DC and CS are tied to GND (I2C address 0x3C), and R17 + C7 reset the screen at power-up. Set the module to I2C mode before use; most generic ones ship in SPI mode, and the seller's notes say which resistor to move. A 4-pin I2C module also works on J9 pins 1-4.
5. **OLED solder jumpers JP1/JP2.** Generic I2C OLEDs come as GND-VCC-SCL-SDA or VCC-GND-SCL-SDA. Bridge each jumper's middle pad to G or V to match your module before plugging it in.
6. **Slots around the BME680** keep heat from the rest of the board away from the humidity sensor.

## Before soldering: check these guesses

- **BME680 pin order**: the socket is VCC, GND, P3, P4, SDO, CS. Sellers print pins 3 and 4 as either SCL, SDA or SDA, SCL. Read the printing on yours and set JP3 (pin 3) and JP4 (pin 4): bridge the middle pad to C for SCL or to D for SDA. Never bridge both jumpers to the same side. If VCC/GND/SDO/CS are elsewhere on your module, use 6 jumper wires.
- **Battery polarity**: J1 pin 1 (square pad, marked -) is minus. Many Amazon batteries are wired the other way. Check with a meter before plugging in.
- **Battery plug height**: J1 faces up, under the screen. If the plug and wires don't fit under the screen, leave J1 empty and solder the battery wires straight to the TP4056's B+ and B- pads (same circuit). That also avoids the polarity problem.
- **PMS5003 adapter board**: J8 is in the Plantower datasheet order 5V, GND, SET, RX, TX, RST. Check that your adapter board's pin labels match, or use jumper wires.
- **MiCS5524 header**: 5V, GND, AOUT, EN, from Adafruit's published schematic. Line the module's printed labels up with the board's labels.

## Assembly order

1. LED1 first (the only surface-mount part). **Orientation:** line up the LED's cut corner with the cut corner drawn on the board outline. That corner is pad 3 (GND), not pin 1, so do not go by the "1" label. Getting it backwards puts 5 V on GND and kills the LED. Tin one pad, place the LED, then do the rest.
2. Resistors, diodes (match the band to the line on the board), small capacitors, then U2, Q1 (flat side as drawn), button, buzzer (+ in the square pad), electrolytic capacitors (long leg in the square pad), headers and sockets.
   - **Lay C1 and C2 flat** (bend the leads 90 degrees so the can lies on the board). They are 11 mm tall standing up, and the screen sits about 10 mm above that part of the board. Lay C2 toward the right (toward C1) and C1 upward (toward the XIAO). Those are the only directions with room.
3. Bridge JP1/JP2 for your OLED and JP3/JP4 for your BME680. Bridge the middle pad to ONE side only. A blob across all three pads of JP1 or JP2 shorts 3.3 V to GND.
4. Set the MT3608 to 5.0 V on its own first, then wire it to J4. Wire the TP4056 to J2.
   - **Leave SW1 empty.** Solder the panel switch's two wires into J3.
5. With no modules plugged in, switch on and measure 5 V at C1 and 3.3 V at the XIAO 3V3 pin (with the XIAO plugged in). Then add the modules one at a time.

## Independent audit (Dec 8)

- Checked: DRC 0 violations (KiCad 7.0.11, zones refilled, footprints compared to the library); schematic and board match on all 153 pins; Gerbers match the board.
- Not run: ERC. Open the schematic in KiCad 8 or 9 and run Inspect > Electrical Rules Checker before ordering. Expect only "power pin not driven" warnings and the unused PMS RESET pin.
- Changed after the audit: SW1 is not fitted (use the J3 switch), and D1 is now onsemi 1N5817G because Diodes Inc discontinued 1N5817. The copper did not change.
- Before first power: measure the battery plug polarity, set the MT3608 to 5.0 V and lock its trimmer, and check 3V3 to GND reads above 100 kOhm after bridging JP1/JP2 (their pads are only 0.3 mm apart).
- Battery life: about 7 hours with the dust fan, gas heater and Wi-Fi all running. Use USB power for demos.
- Heat inside the case makes the BME680 read warm and dry. Add vents near it and calibrate against a reference hygrometer.
