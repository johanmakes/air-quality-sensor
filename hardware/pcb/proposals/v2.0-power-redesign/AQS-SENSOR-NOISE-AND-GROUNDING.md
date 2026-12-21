# AQS Sensor Noise, Grounding, ESD and Enclosure Review

Date: 9 Dec 2026. CAD reasoning and DS. Nothing measured. Sources [S#] are in `REFERENCES.md`.

## 1. Board ground structure (CAD, `aqs.kicad_pcb`)

### Board and pours

- A 2-layer, 1.6 mm board, about 90 × 70 mm.
- A GND pour on F.Cu (zone at line 5313) and a full-board GND pour on B.Cu (100.3–189.7, 100.3–169.7 in board coordinates).

### Keep-outs

| Name | Layer | Area (board mm) | Rule | Purpose |
|---|---|---|---|---|
| BOOST_GND_KEEP | B.Cu | x 29.5–37, y 52–62.2 | No tracks; vias and pour allowed | Keeps the B.Cu plane solid under the boost |
| BOOST_IC | F.Cu | x 28.4–32.4, y 56.8–59.3 | Nothing restricted | Marks the U4 area |
| Horizontal strip | F + B.Cu | x 64.6–89.4, y 49.1–51.9 | No tracks or vias; pour allowed | Thermal/routing barrier around the BME680 corner (interpretation: ASSUME) |
| Vertical strip | F + B.Cu | x 60.6–63.4, y 53.6–69.4 | Same | As above |

### Ground returns between the board and the charger

| | Ground returns | Basis |
|---|---|---|
| v1.4 | J2.2 and J2.4 | CAD |
| B2 | J2.2 and J2.4 (unchanged) | Proposal D-7 |

- All battery and charger current returns through these two wire pads, up to 1.7 A in bursts (CALC).
- **Recommendation:** short, twisted OUT and GND wires of 22–24 AWG, so that each GND pad carries about 0.85 A.

## 2. Noise sources

| Source | Character | Location (CAD) | Affects |
|---|---|---|---|
| U4 boost SW node | About 1 MHz (ASSUME) switching, fast edges | (31, 58) | Everything nearby. FB noise. EMI to the XIAO antenna |
| L1 field | Magnetic, shielded inductor (XEL is a shielded molded type, MFR) | (34.6, 59) | Low |
| PMS5003 fan | Motor current ripple on 5V | Off board (J8) | 5V and the MiCS analog reference |
| MiCS heater | 25–35 mA DC, switched by U2 | Off board (J5) | Ground shift at switching |
| ESP32 Wi-Fi TX | 340 mA bursts on 3V3 [S11], reflected on 5V | XIAO | ADC readings during TX |
| Buzzer | 30 mA (ASSUME), switched by Q1, D2 flyback | (64.5, 42.3) | 5V ripple |
| LED PWM | Up to 37 mA at about 1 kHz (SK6812 internal PWM, ASSUME) | (79, 28) | 5V ripple |

## 3. Analog channels

### MiCS5524 (GPIO1, ADC1)

- MICS_AOUT → R3 100k / R4 100k divider → C4 100 nF → GPIO1.
  - Source impedance 50 kΩ; τ = 5 ms (CALC).
  - Fine for a gas signal that changes in seconds.
- GPIO1 is on ADC1, which works while Wi-Fi is on. ADC2 does not (ESP32-S3 DS [S11]).
- **Recommendation (firmware):**
  - average 16–64 samples;
  - avoid sampling during TX bursts if possible;
  - never compare readings across heater on/off states without a settling time.
- MiCS warm-up and burn-in periods are UNKNOWN (SGX sheet not retrieved). The firmware should treat the first minutes after the heater turns on as invalid.

### VBAT_ADC (GPIO2, ADC1)

- R1/R2 100k/100k with C3 100 nF; τ = 5 ms.
- [BAT] max 4.5 V gives 2.25 V at the pin. That is inside the ESP32-S3 ADC range with 11–12 dB attenuation (ASSUME).
- It reads the switched OUT, not the cell (H16).

### ESP32 ADC accuracy

- Uncalibrated ADC errors are significant. Use eFuse calibration (Espressif API), and calibrate VBAT against a meter once.

## 4. Digital interfaces

| Interface | Notes |
|---|---|
| I²C (SDA GPIO5, SCL GPIO6) with 4.7 kΩ pull-ups to 3V3 | Carries the OLED (cable to the lid) and the BME680. The cable length adds capacitance; 100 kHz is the conservative rate (ASSUME). Keep SCL/SDA away from the SW node |
| UART to the PMS (GPIO43/44) with R11 1 kΩ series | The 1 kΩ also limits back-feed (BF2) |
| LED data via U2 → R7 330 Ω → LED1 DIN; J6 for an external LED | 5V logic levels from U2 |
| OLED reset R17/C7 RC | Power-on reset delay (CALC, about 10 ms) |

## 5. Thermal effects on the sensors

- The BME680 temperature and humidity read high if the board or case is warm. Heat sources on and around the board:
  - the charger, about 1.04 W while charging;
  - the MiCS heater, about 0.17 W (35 mA × 5 V);
  - the boost (+33 °C junction at peak) and the LDO (76 mW typical).
- **B2 places the LDO at (39.5, 53.5)**, outside the keep-out-bounded BME corner.
- **Enclosure recommendations:**
  - put the BME680 in its own vented compartment;
  - put the PMS inlet and outlet on the outside wall;
  - keep the MiCS away from the BME;
  - keep the charger and pack in a separate bay, away from both.
- **Firmware:** apply the BME680 temperature offset only after comparing with a reference thermometer. Readings while charging are flagged as less reliable.

## 6. ESD and user-touchable points

| Point | Path to silicon | Protection on the board | Recommendation |
|---|---|---|---|
| SW2 button | GPIO3 via 10 kΩ pull-up R8 | None | Keep the button cap insulating; optionally 100 Ω series + 100 nF (engineer) |
| XIAO USB-C | XIAO module | As the module provides (UNKNOWN) | — |
| #4755 USB-C | Charger module | As the module provides (UNKNOWN) | — |
| J6 external LED header | U2 output via R7 | None | If the LED is outside the case: an ESD diode, or keep it inside |
| OLED cable to the lid | I²C at 3V3 | None | Keep the cable inside the case |
| Panel rocker | Power path | — | — |

- GPIO3 is an ESP32-S3 strapping pin (JTAG source select; only used if the eFuse is set, per Espressif). The R8 pull-up is compatible (ASSUME, low risk).

## 7. Enclosure and battery

- The pack must not be pressed, pierced or bent:
  - give it a padded bay with clearance for swelling;
  - keep it away from screws and sharp edges.
- Charge only inside 0–45 °C [S18]. Until D-8 is reviewed, nothing on the charger enforces this (H14). Do not charge the device in a hot place.
- Ventilation: the PMS needs free inlet and outlet airflow (Plantower). The charger's 1 W needs a vent.
- The panel switch must be reachable, so the user can turn the device fully off.
