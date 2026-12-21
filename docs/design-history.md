# Design history

Everything below happened in December 2026. **No version has been built or tested;** each revision came from a review of the previous one on paper.

## Sensors and architecture

- First idea: ESP32 + Adafruit PMSA003I + BME688 + MQ-2 gas sensor.
- Because of the $70-80 budget and a custom PCB, the plan moved to a **XIAO ESP32-S3**, generic **PMS5003**, **BME680**, and **MiCS-5524** instead of the MQ-2 (much lower heater power). ENS160 was rejected for power and warm-up time.
- Screen grew from a 1.3 in to a **2.42 in SSD1309 OLED** mounted in the lid. Touch was considered and not used.
- One button: **MUTE**. Login QR shown once on first boot; hold MUTE 10 s to show it again.
- **Dec 9 change:** the battery was dropped. The sensor now runs from a USB-C wall charger. The MUTE button and status LED were removed (everything is on the touchscreen and web page), and the screen became a **Waveshare 3.5 in capacitive touch LCD** that covers most of the front. The BME680 became a **BME688** breakout mounted by its own intake vent.

## PCB versions

| Version | What changed | Why |
|---|---|---|
| **v1** | First carrier board, 90 × 70 mm, 2 layers. XIAO fed from an MT3608 5 V boost module through a Schottky diode. 74AHCT125 buffer for the MiCS heater enable (needs 5 V logic) and the LED. BME680 in a slot-isolated corner. Designed in KiCad from Python scripts and auto-routed | Get every module onto one board |
| v1 review | MiCS heater pull-up (heater off at boot), gas divider 100k/100k, SW1 slide switch overloaded → use a panel rocker on J3, capacitors laid flat under the screen | Audit findings |
| **v1.1** | Slide switch removed (rocker on J3 is the only switch). **Reverse-battery protection** (Q2 P-FET + Q5 N-FET). **Over-voltage cut-off** (TL431 + PNP + Q3 P-FET, trips ~5.2–5.4 V). Solder jumpers JP1/JP2 removed | A reversed battery or a boost fault could destroy the XIAO and sensors |
| **v1.2** | Q6 + R24/R25 interlock so a reversed battery plus USB charging can't turn Q2 half-on. Q3 upgraded to a 40 V part (Si2319CDS) | Review found a reversed-battery + USB fault that could reach ~1 A / 7 W |
| **v1.3** | 2 A fast fuse F1 added, P6KE7.5A TVS clamp on the boost output, power flags for ERC | Bound an MT3608 runaway (its trimmer can fail and send the output very high) |
| v1.3 review | The TVS is a pulse part being used as a DC clamp (3–14 W fault vs ~2 W it can shed); fuse behaviour in the 2–4 A band not guaranteed → **protection not defensible** | Second design review |
| **v1.4** | MT3608 module and TVS removed. **TI TPS61023 boost on the board** at a fixed 4.85 V with built-in OVP. Cut-off retuned with 0.1 % resistors (5.200–5.335 V). Fuse moved to the battery side. TP4056 replaced by the **Adafruit #4755** charger (load sharing, timers, input OVP). Generic battery replaced by the protected **Adafruit #2011** 2000 mAh pack. LED changed to the SK6812 (5.5 V max vs 5.3 V). Wider battery traces | Replace unprotected modules with parts that have datasheet guarantees |
| v1.4 note | Correction: the #4755 module has its charge safety timers **disabled** (TMR tied to ground) and no battery temperature sensing (fixed 10k on TS) | Found while checking v2.1 |
| v1.4 review (Dec 9) | **Engineering hold:** boost layout deviates from TI's reference; no protection path has a guaranteed response time, so the worst-case peak can't be proven below 5.5 V; battery pack protection values unknown | Third design review |
| **v2.1 candidate** (Dec 9) | Battery moved onto the #4755 charger; fixed 5 V TPS610333 boost; reverse-battery circuit and TL431 cut-off removed. **Not approved to be built, powered or charged**: four must-fix requirements for v2.2 are open (over-voltage on 5V, battery reading backup, boost feedback routing, charging temperature) | Simpler power path with datasheet-bounded parts; see the status page |
| **v3.0 exploration** (Dec 9) | Battery, charger and boost removed. Own USB-C input (J1, power only). First a load switch, then a **TI TPS259470A eFuse** (under/over-voltage cut-off, ~2 A limit, slow start) and a snubber. **LM66100 ideal diode** + removable JP1 into the XIAO. 11-pin header for the 3.5 in touchscreen. R27 on PMS TX. Frozen as **rc1** | Power banks publish no output specs; a wall charger is simpler and safer than my own lithium system |
| rc2 (Dec 10) | Correct TI pad layout for U6; male header for the BME688 cable; label fixes | The BME module's cable would have plugged in with power reversed |
| rc3 / rc4 (Dec 13-14) | Small part moves and silkscreen trims | JLCPCB DFM: 25 → 10 → 0 red items |
| rc5 (Dec 14) | Display jumpers JP6-JP8 closed in copper | Checked against Waveshare's schematic; no hand soldering needed |
| rc6 (Dec 14) | R28 10k pull-up on PMS5003 RESET | Plantower datasheet Fig. 3 |
| rc7 (Dec 14) | D3 SMAJ6.0CA TVS on VBUS, D4 PESD5V0S2BT ESD on CC | Surge/ESD placeholders were never filled |
| **rc8** (Dec 14) | C20 100 nF at the eFuse input. **Board I'm ordering** | TI layout guideline (SLVSFC9C 8.4.1) |

