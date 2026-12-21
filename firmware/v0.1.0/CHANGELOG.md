# Changelog
## v0.1.0 (Dec 14, 2026) - first complete draft
- Targets PCB v3.0-rc7 (copper and pins identical to rc6).
- Sensors: PMS5003 (UART1, frame and checksum parser), BME680/688 (BSEC2, config chosen automatically, calibration saved every 6 h), MiCS5524 (32x averaged ADC, x2 divider, heater on GPIO4 LOW, learned baseline).
- Screen: ST7796S with LovyanGFX, SWRESET at start-up, PSRAM sprite. FT6336U touch polled over the shared I2C bus at 100 kHz.
- Logic: EPA 2024 PM2.5 AQI, BSEC IAQ, gas ratio, overall = worst, mold risk from damp/wet hours, 72 h history.
- Alarm: buzzer bursts, 1 h mute, sound on/off (software only).
- Boot self-check, which includes the brownout/restart reason.
- Wi-Fi: hotspot with a random password, one-time QR login, captive portal, optional home Wi-Fi, mDNS, web page + JSON API + CSV, PIN-protected settings, OTA (web upload + PlatformIO espota), and a 60 s watchdog.
