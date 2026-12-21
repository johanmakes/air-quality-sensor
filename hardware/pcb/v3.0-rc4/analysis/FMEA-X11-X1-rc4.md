# Failure-mode analysis: X11 (no backup fuse) and X1 (PC back-feed) - rc4 (2026-12-14) - PAPER ONLY
Not validated. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. Sources reused from rc1 ROUND-35-VERIFICATION §1, ENGINEERING-STATUS §3, ROUND-34-VERIFICATION §5 (frozen folder), re-checked against the rc4 board: power path unchanged since rc1 (J1 -> JP5 bridge (F1 DNP) -> U5 TPS259470A -> 5V; 5V -> U6 LM66100 -> JP1 -> XIAO pin 14 = XIAO USB VBUS).
Severity: critical = damage/fire risk or core function lost; major = protection/requirement not met; minor. Occurrence: rough, ASSUME.

## X11 - no independent backup if U5 fails short
| # | Failure mode | Cause | Effect on board | Existing control | Detection | Sev | Occ |
|---|---|---|---|---|---|---|---|
| 11a | 5V load short (U5 healthy) | solder bridge, damaged module, wiring | U5 limits 1.80-2.20 A, ITIMER open -> fast turn-off and ~110 ms auto-retry (DS SLVSFC9C) | U5 ILIM + thermal shutdown | board does not start / retries | major | low |
| 11b | U5 IN-OUT short | part damage (over-stress, ESD, assembly) | 5V = charger directly; charger OCP is the only limit (UNKNOWN, often ~3.3-5 A on a 3 A charger) | NONE on board | none until overheating | critical | low (UNKNOWN) |
| 11c | 11b + 5V load short | two faults | charger short-circuit current through PCB traces and the short; heat at the fault | charger OCP only | smell/heat | critical | very low |
| 11d | short J1 -> before U5 | J1 solder bridge VBUS-GND | charger OCP only | none (fuse would sit after this point anyway) | charger shuts off/hiccups | major | low |
| 11e | U6 branch short (XIAO side) | XIAO fault, wrong module | U5 limits at 1.8-2.2 A but U6 IMAX is 1.5 A (DS); U6 short-time rating UNKNOWN | U5 ILIM | XIAO dead | major | low |
Fuse options (from R35, Littelfuse 466 DS rev 05/18/15, CALC):
- 1.5 A: opens at a plausible 3 A fault within 5 s; costs 40 mV of X3 margin (X3 already fails at spec-limit charger/cable).
- 2 A: sits inside U5's 1.8-2.2 A limit band -> no clean coordination; needs >=4 A to open in 5 s.
- 3 A: needs >=6 A in 5 s -> not effective on a 3 A USB-C charger.
Conclusion X11: no fuse-only backup is both effective on a USB-C charger and X3-neutral. Remains OPEN. Candidate directions (NOT agreed, need their own analysis): (i) 1.5 A fuse + accept larger X3 constraint (charger documented >=4.85 V); (ii) a second current-limited switch in series (doubles RON, worse X3); (iii) owner rule: only use chargers whose OCP is documented <=3.5 A, and never leave the device unattended during first use (procedure, not protection).

## X1 - PC on the XIAO USB-C
| # | Failure mode | Condition | Effect | Existing control | Sev | Occ |
|---|---|---|---|---|---|---|
| 1a | Board 5V back-feeds the PC port | JP1 fitted + charger on J1 + PC on XIAO USB | U6 conducts forward; current board->PC limited only by path R (~0.17-0.2 ohm) and the PC port protection (DS SLVSEZ8A behaviour; PC side UNKNOWN) | procedure: remove JP1 first; case covers XIAO USB; back silk note | major (PC port) | depends on user |
| 1b | PC pushes current into board 5V | same, PC VBUS higher | U6 turns off after VOFF 0-80 mV, after up to IRCB 1 A max for ~us; may re-trigger (oscillation not analysed) | U5 reverse-current blocking stops it reaching the charger (DS SLVSFC9C) | minor-major | same |
| 1c | PC only, JP1 fitted, no charger | normal programming case if JP1 left in | U6 off, leakage <=0.5 uA (25 C) into 5V; board 5V loads unpowered; XIAO runs | none needed | minor | - |
| 1d | PC only, JP1 removed | intended programming | no path | - | none | - |
Conclusion X1: no isolation part found that works with JP1 fitted, because pin 14 IS the PC VBUS node (MFR schematic). Remains OPEN with procedure + case controls. Candidate directions (NOT agreed): (i) program the XIAO once before fitting it (JP1 out), then update only over Wi-Fi (OTA) so the XIAO USB is never used in the case; (ii) replace JP1 by a keyed/marked shunt with a printed warning tag; (iii) feed XIAO via its 3V3 pin instead (Seeed behaviour with USB attached UNKNOWN; rejected earlier).

## What would close these (none done)
- X11: a reviewed choice among (i)-(iii) with the charger's documented OCP; or a bench test of U5 fault behaviour (after qualified review).
- X1: owner adopts OTA-only updates (firmware decision) + JP1 procedure; or architecture review of a true isolation scheme.
