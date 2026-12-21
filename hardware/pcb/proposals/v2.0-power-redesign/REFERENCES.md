# References: AQS v2.0 power redesign proposal

Date: 9 Dec 2026.

## How the sources were read

| Note | Meaning |
|---|---|
| (none) | Read through the web-fetch tool |
| *browser* | Viewed in a browser on the student's computer |
| 3rd-party | A non-manufacturer copy |

The earlier source list is in `pcb/reviews/v1.4-engineering-resolution/REFERENCES.md` and remains valid. Sources added in this review are marked **new**.

## Sources

| # | Source | Used for |
|---|---|---|
| S1 | **TI TPS61023, SLVSF14B.** https://www.ti.com/product/TPS61023, document viewer sections as listed in the earlier REFERENCES (*browser*) | VFB 580/595/610 mV; OVP 5.5/5.7/6.0 V; VOUT/SW abs max 7 V; recommended VOUT 2.2–5.5 V; L 0.37–2.9 µH; COUT 4–1000 µF effective; pre-charge 200–350 mA; soft start 700 µs typ; RθJA 142.7 °C/W; Fig 10-1 layout |
| S2 | **TI TPS25947xx (TPS259470), SLVSFC9C.** https://www.ti.com/product/TPS25947 (*browser*) | OVLO 1.183/1.20/1.223 V; tOVLO 1.2 µs typ; RON ≤ 45 mΩ; IQ 428/610 µA; RILM = 3334/ILIM; RPW0010A land |
| S3 | **TI TPS25200, SLVSCJ0F** (**new**). https://www.ti.com/product/TPS25200 | Clamp 5.25/5.4/5.55 V; OVLO > 7.6 V; 0.6 µs "for reference only" |
| S4 | **ADI LTC4365, Rev B** (**new**). https://www.analog.com/en/products/ltc4365.html (*browser*, PDF page screenshot) | VOV 492.5/500/507.5 mV; tFAULT 1 typ / 2 µs max (12 V, 50 mV overdrive); tGATE(FAST) 2/4 µs |
| S5 | **TI LP38692, SNVS322M** (**new**). https://www.ti.com/product/LP38692 | VIN 2.7–10 V, abs 12 V; ±2.5 % at 25 °C, ±5 % from −40 to 125 °C (VIN ≥ VOUT + 1 V); dropout 45/100 mV at 0.1 A, 450/800 mV at 1 A; Iq 55/100 µA; COUT ≥ 1 µF ceramic, ESR 5–500 mΩ; TSD 160 °C; RθJA 68.5 °C/W; LCSC C28191 |
| S6 | **Adafruit BQ24074 breakout Eagle schematic** (**new**). `Adafruit_BQ24074.sch`, master branch, from Adafruit's GitHub PCB repository for product 4755 (raw.githubusercontent.com) | BATT JST pin 1 GND / pin 2 VLIPO; ILIM R1 1k; ISET via 1A jumper to R9 1k; TMR to GND; TS via THERM jumper to R10 10k; ITERM R2 10k; CE low via R8; EN1/EN2 jumpers SJ1/SJ2; D2 SK34A |
| S7 | **TI BQ24074, SLUS810N** (**new**). https://www.ti.com/product/BQ24074 | KISET 797/890/975; KILIM 1500/1610/1720; VO(REG) 4.3/4.4/4.5 V; TJ(REG) 125 °C; VO(SC2) 200–300 mV, 250 µs deglitch; TS window; VBAT(REG) 4.16–4.23 V |
| S8 | **Opsco SK6812-012, Version B/1, 11 Aug 2025** (**new**). LCSC C5378720 datasheet (datasheet.lcsc.com, *browser*) | Pin table 1 GND, 2 DIN, 3 VDD, 4 DOUT; top-view corners; 12 mA per channel; VDD 3.7–5.5 V; −40 to +80 °C |
| S9 | **AOS AO3401A, Rev 3.1.** https://www.aosmd.com/sites/default/files/res/datasheets/AO3401A.pdf | Rds; Fig 9 SOA; Fig 10 single-pulse power (read by eye) |
| S10 | **Littelfuse 251/253, rev 09/26/24** (3rd-party-hosted manufacturer PDF; link in the earlier REFERENCES) | 0.0473 Ω; melting I²t 0.405 A²s; opening times |
| S11 | **Espressif ESP32-S3 Series Datasheet v2.2.** https://www.espressif.com/en/support/documents/technical-documents | Table 5-2 VDD 3.0/3.3/3.6 V; Table 5-7 TX 340 mA peak; ADC1/ADC2; strapping pins |
| S12 | **Plantower PMS5003 manual V2.3** (3rd-party copy) | 4.5/5.0/5.5 V; ≤ 100 mA; standby ≤ 200 µA; 30 s stabilisation |
| S13 | **Adafruit product 3199, MiCS5524 breakout.** https://www.adafruit.com/product/3199 | Heater 25–35 mA |
| S14 | **Bosch BME680 datasheet** | Heater current |
| S15 | **Seeed XIAO ESP32-S3** wiki and schematic v1.4 (links in the earlier REFERENCES) | 5V pin = VBUS; diode advice; 3V3 700 mA |
| S16 | **TI SN74AHCT125, SCLS264R.** https://www.ti.com/product/SN74AHCT125 | ICC, ΔICC; VCC 4.5–5.5 V; no Ioff specification |
| S17 | **JST PH series catalogue.** https://www.jst-mfg.com | 2 A (AWG 24) |
| S18 | **PKCELL LP-803860 specification** (Adafruit 2011). https://www.mouser.com/datasheet/2/737/LiIon2000mAh37V-932768.pdf | 1C continuous; charge 0–45 °C; PCM part numbers |
| S19 | **Coilcraft XEL4020.** https://www.coilcraft.com | XEL4020-102 Isat 9.0 A typ |

## Not obtained (UNKNOWN in the documents)

- **Batteries and protection:**
  - R5402N code-101 values; SME8205 datasheet.
  - LP38692 guaranteed transient behaviour and pin table (not recorded).
  - TPS61023 minimum or maximum current limit.
  - Littelfuse clearing I²t and re-rating.
  - #4755 EN1/EN2 jumper defaults and module quiescent current.
- **Loads and other parts:**
  - PUI buzzer sheet, OLED panel current, PMS in-rush.
  - SK6812 pad dimensions.
  - MiCS SGX sheet (warm-up).
- **Purchasing:** all prices and stock.
