# Air Quality Sensor Carrier Board v1.2

A 90 x 70 mm, 2-layer carrier board. The XIAO ESP32-S3, the sensor breakouts and the OLED plug into headers. Everything is through-hole except one 5 x 5 mm LED, four small SOT-23 transistors (Q2, Q3, Q5, Q6) and two tiny 0603 resistors (R24, R25). JLCPCB solders all of those for you.

v1.1 fixed the problems found in the Dec 8 audit. v1.2 makes the reverse-battery protection safe even with USB plugged in (new Q6, R24, R25) and gives the over-voltage switch Q3 more voltage margin (40 V Si2319CDS). See `CHANGELOG.md` for every change and why.


## Files

| File | What it is |
|---|---|
| `kicad/aqs.kicad_pro` | KiCad project. Open it in KiCad 7, 8 or 9: newer versions convert it when you save |
| `kicad/aqs.kicad_sch`, `schematic.pdf` | Schematic. Wires are made with net labels: pins with the same label are connected |
| `kicad/aqs.kicad_pcb` | Board layout, routed, with a ground pour on both layers |
| `aqs-v1.2-gerbers-jlcpcb.zip` | Manufacturing files: upload this zip to JLCPCB or PCBWay |
| `aqs-v1.2.step` | 3D model of the board, for designing the case in Fusion or Tinkercad |
| `jlc-assembly-bom.csv`, `jlc-assembly-cpl.csv` | Files for JLCPCB to solder the 7 small surface-mount parts |
| `BOM.csv` | Parts list with part numbers, where stock was checked, and prices |
| `board-top.png`, `board-bottom.png` | Pictures of the finished board, drawn from the Gerber files |
| `v1.2-white-top.png`, `v1.2-white-bottom.png` | The same, with white solder mask |
| `FINAL-REVIEW-v1.2-REV2.md` | Revised final review (supersedes where it differs): guaranteed vs extrapolated limits, full reverse-battery path proof, R24 and MT3608 fault analysis |
| `FINAL-REVIEW-v1.2-REV3.md` | Final independent audit REV3 (supersedes REV1/REV2 where it differs): verdict B, classification table, supervised test plan, documentation defects listed |
| `FINAL-REVIEW-v1.2.md` | Final electrical review: all 4 battery/USB cases, R24 leakage vs temperature, Q3 checks, fabrication verdict |
| `REVIEW-v1.2.md` | Engineering review of the v1.2 changes (text, for pasting into another reviewer) |
| `CHANGELOG.md` | What changed from v1 to v1.1 to v1.2, and why |
| `scripts/` | Python that generates the schematic and board from `design.py` (one list of every part and connection) |

## Checks (v1.2, Dec 8)

- Design rule check: 0 errors, 0 warnings, 0 unconnected pads (KiCad 7.0.11, zones refilled).
- Schematic and board: all 173 pins on the same nets (0 differences).
- Gerbers: every pad on both copper layers (173 top, 147 bottom) and all 163 drill holes match the board.
- Every v1.1 footprint is in the same place; only Q6, R24 and R25 were added (left of the TP4056 pads) and the board was re-routed.
- Power tracks (battery, switch, boost, 5 V) are all 0.6 mm; signals 0.3 mm.
- KiCad's own ERC was **not** run (it needs KiCad 8 or 9). A netlist check found only the expected warnings. Run Inspect > Electrical Rules Checker in KiCad 8/9 before ordering.

## Ordering at JLCPCB (with the tiny parts soldered for you)

JLCPCB solders the 7 surface-mount parts (Q2, Q3, Q5, Q6, R24, R25 and LED1). You solder everything else, which is all through-hole.

1. Upload `aqs-v1.2-gerbers-jlcpcb.zip`. Use these settings:
   - 2 layers, 1.6 mm, FR-4, HASL, quantity 5, any colour.
   - The board has two milled slots around the BME680 corner. JLC handles them from the outline file automatically.
