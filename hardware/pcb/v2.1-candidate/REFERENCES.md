# REFERENCES — AQS v2.1 candidate

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

**How sources were read:**
- web fetch in the container;
- *browser* means viewed in a web browser;
- 3rd-party means a non-manufacturer copy.

The earlier registers stay valid for what they cite:
- the v1.4 review notes;
- the v2.0 proposal notes.

## Sources

| # | Source, revision, link | Sections used | Claims supported |
|---|---|---|---|
| S1 | **TI TPS61033 / TPS610333, SLVSGI6D, Oct 2022, rev. Sep 2023.** https://www.ti.com/product/TPS610333 · PDF https://www.ti.com/lit/gpn/tps61033 | §6 pin table, §7.1, §7.3, §7.4, §7.5, §8.3.2–8.3.9, §8.4.2, Fig 9-6 | VOUT 4.93/5.00/5.07 V (FB = VIN, VIN < VOUT, PWM); fSW 2.0/2.4/2.8 MHz (VIN 3.6 V); valley ILIM 1.55/1.85/2.25 A (VIN 3.6 V, VOUT 5 V); OVP 5.5/5.75/6.0 V, 0.11 V hysteresis, no response time; pre-charge 330 mA typ (VOUT < 0.4 V); max pre-charge 800/1100 mA (table) vs "900 mA typical" (§8.3.2 text); MODE 1 MΩ pull-down; PG may float or go to GND (§8.3.6); RθJA 117.5 / 65.8 °C/W (§7.4, second column measured on the TI EVM); TSD 170 °C typ; effective L 0.33–1.3 µH; COUT effective 4–1000 µF (≤ 1 A); VOUT abs max 7 V; load transient is a plot only |
| S1a | **LCSC TPS610333DRLR, C22382287.** https://lcsc.com/product-detail/DC-DC-Converters_Texas-Instruments-TPS610333DRLR_C22382287.html | product page | Part exists in the LCSC catalogue. Stock 281 shown on a page cached 25 Nov 2026: **re-check** |
| S1b | **Digi-Key TPS610333DRLR 22106777** | product page (search result) | Package SOT-583, fixed 5 V |
| S2 | **TI TPS61023, SLVSF14B** (v1.4 part) | earlier register | No maximum current limit (the reason for CH-01) |
| S3 | **TI TPS25947, SLVSFC9C** | earlier register | tOVLO 1.2 µs typ only |
| S4 | **TI TPS25200, SLVSCJ0F** | earlier register | Clamp 5.25/5.4/5.55 V; 0.6 µs "for reference only" |
| S5 | **TI LP38692, SNVS322M.** https://www.ti.com/product/LP38692 | electrical characteristics, dropout, capacitor section | ±5 % only for VIN ≥ VOUT + 1 V; dropout 100 mV max at 0.1 A, 800 mV max at 1 A; transient plots only; COUT ≥ 1 µF, ESR window; RθJA 68.5 °C/W |
| S6 | **ADI LTC4365, Rev B.** https://www.analog.com/en/products/ltc4365.html (*browser*) | electrical characteristics | VOV ref 492.5/500/507.5 mV; tFAULT 1 typ / 2 µs max **at VIN = VOUT = 12 V**; gate fast turn-off 2/4 µs |
| S7 | **TI BQ24074, SLUS810N.** https://www.ti.com/product/BQ24074 | electrical characteristics; TS; timers; SC protection | KISET 797/890/975; KILIM 1500/1610/1720, RILIM min 1.1 kΩ; TJ(REG) 125 °C; VO(SC2) and 250 µs deglitch; TS thresholds (VHOT used to estimate about 47–55 °C with a 10 k NTC) |
| S8 | **Adafruit BQ24074 breakout Eagle schematic,** `adafruit/Adafruit-BQ24074-PCB`, master | full sheet | BATT JST pinout; R1 ILIM 1 k; ISET 1 k via the 1A jumper; TMR to GND; TS via THERM jumper to 10 k; EN1/EN2 jumpers; D2 SK34A |
| S9 | **Adafruit product 4755 page / guide** | jumpers | 0.5 A charge option; intended pack connection |
| S10 | **Opsco SK6812-012, Version B/1, 11 Aug 2025,** LCSC C5378720 datasheet (datasheet.lcsc.com) | pin table, drawing, recommended land, limits | Pins 1 GND, 2 DIN, 3 VDD, 4 DOUT; land 1.8 × 1.2 mm; VDD 3.7–5.5 V (abs); 12 mA/channel |
| S11 | **Littelfuse 251/253 PICO II, rev 09/26/24** | ratings, time-current | 0251002: 47.3 mΩ cold; melting I²t 0.405 A²s; 200 % ≤ 1 s; 400 % ≤ 30 ms; 1000 % ≤ 4 ms. Interrupting rating: **re-read before release** |
| S12 | **Plantower PMS5003 manual V2.3** (3rd-party) | electrical | 4.5/5.0/5.5 V; ≤ 100 mA |
| S13 | **Espressif ESP32-S3 Series Datasheet v2.2** | Tbl 5-2, 5-7 | VDD 3.0–3.6 V; TX 340 mA peak |
| S14 | **Seeed XIAO ESP32-S3** wiki and schematic | power section | 5V pin = VBUS path; SGM6029 regulator |
| S15 | **TI SN74AHCT125, SCLS264R** | electrical | VCC 4.5–5.5 V, 7 V abs; ΔICC; **no Ioff row** |
| S16 | **PKCELL LP-803860 specification** (Adafruit 2011), via Mouser | ratings | 1C continuous; charge 0–45 °C; PCM part numbers (no thresholds) |
| S17 | **Coilcraft XEL4020, doc 1302-1** | XEL4020-102 | 1.0 µH ±20 %; Isat 9.0 A typ; DCR 14.6 mΩ max |
| S18 | **PUI Audio AI-1223-TWT-5V-2-R product page** (puiaudio.com; the PDF was blocked, 403) | specs table | ≤ 30 mA at 5 V |
| S19 | **Samsung CL21A106KAYNNNE / CL31A226KAHNNNE** (LCSC C15850 / C12891) | catalogue | 10 µF 0805 25 V X5R / 22 µF 1206 25 V X5R. DC-bias curves **not read** (ASSUME derating) |
| S20 | **Bosch BME680 datasheet BST-BME680-DS001** | electrical | Heater current |
| S21 | **TI BQ24072/3/4/5/9, SLUS810K (Mar 2015)**, read from a public mirror of rev K (current TI rev N not re-read) | Electrical characteristics, power path | VDO(BAT-OUT) 50 typ / 100 max mV at IOUT 1 A, VIN 0 V, VBAT > 3 V, TJ 0–125 °C; no MIN |
| S22 | **NKK "Series CW Miniature Power Rockers"** (Farnell datasheet 1784498) | general specifications | Contact resistance 20 mΩ max (initial/after life not stated); 4 A @ 30 V DC resistive |
| S23 | **Espressif ESP32-S3-PICO-1 Series Datasheet v1.1 (2024-01-29)**, same ESP32-S3 die (current ESP32-S3 chip datasheet not re-read); also ESP32-S3 Series Datasheet v0.6.1 (2021) Table 17 | Tables 3-5 and 3-6 | DNL ±4 LSB, INL ±8 LSB (25 °C, Wi-Fi off, 100 nF); total error ATTEN3 (0–2900 mV) ±50 mV; ATTEN0–2 ±5/±6/±10 mV |
| S24 | **ESP-IDF ADC docs (ESP32-S3)**, oneshot/calibration pages | attenuation, calibration | ATTEN DB_12 range 0–3100 mV; reference 1000–1200 mV between chips; curve-fitting eFuse calibration; ADC2 shared with Wi-Fi; 100 nF bypass + multisampling suggested |
| S25 | **Espressif ESP32-S3 Series Datasheet v2.2** (documentation.espressif.com) | Tables 5-5, 5-6 | INL ±8 / DNL ±4 LSB (100 nF, DC, 25 °C, Wi-Fi off); total error after HW+SW calibration ATTEN0–3 ±5/±6/±10/±50 mV (0–850/1100/1600/2900 mV) |
| S26 | **Waveshare wikis: 2.42inch OLED Module; 0.96inch OLED Module (FAQ currents); 1.3inch OLED (B) product page** | specs, FAQ | 2.42 in ~196 mA full on; 1.51 in ~171 mA; 1.3 in ~29 mA; 0.96 in ~25 mA (all at 3.3 V, "about"); 1.3 (B) SH1106, 40.5 × 37.5 mm, SPI/I²C |
| S27 | **Adafruit product 938** (1.3" 128×64 OLED) | description, technical details | SSD1306; 3.3 V regulator + level shifting; I²C default; "~40 mA on average" / "~25 mA"; PCB 35.6 × 33 mm |
| S28 | **Adafruit Eagle design files** for #938, `Adafruit 1.3in 128x64 OLED STEMMA QT.sch/.brd`, github.com/adafruit/Adafruit-1.3inch-128x64-Mono-OLED-PCB (CC BY-SA) | schematic nets, board outline, holes, header, panel package | AP2112K-3.3, APX803, BSS138 shifters, 10 k pull-ups, BS1/SA0 straps; PCB 35.56 × 33.02 mm; holes 2.5 mm at 30.48 × 27.94; JP2 8 pins; active 29.4 × 14.7 mm (tDocu) |
| S32 | **Diodes AP22815/AP22615 DS41022 Rev 7-2** | electrical characteristics | VIN 3.0–5.5 V; OVP rising 5.5/5.7/5.9 V; tOVP 1 µs typ only (IOUT 0.5 A, CL 1 µF); RDS(on) 40/50 mΩ; table at 25 °C |
| S33 | **Kinetic KTS1681A Rev 04d (Dec 2018)** | electrical characteristics | VIN 2.3–28 V; OVLO 5.68/5.95/6.18 V, adjustable 4–22 V; tOFF_RES 100 ns (single value, "typ"); RON 28/38 mΩ |
| S34 | **Adafruit product 2011** (Lithium Ion Battery 3.7 V 2000 mAh) | description | "do not have thermistors built-in"; 2-pin JST-PH; PCM cuts at 3.0 V |
| S35 | **Adafruit `Adafruit-BQ24074-PCB` / `Adafruit_BQ24074.sch`** (root, master, Eagle 9.6.2; read as XML 9 Dec; `REV_B` folder not read) | net list | TS–THERM jumper–R10 10 k–GND; TS on JP3.9; TMR to GND; /CE R8 10 k to GND, on JP3.7; BATT JST 1 GND, 2 VLIPO |
| S36 | **TI SLUS810N §8.5 Battery-Pack NTC Monitor, §9.3.6** | TS | ITS 72/75/78 µA; VHOT 270/300/330 mV; VCOLD 2000/2100/2200 mV; tDGL 50 ms typ; 10 k to VSS keeps TS valid (monitoring off); nominal 0/50 °C with a 10 k NTC |

## Not obtained (UNKNOWN)

- **TPS610333:**
  - behaviour with FB open;
  - valley ILIM at VIN 3.0 V;
  - OVP response time;
  - Fig 9-12 layout (not viewed);
  - DRL land drawing compared with KiCad SOT-583-8.
- **LTC4365:** timing at 5 V.
- **Battery pack:**
  - R5402N101KD code-101 thresholds and delays;
  - SME8205 datasheet.
- **Littelfuse 251:**
  - clearing I²t;
  - pulse and temperature derating.
- **BQ24074:**
  - BAT-FET resistance (not recorded);
  - module OUT capacitance.
- **Loads and other parts:**
  - OLED module current;
  - PMS5003 in-rush;
  - SGM6029 efficiency;
  - AHCT125 Ioff.
- **Purchasing:** all prices and stock (none re-checked in this pass, except the LCSC page cache noted at S1a).
