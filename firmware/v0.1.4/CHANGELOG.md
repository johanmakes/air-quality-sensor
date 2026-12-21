# Changelog
## v0.1.4 docs update (Dec 15, 2026) - safe test plan, code and .bin unchanged
- BRING-UP-TEST stage 4: removed the match smoke, rubbing alcohol and lighter gas tests. New tests: side-by-side with a reference PM2.5 monitor, salt-jar humidity test (~75 % RH, mold WATCH/HIGH), USB-C voltage meter (>= 4.9 V). Gas/smoke alarm path checked with Test alarm + PC tests only.
- THRESHOLDS: gas and smoke-jump rules marked as untested guesses.
## v0.1.4 (Dec 15, 2026) - alarm beep check
- Checked the "alarm could miss beeps" bug that was fixed in the old aqs.ino draft on the PC (rc8 copy). That bug came from the draft's 2 s loop testing a 1 s clock window. v0.1.x never had it: alarm bursts are triggered by events (alarm start, then every 30 s) and timed by buzzerLoop().
- Found and fixed a different small beep bug: a tap's 20 ms click (or the self-check chirp) replaced an alarm or Test-alarm burst that was playing, cutting the 3 beeps short. buzzerChirp() now does nothing while a pattern is playing.
- The aqs.ino drafts on the PC (rc7 and rc8 folders) are NOT the firmware. The only current firmware is this one.
## v0.1.3 (Dec 15, 2026) - compared with the owner's old aqs.ino draft
- Took one idea from the old draft: if the BME68x does not answer at 0x77, also try 0x76 (the module's own address jumper could override the PCB pull-up). Self-check shows CHECK instead of FAIL in that case, and everything keeps working.
- Nothing else from the draft was needed: v0.1.x already covers all its features (PMS parser with better resync, MiCS averaging x2, IPS invert, PM2.5 alarm) and adds BSEC2 IAQ, touch, Wi-Fi, OTA, mold risk and self-check. The draft also turned the gas heater on before anything else and used Arduino_GFX + Adafruit_BME680 instead of LovyanGFX + BSEC2.
## v0.1.2 (Dec 14, 2026) - board rc8
- Targets PCB v3.0-rc8 (rc7 + C20 100 nF at the eFuse input). No pin or code-logic changes: only the board name and version strings.
- Screen orientation stays configurable (LCD_ROTATION etc. in config.h) until the updated case decides which way up the screen sits.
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
