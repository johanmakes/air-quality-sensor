# AQS Firmware Architecture (proposal)

Date: 9 Dec 2026. No firmware has been written or run.

The GPIO map comes from the v1.4 CAD netlist (`scripts/design.py`). It is **unverified on hardware**.

**Firmware never replaces hardware battery protection or over-voltage protection.** Every power-related feature here is stress reduction or user information only. The pack PCM, F1 and (in B2) the LDO are the protections.

## 1. Platform

- **Seeed XIAO ESP32-S3:** 8 MB flash, PSRAM (MFR).
- **Toolchain:** PlatformIO with the Arduino-ESP32 core (simplest for a student). ESP-IDF directly is the alternative.
- **Libraries (to evaluate; licences to check):**
  - U8g2 for the SSD1309.
  - Bosch BSEC2 or the BME68x Sensor API for the BME680. BSEC2 has its own licence terms.
  - A plain UART parser for the PMS5003. It is simple enough to write.
  - qrcode for the login QR code.
  - Adafruit NeoPixel or the RMT driver for the SK6812.

## 2. Pin map (CAD; verify on hardware)

| XIAO pin | GPIO | Net | Use | Notes |
|---|---|---|---|---|
| D0 | 1 | MICS_ADC | ADC1 | MiCS analog via a 100k/100k divider |
| D1 | 2 | VBAT_ADC | ADC1 | [BAT] via 100k/100k; reads 0 V when the switch is off |
| D2 | 3 | BTN | Input, external 10 kΩ pull-up | Strapping pin (JTAG select, eFuse-dependent) |
| D3 | 4 | MICS_HEAT_OFF | Output → U2 → MiCS EN | R5 pull-up = heater off at reset (design intent; Adafruit 3199 EN polarity UNVERIFIED) |
| D4 | 5 | SDA | I²C | 4.7 kΩ to 3V3 |
| D5 | 6 | SCL | I²C | 4.7 kΩ to 3V3 |
| D6 | 43 | PMS_RX_MCU | UART TX → R11 → PMS RX | U0TXD: the ROM boot log goes to the PMS |
| D7 | 44 | PMS_TX | UART RX ← PMS TX | |
| D8 | 7 | PMS_SET_MCU | Output → R12 → PMS SET | High = run, low = sleep (Plantower) |
| D9 | 8 | BUZ | Output → Q1 base | Active buzzer |
| D10 | 9 | LED_CTRL | Output → U2 → LED1 DIN | R6 pull-down |

- OLED_RES uses an RC reset (R17/C7). There is no GPIO for it.
- No GPIOs are spare, so !PGOOD and !CHG from the #4755 cannot be read (H16).

## 3. Module structure (PlatformIO)

```
aqs-firmware/
├── platformio.ini            # board = seeed_xiao_esp32s3, monitor via USB-CDC (not UART0)
├── include/
│   ├── board_pins.h          # the table above, single source of truth
│   └── config.h              # thresholds, intervals, feature flags
├── src/
│   ├── main.cpp              # setup(): safe pin states first, then the scheduler
│   ├── app/
│   │   ├── app_state.cpp/.h  # BOOT → WARMUP → RUN → LOW_BATT → SLEEP state machine
│   │   └── scheduler.cpp/.h  # cooperative tasks, timing, load staggering
│   ├── power/
│   │   ├── battery.cpp/.h    # VBAT_ADC read, calibration, current correction, USB heuristic
│   │   └── load_manager.cpp/.h # grants "peak tokens" (Wi-Fi TX, LED white, buzzer, PMS start)
│   ├── sensors/
│   │   ├── pms5003.cpp/.h    # frame parser, checksum, SET control, sleep/wake
│   │   ├── mics5524.cpp/.h   # heater control, warm-up timer, averaged ADC
│   │   └── bme680.cpp/.h     # BSEC2/BME68x wrapper, temperature offset
│   ├── ui/
│   │   ├── display.cpp/.h    # U8g2 SSD1309 pages, QR code page
│   │   ├── led.cpp/.h        # SK6812 status colours, brightness cap
│   │   ├── buzzer.cpp/.h     # alarm patterns, mute
│   │   └── button.cpp/.h     # debounce, short/long press
│   ├── air/
│   │   └── air_quality.cpp/.h # thresholds → level (good/moderate/poor), mould-risk from RH/T
│   ├── net/
│   │   ├── wifi.cpp/.h       # provisioning, reconnect back-off
│   │   └── login_qr.cpp/.h   # builds the URL/token shown as a QR code
│   └── sys/
│       ├── watchdog.cpp/.h   # task WDT; reboot counter in RTC memory
│       ├── storage.cpp/.h    # NVS: calibration, settings; writes gated by battery
│       └── log.cpp/.h        # USB-CDC logging only
└── test/                     # unit tests for the parsers and the state machine (native env)
```

