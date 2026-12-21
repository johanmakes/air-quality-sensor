# Round 35 verification — v3.0 EXPLORATION (9 Dec 2026) — NOT FOR MANUFACTURE

Nothing has been built, powered or measured. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. There are **no TEST results**. This answers the review's round-34 reply, items 1–5, in its order.

## Correction to round 34 (X1-D)
Round 34 said that PMS TX reaches the XIAO "through R11 1 kΩ". **That was wrong.** In CAD, R11 sits on the other line: XIAO TX (D6) → R11 → PMS RX. The line PMS TX → XIAO RX (D7) had **no series resistor**.
- Case D (JP1 removed, charger only) therefore had no resistor at all. The current was limited only by the PMS5003 output drive, which is UNKNOWN.
- Case C (XIAO powered, PMS unpowered) is the one R11 covers.
- The fix is applied in §2.

## 1. X11 — eFuse IN-OUT short and independent backup (`calc/x11_backup_r35.py`)
Fuse data: Littelfuse 466 series (1206), DS rev 05/18/15.
- Nominal cold R: 1.5 A = 0.046 Ω, 2 A = 0.030 Ω, 3 A = 0.019 Ω. A maximum R is not given.
- Opening time: at 100 % of rating ≥ 4 h; at 200 % ≤ 5 s; at 300 % ≤ 0.2 s. Between 100 % and 200 % the DS gives **no opening time**.
- Re-rating: 0.75 for continuous use, × 0.80 at 70 °C (DS example). At 60 °C I used 0.65 (ASSUME).

| Fuse | Continuous limit at 60 °C | Normal 0.866 A | Opens ≤ 5 s at | X3 cost |
|---|---|---|---|---|
| 466 1.5 A | 0.98 A | OK | ≥ 3.0 A | −40 mV |
| 466 2 A | 1.30 A | OK | ≥ 4.0 A | −26 mV |
| 466 3 A ("above ILIM max") | 1.95 A | OK | ≥ 6.0 A | −16 mV |

**Normal coordination.** U5 limits at 1.80–2.20 A. With ITIMER open it responds fast, turns off and retries about every 110 ms (DS), so the average fuse current stays low and the fuse should not open in a limited overload (CALC).

**Backup value.** Assume U5 is shorted and the 5V side is also shorted. The current is then whatever the charger's OCP allows, which is UNKNOWN.
- A fuse "above ILIM max" (3 A) needs **≥ 6 A for 5 s** to open. A USB-C charger rated 3 A will not reliably deliver that, so the 3 A fuse is **not an effective backup** on USB-C chargers (CALC from the DS table).
- Only the 1.5 A fuse opens at a plausible 3 A fault. It costs 40 mV of X3, which is already negative (§3).

**OVP crowbar (idea, not in CAD).**
- Ahead of U5 it would fire on every normal plug-in, because the ring reaches 5.75–7.56 V.
- Behind U5 it only acts when U5 is shorted.
- It must then hold the charger's short-circuit current, about 3 W at 3 A, for as long as the fuse fails to open. That may be indefinitely with a fold-back OCP. No part is chosen.

**Status: X11 OPEN.** On a USB-C charger, no fuse-only backup is both effective and X3-neutral. The charger's OCP is not claimed as protection.

## 2. X1-D — PMS TX into an unpowered XIAO (CAD changed)
ESP32-S3 DS v2.2, Table 5-4 (3.3 V, 25 °C):
- CIN 2 pF typ; VIL max 0.25 × VDD; VIH min 0.75 × VDD; IIL/IIH 50 nA max.
- RPU **45 kΩ typ, no min or max given**.
- Table 5-1 abs max covers the power pins (−0.3 to 3.6 V).
- There is **no specification for a pin driven while the chip is unpowered**. Phantom-power current limit: UNKNOWN.

PMS5003 data lines are 3.3 V TTL (MFR).

**Fix applied:** **R27 10 kΩ** in series, PMS TX → XIAO RX (new net PMS_TX_MCU).
- Injection into an unpowered pin: (3.3 − ~0.5) / 10 k ≈ **0.28 mA**, down from unlimited (CALC). The effect of that on the ESP32-S3 is UNKNOWN; the DS is silent.
- UART timing at 9600 baud: τ = 10 k × (2 pF DS + ~10 pF trace, ASSUME) ≈ 0.12 µs against a 104 µs bit, which is negligible (CALC).
- Low level with the ESP32 RX pull-up on (45 k typ): 3.3 × 10/55 ≈ 0.60 V against VIL max 0.825 V. That margin depends on RPU min, which is UNKNOWN. So firmware should leave the RX pull-up off. This is a **functional** setting, not a protection.
- 22 kΩ was rejected: with the pull-up on, it gives ≈ 1.08 V, above VIL.

