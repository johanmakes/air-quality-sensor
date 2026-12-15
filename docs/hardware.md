# Hardware

> **Current board: v3.0-rc8 (USB-C powered).** Everything about it (power path, checks, open risks, files) is in [`hardware/pcb/v3.0-rc8/README.md`](../hardware/pcb/v3.0-rc8/README.md), and the module wiring is in [`MODULES-AND-WIRING.md`](../hardware/pcb/v3.0-rc8/MODULES-AND-WIRING.md). The rest of this page describes the retired battery-powered **v1.4** board, kept for the design history.

## Retired: carrier PCB v1.4

> **Not built, not tested, not ordered.** Values come from datasheets (DS), CAD files or calculations (CALC). The board is on an **engineering hold** after the Dec 9, 2026 review (see the bottom of this page).

Files: [`hardware/pcb/v1.4/`](../hardware/pcb/v1.4/)

| File | What it is |
|---|---|
| `schematic-v1.4.pdf` | Full schematic |
| `aqs-v1.4.step` | 3D model of the assembled board |
| `board-top-v1.4.png`, `board-bottom-v1.4.png` | Renders from the Gerbers |
| `C-BOM-v1.4.csv` | Full parts list with manufacturer part numbers |
| `E-manufacturing/` | JLCPCB Gerber zip, assembly BOM and placement (CPL) files, assembly notes |
| `source/aqs-pcb-v1.4-source.zip` | KiCad 7 project and the Python generator scripts. Rebuild: `cd kicad && bash ../scripts/build.sh 100` |
| `VERDICT-v1.4.md` | Readiness verdict table |

## Board overview

- 90 × 70 mm, 2 layers, 1.6 mm FR-4, JLCPCB rules.
- The XIAO ESP32-S3 and the sensor modules plug into female headers, so they can be swapped.
- Small surface-mount parts (boost converter, MOSFETs, precision resistors, LED) are meant to be soldered by JLCPCB assembly. The through-hole parts are hand-soldered.
- The BME680 sits in a corner isolated by slots in the board, so heat from the rest of the board doesn't skew temperature and humidity.

## Power path

> **This page describes v1.4.** v2.1 changed the power section (battery on the #4755 charger, fixed 5 V TPS610333 boost, no Q2/Q5/Q6). For v2.1 and the v2.2 must-fix list see [AQS-STATUS-AND-REQUIREMENTS.md](../hardware/pcb/v2.1-candidate/AQS-STATUS-AND-REQUIREMENTS.md). The eFuse idea below was later dropped (no option guarantees its timing at 5 V).

```
Adafruit #2011 LiPo (protected, 2000 mAh)
  → J1 (JST-PH)
  → F1 2 A fast fuse
  → Q2 / Q5 / Q6 reverse-battery protection
  → Adafruit #4755 USB-C charger (TI BQ24074, load sharing)
  → J3 rocker power switch (NKK CWT12AAS1, in the case wall)
  → U4 TI TPS61023 boost, fixed 4.85 V (internal OVP 5.5–6.0 V)
  → Q3 over-voltage cut-off (TL431 + Q4, trips at 5.20–5.34 V, CALC)
  → 5 V rail: XIAO (through D1), PMS5003, MiCS-5524, LED, buzzer, buffer
```

The XIAO's own 3.3 V regulator powers the BME680 and the OLED.

Key numbers (CALC, not measured): 5 V rail 4.72–4.98 V; cut-off trip 5.200–5.335 V; boost can supply at least 2.25× the worst-case load; a 5 V short is limited to about 350 mA by U4.

## Signals (XIAO ESP32-S3 pins)

| XIAO pin | Signal | Goes to |
|---|---|---|
| D0 | MICS_ADC | MiCS-5524 analog out through a 100k/100k divider (reading × 2) |
| D1 | VBAT_ADC | Battery voltage sense |
| D2 | BTN | MUTE button SW2 (to GND) |
| D3 | MICS_HEAT_OFF | MiCS heater enable through the 74AHCT125 buffer. HIGH = heater off; pulled up so the heater is off at boot |
| D4 / D5 | SDA / SCL | I2C bus: BME680 (0x77) and OLED (0x3C) |
| D6 / D10 | PMS RX / TX | PMS5003 UART (9600 baud) |
| D9 | PMS_SET | PMS5003 sleep/wake |
| D8 | BUZ_CTRL | Buzzer through Q1 |
| D7 | LED_CTRL | SK6812 RGB LED through the 74AHCT125 (3.3 V → 5 V level shift) |

## Connectors

| Ref | Purpose | Pins |
|---|---|---|
| J1 | Battery | 1 = −, 2 = + (check your plug with a meter first) |
| J2 | Adafruit #4755 charger | wire pads |
| J3 | Rocker power switch | wire pads |
| J5 | MiCS-5524 | 5V, GND, AO, EN (wire by name if your breakout differs) |
| J6 | Optional external LED strip | 5V, DIN, GND |
| J8 | PMS5003 adapter | 5V, GND, SET, RX, TX, RST(nc), nc, nc |
| J9 | 2.42 in OLED (7-wire cable) | GND, VCC(3V3), SCL, SDA, RES, DC(GND), CS(GND). Set the module to I2C |
| J10 | BME680 | 3V3, GND, P3, P4, SDO, CS. Adafruit #3660 with 4 wires: Vin→1, GND→2, SCK→3 (JP3 = C), SDI→4 (JP4 = D) |

**Always wire modules by the names printed on them**, not by position: sellers' pin orders differ.

## Sensors

| Sensor | Measures | Notes |
|---|---|---|
| PMS5003 | PM1.0, PM2.5, PM10 (µg/m³) | Mount 20 cm+ above the floor; sleep it between readings to save power and fan life |
| MiCS-5524 | Reducing gases: CO, ethanol, VOCs, etc. | Not specific to one gas. Gives a relative "gas index", not a calibrated ppm. Heater needs warm-up |
| BME680 | Temperature, humidity, pressure, gas resistance (VOC) | Humidity + temperature drive the mold-risk estimate |

**Mold and mildew risk** is an estimate: no affordable sensor detects spores. Planned rule: risk rises when relative humidity stays above about 70 % at 20–30 °C for hours, and higher still with rising VOCs.

## Engineering hold (Dec 9, 2026)

From the [v1.4 design review](design-review-v1.4.md):

1. **Boost layout: revise.** Re-place L1, C10 and C11 to follow TI's reference layout so the output-capacitor current returns on the top layer.
2. **Over-voltage: no provable worst-case peak.** Modelled single-fault peaks are about 5.4–6.1 V against a 5.5 V LED limit. Candidate fixes: an eFuse with over-voltage lockout, extra output capacitance.
3. **Battery protection: not established.** The pack's protection settings are unknown, and there's no defined charging path for a tripped pack (use a standalone charger to recover one).

Proposed (not yet approved): re-place the boost per TI, add an eFuse with OVLO, add 2–4 × 22 µF output capacitors, add copper around Q2/Q5, recheck the fuse, and make the firmware shut down below 3.3 V battery.

Before ordering: KiCad 8/9 ERC, check the Q2/Q3/Q5/SK6812/L1 drawings by eye, confirm U4 and LED1 rotation in JLCPCB's preview, and get a qualified professional to review the power circuit.
