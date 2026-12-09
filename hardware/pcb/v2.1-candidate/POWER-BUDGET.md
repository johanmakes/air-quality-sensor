# POWER BUDGET — AQS v2.1

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

All values are estimates. The script is `calc/aqs_v21_calc.py` and its output is `calc/calc-output-v2.1.txt`. No current has been measured.

## 1. Loads

| Rail | Load | Typical | Peak | Label | Source / gap |
|---|---|---|---|---|---|
| 3V3 | ESP32-S3 Wi-Fi connected idle | 100 mA | — | MFR | Seeed wiki; supply voltage not stated |
| 3V3 | ESP32-S3 TX 802.11b 21 dBm | — | 340 mA | DS | Espressif v2.2 Tbl 5-7 |
| 3V3 | XIAO overhead | 10 mA | 20 mA | ASSUME | — |
| 3V3 | OLED SSD1309 2.42 in | 20 mA | 60 mA (M2) / **196 mA (M2b)** | ASSUME / MFR | Our generic module is unidentified. Waveshare's 2.42 in SSD1309 module wiki gives **about 196 mA full-on at 3.3 V** (MFR), so the old 20–60 mA guess was probably far too low. |
| 3V3 | BME680 + heater | 1 mA | 18 mA | DS | Bosch |
| 3V3 | Pull-ups, button | 0.5 mA | 2 mA | CALC | CAD values |
| 5V | PMS5003 active | 100 mA | 100 mA | DS | ≤ 100 mA |
| 5V | PMS5003 fan start | 0 | +100 mA | ASSUME | **In-rush not published: UNKNOWN** |
| 5V | MiCS5524 heater | 35 mA | 35 mA | MFR | Adafruit 25–35 mA |
| 5V | SK6812 | 5 mA | 37 mA | DS | 12 mA/channel (Opsco), IC current ASSUME |
| 5V | Buzzer AI-1223-TWT-5V | 0 | 30 mA | MFR | PUI product page (max). Datasheet PDF blocked (403). |
| 5V | SN74AHCT125 | 1.5 mA | 3 mA | DS | ΔICC with 3.3 V inputs |

The 3V3 total is 132 mA typical and 440 mA peak, or **576 mA with the OLED full-on** (M2b).

**XIAO regulator limit — UNVERIFIED:** the SGM6029 is rated 1 A for its A/B/C variants but 0.6 A for D/E (DS Rev A.1). Which variant Seeed fits is UNKNOWN, so the 576 mA M2b peak may be 96 % of a 0.6 A part. The XIAO draws this through D1 (0.30–0.45 V), its internal diode (0.6 V ASSUME) and the SGM6029 (η 0.85–0.88 ASSUME).

## 2. Modes (5V rail, CALC)

| Mode | Definition | 5V current | v2.0 value |
|---|---|---|---|
| M1 | All on, continuous | **264 mA** | 266 mA |
| M2 | TX + LED white + buzzer + PMS start | **745 mA** | 749 mA |
| **M2b** | M2 with OLED all pixels on (196 mA) | **881 mA** | — (new) |
| M3 | M2 without fan start | **645 mA** | 649 mA |
| M4 | PMS sleep, Wi-Fi off, OLED dim | **89 mA** | 88 mA |

The changes from v2.0 are small:
- The XIAO input current is computed at 4.93 V (the U4 DS minimum) instead of 4.85 V.
- M4 was re-derived.

## 3. Converter and battery

| Item | Value | Label |
|---|---|---|
| U4 output | 4.93–5.07 V | DS |
| U4 efficiency | 0.85–0.92 | ASSUME (DS curves typical) |
| Path resistance, pack to U4 (excluding the cell) | about 237 mΩ | mostly ASSUME (F1 47.3 mΩ DS) |
| U4 VIN | the **BAT node** = cell − I × 0.237 Ω (path drop) | CALC (corrected 9 Dec; the first issue wrongly used the cell voltage) |

**Battery current (CALC):**

| Mode | 3.0 V cell | 3.7 V cell |
|---|---|---|
| M1 | 0.50–0.55 A | 0.40–0.44 A |
| M2 | 1.56–1.71 A | 1.20–1.31 A |
| M3 | 1.32–1.45 A | 1.03–1.12 A |
| M4 | 0.17–0.18 A | 0.13–0.14 A |

