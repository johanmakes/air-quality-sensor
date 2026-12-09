# Design review: PCB v1.4 (Dec 9, 2026)

**Verdict: ENGINEERING HOLD.** v1.4 is not ready to order. Nothing has been built or tested; every finding comes from the CAD files, datasheets or calculations.

Evidence labels: **DS** = manufacturer datasheet, **CAD** = read from the design files, **CALC** = calculated, **ASSUME** = assumption, **NOT ESTABLISHED** = no evidence available.

## The three blocking findings

### 1. Boost converter layout doesn't follow TI's reference (fixable)

- TI's TPS61023 layout example (datasheet Figure 10-1) puts the inductor **below** the chip, routes the switch node under the package, and returns the output-capacitor current to the chip's GND pin **on the top layer**. (DS)
- v1.4 puts the inductor **beside** the chip. That forces the output-capacitor return current **through vias**, including a single via at the GND pin. (CAD)
- **Why it matters:** in a boost converter the output-capacitor loop carries fast, high current pulses. A longer loop through vias adds inductance, which means more voltage spikes and noise.
- **Fix:** move L1, C10 and C11 to copy TI's layout.

### 2. No provable worst-case over-voltage peak

- The 5 V rail is guarded by the TPS61023's own over-voltage stop (5.5–6.0 V threshold, DS) and a separate cut-off (TL431 + Q4 + Q3) that trips at 5.200–5.335 V (CALC).
- None of these, nor any replacement part I checked, has a **maximum response time** in its datasheet. The TPS25947 eFuse lists 1.2 µs **typical only**; the TLV6700 lists 18–29 µs nominal. The TPS61023 also has no guaranteed maximum current limit. (DS)
- Without a maximum response time, the worst-case spike can't be proven. Modelled single-fault peaks are about **5.4–6.1 V** (CALC), and the status LED's absolute maximum is **5.5 V** (DS).
- **Candidate fixes:** an eFuse with over-voltage lockout (TPS25947 family) as a second, faster disconnect, and 2–4 extra 22 µF output capacitors to slow any rise.

### 3. Battery protection values are unknown

- The Adafruit #2011 pack uses a Ricoh R5402N101KD protection chip with an SME8205 MOSFET (DS, cell drawing). The exact trip thresholds for that chip version and the MOSFET data could not be found. (NOT ESTABLISHED)
- The reverse-battery circuit (Q2/Q5/Q6) gives **no defined charging path** to a pack whose protection has tripped. (CAD)
- **Rule I follow:** no lithium design gets approved on incomplete protection evidence.
- **Workaround until fixed:** recover a tripped pack with a standalone charger, and have the firmware shut down at 3.3 V or above.

## What is fine on paper (not tested)

- Normal 5 V output 4.72–4.98 V (CALC)
- XIAO power path, with at least 90 mV margin on its regulator (CALC)
- Boost can supply the worst-case load (CALC)
- Fuse coordination for hard shorts (CALC). Battery peak about 1.42–1.46 A, which is 95–97 % of the fuse rating, and Q2 heats up by about 56–89 °C. Both are tight and get rechecked in the next revision
- DRC 0 errors; schematic matches PCB; Gerbers and drill files match the board (CAD)

## Proposed changes for the next revision (not done yet)

| ID | Change | Fixes |
|---|---|---|
| D-1 | Re-place the boost (L1, C10, C11) per TI Figure 10-1 | Finding 1 |
| D-2 | Add an eFuse with over-voltage lockout on 5 V | Finding 2 |
| D-3 | Add 2–4 × 22 µF output capacitors | Finding 2 |
| D-4 | More copper on Q2/Q5 for cooling | Q2 temperature |
| D-5 | Recheck fuse rating against the battery peak | Fuse margin |
| FW | Firmware low-battery shutdown at ≥ 3.3 V | Finding 3 |

## Before ordering

1. ERC in KiCad 8 or 9
2. Check the Q2, Q3, Q5, SK6812 and L1 footprints against their datasheet drawings by eye
3. Confirm U4 and LED1 rotation in JLCPCB's assembly preview
4. A qualified electronics professional reviews the power circuit and boost layout
5. Update the case for the #4755 charger
