# AQS v3.0-rc4: charger, cable and use rules (Dec 14, 2026)

Status (rev 2 after review round 53): rc4 is documentation-complete. It is NOT validated or release-approved. This file adds no board change. It turns open risks X3, X1 and X11 into supply and use rules, as review round 52 recommended ("X3 stays a supply rule").
Owner decision (Dec 14, 9:03 AM PT): "just do what will probably work and if the charger thing is a problem fix it". That means rc4, no rc5 for now.

## 1. Charger rule (X3: low 5 V)
- **Why (CALC):** The PMS5003 and the SN74AHCT125 need at least 4.5 V. The rc4 path is cable → J1 → U5 eFuse (RON ≤ 45 mΩ, DS) → 5V.
  - A 4.75 V source (USB minimum) with a ≤ 0.5 m cable gives about +7 mV of margin at worst (Round 34).
  - At the full USB Type-C worst case (0.25 Ω loop including contacts), the margin is −36 mV, which FAILS (Round 35).
  - A source at 4.9 V or more passes with margin.
- **Rule:**
  1. Use a branded USB-C wall charger with a 5 V output of at least 1.5 A (3 A preferred) and a safety listing (UL/ETL/CSA).
  2. Use a USB-C to USB-C cable rated 3 A. 0.5 m is best; 1 m is the most. No USB-A adapters, extension cables or hubs.
  3. Do not use laptop USB ports, power banks with auto-off, or cheap unbranded chargers.
- **What this rule does NOT do:** It is a functional supply requirement, not a safety control. A charger label (5 V, 1.5 A) does not guarantee ≥ 4.9 V at the board under load. A 4.75 V USB source can still fail X3 (CALC). An inline USB meter reading is only a measurement under the conditions observed. It does not validate the supply or prove safe operation.

## 2. Signs the charger is a problem (ASSUME, typical behaviour, not tested)
- PMS5003 readings drop out, freeze or restart, especially when the fan starts.
- Display flicker or the XIAO resetting when the buzzer or backlight turns on.
- An inline meter shows less than 4.8 V while the device runs.

## 3. Fix order if the charger is a problem (cheapest first)
1. Use a shorter or thicker 3 A cable (0.3–0.5 m).
2. Use a different charger whose meter reading under load is ≥ 4.9 V.
3. Only if 1 and 2 fail: start rc5 with a 5 V buck-boost regulator plus a fuse. This was rejected for now as not low-risk (review round 36/R52). It needs a new failure-mode analysis, CAD and all checks again.

## 4. Firmware updates (X1: back-feed into a PC)
- Never plug the board's J1 charger and a computer into the XIAO's own USB-C at the same time.
- Use OTA (Wi-Fi) firmware updates once the first firmware is loaded.
- The first firmware load is done with the XIAO **out of its socket** (U1A/U1B), with no charger connected.
- The case keeps the XIAO USB-C closed (case v4.x).
- These are PROCEDURAL controls only. They are not electrical isolation and do not prove that back-feed paths are removed (X1 stays OPEN).

## 5. Short-circuit protection (X11)
- The U5 eFuse limits current to about 1.8–2.2 A (ILIM 1.65 kΩ, DS). There is no separate fuse (F1 not fitted, JP5 bridged).
- Electrical safety gap: there is NO independent backup fuse. Relying on the charger's own over-current protection is an UNRESOLVED single-fault protection gap. Charger OCP is NOT verified for any specific charger.

## 6. Display jumpers
- JP6/JP7/JP8 stay OPEN until the exact module revision, backlight current, touch wiring and touch address are confirmed from the maker's documents. Third-party driver evidence (touch 0x38) is not manufacturer confirmation.

## 7. Gate before manufacturing or power-up
- Ordering and power-up of rc4 require a qualified electrical review. That gate is NOT met; the owner has no reviewer available. The ordering decision is the owner's, with this gate recorded as unmet.

## 8. Still open (not hidden)
- X1-D/R11, X6 (plug-in transient), display maximum current and R26 pulse rating are unchanged. See OWNER-DECISION-CHECKLIST-rc4.md §B.
- No qualified engineer review has been done (no engineer is available to the owner).
