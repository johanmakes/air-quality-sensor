# Carrier PCB v3.0-rc8 (December 14, 2026)

> **This is the board I'm ordering, but it is not validated.** Nothing has been built, powered or tested. The checks below are CAD checks (ERC, DRC, the board house's online DFM and assembly preview), not measurements. No qualified electronics engineer has reviewed it.

rc8 is the eighth release candidate of the v3.0 board, which replaced the battery-powered v1.x/v2.x designs with **USB-C power from a wall charger**.

## What the board is

- 90 × 70 mm, 2 layers, assembled by JLCPCB (top side only, including the through-hole parts, so I don't have to solder).
- Carrier for a **Seeed XIAO ESP32-S3** plus plug-in modules:
  - **PMS5003** particle sensor (5 V, UART) on J8
  - **BME688** breakout (I2C) on J10
  - **Adafruit MiCS5524** gas sensor (5 V analog, heater switched through an SN74AHCT125) on J5
  - **Waveshare 3.5" capacitive touch LCD** (ST7796S display, FT6336U touch) on J9
  - an active buzzer on the board
- No battery, no buttons, no status LED: everything is controlled on the touchscreen and the web page.

## Power path

```
USB-C J1 (power only: 5.1k Rd on CC1/CC2, D4 PESD5V0S2BT ESD on CC)
  → VBUS_IN (D3 SMAJ6.0CA TVS, C15 1 µF, R26 1 Ω + C19 4.7 µF snubber)
  → JP5 (F1 fuse footprint not fitted)
  → C20 100 nF right at the eFuse input (new in rc8)
  → U5 TI TPS259470A eFuse
  → 5 V rail (PMS5003, MiCS heater, buffer, buzzer)
  → U6 TI LM66100 ideal diode → JP1 jumper → XIAO 5 V pin
```

The 3.3 V rail (BME688, display, touch) comes from the XIAO's own regulator.

| eFuse setting | Parts | Result (datasheet equations) |
|---|---|---|
| Under-voltage lockout | 390k / 150k | ≈ 4.3 V |
| Over-voltage lockout | 374k / 100k | ≈ 5.7 V |
| Current limit | R_ILM 1.65k | ≈ 2.0 A |
| Turn-on ramp | dV/dt 3.3 nF | ≈ 8 ms |

**Use rules:** power it only from a branded USB-C wall charger with a short (≤ 1 m, 3 A) USB-C-to-C cable, never a USB-A cable or a computer port. Check the voltage under load with a USB-C meter (it should stay at 4.9 V or more). **Remove JP1 before plugging a computer into the XIAO's own USB port**, otherwise the board's 5 V can flow back into the computer. Firmware updates are done over Wi-Fi so this never needs to happen in normal use.

## Checks done (CAD only)

- KiCad 10 ERC: 1 item, intended (LM66100 ST pin tied to GND, as TI's datasheet allows).
- KiCad 10 DRC: 0 errors, 0 unconnected. 2 known `lib_footprint_mismatch` warnings (silkscreen edited on the board copies of U5 and R5).
- JLCPCB online DFM: 0 danger, 165 warnings (same as rc7).
- JLCPCB assembly preview: every part on its pads; C20 matched LCSC C14663; D4 orientation correct.
- SHA-256 hashes of the Gerber zip, KiCad files, BOM and CPL: `checks/SHA256-rc8.txt`.

## Known open risks (none closed)

| Risk | What could happen | What I'm doing about it for now |
|---|---|---|
| USB-C current | The board doesn't read how much current the charger advertises; its ~0.58 A peak is above the 0.5 A USB default | Use a USB-C charger and C-to-C cable only |
| Low voltage | A weak charger or long cable can drop 5 V below the 4.5 V the PMS5003 and buffer need | Short 3 A cable, meter check, swap charger; a regulated 5 V stage is the fix if needed |
| Back-feed | Board 5 V into a computer through the XIAO's USB | Remove JP1 first (warning on the silkscreen); Wi-Fi updates |
| No backup fuse | The eFuse is the only over-current protection | Branded, listed charger |
| Plug-in ringing | A model shows plug-in voltage spikes above some parts' 6 V rating | Snubber + TVS + 28 V-rated eFuse input |
| Over-voltage cut-off | The eFuse cuts off at 5.52–5.89 V, a bit above the 5.5 V recommended max of two parts | Charger must stay ≤ 5.5 V |
| Display | Max current not published; resets are RC-only; touch shares the I2C bus through the module's level shifter | Firmware software reset and I2C scan at boot |
| Ground stitching | Only 5 stitching vias, all near J1/U5 | Watch for noise on the first boards |

## Files

| Path | What it is |
|---|---|
| `kicad/` | KiCad 10 project (schematic, PCB, project footprint and symbol libraries) |
| `aqs-v3.0-rc8-gerbers-REVIEW-ONLY.zip` | Gerbers and drill files as uploaded to JLCPCB |
| `jlc/` | JLCPCB assembly BOM and placement (CPL) files |
| `jlc-preview/` | Screenshots from the JLCPCB assembly preview |
| `checks/` | ERC/DRC reports, DFM result rows, SHA-256 hashes |
| `CHANGES-rc8.md` | Exactly what changed from rc7 |
| `MODULES-AND-WIRING.md` | Which modules to buy and how each one is wired |
