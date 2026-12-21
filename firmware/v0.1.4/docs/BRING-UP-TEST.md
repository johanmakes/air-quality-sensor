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
Safety: **no smoke, flames, lighter/fuel gas, solvents or alcohol tests.** The gas and smoke alarm logic is checked with the **Test alarm** button and the PC logic tests. The gas thresholds stay at their default guesses; only the clean-air baseline is observed. Mark every result as measured, and keep planned tests separate from completed ones. Record three things separately: **sensor accuracy** (4.1, 4.5), **humidity response** (4.2) and **mold-risk algorithm behaviour** (4.2, 4.4). The Test alarm button checks the beep/banner path only, not automatic smoke or gas detection.
| # | Test | Expect |
|---|---|---|
| 4.1 | **Side-by-side with a reference monitor.** Put the sensor next to a store-bought PM2.5 monitor (or a nearby official AirNow / PurpleAir reading) for 1 h indoors, then 1 h by an open window. Write down both PM2.5 values every 10 min | Our PM2.5 follows the same ups and downs. Write down the difference: it shows accuracy but is not a calibration |
| 4.2 | **Salt-jar humidity test (~75 % RH).** This checks the humidity sensor, not mold. Put a small dish of table salt mixed with a little water (wet sand texture, no standing water) in a large clear plastic bin, covered with a paper towel so no salt can splash. Stand the sensor, in its closed case, on a raised block well away from the dish. Keep the bin at steady room temperature (out of sun, away from heaters and windows) so nothing condenses. Run the USB-C cable out through the lid gap and close it for 6-12 h. Check for fog or droplets every couple of hours and stop the test if you see any | **Pass:** humidity rises and settles close to what an **independent reference hygrometer** placed next to the sensor in the bin reads (it should be near 75 %, but don't assume it). Write down both values and the offset. **Algorithm expectation (not a pass test):** damp hours count up, so the Mold tab should show WATCH after 3 h and HIGH after 12 h. That only shows the code follows its rule; it doesn't prove mold detection |
| 4.3 | **USB voltage meter.** Plug the USB-C meter straight into the board's USB-C port and the charger cable into the meter, so it measures at the board's input. Read it during the boot self-check, with Wi-Fi on, and while tapping Test alarm, and write down the lowest value and when it happened | 4.9 V or more the whole time. If it drops lower, try the shorter 3 A cable, then another charger (the March buck-boost only happens if both read low) |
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
