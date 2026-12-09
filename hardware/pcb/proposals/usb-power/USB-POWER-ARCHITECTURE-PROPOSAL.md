# USB power-bank architecture — proposal (9 Dec 2026)

**PROPOSAL ONLY — NOT A DESIGN. NOT APPROVED FOR MANUFACTURE, CHARGING OR POWER-UP.**

I chose direction 0: a portable, store-bought USB power bank. This note defines what a future board would need. **No CAD, BOM, firmware or case file was changed. v1.4 and the v2.1 candidate are unchanged. Nothing is ordered. Nothing here is validated.** Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. No prices or stock were checked.

## 1. Architecture

```
 [Certified USB power bank]          (bank's own cell, charger, protection: bank MFR)
          │ USB cable (A-to-C or C-to-C), strain-relieved at the case
          ▼
 ┌──────────── our board ─────────────────────────────────────────────────┐
 │ J_USB  USB-C receptacle (power-only sink)                              │
 │   CC1, CC2 ── 5.1 kΩ ── GND  (Rd, so a C-to-C source turns on 5 V)    │
 │   VBUS ── ESD/TVS ── fuse or PTC ── bulk C ── board 5V                 │
 │                                              │                          │
 │      ┌───────────────┬──────────────┬────────┼──────────┬───────────┐  │
 │   PMS5003        MiCS5524        SK6812   buzzer    AHCT125 (VCC)     │
 │                                              │                          │
 │                         D1 (Schottky, or a lower-drop ideal diode)      │
 │                                              ▼                          │
 │                           XIAO 5V pin ── (XIAO diode, ASSUME) ── SGM6029 ── 3V3 │
 │                                              ▲            (ESP32-S3, #938 OLED, BME680) │
 │                           XIAO USB-C (programming only; its VBUS is blocked from   │
 │                           board 5V by D1)                                          │
 └────────────────────────────────────────────────────────────────────────┘
```

**Decision in this note: 5 V enters through a dedicated USB-C on our board, not through the XIAO's USB-C.** Reasons:
- The board's 5 V loads (≈ 0.3 A typical, ≈ 0.8 A peak, CALC §4) would otherwise flow out of the XIAO's 5V pin through the XIAO's own connector and traces. Their current rating is not published (UNKNOWN).
- Our own input can carry the ESD, fuse/PTC and bulk capacitance we choose and document.
- The XIAO's USB-C stays free for programming, and D1 keeps the laptop's VBUS and the bank apart.

**XIAO 5V pin (MFR + ASSUME).** Seeed's expansion-board guidance (Seeed blog, 24 Nov 2025, "Using a Schottky Diode to Prevent Power Backfeeding"; Seeed forum thread 273498 quoting the wiki) is to feed an external 5 V into the XIAO 5V pin through a Schottky diode, anode at the external supply and cathode at the 5V pin, so the USB VBUS does not back-feed the external supply. That implies the 5V pin is tied to the XIAO's USB VBUS (**ASSUME**: not stated directly in the pages read; the Seeed schematic should be re-read before CAD). Our v2.1 already does this with D1 (1N5817). The v2.1 calc also assumes a 0.6 V XIAO-internal diode before the SGM6029 (ASSUME); this matters for low-voltage headroom (§4).

**P9 back-powering (AHCT125 has no Ioff: DS SCLS264, UNKNOWN behaviour unpowered).** The case remains: XIAO powered from its own USB (programming) while the bank is unplugged, so board 5V is off and 3V3 GPIOs drive the unpowered AHCT125 inputs. Options for the future CAD (none chosen):
- (a) Replace the AHCT125 with a level shifter or buffer whose DS specifies **Ioff** (partial-power-down) and that accepts 3.3 V inputs with 5 V outputs. Part UNKNOWN; must be read from a DS.
- (b) Power the buffer so it is always powered whenever the XIAO is (e.g., from the XIAO side), checking the output levels against the SK6812/buzzer limits.
- (c) Procedure "plug the bank in when programming" is **not** protection.
P9 stays **OPEN**.

## 2. Bank requirements (what the bank's own documents must show)

