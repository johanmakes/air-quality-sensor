# D. Connector pinouts: AQS carrier PCB v1.3

**No prototype has been built. Pin numbers and nets below are read from the v1.3 KiCad files [CAD]. Where a module's own pin order is involved, the source and its status are given. "UNVERIFIED" means you must check the printing on the part you actually receive before connecting it.**

Board coordinates are KiCad millimetres (board top-left corner = (100, 100)). Pin 1 is the **square pad** on every header.

## Power connectors

| Conn | Purpose | Pin → net (board side) | Connects to | Polarity / warning | Status |
|---|---|---|---|---|---|
| **J1** (JST-PH 2-pin, (110.5, 164.5)) | LiPo battery | 1 = BATT_NEG_IN (−), 2 = BATT_IN (+). Silk "−" / "+" | Battery plug | Battery plugs vary: pin 1 must be the battery **minus**. Check with a meter before plugging. A reversed plug is blocked by Q2/Q5/Q6 (by design, not tested) | CAD. Adafruit battery order confirmed earlier; your pack NOT VERIFIED |
| **J2** (1×4 wire pads, (114, 158)) | TP4056 charger module | 1 = BATT_POS (B+), 2 = BATT_NEG (B−), 3 = TP_OUTP (OUT+), 4 = GND (OUT−) | Module pads B+, B−, OUT+, OUT− with 4 short wires | **B+/B− swapped at J2 is NOT protected.** Use red/black/colour-coded wires; check continuity J2.1↔B+, J2.2↔B−, J2.3↔OUT+, J2.4↔OUT− before power. J2.4 is the board's only GND return to the module | CAD; module NOT VERIFIED |
| **J3** (1×2 wire pads, (110.5, 148.5)) | Power switch (NKK CWT12AAS1 rocker in the lid) | 1 = TP_OUTF (after fuse F1), 2 = BAT | Switch common + one outer terminal | Not polarised. v1.3: J3.1 is now fed through F1 | CAD |
| **J4** (1×4 wire pads, (127.5, 158)) | MT3608 boost module | 1 = BAT (VIN+), 2 = GND (VIN−), 3 = 5V_RAW (VOUT+), 4 = GND (VOUT−) | Module pads | Set the module to 5.0 V **before** wiring it in. VIN and VOUT swapped would feed the battery rail into the output side | CAD; module NOT VERIFIED |

## Sensor and user-interface connectors

