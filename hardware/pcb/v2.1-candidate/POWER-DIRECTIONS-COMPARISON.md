# Power directions compared: 0 power bank / 1 custom v2.2 / 2 pause (9 Dec 2026)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

Comparison only. **No redesign, no part selection, no CAD change.** The choice is the owner's. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. No prices or stock were checked; none are given.

## The three directions in one line each

- **0. Power bank (or wall adapter):** remove the battery, charger and boost from our board. Power the board with plain 5 V USB from a store-bought power bank (portable) or a USB wall adapter (fixed).
- **1. Custom v2.2:** keep our own battery, charger and boost, and design v2.2 to close V22-1 to V22-4.
- **2. Pause:** keep v2.1 as it is and wait for answers from TI, ADI and Adafruit before choosing.

## Comparison

| Topic | 0. Power bank / adapter | 1. Custom v2.2 | 2. Pause for vendor answers |
|---|---|---|---|
| **Board complexity** | Much lower. The #4755, #2011, U4 boost, L1, F1 path, switch path and VBAT sense could go. The board still needs a 5 V USB input (connector, CC resistors if USB-C, ESD protection, input fuse or PTC, bulk capacitance) — a new, smaller input section that also needs CAD and review | Higher than v2.1: an OV barrier that meets V22-1 (no DS-qualified part found yet), an independent battery measurement (V22-2), FB re-route (V22-3), a hardware charge-temperature cut-off with an external sensor (V22-4) | None now; complexity decided later |
| **V22-1 (P1b over-voltage)** | Our boost is gone, so F-1/F-1b disappear. A **new** question replaces it: the bank's or adapter's own output in a fault is UNKNOWN (consumer products rarely publish OV behaviour). Our 5 V loads need 4.5–5.5 V (PMS5003 MFR; SK6812 5.5 V abs; AHCT125 4.5–5.5 V DS). USB 2.0 allows 4.75–5.25 V at the source (spec, not re-read here: ASSUME) | Must be solved on our board; no option meets it from DS guarantees so far | Still OPEN; vendor answers might bound FB-open/OVP behaviour, or might not |
| **V22-2 (battery reading)** | Not needed as a safety item (no battery on our board). A bank's charge level is not readable over plain USB (ASSUME) | Required | OPEN |
| **V22-3 (FB routing)** | Gone (no boost) | Required | OPEN |
| **V22-4 (P6 charge temperature)** | **Moves to the bank's own charger and protection** (UNKNOWN for a specific bank; depends on the product's certification and documentation). Wall adapter: no battery, so P6 does not apply | Required: external sensor + hardware cut-off; window calc preliminary | OPEN |
| **New checks this direction needs** | (a) **Low-current auto-shutoff:** many banks switch off below some load current (threshold UNKNOWN per product); our M1 is about 264 mA at 5 V (CALC, POWER-BUDGET), but any low-power or sleep mode could fall below it. Needs the bank's manual or an "always-on/low-current" mode. (b) 5 V tolerance vs our 4.5–5.5 V parts, at our peak load and cable drop. (c) Peak current: M2 ≈ 745 mA at 5 V (CALC) within the bank port rating (MFR of the chosen bank). (d) **Cable/connector strain** in a wall mount (strain relief, retention, cable exit in the case). (e) Back-powering (P9, AHCT125 no Ioff) still applies when USB is plugged into the XIAO | All of V22-1..4 plus F1 coordination, M-2, M-3, U4 pin 1, KiCad 8/9 ERC, JLC DFM | — |
| **Portability** | Bank: portable, but a separate box and cable on the wall unit. Adapter: fixed to an outlet | Fully self-contained | — |
| **Runtime (CALC, ASSUME)** | At M1 (5 V × 0.264 A = 1.32 W; old 2.42 in OLED figure, so conservative): **5,000 mAh bank ≈ 11–13 h; 10,000 mAh ≈ 22–25 h**. Assumes rated mAh at 3.7 V and 80–90 % bank conversion efficiency (ASSUME); real banks vary. Adapter: unlimited | About 4.2 h at M1 on the 2000 mAh pack (CALC, POWER-BUDGET §5) | — |
| **Cost uncertainty** | Removes #4755, #2011 and boost parts; adds a bank or adapter and USB input parts. Net cost UNKNOWN (no prices checked) | Adds parts (OV barrier, sensor, comparator or new charger, gauge); UNKNOWN and likely higher | None now |
| **Evidence needed** | Chosen bank's manual: output voltage range, port current, low-current behaviour, certification marks; a USB input section designed and reviewed; updated fault analysis for USB-in faults | Guaranteed DS values closing V22-1..4 (status file §3), vendor answers, full ERC/DFM, qualified review | TI/ADI/Adafruit replies (questions drafted, **not posted**; the owner would post them) |
| **Fit with Dec 18 order / Jan 7 due date** | Most plausible of the three, because the power section becomes much simpler. Still needs a CAD change, checks and review before any order — **not guaranteed** | Unlikely by Dec 18: V22-1 has no DS-qualified solution yet; P6 needs a new sub-circuit | Misses Dec 18 unless answers arrive quickly (response times UNKNOWN) |

## What does not change with any direction

- The v2.1 candidate stays **NOT APPROVED** for manufacture, charging or power-up.
- Firmware is not protection; calculations and tool-assisted reviews do not establish safety.
- A qualified review is still needed before anything is called reviewed (status file §6).

## Decision needed (owner)

Choose 0, 1 or 2. If 0: also choose bank (portable) or adapter (fixed). This document does not choose.
