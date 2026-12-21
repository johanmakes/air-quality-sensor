# Changelog: carrier board v1 → v1.1 (Dec 8, 2026)



## 1. Power switch: SW1 removed, J3 is the only switch

- **Problem:** SW1 (C&K JS202011AQN) is rated 0.3 A. The board draws about 0.43 A on average and 1.1 A at peaks. J3 was wired in parallel with SW1, so with SW1 on, J3 couldn't switch the device off.
- **Fix:** removed SW1 from the schematic and board. J3 (TP_OUTP ↔ BAT) is now the only switch and is labelled POWER SWITCH. Wire a panel rocker with a DC rating to it: NKK CWT12AAS1, 4 A at 30 V DC (see the final review below).
- **Check:** the TP_OUTP net is now only J2.3 and J3.1, and the BAT net is J3.2, J4.1, C2.1 and R1.1. So with J3 open, nothing after the TP4056 gets power.

## 2. Reverse-battery protection: Q2 (AO3401A) + Q5 (AO3400A), new

- **Problem:** with a reversed battery plug, −3.7 V reached the TP4056 module and, through it, the whole board. Many Amazon LiPos are wired the opposite way to JST's standard.
- **Fix:** two MOSFETs between J1 and the TP4056 B+/B- pads:
  - Q2 (P-channel) in the plus line. Gate goes to battery minus (J1.1), source to TP4056 B+, drain to J1.2.
  - Q5 (N-channel) in the minus line. Gate goes to battery plus (J1.2), source to TP4056 B-, drain to J1.1.
  - New nets: BATT_IN (J1.2) and BATT_NEG_IN (J1.1).
- **Why two FETs:** with only one P-FET, a reversed battery plus USB charging can hold that FET half-on, about 0.6 W in a SOT-23, which is too hot. With both FETs, they can only conduct together if the charger voltage minus the reversed battery voltage is more than both thresholds added together. That only happens for a reversed battery below about 3.1 V with the lowest-threshold parts (about 2.3 V with typical parts). See the final review below.
- **Datasheet checks (AOS):**
  - AO3401A: −30 V, ±12 V gate, −4 A, Rds(on) < 85 mΩ at −2.5 V, Vth −0.5 to −1.3 V.
  - AO3400A: 30 V, ±12 V gate, 5.7 A, Rds(on) < 48 mΩ at 2.5 V, Vth 0.65 to 1.45 V.
  - Gate voltage is ±(2.5 to 4.2 V), well inside ±12 V.
  - Worst-case loss at 1 A charging: Q2 about 85 mW and Q5 about 48 mW. At 125 °C/W that is about a 10 °C rise.
  - Added drop: about 0.13 V at 1 A. It only slows the end of charging a little, because the current tapers to near zero in the constant-voltage phase.
- **Assembly note:** the README no longer suggests soldering the battery straight to the TP4056 pads, because that would skip the protection.

## 3. 5 V over-voltage cut-off: Q3, U3, Q4, R18–R23, C8, new

- **Problem:** the MT3608 trimmer can set up to 28 V. A slip of the screwdriver would destroy the PMS5003, MiCS5524, WS2812B, buffer and XIAO.
- **Fix:** the boost output is now its own net, 5V_RAW. Q3 (AO3401A) passes it to the 5 V rail.
  - U3 (TI TL431B) compares 5V_RAW × R19/(R18+R19) with 2.495 V. Above the trip point it pulls Q4 (2N3906) on, which ties Q3's gate to its source, so Q3 turns off.
  - R23 (1 MΩ, Q3 gate to REF) adds about 55 mV of hysteresis so Q3 snaps fully on or off and never sits half-on. Half-on at 0.5 A would overheat a SOT-23.
  - C8 (1 nF) filters the boost ripple at REF (about 5 µs).
  - Trip point 5.20 to 5.41 V. Release 5.15 to 5.36 V. Both cover the worst case of TL431B Vref 2.483–2.507 V, Iref 0–4 µA, 1 % divider resistors and 5 % on R23, at 25 °C.
  - Normal setting is 5.0 V, so there is at least 150 mV of margin before a false trip.
- **Datasheet checks:**
  - TL431B (TI): 37 V max, cathode needs 0.6 mA min. It gets 0.73 mA at the trip point through R20 3.3 kΩ.
  - At a 28 V mis-set: U3 about 7.8 mA. R20 is now a 0.6 W part (see the final review below).
  - Q4 2N3906 (onsemi): 40 V, 200 mA, E-B-C. Its base current is limited by R20, and its collector current is under 0.1 mA (R22 + R23).
  - Q3 AO3401A: 30 V, so it survives the 28 V worst case. When tripped, Vgs is about 0 V. In normal use Vgs is about −4.8 V (Rds(on) < 60 mΩ), so it loses about 25 mW at 0.65 A.
- **Limit:** TL431BC is rated 0–70 °C, which is fine indoors. The trip point moves a few tens of mV over temperature.

## 4. OLED jumpers JP1/JP2 removed

- **Problem:** JP1/JP2 had 3.3 V and GND pads only 0.3 mm apart. One solder blob shorted the 3.3 V supply.
- **Fix:** removed both jumpers. J9 pin 1 is now always GND and pin 2 always VCC (3.3 V). The screen connects with 7 separate wires, so each wire goes to the pin with the same name. The silkscreen says so.
- **Check:** J9 is now 1 GND, 2 3V3, 3 SCL, 4 SDA, 5 RES, 6/7 (DC/CS) as before. No functions were lost: any GND/VCC order still works because the wires are separate.

## 5. Documentation

