# P1b: single-fault over-voltage on 5V — options compared

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP.** Analysis only: nothing selected, nothing implemented. **P1b is NOT MET.** v1.4 is unchanged. All other blockers stay (P6, M-2, F1, M-3, M-20, M-22, U4 pin 1, KiCad 8/9 ERC, JLC preview).

**Reused work (not redone):**
- the earlier architecture-decision notes (DC1–DC7, F1–F8, the 200 µF estimate and its 9 assumptions)
- `DESIGN-DECISIONS.md` D3 concept table
- `FAULT-ANALYSIS.md` F-1
- `calc/aqs_v21_calc.py` §4/§4b

## 1. Requirement and the 5.5 V loads

P1b: no single credible fault may raise 5V above **5.5 V**.

| 5.5 V-limited load | Limit | Source |
|---|---|---|
| SK6812 (Opsco) | VDD 3.7–5.5 V | DS |
| PMS5003 | 4.5/5.0/5.5 V | DS |
| XIAO via SGM6029 | 5.5 V recommended, 6 V abs | DS |
| SN74AHCT125 | 7 V abs | DS (not limiting) |
| MiCS5524 breakout | UNKNOWN | — |

## 2. What TPS610333 OVP does NOT guarantee (DS SLVSGI6D)

- **Threshold:** 5.5 / 5.75 / **6.0 V**. Even the minimum equals the load limit, so OVP alone cannot keep 5V ≤ 5.5 V.
- **Response time / delay: not specified.** Overshoot above the threshold during the delay: UNKNOWN. The CALC is +0.03–0.09 V per µs of delay on 15–40 µF.
- **Behaviour with FB open: not described** (no internal FB bias documented). The worst case assumed is that regulation is lost and the rail rises to OVP.
- **No latch.** OVP stops switching with 0.11 V hysteresis, so the rail can cycle at 5.5–6.0 V for as long as the fault lasts.
- **Valley ILIM bound below VIN 3.6 V: not specified** (DC1), so the fault energy bound rests on an ASSUME.
- **Result (CALC):** 5V can reach about 5.53–6.1 V plus the unknown delay term.

## 3. Independent architectures (primary datasheets; guaranteed vs typical)

| # | Architecture | Key DS facts | Response time | Overshoot vs C | FET / start-up / new failure modes | P1b? |
|---|---|---|---|---|---|---|
| A | **OV controller + N-FET after U4** (ADI **LTC4365**, Rev B) | VOV ref 492.5/500/507.5 mV (DS); trip set by divider, e.g. 5.12–5.30 V (CALC); ΔVGATE at 5 V 3.0/3.6/4.2 V; UVLO 1.8/2.2/2.4 V | tFAULT **max 2 µs, at VIN = VOUT = 12 V only**; tGATE(FAST) max 4 µs at CGATE 2.2 nF | ≥ about 200 µF effective gives about 5.40 V peak (CALC, 9 assumptions, earlier architecture notes). With 100 µF, about 5.43 V; not proof | Needs FET Qg ≤ the 2.2 nF condition (FET UNKNOWN). Adds series R and heat. New faults: FET short (latent, F5), divider faults, gate leak. Start-up: inrush into ≥ 200 µF through the FET, and the 1.1 A pre-charge must be re-checked | **Not proven** (5 V timing not specified) |
| B | **eFuse with OVLO** (TI **TPS25947**) | OVLO reference 1.183–1.223 V (DS) | tOVLO 1.2 µs **typ only** | not boundable | Same new faults as A | **Not proven** |
| C | **Fixed-OVP load switch** (Diodes **AP22815**, DS41022 Rev 7-2) | VIN 3.0–5.5 V; OVP rising **5.5 / 5.7 / 5.9 V**; RDS(on) 40/50 mΩ | tOVP **1 µs typ only** (25 °C) | threshold max 5.9 V > 5.5 V | Threshold too high even before timing | **Fails** (threshold) |
| D | **Adjustable OVP switch** (Kinetic **KTS1681A**, Rev 04d) | OVLO internal 5.68/5.95/6.18 V, adjustable 4–22 V by divider; RON 28/38 mΩ | tOFF_RES 100 ns (single value, "typ" in the features list) | depends on the true max | The adjust reference tolerance was not read in this pass. New faults as A | **Not proven** (no max timing) |
| E | **TPS25200-type clamp** | clamp 5.25/5.4/**5.55 V** | 0.6 µs "for reference only" | — | Clamps instead of disconnecting | **Fails by 50 mV** at its DS max |
| F | **Crowbar (SCR/TVS) + fuse** | U4 limits current (2.25 A valley at 3.6 V); F1 is on the battery side and would not blow from a 5V crowbar | — | — | Sustained dissipation; no DS-qualified part found | **Not pursued** |
| G | **LDO post-regulator** (v2.0 B2, LP38692) | ±5 % needs VIN ≥ 6 V | — | output not bounded with a 5.5–6 V input | Rejected earlier (accuracy) | **Fails** |
| H | **Boost with internally sensed fixed output** (no external FB pin; part not chosen) | removes the "FB joint open" fault class; must meet M2 current from 3.0 V | n/a | n/a | Internal failures (F4) remain; a part with enough ILIM and a documented DS is not identified | **Changes the fault list**, not proven |
| I | **Supervisor pulling U4 EN low** (earlier architecture notes) | stops switching; output disconnected in shutdown (DS §8.3.2) | EN response not specified | — | Supplementary only | **Not credited** |

**Pattern:** every disconnect/switch option read so far gives either a threshold above 5.5 V or a response time that is typical only, or specified only at another voltage. **No option meets P1b from datasheet guarantees alone.**

## 4. Open questions

1. Does TI guarantee the TPS610333 FB-open behaviour, OVP delay, or ILIM over VIN 3.0–4.2 V? (The E2E question in the earlier notes is ready; not posted.)
2. Will ADI state an LTC4365 tFAULT maximum at VIN about 5 V?
3. Does a fixed-output boost with internal feedback exist that meets the M2 load at a 3.0 V cell, with a documented ILIM over VIN (option H)?
4. What is the MiCS5524 breakout supply limit (DC4)?
5. Is FB-open a credible field fault for a reflowed SOT-583 joint with a direct pad-to-pad trace (DC2)? Inspection (AOI/X-ray) is a process control, not a circuit guarantee.

## 5. Recommended next decision (not taken here)

Choose one, with a qualified reviewer:
- **(i)** P1b stays a **documented residual risk** for the bench prototype (FB-open covered only by assembly inspection plus a supervised first power-up on a current-limited supply by a qualified person); or
- **(ii)** P1b becomes a **v2.2 design requirement**, pursued by asking ADI/TI the questions above (A with vendor timing at 5 V) or by searching for option H.

Option (ii) needs vendor answers before any CAD work. Neither option makes P1b met.