## Where every version lives

Every version is kept in this repository, unchanged except that review notes and old packaging zips were left out.

| Part | Versions (oldest → newest) |
|---|---|
| PCB | [v1.0](../hardware/pcb/v1.0) · [v1.1](../hardware/pcb/v1.1) · [v1.2](../hardware/pcb/v1.2) · [v1.3](../hardware/pcb/v1.3) · [v1.4](../hardware/pcb/v1.4) · [v2.0 power proposal](../hardware/pcb/proposals/v2.0-power-redesign) · [v2.1 candidate](../hardware/pcb/v2.1-candidate) · [USB power study](../hardware/pcb/proposals/usb-power) · [v3.0-rc1](../hardware/pcb/v3.0-rc1) · [rc2](../hardware/pcb/v3.0-rc2) · [rc3](../hardware/pcb/v3.0-rc3) · [rc4](../hardware/pcb/v3.0-rc4) · [rc5](../hardware/pcb/v3.0-rc5) · [rc6](../hardware/pcb/v3.0-rc6) · [rc7](../hardware/pcb/v3.0-rc7) · **[rc8](../hardware/pcb/v3.0-rc8)** |
| Case | [v1](../hardware/case/v1) · [v2](../hardware/case/v2) · [v3](../hardware/case/v3) · [v3.1](../hardware/case/v3.1) · [v3.2](../hardware/case/v3.2) · [v3.3](../hardware/case/v3.3) · [v4.0](../hardware/case/v4.0) · [v4.1](../hardware/case/v4.1) · **[v4.2](../hardware/case/v4.2)** |
| Firmware | [v0.1.0](../firmware/v0.1.0) · [v0.1.1](../firmware/v0.1.1) · [v0.1.2](../firmware/v0.1.2) · [v0.1.3](../firmware/v0.1.3) · **[v0.1.4](../firmware/v0.1.4)** · [v0.1.5](../firmware/v0.1.5) (comments only) |

Notes: rc5, rc6 and rc7 were small copper changes made on my PC, so their folders hold the review notes for that step; the full KiCad project for the final board is in rc8. The v1.0-v1.3 schematic PDFs are left out; the schematics are inside each version's KiCad zip.

## Firmware versions

| Version | What changed |
|---|---|
| v0.1.0 (Dec 14) | First full firmware: sensors, touchscreen UI, alarm, hotspot + QR login, web page, OTA, self-check |
| v0.1.1 (Dec 14) | Fixes after review; feature freeze for hardware bring-up |
| v0.1.2 (Dec 14) | Targets board rc8 (version strings only) |
| v0.1.3 (Dec 15) | BME68x: also try address 0x76 if 0x77 doesn't answer |
| v0.1.4 (Dec 15) | Tap click no longer cuts an alarm beep pattern short; safer bring-up test plan |
| v0.1.5 (Dec 18) | Comments only (same code and binaries as v0.1.4) |

## Case versions

See [case.md](case.md#version-summary).

## What I learned

- Cheap modules (TP4056, MT3608) are easy to wire but come with no guarantees, which made the protection circuits around them hard to prove safe. Moving to parts with real datasheets (TPS61023, BQ24074) made the design easier to check.
- Every review was done on paper. Instead of fixing the four v2.2 must-fix problems, I removed the battery entirely and moved to USB-C power (v3.0). The rc8 board is what I'm ordering; the first real test is measuring the 5 V rail with a USB-C meter.
- I kept every old version and wrote a change log for each one, so a reviewer can see why each part is there.
