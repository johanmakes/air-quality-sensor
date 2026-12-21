# AQS air quality sensor - firmware v0.1.4

For the Seeed XIAO ESP32-S3 on carrier PCB **v3.0-rc8** (same pins as rc6/rc7). Status: **compiles with 0 warnings in our code; the logic tests pass on a PC (38/38). Nothing has run on real hardware yet.**

## What it does
- **Dust and smoke:** PMS5003, PM1/PM2.5/PM10, US AQI (EPA 2024 table), and a fast-rise (possible smoke) alarm, which hasn't been tested with smoke.
- **Chemical fumes (VOC):** BME680/BME688 with Bosch BSEC2, giving IAQ 0-500, estimated CO2 and estimated VOC.
- **Gas:** MiCS5524 compared with the room's learned clean-air level. The maker says it reacts to gases such as CO, methane and alcohol vapour, but it gives no ppm, can't tell gases apart, and hasn't been tested with real gas.
- **Temperature, humidity and pressure,** plus a **mold risk indicator** (LOW/WATCH/HIGH) based on how many hours in the last 24 were damp. It estimates conditions and cannot see mold.
- **3.5" touchscreen,** with tabs Home | Details | Mold | Settings. There are no physical buttons.
- **Buzzer alarm** for BAD/DANGER. You can mute it for 1 hour by tapping the big card, or turn the sound off in Settings. Muting only silences the sound: a red ALARM banner stays on every page. Settings also has a **Test alarm** button.
- **Important:** this is an educational air-quality monitor. It is **not** a certified smoke alarm or CO detector and does not replace them.
- **Boot self-check:** colour bars, I2C scan (expects 0x38 touch and 0x77 BME), each sensor, a beep, and the reason for the last restart (a BROWNOUT means the supply dipped).
- **Wi-Fi without the internet:** the sensor makes its own hotspot `AirSensor-XXXX`. On first boot the screen shows a **QR code**. Scan it and the phone joins and opens the page, and the QR then goes away. You can show it again from Settings.
- **Web page (the "app"):** live readings, a 24-hour graph, and **CSV download** for the poster graphs. Settings (home Wi-Fi, temperature correction, sound) and firmware update need user `admin` and the **PIN** shown on the screen.
- **Updates over Wi-Fi only (OTA)**, using either PlatformIO or the `/update` page.

## Files
- `src/` holds the code. Start with `main.cpp` and look in `config.h` for every pin and threshold.
- `docs/HOW-TO-FLASH.md` covers the first flash and later updates.
- `docs/BRING-UP-TEST.md` is the step-by-step test plan for when the boards arrive.
- `docs/FLOWCHART.md` and `FLOWCHART.png` are the program flowchart.
- `docs/THRESHOLDS.md` lists the alarm levels and their sources.
- `docs/ATTRIBUTION.md` documents AI use and the libraries.
- `test/host_test_air_logic.cpp` holds the PC tests, run with `bash tools/run_host_tests.sh`.
- `prebuilt/` contains ready-made `.bin` files, so you don't need to compile anything.
