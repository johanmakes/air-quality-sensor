# Libraries and data sources


## Libraries used
| Library | Version | Author | Licence |
|---|---|---|---|
| ESP32 Arduino core (via pioarduino platform 55.03.313) | 3.3.13 | Espressif Systems | LGPL-2.1 / Apache-2.0 |
| LovyanGFX | 1.3.1 | lovyan03 | FreeBSD (BSD-2) |
| Bosch BSEC2 | 1.9.2610 | Bosch Sensortec | Arduino wrapper BSD-3-Clause; the pre-compiled BSEC binary is under Bosch's "License Terms and Conditions ... BME688 Software (BSEC 2.x)" (link in the library LICENSE). Read it before publishing firmware files publicly. |
| Bosch BME68x Sensor library | 1.3.40408 | Bosch Sensortec | Copyright Bosch Sensortec 2021 (see library LICENSE) |

## Data sources cited in the code
- Plantower PMS5003 datasheet v2.3 (frame format, 30 s warm-up).
- US EPA 2024 PM2.5 AQI breakpoints; EPA mold guidance (humidity below 60 %).
- Bosch BSEC2 documentation (IAQ scale, accuracy 0-3).
