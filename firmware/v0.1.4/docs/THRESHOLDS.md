# Thresholds and where they come from

All values live in `src/config.h`. "GUESS" items must be checked during testing.

| What | Value | Source / reason |
|---|---|---|
| PM2.5 Good / Moderate / Sensitive / Unhealthy / Very unhealthy | <=9.0 / 35.4 / 55.4 / 125.4 / 225.4 ug/m3 | US EPA AQI table, updated Feb 2024 (EPA fact sheet "PM NAAQS Air Quality Index", https://www.epa.gov/system/files/documents/2024-02/pm-naaqs-air-quality-index-fact-sheet.pdf). Device uses a ~1-minute average, not the official 24-hour average, so its "AQI" is an instant estimate. |
| Alarm for dust/smoke | PM2.5 >= 55.5 (Unhealthy) or a jump of 30 ug/m3 within 2 min | Unhealthy for everyone per EPA; the jump rule is our own GUESS (not tested with smoke); checked against a reference PM monitor only. |
| IAQ (Bosch) | <=100 good, <=150 moderate, <=250 poor, <=350 bad (alarm), >350 danger | Bosch BSEC IAQ scale (0-500). IAQ is relative to the room's own history; it is not a measured concentration. |
| Gas (MiCS5524) | ratio >=1.5 watch, >=2.5 alarm, >=4 danger | GUESS. The MiCS5524 gives no gas identity or ppm. Not tested with real gas (no gas, solvent or alcohol tests for safety). The alarm path is checked with Test alarm and the PC tests. Thresholds stay guesses until compared with a reference instrument. |
| Mold risk indicator | WATCH: >=3 h at RH>=70 % in 24 h, or RH now >=65 %. HIGH: >=12 h at RH>=70 % or >=6 h at RH>=80 % in 24 h. Only counted at 10-35 C | EPA: keep indoor humidity below 60 %, ideally 30-50 % (EPA mold course, https://www.epa.gov/mold/mold-course-chapter-2). The 70/80 % hour counts are our simplified model of "sustained dampness" (building-science sources describe mold growth when surfaces stay near 80 % RH). An ESTIMATE of conditions, not a mold detector. |
| Temperature offset | 2.0 C subtracted | GUESS: the BME680 is warmed by the electronics. Measure against a normal thermometer after 1 hour and set it on the web Settings page. |
| Wi-Fi transmit power | 11 dBm | Lower current peaks on the USB-C supply (open risk USB-CC / X3). |