## 4. Key behaviours

### 4.1 Boot (first 10 ms of `setup()`)

1. Drive every 5V-domain output to a known level:
   - LED_CTRL low;
   - MICS_HEAT_OFF high (heater off);
   - BUZ low;
   - PMS_SET low (PMS asleep).
2. Read VBAT_ADC. If it is below about 0.5 V, the board is off and the XIAO is on its own USB (power state S7). Then keep TX, PMS_SET, LED_CTRL and MICS_HEAT_OFF in their back-feed-safe state (BF2–BF4) and do not start the sensors.
3. Wait about 1 s, then start Wi-Fi. This staggers the PMS start and the TX peak.

### 4.2 Load manager (stress reduction for F1, the boost and the LDO; H6)

- Peak loads ask for a "token":
  - Wi-Fi TX window;
  - LED at more than 30 % brightness;
  - buzzer;
  - PMS wake.
- At most two peak loads run at once.
- The LED brightness is capped (for example 40 %) on battery.
- **This is not protection.** F1 and the PCM remain the protection.

### 4.3 Battery estimate (H16)

- Cell estimate: V_cell ≈ V_BAT_ADC × 2 × k_cal + I_est × 0.177 Ω (B2) or 0.330 Ω (v1.4).
  - I_est comes from the active loads (C1 table).
  - k_cal comes from a single calibration against a meter.
- **USB heuristic:** a reading above about 4.25 V and steady means USB is present (BQ24074 VO(REG) 4.3–4.5 V). This is an ASSUME heuristic and is displayed as "charging / external power".
- **Thresholds** (configurable; the pack's own PCM values are UNKNOWN):

| Estimated cell | Action |
|---|---|
| 3.50 V | Low-battery icon |
| 3.40 V | Warn; dim the LED and display; disable the buzzer except alarms |
| 3.30 V | Save state; PMS sleep; heater off; Wi-Fi off; show "Charge me"; deep sleep with a 10-minute wake check |

- Hysteresis: 0.1 V.
- The device still draws standby current (5V loads in standby, LDO Iq, boost Iq). The user must switch it off or charge it. **The PCM is the final over-discharge protection.**

### 4.4 Sensors

- **PMS5003:**
  - wake, then discard 30 s of data (DS stabilisation);
  - average;
  - sleep in duty-cycled mode (for example 1 min on per 5 min, configurable).
- **MiCS5524:**
  - the heater stays on in RUN;
  - readings are invalid during warm-up (duration UNKNOWN; start with 3 min, configurable);
  - report a relative trend, not ppm, unless calibrated.
- **BME680:**
  - BSEC2 for IAQ if its licence suits;
  - mould/mildew risk from RH and T (for example RH > 70 % for many hours = elevated risk, configurable).
  - The rule is a heuristic. It is not a measurement of mould.

### 4.5 Watchdog

- Task WDT on the main loop, 5 s.
- Reboot counter in RTC memory. After 3 reboots inside 5 minutes, go to a safe mode: sensors off, display error, Wi-Fi off.

### 4.6 Storage

- NVS writes happen only when the estimated cell is above 3.4 V or USB is present, and at most once a minute.

## 5. Implementation order

1. `board_pins.h`, safe boot states, USB-CDC log. Verify that every pin toggles, on the bench with the teacher, using a current-limited bench supply.
2. VBAT_ADC read and calibration; board-off detection.
3. Display, button, LED (low brightness), buzzer.
4. PMS5003 parser and SET control.
5. BME680.
6. MiCS heater control and ADC averaging.
7. Load manager and the app state machine (WARMUP / RUN / LOW_BATT / SLEEP).
8. Wi-Fi, QR login page.
9. Watchdog, safe mode, NVS settings.
10. Unit tests for the parsers, thresholds and state machine (PlatformIO native).

## 6. What firmware must not be used for

- It must not be the only response to over-voltage: the LDO and the boost OVP are the hardware bounds.
- It must not be the only response to over-discharge, over-charge or over-temperature: the PCM and the charger are.
- It must not test faults on the battery.
