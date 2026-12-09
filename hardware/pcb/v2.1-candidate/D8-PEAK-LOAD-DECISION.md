# D8 — Peak load at low battery: load management (rev 2)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026, overnight.
- **Rev 2** follows a review comment. Rev 1 wrongly called U4's current limit a "hardware cap" on battery current. That claim is **withdrawn**.
- **No CAD change.** F1 and the PCB are unchanged.

## 1. Problem

U4's input is the **BAT node**: the cell voltage minus the drop across the pack PCM, the BQ24074 FET, the wiring, F1 and the switch. That path is about 0.237 Ω, mostly ASSUME. Once this drop is included (SR-21), the worst-case peak loads leave little or no headroom at a low battery.

## 2. Current breakdown

Source: `calc/calc-output-v2.1.txt` §3b, CALC.

**Equations** (boost in continuous conduction, losses lumped into η):

- I_in = I_L,avg = V_OUT · I_OUT / (η · V_IN). This is the battery current through F1.
- V_IN = V_cell − I_in · R_path, solved together with the line above.
- D = 1 − V_IN · η / V_OUT
- ΔI_L = V_IN · D / (L · f_SW)
- I_L,valley = I_L,avg − ΔI_L/2
- I_L,peak = I_L,avg + ΔI_L/2

**Inputs:**
- V_OUT 5.07 V (DS max, the worst case for current).
- η 0.85 (ASSUME).
- L 0.8–1.2 µH (DS Coilcraft ±20 %).
- f_SW 2.0–2.8 MHz (DS, at VIN 3.6 V only).

| Mode (I_OUT on 5V) | Cell | BAT node | I_in avg (battery) | I_L valley | I_L peak | vs ILIM valley 1.55 A |
|---|---|---|---|---|---|---|
| M1 (0.264 A) | 3.0 V | 2.87 V | 0.55 A | 0.08–0.33 A | 0.77–1.01 A | far below |
| M1 | 4.2 V | 4.11 V | 0.38 A | −0.02–0.19 A | 0.57–0.78 A | far below (current reverses: normal in forced PWM) |
| M2 (0.745 A) | 3.0 V | 2.59 V | 1.71 A | 1.26–1.50 A | 1.93–2.17 A | close |
| M2 | 3.3 V | 2.94 V | 1.51 A | 1.05–1.29 A | 1.73–1.98 A | below |
| M2 | 3.7 V | 3.39 V | 1.31 A | 0.85–1.09 A | 1.53–1.77 A | below |
| M2b (0.881 A) | 3.0 V | 2.50 V | (2.10 A if unlimited) | 1.65–1.89 A | 2.32–2.56 A | **above → U4 limits, 5V sags** |
| M2b | 3.3 V | 2.86 V | 1.84 A | 1.37–1.61 A | 2.06–2.30 A | **may reach the limit** |
| M2b | 3.7 V | 3.32 V | 1.58 A | 1.12–1.36 A | 1.80–2.04 A | below |
| M2b | 4.2 V | 3.88 V | 1.36 A | 0.93–1.15 A | 1.56–1.78 A | below |

## 3. TPS610333 current limit: what is guaranteed

Source: DS SLVSGI6D rev D.

| Figure | Value | Conditions | Status |
|---|---|---|---|
| Valley current limit, min / typ / max | 1.55 / 1.85 / 2.25 A | **VIN = 3.6 V, VOUT = 5.0 V** (§7.5) | Guaranteed only at these conditions. TJ range as for the §7.5 table. |
| Valley limit at any other VIN (2.5–3.5 V, 3.7–4.5 V) | — | — | **UNKNOWN.** §7.6 has no ILIM-vs-VIN plot. **Not extrapolated.** |
| Pre-charge current | 330 mA typ | VIN 1.8–5.5 V, VOUT < 0.4 V | Typical only |
| Max pre-charge current | 800 typ / 1100 max mA (table) | VIN 2.4 V, VOUT > 0.4 V | The DS text (§8.3.2) says "900 mA typical": internal inconsistency |