- **README:**
  - New sections on the power switch, reverse protection and the over-voltage cut-off, with a test procedure.
  - Battery life corrected to about 7 h at full load (it said about 3 days before).
  - USB power for demos: use the TP4056's USB-C port with the battery connected.
  - SOT-23 soldering notes, and the 8 mm TO-92 height limit under the screen.
  - Removed all SW1 and JP1/JP2 instructions.
- **BOM:**
  - Removed SW1 and JP1/JP2.
  - Added AO3401A ×2, AO3400A ×1, TL431BCLP, 2N3906BU, 1 nF C0G, plus 11.3 k 1 %, 10.2 k 1 %, 3.3 k and 1 M resistors.
  - The 10 k count is now 5 and the 100 k count is now 8.
  - D1 is onsemi 1N5817G.
- **Silkscreen:** "v1.1" on both sides, the POWER SWITCH label and the OLED wiring note.

## Netlist changes (checked automatically, v1 → v1.1)

- **Removed:** SW1, JP1, JP2.
- **Added:** Q2, Q3, Q4, Q5, U3, R18–R23, C8.
- **Moved to a new net:**
  - J1.1: BATT_NEG → BATT_NEG_IN
  - J1.2: BATT_POS → BATT_IN
  - J4.3: 5V → 5V_RAW
  - J9.1: OLED_P1 → GND
  - J9.2: OLED_P2 → 3V3
- Every other pin is on the same net as in v1.

## Verification done on v1.1

- **DRC** (KiCad 7.0.11 pcbnew engine, zones refilled, footprints compared to the KiCad library): 0 violations, 0 warnings, 0 unconnected pads.
- **Schematic vs board:** all 166 pins match (0 differences).
- **ERC:** KiCad's own ERC couldn't run here, because it needs KiCad 8/9, which couldn't be installed. A netlist pin-type check found only the expected warnings: modules feed 5 V/GND through connectors with no power flag, and the PMS RESET pin is intentionally unused. **Run KiCad 8/9 ERC before ordering.**
- **Track widths:** all battery, switch, boost and 5 V nets are 0.6 mm (about 1.6 A at a 10 °C rise). Signals are at least 0.3 mm.
- **Gerbers:** regenerated from this board. Pad flashes match on both copper layers (166 front, 147 back) and all 162 drill hits match the board.
- **Not verified on real hardware:** nothing has been built yet. Test the reverse protection and the over-voltage cut-off on the first board, using the README procedure.

## Final review (Dec 8, after the four extra concerns were raised)

No copper, footprint or net changed. Gerbers are identical apart from file dates. DRC is still 0/0 and the schematic still matches the board on 166/166 pins.

1. **USB power while running.** Numbers come from the TP4056 datasheet (UMW): 1.2 kOhm PROG = 1000 mA; termination at 0.085-0.115 x set current; float 4.17-4.263 V; thermal cut-back above 135 C; no thermal resistance given.
   - Load is about 0.43 A average and 1.1 A peak, so roughly 0.5 A is left for charging when the charger isn't hot.
   - The charger will **never terminate** while the device is on, because the load is always above 0.115 A. It holds the battery at float.
   - The heat cut-back can't be calculated without a thermal resistance. An estimate with 70-100 C/W gives 0.65-0.9 A, still above the load.
   - Result: OK for demo days, not proven for continuous use. The README now says so, with a check to do and a USB-A to C cable note. No hardware change: a proper power-path circuit would need the module's USB input wired to the board, which is a v2 change.
2. **Power switch.** Generic KCD11 listings give only 3 A at 250 VAC (no DC rating). New BOM part: **NKK CWT12AAS1**, 4 A at 30 V DC resistive, 20 mOhm max (NKK datasheet). It's SPDT ON-ON, so use the common plus one outer terminal. It needs a bigger case cut-out.
3. **R20.** Worst case is the boost at 30 V (beyond its 28 V spec), Q4 VEB 0.6 V, TL431 saturated at 1.8 V, and R20 at -1 %: I = 27.6 V / 3267 Ohm = 8.45 mA, so P = 0.233 W. At 28 V it's 0.201 W.
   - Yageo MFR-25 is rated 0.25 W at 70 C, so it would run at 93 % of its rating.
   - **Changed R20 to Vishay MBB02070C3301FC100.** It's the same 6.3 x 2.5 mm body and fits the same 10.16 mm footprint, rated 0.6 W (0.4 W at 125 C film temperature): 39-58 % loaded.
   - The schematic and board value now read "3.3k 0.6W".
4. **Power circuit recheck.** All pinouts were confirmed against KiCad's part-specific symbols: AO3401A (extends TP0610T), AO3400A, TL431LP and 2N3906 (1 G, 2 S, 3 D for the FETs; REF/A/K; E/B/C). Body diode directions are correct for every FET. Q3 sees -4.8 V gate in normal use and about 0 V when tripped.
   - **Correction:** the earlier claim that Q2 and Q5 "can never conduct together" with a reversed battery and USB was too strong. See item 2 in the main changes above. The README now says to check the board runs from the battery before plugging in USB.
   - At a 30 V boost: TL431 REF current is at most about 2.5 mA (abs max 10 mA), and Q3 Vds 30 V equals its rating. That's only possible if the MT3608 exceeds its own 28 V maximum.

## Assembly file correction (Dec 8, final report)

- `jlc-assembly-cpl.csv`: rotations changed from KiCad's values to JLC's convention. Q2 and Q5 go 90 to 270, Q3 0 to 180, LED1 0 to 180. This uses the +180 degree correction for `SOT-23` and `LED_WS2812B_PLCC4` from KiBot's JLC rotation table. It's a manufacturing-file fix only: the board, schematic and Gerbers are unchanged. Still confirm it in JLC's placement preview.
- Full engineering report: `FINAL-REVIEW.md`.