| M2b | **1.91–2.10 A** | 1.45–1.58 A |

**Pack limit:** 1C = 2.0 A continuous (MFR, PKCELL). M2 at 3.0 V uses 78–86 % of it; **M2b at 3.0 V reaches 96–105 %**. F1 sees 140 % of its 75 %-derated rating during an M2b burst.

**Finding (new): with a full-white OLED, the worst-case peak is at the limit of the boost, the pack and the fuse at low battery.** Hardware options for the engineer:
- A documented low-current OLED module.
- A higher low-battery cut-off.
- Moving the OLED to a separately limited supply.

A firmware limit (never all pixels on, stagger TX, LED and buzzer) reduces stress but is **not** protection (P8).

**U4 headroom, corrected (CALC, η 0.85 ASSUME, ILIM 1.55 A min ASSUME valid below 3.6 V):**

| Cell | M2 (745 mA): BAT node → U4 capability → margin | M2b (881 mA): BAT node → capability → margin |
|---|---|---|
| 3.0 V | 2.59 V → 0.77 A → **+3 %** | 2.50 V → 0.74 A → **−16 %** |
| 3.3 V | 2.94 V → 0.87 A → +17 % | 2.86 V → 0.85 A → **−3 %** |
| 3.5 V | 3.17 V → 0.94 A → +26 % | 3.10 V → 0.92 A → +4 % |
| 3.7 V | 3.39 V → 1.00 A → +35 % | 3.32 V → 0.99 A → +12 % |

**M2b exceeds U4's capability below about a 3.4 V cell.** M2 has only +3 % at a 3.0 V cell. When capability is exceeded, 5V sags (brown-out, P2), not over-voltage.

## 4. Thermal (CALC, ASSUME on loss split)

| Part | Condition | Dissipation | Rise |
|---|---|---|---|
| U4 | M1, η 0.90, 70 % of the loss in the IC | about 0.10 W | +about 12–17 °C (RθJA 117.5 °C/W DS; 65.8 on TI EVM) |
| U4 | M2 burst, η 0.85 | about 0.47 W | +about 55 °C if sustained. Bursts are ms long, so the real rise is less (ZθJA not given: UNKNOWN). |
| L1 | M2, 1.6 A, DCR 14.6 mΩ max | 37 mW | negligible |
| F1 | M1 | 14 mW | negligible |
| BQ24074 | Charging 1 A at a 3.0 V cell | about 1.69 W | TJ(REG) 125 °C throttles it (DS). Module RθJA UNKNOWN. |

## 5. Runtime (CALC, ASSUME)

Energy is 2.0 Ah × 3.7 V = 7.4 Wh nominal (MFR). Usable energy is assumed to be 85 % (ASSUME, cut-off 3.3 V).

| Mode | Battery power | Runtime |
|---|---|---|
| M1 continuous | 5.0 × 0.264 / 0.88 ≈ 1.50 W | **about 4.2 h** |
| M4 low power | 5.0 × 0.089 / 0.85 ≈ 0.52 W | **about 12 h** |

These are not tested. Cell capacity at the actual current and temperature is not known.

**Recommendation:** replace the generic OLED with a module that has a documented, lower current, or keep the lit pixel count low.

## 6. What is missing

- OLED module current, from the real module.
- PMS5003 in-rush.
- U4 efficiency on this board.
- Valley current limit at VIN 3.0 V.
- BQ24074 BAT-FET resistance (not read).
- Pack PCM resistance.
- SGM6029 efficiency at 440 mA.
- Battery internal resistance at end of discharge.

Each one changes M2 battery current and the low-battery margin. **All of them need bench measurement on a future reviewed prototype (not v2.1), not calculation.**

## 7. Low battery

The analysis assumes the cell stays at or above 3.0 V under load. Below 3.0 V, both the U4 margin and the pack PCM behaviour are UNKNOWN.

A firmware shutdown at about 3.3 V (estimated cell voltage from the BAT/2 divider) is recommended to stay inside the analysed range. **This is an operating limit, not protection (P8).** The pack PCM is the only hardware over-discharge protection.