**R11 (case C) is unchanged at 1 kΩ.** The PMS RX input's pull-up and VIL are UNKNOWN (not in the PMS DS), so a larger R11 could break the logic low. Injection into an unpowered PMS RX is (3.3 − 0.6)/1 k ≈ 2.7 mA (CALC); the PMS's limit is UNKNOWN. **OPEN.**

## 3. X3 — full worst case (`calc/x3_full_r35.py`)
Inputs:
- **Source:** 4.75 V, the vSafe5V minimum.
- **Cable:** USB Type-C Cable and Connector Spec **R1.3 §4.4.1** (read on p.123): "maximum allowable cable IR drop for ground … 250 mV and for VBUS … 500 mV through the cable to the cable's maximum rated VBUS current". Per Figure 4-1 this includes the contact resistance at both ends. A compliant 3 A cable is therefore ≤ 0.250 Ω loop, contacts included (spec limit).
- **Sink:** Table 4-3 (p.126) budgets 750 mV of IR drop at the sink.
- **Board:** U5 RON 45 mΩ max (DS); board copper ×1.137 for 60 °C; loads ×1.1 (5V 268 mA nominal, 3V3 500 mA).

| Case | V at PMS (need ≥ 4.50) | Source min needed |
|---|---|---|
| Spec limits, no fuse | **4.464 V (−36 mV) FAIL** | 4.784 V |
| + 466 1.5 A fuse | 4.422 V (−78 mV) | 4.824 V |
| + 466 3 A fuse | 4.447 V (−53 mV) | 4.801 V |
| Round-34 ASSUME cable (0.5 m 24 AWG + 0.11 Ω contacts) | 4.504 V (+4 mV) | 4.746 V |
| Spec limits, board copper halved | 4.480 V (−20 mV) | 4.769 V |
| Spec limits, 3V3 peak 350 mA instead of 500 | 4.519 V (+19 mV) | 4.732 V |

- **Copper cuts:** they recover at most ~16 mV in total (≈ 8 mV J1→U5, ≈ 8 mV U5→PMS). That cannot close −36 mV, so **no copper change was applied**. Nothing would justify it.
- **Snubber:** R26 is a shunt branch (VBUS_IN–R26–C19–GND). It carries no DC current and is **not** in the series path.
- **Real sources and cables:** under the USB specs alone, X3 **fails**. Passing needs:
  - a source documented at ≥ 4.79 V at 0.86 A with a spec-limit cable; or
  - a documented low-resistance cable. Cable resistance is rarely published, so this is UNKNOWN per cable.
  The owner's chargers document neither (A2 UNKNOWN).
- **Load reduction:** a 3V3 peak ≤ 350 mA passes by +19 mV. That would rely on firmware scheduling (no simultaneous Wi-Fi TX burst, display full-on and PMS start), and it is not a guarantee.
- **Robust option (proposal, not in CAD):** a regulated 5 V rail for the 4.5 V-minimum loads (PMS5003, AHCT125), for example a buck-boost. This would also let a 1.5 A backup fuse fit (§1). No part is chosen and its datasheet has not been read. This needs agreement.
- **X3 status: FAIL at spec limits. OPEN.** +4 mV is not accepted.

## 4. Display (Waveshare 3.5" capacitive touch LCD, SKU 29318)
Sources (MFR):
- **Product page:** SKU 29318, VCC 3.3 V/5 V via an on-board translator, ST7796S over 4-wire SPI, FT6336U over I²C. The pin table has 15 pins, including a separate 3V3 pin, TP_INT, SD_CS and MISO.
- **Wiki FAQ:** "operating current is about 63 mA" at 3.3 V.
- **Schematic:** read in round 34.

| Item | Status |
|---|---|
| Exact revision | **UNKNOWN**: not marked on the product page, wiki or schematic |
| Current | ~63 mA (MFR, typical wording); **maximum UNKNOWN** |
| BL | Active-high NPN switch, base via 1 kΩ (MFR schematic); LED current UNKNOWN; **disconnected (JP6 open)** |
| Touch I²C address | **UNKNOWN**; may clash with the shared sensor bus (BME680 at 0x77, others) |
| TP_INT, SD_CS, MISO | Not wired (polling touch; no TF card use) |

