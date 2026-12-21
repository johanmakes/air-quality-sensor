# Changelog
## v0.1.1 (Dec 14, 2026) - after a design review of v0.1.0
- Mute now only silences the sound. A red ALARM banner shows on every page while an alarm is active, including when muted ("sound muted").
- New **Test alarm** button in Settings: 3 beeps plus an ALARM TEST banner, even while muted. Settings is now a 3x3 grid of buttons.
- The MiCS clean-air baseline is saved to flash every 6 h, only while the air is clean (ratio < 1.2) and only if it changed by more than 2 %. It's checked to be 100-4900 mV before use, so a reboot in polluted air no longer hides a gas alarm.
- I2C timeout set to 50 ms (Wire.setTimeOut), so a stuck device can't hang the loop.
- Wording: "Mold risk indicator (estimate)". The web page now says the device is not a certified smoke/CO alarm.
- History stays RAM-only .
- A real alarm always takes priority over the Test alarm banner .
- Review verdict: v0.1.1 = hardware bring-up candidate, feature freeze. Compiled and host-tested only, NOT hardware-validated.
## v0.1.0 (Dec 14, 2026) - first complete draft
- Targets PCB v3.0-rc7 (copper and pins identical to rc6).
- Sensors: PMS5003 (UART1, frame and checksum parser), BME680/688 (BSEC2, config chosen automatically, calibration saved every 6 h), MiCS5524 (32x averaged ADC, x2 divider, heater on GPIO4 LOW, learned baseline).
- Screen: ST7796S with LovyanGFX, SWRESET at start-up, PSRAM sprite. FT6336U touch polled over the shared I2C bus at 100 kHz.
- Logic: EPA 2024 PM2.5 AQI, BSEC IAQ, gas ratio, overall = worst, mold risk from damp/wet hours, 72 h history.
- Alarm: buzzer bursts, 1 h mute, sound on/off (software only).
- Boot self-check, which includes the brownout/restart reason.
- Wi-Fi: hotspot with a random password, one-time QR login, captive portal, optional home Wi-Fi, mDNS, web page + JSON API + CSV, PIN-protected settings, OTA (web upload + PlatformIO espota), and a 60 s watchdog.