**Therefore:** U4's limit **may** reduce battery current when the load exceeds what U4 can deliver. Below VIN 3.6 V this is **UNPROVEN**. It must not be counted as a hardware limit on battery current. The hardware protections in the battery path are:
- the pack PCM (thresholds UNKNOWN);
- the BQ24074 battery-path short-circuit cut-off (DS, 250 µs deglitch);
- F1.

**F1 is not shown to be coordinated with these** (M-6). F1 stays at 2 A. The outside review also advised against raising it to 2.5–3 A.

## 4. OLED boundary (M2b)

- **Rail:** the OLED is fed from **3V3**: J9.2, from the XIAO's SGM6029 regulator, which is fed from 5V through D1 and the XIAO's own diode (CAD).
- **Waveshare 2.42 in module:** about **196 mA all pixels on, at the module's 3.3 V input** (MFR, wiki). This figure already includes the module's own 3.3 V → 13 V converter losses.
- **DM-OLED24-630 datasheet:** gives the **panel** current at VCC 13 V: 100 % on, 31.7 typ / 39.6 mA max (MFR).
  - Converted to the module's 3.3 V input: 13 × 0.0396 / (3.3 × η_module).
  - With η_module 0.75–0.85 (ASSUME), that is **184–208 mA**.
  - The two sources are consistent.
- **On the 5V rail:**
  - M2b uses OLED 196 mA instead of 60 mA, so +136 mA at 3V3.
  - Through the SGM6029 (η 0.85 ASSUME, input 3.86 V), that is about +136 mA at 5V.
  - So M2b = 0.881 A vs M2 0.745 A (CALC).
- **Our generic module is unidentified.** Similar current is assumed until it is documented or measured.

## 5. Decision: load management (not a safety control)

- Keep U4 = TPS610333.
- A stronger boost (TPS61235P, valley 6.5–9.5 A, LCSC C544673) was **not** chosen:
  - it raises the possible battery and fault currents;
  - its recommended VIN max (VOUT − 0.6 V = 4.4 V at VOUT min 5.0 V) is below the BQ24074 OUT maximum with USB (4.5 V, DS);
  - its FB pin must still be tied to VOUT, so the open-FB fault class remains.

**Load-management rules.** These are firmware operating limits. They keep the device inside the analysed range. **They are not protection (P8)**: if the firmware fails, protection still rests on the PCM, the BQ24074 and F1.

1. Measure the BAT node with VBAT_ADC:
   - Below 3.2 V under load: no Wi-Fi TX bursts, no buzzer, no LED white.
   - Below 3.0 V: shut down.
   - The thresholds are CALC and need bench confirmation.
2. OLED: at most about 30 % of pixels lit, at reduced contrast. Never use full-white screens.
3. Never overlap Wi-Fi TX with the PMS fan start, or the buzzer with LED white.
4. Start the PMS at least 2 s after boot, with Wi-Fi idle.

**Rounds 7–8 refinement (9 Dec; see `PATH-RESISTANCE.md` §6).**
- R_path is 235 / 296 / 531 mΩ (low / nominal / **assumed high-case**). The 237 mΩ used above is near the low bound.
- VBAT_ADC (ADC1, ATTEN3) has a worst-case error of about ±198 mV at the BAT node. ±148 mV of that is DS/CALC; the temperature and Wi-Fi share is ASSUME.
- **Gate peak events at ≥ 3.6 V** on a reading taken in the M1 baseline state, with 0.1 V hysteresis. Use **≥ 3.7 V** if the load at the sample is not fixed.
- Rule 1's "below 3.2 V under load" is **not reliable for Wi-Fi TX**: the 5 ms input filter hides bursts shorter than a few ms. It is kept only as a secondary check for long steps (> 25 ms).
- The 3.0 V shutdown is unchanged.
- M2b stays forbidden.

## 6. What this does not fix

- P1b (FB-open over-voltage).
- Fuse coordination (M-6).
- ILIM below 3.6 V (M-2).
- If the rules fail at a low battery, 5V sags and the board browns out. Whether U4 then limits the battery current is **not established**.