**CAD change (applied):** J9.9/J9.10 are now TP_SDA/TP_SCL, joined to SDA/SCL only through **JP7/JP8, open solder jumpers**. With BL and touch both unverified, both are now disconnected by default. The SPI LCD lines stay connected, because they are wired by MFR pin names.

## 5. X6 — ring (5.75–7.56 V CALC, round 34) vs every input-connected part
| Part (net) | Rating (source) | Peak seen | Result |
|---|---|---|---|
| J1 GCT USB4135 (VBUS_IN) | Voltage rating UNKNOWN (GCT drawing/spec not read) | 7.56 V | UNKNOWN |
| C15 1 µF 25 V X7R | 25 V (BOM value) | 7.56 V | OK on rating |
| C19 4.7 µF 25 V X7R | 25 V (BOM value) | 7.56 V | OK on rating |
| R26 1 Ω 0805 | Pulse energy ≈ 60–65 µJ per plug (round 33 CALC); pulse rating UNKNOWN (no MPN) | — | UNKNOWN |
| D3 TVS (NOT SELECTED, not fitted) | — | — | n/a |
| JP5 / F1 (DNP) | Copper | — | n/a |
| U5 IN (VBUS_F) | 28 V abs; slew 100/10 V/µs (DS) | 7.56 V, +5.7/−1.0 V/µs | Inside abs max (not immunity) |
| U5 EN/UVLO, OVLO pins | 6.5 V abs (DS) | 2.10 V / 1.59 V | Inside |
| R18 390 k, R23 374 k 0603 | Working-voltage rating UNKNOWN (generic, no MPN; typical 0603 parts are rated far above 8 V, ASSUME) | 7.56 V | ASSUME OK |
| R19/R20, D4 (CC lines) | Not on VBUS | — | n/a |
| 5V side (C17, C1, U6, loads) | Behind U5, which is off during the plug-in ring (tD,ON ≈ 1 ms DS) | — | Shielded on the first edge |

- **Re-applied step with U5 on** (bounce or a source step after turn-on): 115 µF on 5V behind the cable. ζ ≈ 0.47–2.4, with overshoot ≤ ~19 % of the step only at L 2.2 µH with the lowest R (CALC). Not modelled in the time domain.
- If U5 is shorted, the ring and any source overvoltage reach every 5V part (§1).
- **X6 status:** documented. OPEN on J1's rating and R26's pulse rating, both of which need MPNs and datasheets.

## 6. CAD changes this round
- **R27** 10 kΩ 0603 on PMS TX.
- **JP7/JP8** open on the touch I²C lines.
- No copper change for X3 (§3).
- The router left the 5V test-point branch and two small F.Cu GND islands open; these were fixed with locked copper after routing (`scripts/post_route_r35.py`: 5V track to TP2, two 0.6/0.3 mm GND vias).
- **DRC 0 violations / 0 unconnected** (KiCad 7). **ERC-lite 0 errors** (51 nets, 175 pins, 56 parts). Neither is proof of electrical correctness.

## 7. Blockers after round 35
| ID | Status |
|---|---|
| X11 backup | OPEN: no fuse-only backup is both effective on a 3 A USB-C charger and X3-neutral |
| X3 | **FAIL at USB spec limits (−36 mV)**; needs a regulated 5 V rail, a documented ≥ 4.79 V source, or a documented low-R cable |
| X1-D | Improved by R27 (0.28 mA, CALC); ESP32 unpowered-pin limit UNKNOWN |
| X1-C (R11) | OPEN: PMS RX pull-up/VIL UNKNOWN |
| X1 back-feed | OPEN, documented |
| X6 | Documented; J1 and R26 ratings UNKNOWN |
| Display | Revision/max current/touch address UNKNOWN; BL and touch disconnected (JP6/JP7/JP8 open) |
| Release checks | KiCad 8/9 ERC, full DFM, stencil (RPW p.74) not done; required before any release |

## 8. Evidence log (this round)
| Source | Used for |
|---|---|
| USB Type-C Cable and Connector Spec R1.3 (July 14 2017), p.123 §4.4.1, p.124 Fig 4-1, p.126 Table 4-3 (TI E2E mirror, read in the browser) | Cable IR drop limits, sink IR budget |
| ESP32-S3 Datasheet v2.2, Tables 5-1 and 5-4 (Espressif HTML) | CIN, VIL/VIH, RPU, IIL; no unpowered-pin spec |
| Littelfuse 466 series DS rev 05/18/15 | Fuse cold R, opening times, re-rating |
| Waveshare product page SKU 29318 + wiki | Pins, interface, ~63 mA, no revision, no address |
| TI SLVSFC9C | ILIM, tD,ON, RON (round 34) |