2. Turn on **PCB Assembly**. Choose Economic, Top side, and assemble 2 (or all 5) boards.
3. Upload `jlc-assembly-bom.csv` as the BOM and `jlc-assembly-cpl.csv` as the CPL / pick-and-place file.
   - Parts: AO3401A = LCSC C15127 (Q2), Si2319CDS-T1-GE3 = C146287 (Q3), AO3400A = C20917 (Q5), BSS138LT1G = C82045 (Q6), 100k 0603 = C25803 (R24), 1k 0603 = C21190 (R25), WS2812B-B/W = C114586 (LED1). Some of these may be JLC "extended" parts, which add a small setup fee each. JLC shows live stock and price on that page. If one is out of stock, stop and ask before picking a substitute.
4. **Check the placement preview carefully.** KiCad and JLC sometimes disagree on rotation. The CPL file already adds the usual +180 degree JLC correction for SOT-23 and WS2812B footprints (KiCad rotation 90 becomes 270, 0 becomes 180, per KiBot's JLC rotation table). That table is community-maintained, so still check:
   - **Q2 and Q5:** the single leg points up, toward the TP4056 pads (J2).
   - **Q3 and Q6:** the single leg points right.
   - **R24 and R25:** no direction; they stand upright (long side up-down).
   - **LED1:** the pin-1 dot is top-left. The cut corner is bottom-right (pad 3, GND).
   - If a part looks turned, rotate it in the preview (usually by 180 degrees) until it matches.
5. Choose express (DHL/FedEx) shipping. Assembly adds a few days, so check the delivery date against Jan 7.

You still buy everything else in `BOM.csv` yourself. Lines marked SOLDERED BY JLCPCB come on the board.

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

LiPo → J1 → reverse-battery FETs Q2/Q5 → TP4056 B+/B- (charging and protection) → TP4056 OUT+ → power switch on J3 → BAT → MT3608 → 5V_RAW → over-voltage cut-off Q3 → 5 V. Then 5 V → D1 → XIAO 5V pin → XIAO's own 3.3 V regulator → OLED and BME680.

### Power switch (J3)

A panel rocker in the case is the **only** power switch. Solder its two wires into J3 (marked POWER SWITCH).

- **Use NKK CWT12AAS1** (Digi-Key 360-1727-ND). NKK's datasheet rates it 4 A at 30 V DC (resistive), with 20 mOhm max contact resistance. The board needs 0.43 A average and 1.1 A peak at 3.0-4.2 V DC, so it has almost 4x margin on the peak.
- It's an ON-ON (SPDT) switch with 3 terminals. Find the middle (common) terminal with a meter's continuity beep. Wire the common and ONE outer terminal to J3, and leave the other outer terminal empty. That makes it ON-OFF.
- Its panel cut-out is bigger than the KCD11 hole in case v3.1. Digi-Key lists 19.2 x 6.8 mm, but NKK's similar CW switches use 19.2 x 12.9 mm, so measure the switch before printing the lid.
- Generic "KCD11" rockers are rated 3 A 250 VAC on the listings I checked (for example SHOU HAN KCD11, LCSC C5884405). No DC rating is published, so they're not verified for this use. It sits between the TP4056 output and everything else, so OFF really is off. The small slide switch SW1 from v1 is gone: it was rated 0.3 A and the board averages about 0.43 A.

### Reverse-battery protection (Q2, Q5, Q6)

If the battery plug is wired the wrong way round, nothing is damaged: the board simply doesn't turn on. Q2 (P-MOSFET, plus line) and Q5 (N-MOSFET, minus line) switch fully on only when the battery is the right way round (about 0.1 V lost at 1 A), and charging works through them.

New in v1.2: Q2's gate is no longer tied straight to the battery minus wire. Q6 (a small N-MOSFET) connects it there only when it sees the battery the right way round; otherwise R24 (100k) holds Q2 off. In v1.1 a reversed, nearly empty battery (below about 3.1 V) plus USB could turn both FETs partly on and overheat them. In v1.2 Q2 stays off in that case whatever the charger does, so that fault path is gone (calculated from datasheets, not yet tested on a real board).

- Check the battery polarity anyway: the device won't work until it's right.
- It's still good practice to check the board turns on from the battery alone before you plug in USB.
- R24 draws about 0.04 mA from the battery all the time, even when switched off. That would take years to drain the 3000 mAh battery.
- **Always plug the battery into J1** (or solder its wires into J1's holes). Don't solder it straight to the TP4056 B+/B- pads: that skips the protection.

### Over-voltage cut-off (Q3, U3, Q4)

The MT3608's trimmer can be turned up to 28 V by accident, which would kill every 5 V part. Q3 (a 40 V Si2319CDS since v1.2, so it has margin even at the boost's 28 V maximum) passes the boost output to the 5 V rail only while it is below about 5.3 V (5.20 to 5.41 V with part tolerances). Above that, U3 (TL431) switches Q3 off within microseconds and the rail goes dead. R20 is a 0.6 W resistor (Vishay MBB0207) because it takes up to 0.23 W while the cut-off is holding back a boost turned all the way up; it comes back by itself once the boost is turned back down below about 5.25 V. R23 gives it a small hysteresis so it snaps fully on or off and never sits half-on.

How to test it once (optional, before plugging in modules): set the MT3608 to 5.0 V, switch on, and measure 5 V at C1. Slowly turn the trimmer up while watching the meter on J4's OUT+ pin (5V_RAW) and C1 (5 V). C1 should drop to near 0 V when OUT+ passes about 5.3 V. Turn it back to 5.0 V and C1 should read 5.0 V again.

### Battery life and USB power

- About **7 hours** on a 3000 mAh battery with the dust fan, gas heater and Wi-Fi all running (about 0.43 A average from the battery, 1.1 A peaks). Not 3 days.
- **Running on USB (for demos):** plug a 5 V USB charger or power bank rated **2 A or more** into the **TP4056 module's** USB-C port. Keep the battery plugged in, and switch on. Use a USB-A to USB-C cable: many cheap TP4056 USB-C modules have no CC resistors and won't power up from a C-to-C cable.
- **What the numbers say** (TP4056 datasheet, UMW version: 1.2 kOhm PROG resistor = 1000 mA, ends charging at 1/10 of that = 85-115 mA, float 4.17-4.263 V, cuts current back above 135 C chip temperature):
  - The charger can give up to 1.0 A. The device takes about 0.43 A on average. So on average about 0.5 A is left over to charge the battery. During 1.1 A peaks (Wi-Fi), the battery covers the extra 0.1 A for a moment.
  - The charger chip turns the extra voltage into heat: (5.0 V - battery voltage) x current. When the battery is low (3.6 V) and charging at 1 A, that's about 1.4 W, so the chip will heat up and cut its current back. Once the battery is full (4.2 V) and the charger only runs the device, it's about 0.35 W, which is cool.
  - The module's thermal resistance isn't published, so how far the current drops when hot can't be calculated exactly. With a guessed 70-100 C/W and 35 C inside the case, it would still give about 0.65-0.9 A. That's above the 0.43 A the device needs, but it is an estimate, not a measurement.
  - **It never says "charged" while the device is on.** The charger can't tell the device's current from the battery's current, and 0.43 A is always above its 0.1 A "done" level. So it holds the battery at 4.17-4.26 V for as long as USB is in. That's safe (the module's DW01 cuts in above about 4.3 V) but ages the battery faster if done for days.
- **So:** USB power is fine for a demo day or a long test, but it isn't proven to run forever. Don't leave the device on USB for days or weeks. Check the battery voltage on the screen during the first long USB run. If it keeps falling while plugged in, the charger is too hot or the USB supply is too weak: improve airflow around the TP4056 or use a stronger supply.
- USB into the XIAO only (for programming) powers the XIAO and screen, but not the dust sensor, gas heater, buzzer or LED (D1 blocks it).
- To fully charge the battery, switch the device off and leave USB plugged into the TP4056 until its LED shows done.

## Setup QR code

Show the login QR code only on first start: save a "setup done" flag in flash (`Preferences`) once a phone has connected, and skip the QR after that. Holding the button for 10 s clears the flag and shows the QR again.

## Code rules for sleep (from the design review)

- **Before deep sleep, hold PMS SET low:** `digitalWrite(7, LOW); gpio_hold_en(GPIO_NUM_7); gpio_deep_sleep_hold_en();`. Otherwise the pin floats, the PMS5003's own pull-up wakes it and the fan keeps running (about 100 mA). Call `gpio_hold_dis(GPIO_NUM_7)` after waking.
- **Heater:** nothing needed. R5 keeps it off while the ESP32 sleeps. Drive D3 LOW to heat. The MiCS5524 needs a few minutes of heating before readings settle, so compare against a baseline taken after warm-up.
- **LED:** a WS2812 keeps its last color when the data line stops. Send "off" (`strip.clear(); strip.show();`) before sleeping.
- **Current:** at full load (Wi-Fi burst 0.35 A through the XIAO's regulator, PMS fan 0.1 A, heater 35 mA, LED 60 mA, buzzer 30 mA) the 5 V rail draws about 0.65 A. That is about 1.1 A peak and 0.43 A average from the battery, which is why the power switch must be the 3 A rocker on J3.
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
- The gas divider (R3/R4, 100k/100k) lightly loads the MiCS output, so readings are relative. Use a baseline.

Guesses to check when parts arrive:
- PMS adapter pin order and battery plug polarity (see below; a reversed battery no longer damages the board, it just won't turn on). The BME680 SCL/SDA order is set with JP3/JP4.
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
- TI SN74AHCT125N DIP-14: pins 1/4/10/13 OE, 7 GND, 14 VCC, as wired.
- onsemi PN2222A TO-92: E-B-C. Worldsemi WS2812B: 1 VDD, 2 DOUT, 3 VSS, 4 DIN.
- v1.1/v1.2 parts: AO3401A and AO3400A (AOS, SOT-23), Si2319CDS (Vishay, SOT-23) and BSS138LT1G (onsemi, SOT-23): 1 gate, 2 source, 3 drain. TI TL431BCLP (TO-92): 1 REF, 2 anode, 3 cathode. onsemi 2N3906 (TO-92): E-B-C. The TO-92 holes are on the wide 2.54 mm footprint so they're easy to hand-solder.
- PUI AI-1223 buzzer: 7.6 mm. XIAO ESP32-S3: 2.54 mm pitch, rows 15.24 mm apart.
- Removed: the optional 1.25 mm PicoBlade J7. Its pad rings (0.15 mm) were below JLC's minimum, and the part was out of stock. Use J8 with the sensor's adapter board.

## Changes from the build plan, and why

1. **New part U2 (SN74AHCT125N buffer).** The Adafruit MiCS5524 schematic shows its EN pin driving a P-MOSFET from 5 V with a 10 k pull-down. Adafruit says to pull EN "high to 5V" to turn the heater off. A 3.3 V pin would leave the heater partly on. The buffer turns 3.3 V into 5 V for EN. It also drives the LED data line, because a WS2812 on 5 V needs about 3.5 V to read a "high" reliably.
2. **The LED runs on 5 V, not BAT.** The through-hole NeoPixels are rated 4.5 to 6 V and Adafruit's 5 mm pack was out of stock, so the board uses a WS2812B 5 x 5 mm chip (big pads, easy to hand-solder). J6 also lets you wire an LED off the board, for example behind a light pipe.
3. **The XIAO is powered from 5 V through D1, not from its battery pads.** The XIAO's battery pads are on the underside, which a plug-in board can't reach. The XIAO wiki allows feeding its 5V pin through a diode.
4. **Bigger 2.42 in OLED on a cable (J9, 7 pins: GND VCC SCL SDA RES DC CS).** The 1.3 in screen was too small to read. The 61.5 x 39.5 mm module can't plug in on the board, so it mounts in the case lid and connects to J9 with 7 jumper wires. On the board, DC and CS are tied to GND (I2C address 0x3C), and R17 + C7 reset the screen at power-up. Set the module to I2C mode before use; most generic ones ship in SPI mode, and the seller's notes say which resistor to move. A 4-pin I2C module also works on J9 pins 1-4.
5. **OLED wiring by name (v1.1).** v1 had solder jumpers JP1/JP2 to swap the OLED's GND and VCC; their 3.3 V and GND pads were only 0.3 mm apart, so one solder blob could short the supply. v1.1 removes them: J9 pin 1 is always GND and pin 2 always VCC (3.3 V), and since the screen connects with 7 separate wires, you connect each wire to the pin with the same name printed on the screen.
6. **Slots around the BME680** keep heat from the rest of the board away from the humidity sensor.

## Before soldering: check these guesses

- **BME680 pin order**: the socket is VCC, GND, P3, P4, SDO, CS. Sellers print pins 3 and 4 as either SCL, SDA or SDA, SCL. Read the printing on yours and set JP3 (pin 3) and JP4 (pin 4): bridge the middle pad to C for SCL or to D for SDA. Never bridge both jumpers to the same side. If VCC/GND/SDO/CS are elsewhere on your module, use 6 jumper wires.
- **Battery polarity**: J1 pin 1 (square pad, marked -) is minus. Many Amazon batteries are wired the other way. Check with a meter before plugging in.
- **Battery plug height**: J1 faces up, under the screen. If the plug and wires don't fit under the screen, cut the plug off and solder the battery wires into J1's two holes instead (red/plus to the + hole, black/minus to the - hole). Don't solder them to the TP4056 B+/B- pads: that skips the reverse-battery protection.
- **PMS5003 adapter board**: J8 is in the Plantower datasheet order 5V, GND, SET, RX, TX, RST. Check that your adapter board's pin labels match, or use jumper wires.
- **MiCS5524 header**: 5V, GND, AOUT, EN, from Adafruit's published schematic. Line the module's printed labels up with the board's labels.

## Assembly order

1. Q2, Q3, Q5, Q6, R24, R25 and LED1 come already soldered by JLCPCB. Check them with a magnifier: no bridges between legs, and LED1's cut corner at the bottom-right. If you hand-solder them instead, tin one pad, slide the part on with tweezers, then solder the other legs. Keep the four SOT-23 transistors apart: AO3401A (Q2), Si2319CDS (Q3), AO3400A (Q5), BSS138 (Q6). **Orientation:** line up the LED's cut corner with the cut corner drawn on the board outline. That corner is pad 3 (GND), not pin 1, so do not go by the "1" label. Getting it backwards puts 5 V on GND and kills the LED. Tin one pad, place the LED, then do the rest.
2. Resistors (R18 11.3k, R19 10.2k, R23 1M: check the values with a meter, they set the cut-off), diodes (match the band to the line on the board), small capacitors, then U2, Q1, U3 and Q4 (flat side as drawn; U3 is the TL431, Q4 the 2N3906; push them down so they stand no more than 8 mm tall, they sit under the screen), button, buzzer (+ in the square pad), electrolytic capacitors (long leg in the square pad), headers and sockets.
   - **Lay C1 and C2 flat** (bend the leads 90 degrees so the can lies on the board). They are 11 mm tall standing up, and the screen sits about 10 mm above that part of the board. Lay C2 toward the right (toward C1) and C1 upward (toward the XIAO). Those are the only directions with room.
3. Bridge JP3/JP4 for your BME680 (middle pad to ONE side only).
4. Set the MT3608 to 5.0 V on its own first, then wire it to J4. Wire the TP4056 to J2.
   - Solder the panel switch's two wires into J3 (POWER SWITCH).
5. With no modules plugged in, plug in the battery, switch on and measure 5 V at C1 and 3.3 V at the XIAO 3V3 pin (with the XIAO plugged in). If C1 reads 0 V, check the battery polarity (reverse protection) and that the boost is at 5.0 V (over-voltage cut-off). Then add the modules one at a time.

## Audits

- v1.2 review: `REVIEW-v1.2.md` (CONDITIONAL: same conditions; nothing has been tested on a real board yet).
- Heat inside the case makes the BME680 read warm and dry. Add vents near it and calibrate against a reference hygrometer.