| Conn | Purpose | Pin → net | Silk | Module side | Status |
|---|---|---|---|---|---|
| **J5** (1×4 female, (184.5, 109)) | MiCS5524 gas sensor (Adafruit #3199) | 1 = 5V, 2 = GND, 3 = MICS_AOUT (→ R3/R4 100k/100k divider → XIAO D0), 4 = MICS_EN (← U2, 5 V logic; R5 pull-up = heater off at boot) | 5V, GND, AO, EN | Adafruit #3199 breakout: 4 signals 5V, GND, AO (analog), EN. **Physical order on the breakout UNVERIFIED** (a third-party source citing the Adafruit fab print gives 5V, GND, Ao, En) | **Safe rule:** before soldering the header, read the pin names printed on your breakout. If the order is 5V, GND, AO, EN, plug it in with 5V on J5.1. **If it differs, do not plug it in: connect 4 short wires by name** (5V→5V, GND→GND, AO→AO, EN→EN). No PCB change needed |
| **J8** (1×8 male, (187.5, 121.5)) | PMS5003 particle sensor via its 2.54 mm adapter board | 1 = 5V, 2 = GND, 3 = PMS_SET, 4 = PMS_RX (sensor RX, from XIAO TX), 5 = PMS_TX (sensor TX, to XIAO RX), 6 = no connect (sensor RESET), 7 = nc, 8 = nc | 5V GND SET RX TX RST nc nc | Adapter order 5V GND SET RX TX RST was confirmed by a search in v1; **check the printing on your adapter** | CAD; adapter UNVERIFIED |
| **J9** (1×7 male, (119.65, 107.5)) | 2.42 in SSD1309 OLED on a 7-wire cable | 1 = GND, 2 = 3V3 (VCC), 3 = SCL, 4 = SDA, 5 = OLED_RES (R17 100k + C7 reset), 6 = GND (DC → address 0x3C), 7 = GND (CS) | GND VCC SCL SDA RES DC CS | Wire **by name**, not by position: OLED modules differ in pin order. Module must be set to I2C | CAD; module UNVERIFIED |
| **J10** (1×6 female, (168.5, 166)) | BME680 breakout | 1 = 3V3, 2 = GND, 3 = BME_P3 (JP3: C = SCL, D = SDA), 4 = BME_P4 (JP4: C = SCL, D = SDA), 5 = BME_SDO (R15 10k pull-up → address 0x77), 6 = BME_CS (R16 10k pull-up → I2C mode) | VCC GND P3 P4 SDO CS | See below | CAD |
| **J6** (1×3 male, (136.5, 146)) | Optional external LED strip | 1 = 5V, 2 = LED_DIN (buffered, same signal as LED1), 3 = GND | 5V DIN GND | Optional, can stay empty | CAD |
| **SW2** | MUTE button | 1 = BTN (XIAO D2), 2 = GND | MUTE | — | CAD |
| **U1** (2 × 7 female sockets, (156, 112)) | Seeed XIAO ESP32-S3 | Left 1–7: D0 MICS_ADC, D1 VBAT_ADC, D2 BTN, D3 MICS_HEAT_OFF, D4 SDA, D5 SCL, D6 PMS_RX_MCU. Right 14→8: 5V (XIAO_5V, via D1), GND, 3V3 (output), D10 PMS_TX, D9 PMS_SET_MCU, D8 BUZ_CTRL, D7 LED_CTRL | USB-C mark | XIAO USB-C end toward the top edge | CAD |

## BME680: the safe, unambiguous wiring (no PCB change)

No 6-pin BME680 board was verified to plug straight into J10 (see `pcb/v1.2/ORDER-PLAN-v1.2.md`). The recommended part is **Adafruit BME680, product #3660**, connected with **4 wires**:

| Adafruit #3660 pin | Wire to | Solder jumper | Source |
|---|---|---|---|
| Vin | J10.1 (3V3) | — | Adafruit guide: Vin accepts 3–5 V (on-board regulator and level shifting) |
| GND | J10.2 | — | Adafruit guide |
| SCK | J10.3 | **JP3 bridged to C (SCL)** | Adafruit guide: SCK = I2C clock |
| SDI | J10.4 | **JP4 bridged to D (SDA)** | Adafruit guide: SDI = I2C data |
| SDO, CS, 3Vo | Leave unconnected (J10.5 and J10.6 stay empty) | — | Adafruit guide: other pins can stay disconnected for I2C; default address 0x77 |

Rules:
1. Bridge exactly one side of each jumper: JP3 pads 1–2 (C) and JP4 pads 2–3 (D). **Never bridge all three pads of one jumper** (that would short SCL to SDA).
2. Check with a meter before power: J10.3 to XIAO D5 (SCL) ≈ 0 Ω, J10.4 to XIAO D4 (SDA) ≈ 0 Ω, J10.3 to J10.4 not 0 Ω.
3. A generic BME680 board can be used only after you read its printed pin order and set JP3/JP4 to match. Do not assume a seller's listing photo.

## Wiring checks before any power (unpowered, meter only)

1. J1: battery plug minus goes to the pin marked "−".
2. J2: continuity from each J2 pad to the module pad with the same name. B+/B− swapped is the one wiring error the board does not protect against.
3. J4: VIN+ ↔ J4.1, VOUT+ ↔ J4.3.
4. F1 and D3: D3's band toward the square "K" pad. Resistance F1 ≈ 0 Ω.
5. No short between 5V_RAW (J4.3) and GND, BAT (J3.2) and GND, 3V3 (J9.2) and GND (resistance range; capacitors make the reading climb for a second). On the diode range, 5V_RAW to GND shows D3 as a normal diode with the black lead on 5V_RAW; that is expected, a reading near 0 V both ways is not.