| # | Requirement | Why | Evidence that would show it |
|---|---|---|---|
| B1 | 5 V output stays ≥ the value needed at the board (see §4: ≥ about 4.9 V at 0.8 A if the cable is 0.45 Ω; lower is fine with a shorter, thicker cable) and ≤ 5.25 V | PMS5003 4.5–5.5 V (MFR), AHCT125 4.5–5.5 V (DS), SK6812 3.7–5.5 V (DS; owner's figures, 3.7 V min not re-read here), XIAO SGM6029 VIN 5.5 V rec / 6 V abs (DS per earlier notes; re-read) | Bank MFR spec "5 V ± x %" at rated current; or a published load-regulation figure. **Usually not published (UNKNOWN)** |
| B2 | Port rating ≥ 1 A continuous (M2 ≈ 0.72–0.79 A at 5 V, CALC) | Peak load | Bank label/MFR spec (e.g., "5 V ⎓ 2 A") |
| B3 | **No low-current auto-shutoff** at M1 ≈ 0.27 A or any low-power mode (v2.1 M4 ≈ 89 mA), or a documented "always-on / low-current" mode | Many banks switch off below a threshold (value per product UNKNOWN) | Bank manual stating a low-current / trickle / always-on mode and its time limit (some modes time out: UNKNOWN) |
| B4 | Pass-through: may it power the board while it is itself charging? | Wall-plugged use | Bank manual. Not required; note only |
| B5 | Safety certification and documentation from a known brand | P6 and over-voltage move to the bank | Marks and a user manual; no AI review can confirm these |
| B6 | Capacity for the runtime wanted (§4) | Runtime | Bank label (mAh at 3.7 V, and ideally Wh or "rated capacity at 5 V") |

## 3. USB input on our board (requirements, no parts chosen)

| Item | Requirement | Notes / open |
|---|---|---|
| Connector | USB-C receptacle, through-hole or with mechanical posts for retention; footprint from the MFR drawing | Wall mount: the cable will be pulled. Strain relief in the case (clamp or channel) is **required**. Connector part UNKNOWN |
| CC | 5.1 kΩ to GND on CC1 and CC2 (Rd), each on its own resistor | Needed for a C-to-C cable to get 5 V; harmless with A-to-C. No PD negotiation, so a PD bank stays at 5 V (USB Type-C spec behaviour: ASSUME, spec not re-read) |
| ESD | TVS/ESD diode on VBUS (and CC) rated for the USB 5 V line | Part UNKNOWN; standoff above 5.25 V, clamp below the lowest 5 V-load abs max is **not achievable for a fault source** — ESD only |
| Over-current | Fuse or PTC after the ESD part | Its hold current ≥ M2 peak, its resistance counts in the drop (§4), trip vs connector/trace rating. F1 (0251002) could be re-used only after a new coordination calc. UNKNOWN |
| Reverse polarity | Not needed for a keyed USB connector with a compliant cable (ASSUME) | A damaged or non-compliant cable is outside this |
| Bulk capacitance and plug-in transient | Bulk C on board 5V for the PMS fan start and Wi-Fi bursts; USB limits the capacitance a device may present at attach (spec value not re-read: ASSUME about 10 µF) | Hot-plug ringing with ceramic caps and a long cable can overshoot (no data: UNKNOWN). Needs a small series element or a soft-start load switch, decided at CAD with evidence |
| Over-voltage | The bank becomes the 5 V source. **Its fault behaviour is UNKNOWN.** Our board has no regulator of its own on 5 V | Optional: an OVP load switch at the input. Same timing-evidence problem as P1b (typical-only timing). A requirement must be written before CAD: either "bank fault is out of scope (certified product)" or an input OVP with a guaranteed response |
| D1 | Keep a Schottky, or use a lower-drop ideal diode/load switch | §4 shows the XIAO input headroom is tight |

5 V part limits on board 5V: PMS5003 4.5–5.5 V (MFR manual V2.3); SK6812 3.7–5.5 V (owner's figure; Opsco DS abs max 5.5 V per earlier notes); SN74AHCT125 VCC 4.5–5.5 V, abs 7 V (DS); buzzer AI-1223-TWT-5V (MFR, rated 5 V; range not read); MiCS5524 breakout supply limit UNKNOWN (M-15); XIAO via D1 → SGM6029 (VIN max per DS, re-read before CAD).

## 4. Power budget with the #938 OLED (CALC; script `calc/usb_power_calc.py`, output beside it)

Inputs: the v2.1 load list (POWER-BUDGET.md) with the 2.42 in OLED replaced by the Adafruit #938: 25 mA typical (MFR "~25 mA in practice"), 40 mA peak (MFR "~40 mA on average" — **not a maximum; full-on UNKNOWN**, ASSUME 40 mA). SGM6029 efficiency 0.85–0.88 (ASSUME). D1 0.30–0.45 V (DS). XIAO diode 0.6 V (ASSUME).

| Mode | 3V3 | 5 V current at 5.00 V | Worst 5 V current | Board 5V worst case |
|---|---|---|---|---|
| M1 all on | 136 mA | **266 mA** | 279 mA | **4.62 V** |
| M2 peak (TX + LED + buzzer + fan start) | 420 mA | **718 mA** | 793 mA | **4.39 V** |

Worst case = bank at 4.75 V (USB minimum, ASSUME) with 0.45 Ω total path (cable 0.30 + PTC 0.15, both ASSUME).

**Finding (CALC):** at that worst case **M2 drops board 5V to about 4.39 V, below the 4.5 V minimum of the PMS5003 and AHCT125**, and the XIAO's regulator input falls to about 4.39 − 0.45 − 0.6 ≈ 3.3 V, so 3V3 regulation is **not shown**. To keep ≥ 4.5 V at 0.79 A from a 4.75 V bank, the total path resistance must be ≤ about **0.31 Ω**, or the bank must hold ≥ about 4.9 V at 0.8 A with 0.45 Ω. This makes B1 and the cable a real requirement, and favours a lower-drop D1.

**Runtime at M1 (1.33 W at 5 V)**, bank capacity rated at 3.7 V, 80–90 % conversion (ASSUME):

| Bank | Usable energy | M1 runtime |
|---|---|---|
| 5,000 mAh | 14.8–16.7 Wh | **≈ 11–12.5 h** |
| 10,000 mAh | 29.6–33.3 Wh | **≈ 22–25 h** |
| 20,000 mAh | 59.2–66.6 Wh | **≈ 44–50 h** |

Firmware duty-cycling (PMS sleep, Wi-Fi off) would lengthen this but raises the B3 auto-shutoff risk.

## 5. Bank vs wall adapter (fallback)

| | Power bank | Wall adapter |
|---|---|---|
| Portability | Portable; a box and cable beside the unit | Fixed near an outlet |
| Runtime | Limited (§4) | Unlimited |
| Charge safety (P6) | Bank's own charger (UNKNOWN per product) | No battery: P6 does not apply |
| Auto-shutoff (B3) | Risk | None (ASSUME) |
| Voltage under load (B1) | Usually unpublished | Adapter label often gives 5 V at rated current; regulation still UNKNOWN |
| Board design | Same USB input | Same USB input: the board does not change |

Because the board input is the same, the adapter is a no-CAD fallback if a suitable bank cannot be documented.

## 6. Parts that may be removed in a future design (nothing removed yet)

| Ref | Part | Why it could go |
|---|---|---|
| — | Adafruit #4755 charger module, J2 header | No battery on our board |
| — | Adafruit #2011 battery pack | Same |
| U4 | TPS610333 boost | Bank supplies 5 V |
| L1 | XEL4020 inductor | Boost removed |
| C9, C12, C13, C14 (boost input/output caps) | Some may stay as 5V bulk | Re-evaluate at CAD |
| F1 | 0251002 fuse in the battery line | Replaced by a USB-input fuse/PTC (could be the same part only after a new calc) |
| J3 + switch path (NKK rocker) | Power switch | Optional: the bank button or cable acts as on/off; keep if wanted (then it switches USB 5 V) |
| R1, R2, C3 (VBAT divider), VBAT_ADC use of GPIO2 | Battery sense | No battery; frees GPIO2 (ADC1) — could help P9 or other uses |
| TP1 (BAT) | Test point | No BAT net |
| BOOST_IC rule area, boost fine-pitch rule | CAD rules | No fine-pitch boost |

M-20 and V22-2 disappear with the VBAT divider. V22-1, V22-3 and V22-4 are replaced by the input and bank requirements above.

## 7. Open questions

1. Is the bank's own fault behaviour (over-voltage, over-current) accepted as **out of scope** for a certified product, or must our input add OVP (with guaranteed timing)? (Decides the input section.)
2. Which bank, with documents showing B1–B3? (Owner choice; no product named here.)
3. XIAO 5V-pin/VBUS wiring and internal diode: re-read the Seeed XIAO ESP32-S3 schematic.
4. SGM6029 variant (0.6 A or 1 A) and its VIN range/dropout at ≈ 3.3–3.9 V input.
5. D1: Schottky or an ideal-diode/load-switch part (lower drop), with its reverse-blocking DS spec.
6. P9: Ioff-rated buffer or a different supply arrangement.
7. #938 full-on current (M-22) and SSD1306 VBAT (NOT VERIFIED).
8. MiCS5524 breakout supply limit (M-15); buzzer voltage range.
9. USB-C connector and case strain relief design; case change (battery bay no longer needed).
10. Is the J3 power switch kept?

## 8. Evidence needed before any CAD

1. A second review of this note and a decision on question 1 (input OVP or bank out of scope).
2. Seeed XIAO ESP32-S3 schematic re-read for the 5V pin, VBUS and the internal diode; SGM6029 DS re-read (variant, VIN, dropout).
3. DS for each new input part (connector drawing, ESD part, fuse/PTC, D1 replacement if any, Ioff buffer if (a)).
4. A path-resistance budget (cable, connector, PTC, D1) that keeps board 5V ≥ 4.5 V at M2 for the bank minimum chosen; and the 3V3 headroom at that voltage.
5. A requirements matrix and fault analysis rewritten for USB input (cable pull, connector short, ESD, D1 short/open, PTC behaviour, P9).
6. Then KiCad changes in a **new** folder (v1.4 and v2.1 unchanged), DRC + real KiCad 8/9 ERC, JLC preview — and still no power-up approval.
