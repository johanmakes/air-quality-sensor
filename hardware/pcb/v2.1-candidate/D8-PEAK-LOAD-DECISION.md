# D8 — Peak load at low battery: keep TPS610333, define an operating envelope

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026 (overnight follow-up to SR-21).
- **Status:** desk analysis only. **No CAD change.**

## Problem

After correcting U4's input to the BAT node (SR-21), U4 cannot supply the worst-case combined peak M2b at a low battery. M2b is 881 mA on 5V: OLED fully lit, Wi-Fi TX, LED white, buzzer and PMS start all at once. M2b exceeds U4's capability below about a 3.4 V cell, and M2 has only +3 % at a 3.0 V cell (CALC).

## Is the OLED current real?

Yes. Two independent manufacturer sources agree:

| Source | Figure | Converted to the module's 3.3 V input |
|---|---|---|
| Waveshare 2.42 in module wiki (MFR) | about 196 mA full-on at 3.3 V | — |
| DM-OLED24-630 2.42 in SSD1309 datasheet (MFR, displaymodule.com) | Panel VCC 13 V: 100 % on 31.7 typ / **39.6 mA max**; 50 % 26.5 max; 30 % 19.1 max | Through the module's on-board boost (efficiency 0.75–0.85, ASSUME): about 184–208 mA full-on, about 120–140 mA at 50 %, about 85–100 mA at 30 % (CALC) |

A "lower-current 2.42 in module" does not really exist: the current is set by the panel and by how many pixels are lit. A smaller panel would reduce it.

## Options considered

| Option | Effect on M2b | Effect on battery / fuse | Verdict |
|---|---|---|---|
| **K. Keep TPS610333, define an operating envelope** (below) | M2b is not allowed by the envelope. If it happens anyway, U4 hits its current limit and 5V sags (brown-out → XIAO reset → load drops). | U4's valley limit (≤ 2.25 A at 3.6 V, DS) also caps the battery current near the pack 1C (2.0 A) and F1's rating. **This is a hardware cap on battery current.** | **Recommended** |
| T. Switch to TPS61235P (fixed 5.0/5.1/5.2 V, valley 6.5–9.5 A, OVP 5.60–5.93 V, VQFN-9, LCSC C544673) | Plenty of capability (CALC about 2.9 A at a 2.5 V BAT node) | **Removes the cap:** M2b would then draw 1.9–2.1 A at a 3.0 V cell (> pack 1C, F1 140 %), and a fault could draw much more. Its recommended VIN max is VOUT − 0.6 V = 4.4 V at VOUT min 5.0 V, but the BQ24074 OUT can be 4.5 V with USB (DS VO(REG) max): **outside the recommended range.** FB must be tied to VOUT, so the open-FB fault class remains. | **Rejected**: makes the battery side worse |
| R. Lower the path resistance | Each 0.1 Ω saved adds about 0.17–0.2 V at the BAT node | Helps all modes | Desk only: most of the 0.237 Ω is ASSUME (PCM, charger FET, wiring). Short, thick wires to J2/J3 are cheap and worth specifying. |
| S. Smaller OLED | Removes most of the OLED term | — | Product decision (the 2.42 in screen was the student's choice); not changed |

## Operating envelope (option K)

These are **load-scheduling rules, not protection** (P8). The hardware protections are PCM → BQ24074 short-circuit cut-off → F1 → U4 current limit. They are what bound a fault.

1. **Low-battery cut-off on the BAT node:** VBAT_ADC (BAT/2) measures U4's actual input.
   - Stop Wi-Fi TX, buzzer and LED white when BAT under load < 3.2 V.
   - Shut down when BAT < 3.0 V.
   - Thresholds are CALC from section 3 of the calc output; they need bench confirmation.
2. **OLED:** limit the lit area to about 30 % (≤ about 100 mA, CALC) and use a reduced contrast. Never use full-white screens.
3. **Never overlap the following:**
   - Wi-Fi TX bursts with the PMS fan start;
   - the buzzer with the LED at full white.
4. **Start the PMS5003** at least 2 s after boot, with Wi-Fi idle.

Envelope load (M2 with OLED ≤ 30 %): about 0.785 A peak (CALC). U4 margin at a 3.3 V cell: +10 %; at 3.0 V: −3 %. **So the cut-off in rule 1 must act before the cell reaches about 3.2 V under load.**

## What this does NOT fix

- P1b (FB-open over-voltage) is unchanged.
- If firmware fails, M2b can occur. Then 5V sags and the board browns out. **This is not a hazard on paper**, because U4's current limit caps the battery current. U4's limit below VIN 3.6 V is UNKNOWN (M-2).
- At about 2.2–2.6 A average input, F1 is at 110–130 % of its 2 A rating. The fuse's time to open in that range is not specified (M-6).

## Review status

No board change, so no reviewer agreement is needed for CAD. The reasoning is open to outside review.
