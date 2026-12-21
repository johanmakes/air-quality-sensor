# Bring-up test plan (do these in order when the boards arrive)

Write down the result of each step with a date. These results become the testing data. Stop at the first step that fails and look at the "If it fails" column.

## Stage 0: XIAO alone (before it goes into the board)
| # | Do | Expect | If it fails |
|---|---|---|---|
| 0.1 | Flash the FULL .bin (HOW-TO-FLASH, Option A) with the XIAO on the PC | "Hash of data verified" | Use the B+R buttons to enter boot mode. Try another cable (some are charge-only). |
| 0.2 | Watch the console at 115200 | Every 10 s a line like `[20s] WAIT PM2.5=0.0 ...` | Press R. |
| 0.3 | Phone Wi-Fi list | `AirSensor-XXXX` appears after ~25 s (the self-check waits 20 s without a screen) | The XIAO needs its antenna clicked on. |
| 0.4 | The console line shows `WAIT` and the gas reading shows 0 mV | That's normal: no sensors are attached yet | |

## Stage 1: board with the XIAO only (no modules plugged in)
Follow the PCB's CHARGER-AND-USE-RULES first: a USB-C charger with a C-to-C cable, never a PC port and never USB-A-to-C.
| # | Do | Expect | If it fails |
|---|---|---|---|
| 1.1 | Plug in the charger | No smell, nothing gets hot. Touch U5/U6 after 1 minute | Unplug and look for a short. Check the DFM notes. |
| 1.2 | Phone sees `AirSensor-XXXX` | Yes | |
| 1.3 | Join the hotspot (password on the debug console / screen later) and open 192.168.4.1 | The page loads and shows WAIT | |

## Stage 2: add the screen (J9, wired by SIGNAL NAME per J9-DISPLAY-WIRE-MAP.md, VCC to 3V3 only)
| # | Do | Expect | If it fails |
|---|---|---|---|
| 2.1 | Power on | "Starting..." then RED GREEN BLUE WHITE bars | Black screen but the backlight is on: check SCK/MOSI/CS/DC wires, then set `LCD_SPI_HZ` to 10000000. White screen: no init, so check DC and CS. |
| 2.2 | Colours | Left to right: red, green, blue, white | Red and blue swapped: flip `LCD_RGB_ORDER`. Colours inverted (negative): flip `LCD_INVERT`. |
| 2.3 | Text direction | Readable, not upside down or mirrored | Upside down: set `LCD_ROTATION` = 3. |
| 2.4 | Self-check line "Touch" | OK (id 0x64) | FAIL: check TP_SDA/TP_SCL. If the whole I2C bus fails, cut JP7/JP8 (touch then stops, but the screen still works). |
| 2.5 | Settings, then Screen test, then tap the 4 yellow circles | The cyan cross lands under your finger | Cross in the wrong place: change `TOUCH_SWAP_XY` / `TOUCH_INVERT_X` / `TOUCH_INVERT_Y` in config.h, then OTA update. Note the x/y numbers you see at each corner to work out which one. |

## Stage 3: add the sensors one at a time and restart after each
| # | Do | Expect | If it fails |
|---|---|---|---|
| 3.1 | BME68x on J10 (PH2.0 cable) | Self-check shows I2C 0x38 0x77 and BME680 running | At 0x76 it still works (CHECK, not FAIL): the module's address jumper overrides the PCB. Nothing found: check the cable order (J10 pin 1 = VCC). |
| 3.2 | PMS5003 on J8 | The fan spins, then "frame OK" | "no data": check TX/RX and the 1.25 mm adapter. "bad frames": noise, so note it. |
| 3.3 | MiCS5524 on J5 | Somewhere between 100 and 4900 mV, heater on | 0 mV: not plugged in. The heater stays OFF if GPIO4 is HIGH, so check U2. |
| 3.4 | Buzzer | One short beep during the self-check. Then go to Settings and tap Test alarm: you should hear 3 beeps and see the red ALARM TEST banner | No beep: check the Q1 orientation and the 5 V rail. |
| 3.5 | Leave it running for 1 hour, then reboot from Settings and check "Last restart" | "restart by software" | "BROWNOUT": the supply dipped. Try a shorter 3 A cable, then another charger (rules X3 / USB-CC). |

## Stage 4: does it actually sense? (record numbers and photos for the poster)
| # | Test | Expect |
|---|---|---|
| 4.1 | Extinguish a match 1 m from the vent (outdoors or by a window, with an adult) | PM2.5 jumps within ~30 s. A smoke alarm comes if it's above 55 or rises by 30+ quickly. |
| 4.2 | Rubbing alcohol on a cotton ball 10 cm from the vent for 30 s | The IAQ rises and the gas ratio rises. Write down the peak to tune `GAS_*_RATIO`. |
| 4.3 | Short burst of unlit lighter gas near the vent (no flame anywhere, outdoors) | The gas ratio goes above 2.5 and the alarm beeps. Tap the card and it mutes for 1 h. |
| 4.4 | Bathroom after a hot shower for 1-2 h | Humidity above 70 %, then mold WATCH, and the Mold tab graph shows the damp period |
| 4.5 | Thermometer next to the sensor after 1 h | Set the difference as the temperature correction (web Settings) |
| 4.6 | 24 h run, then download the CSV | A file with 144 rows, ready for the poster graph |

## Stage 5: Wi-Fi features
| # | Do | Expect |
|---|---|---|
| 5.1 | First boot (fresh flash) | The QR appears after the self-check. Scanning it joins the hotspot, the page opens and the QR goes away |
| 5.2 | Web Settings: enter home Wi-Fi | The screen shows the home IP and `http://airsensor.local` works. The hotspot turns off after 60 s |
| 5.3 | OTA: upload the same .bin on /update | "Update OK", the device restarts and still works |
| 5.4 | Turn the router off | The hotspot comes back within ~20 s |
