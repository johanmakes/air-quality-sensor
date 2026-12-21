# v3.0 exploration changelog (9 Dec 2026) — NOT FOR MANUFACTURE

- E-1 Branch created from the v2.1 candidate CAD (copy). v1.4 and v2.1 are untouched.
- E-2 Option (a) layout: input from XIAO pin 14. DRC 0, ERC-lite 0. **Superseded by E-4** (owner will not contact Seeed, so X1a cannot close under (a)).
- E-3 Removed SW2 MUTE and R8 (owner: no physical buttons; controls on the screen and in the app). GPIO3 freed.
- E-4 Option b' (review round 30):
  - Added J1 (GCT USB4135-GF-A, power-only USB-C), R19/R20 (Rd 5.1 k), D4 (CC ESD, NOT SELECTED), D3 (VBUS clamp, NOT SELECTED), C15 (1 µF), F1 (NOT SELECTED), U5 (TPS22918), R18, C16 (2.2 nF), C17 (10 µF).
  - D1 1N5817 + JP1 (removable shunt) feed XIAO pin 14.
  - Removed J2, J3, U4, L1, C9–C14, C2, R1/R2/C3.
  - Back silk: "Power: USB-C J1 only", "Remove JP1 before using the XIAO USB".
  - DRC 0, ERC-lite 0 (41 nets, 150 pins).
- E-5 Docs: README, ENGINEERING-STATUS, DISPLAY-PROPOSAL (large touch screen, pending agreement), USB-C-CHARGER-CHECKLIST, EXPLORATION-BOM.csv, calc (trace resistance, X3 b', X6 ring).
- Open: display CAD (after agreement); case; X1, X3 (fails at 4.75 V), X6, X11.
- E-6 Round 32 (9 Dec):
  - D1 1N5817 → **U6 TI LM66100DCKR** ideal diode (CE = VOUT, ST = GND, NC pin 4). Fixes XIAO regulator headroom in every modelled case; adds a reverse path from a PC up to IRCB 0.5–1 A (X1).
  - 5V power class 0.6 → **1.0 mm**; hand-locked 0.4 mm stubs into U5/U6 pins.
  - Status LED removed (LED1, C6, R7, J6); U2 gate 1 tied off (OE to 5V, input to GND).
  - J9 → 11-pin header for the Waveshare 3.5" capacitive touch LCD (3V3 supply; BL to 3V3); R17/C7 LCD reset RC; R21/C18 touch reset RC. LCD_CS D1, LCD_DC D2, SCK D8, MOSI D10.
  - PMS SET tied high via R12 10k (sleep by UART command, manual to confirm).
  - DRC 0 / 0 unconnected; ERC-lite 0 (41 nets, 149 pins, 45 parts).
  - Calc: `x3_budget_r32.py` (4.75 / 4.9 / 5.0 V), `x6_ring_r32.py` (8.6–9.9 V), `trace_resistance.py` refreshed. Old `x3_bprime` files removed.
  - Docs: ENGINEERING-STATUS (A1–A11, X1–X12, budget), BOM with a selected/placeholder column, DISPLAY-PROPOSAL facts, charger checklist (cable, 5.0 V).
- Open: X1, X3 (4.75 V fails), X6, X11, X12, display BL details, case.
- E-7 Round 33 (9 Dec, docs + calc + case draft; **board CAD unchanged**):
  - `EFUSE-INPUT-PROPOSAL-R33.md`: replace U5 TPS22918 with TI TPS259470A eFuse (DS SLVSFC9C: IN 28 V abs, RON 45 mΩ max, ILIM 1.80–2.20 A at 1.65 kΩ, OVLO 5.52–5.89 V CALC, RCB). Not in CAD: needs agreement and an RPW footprint (no KiCad library footprint; TI land pattern not read).
  - X1: LM66100 VON/VOFF/IRCB/tOFF table; board→PC unlimited, PC→board ≤ ~1 A then blocked; still OPEN.
  - X3: `x3_budget_r33.py`: eFuse + no fuse + ≤ 0.5 m cable passes 4.75 V by +44 mV (CALC). Today's CAD still fails.
  - X6: `x6_snubber_r33.py`: snubber 1 Ω/4.7 µF → 5.3–6.4 V (still > 6 V for TPS22918); eFuse survives; slopes vs 100/10 V/µs.
  - Display: schematic read (BL active-high NPN switch, on-module LDO + level translator); revision, max current, touch address UNKNOWN.
  - Case v4.0 draft in `/case/v4.0` (3.5" window, J1 opening + rib, XIAO USB-C closed, no buttons/LED). Fit check 0 clashes vs placeholders.
- E-8 Round 34 (9 Dec, **CAD changed**, agreed in round 33):
  - U5 TPS22918 → **TI TPS259470A** eFuse (RPW0010A). New footprint `aqs:TI_RPW0010A_VQFN-HR-10_2x2mm_P0.45mm` made from DS SLVSFC9C p.73 (drawing 4225163/A); `checks/rpw_footprint_check.py` ALL PASS (stencil not read).
  - New: R22 (UVLO bottom), R23/R24 (OVLO divider), R25 1.65 k (ILM), R26 1 Ω + C19 4.7 µF (J1 snubber). R18 → 390 k, C16 → 3.3 nF C0G.
  - F1 kept as **DNP**; JP5 bridged solder jumper carries the current. Backup protection OPEN.
  - J9.8 LCD_BL → **JP6 open** solder jumper to 3V3 (do not bridge; BL disconnected until Waveshare docs confirm).
  - U5 area hand-routed (locked copper; EF_OV and EF_ILM use B.Cu with vias). DRC rule: 0.15 mm clearance inside the U5 courtyard.
  - AUXOFF, FLT, ITIMER left open (DS pin table allows it; ITIMER open = fastest OC response).
  - `ROUND-34-VERIFICATION.md`: ring vs eFuse limits, ILIM/start-up over temperature, IN-OUT short analysis, X1 cases A–G, X3 tolerances + cable resistance limit, display facts, case assumptions, blockers, evidence log.
- E-9 Round 35 (9 Dec):
  - **Correction:** round 34 said PMS TX reached the XIAO through R11. It did not: R11 is on XIAO TX → PMS RX, and PMS TX had no series R.
  - Added **R27 10 k** (PMS TX → XIAO RX, net PMS_TX_MCU). R11 is unchanged at 1 k (PMS RX data UNKNOWN).
  - J9.9/10 → TP_SDA/TP_SCL via **JP7/JP8, open** (touch address UNKNOWN). BL and touch are disconnected by default.
  - No X3 copper change. Copper cuts give ≤ ~16 mV, against −36 mV at USB spec limits.
  - After routing: 5V branch to TP2, plus GND stitching vias (`post_route_r35.py`). DRC 0/0, ERC-lite 0.
  - `ROUND-35-VERIFICATION.md`, `calc/x3_full_r35.py`, `calc/x11_backup_r35.py`.
- E-10 Round 36 (9 Dec), release gates. **Frozen as v3.0-rc1.** This is the only active candidate; v1.4 and v2.1 are inactive.
  - U5 paste reduced to match TI stencil p.74 (−0.008 / −0.025 mm). U5 re-placed from the library, so the board copy equals the library footprint.
  - Silk: back revision text "v3.0-rc1 2026-12-09 EXPLORATION"; front "JP6 BL, JP7/8 TOUCH: OPEN".
  - Checks: DRC 0/0 with every check enabled; ERC-lite 0; Gerber-vs-board ALL PASS; RPW footprint ALL PASS.
  - BOM: MPN + LCSC for all SMD lines.
  - Review Gerbers exported (REVIEW ONLY). KiCad 8/9 ERC blocked (install refused).
  - See `RELEASE-GATES-R36.md`.

## E-11 (9 Dec 2026, round 36 follow-up, DOCS ONLY, no CAD change)
- Gate 7: THT and module lines in `EXPLORATION-BOM.csv` now carry MPNs/sources (U2 SN74AHCT125N C354152, Q1 PN2222ABU C896866, D2 1N4148-TAP C917479, C1 Rubycon 16YXJ100M5X11 C108735, disc C TDK FG18X7R1H104KNT06 C1620061, axial R YAGEO MFR-25FBF52-xxx). Gaps: 10k/4.7k axial and disc C show 0 at LCSC; buzzer MPN and BME680 maker not chosen. No prices recorded.
- Risk register (`RELEASE-GATES-R36.md` §10): added severity/confidence column and owner actions; new rows Q1 (2N2222 substitution) and Supply. All items stay OPEN.

## E-12 (9 Dec 2026 ~2 PM PT, owner choice "JLC solders all parts", BOM ONLY, no CAD change)
- Frozen copy of the state before this change: `pcb/v3.0-rc1-FROZEN-2026-12-09/` (read-only, includes CAD working-copy tarball).
- All THT parts, headers and sockets now in stock at LCSC for JLC standard assembly: 10k -> YAGEO MFR-25FTE52-10K C172967, 4.7k -> MFR-25FTE52-4K7 C173023, disc C -> Vishay K104K15X7RF53L2 C1620173, BZ1 Huaneng TMB12A05 C96093 (maker spec read: 5 V, <=30 mA, 7.6 mm pins), headers XFCN PZ254V-11-02P/08P/11P, sockets BOOMELE 2.54-1*4P/6P, XIAO sockets 2x SHOU HAN PM2.54-1x7PZZ-H8.5. C1 pitch 2.0 mm confirmed in Rubycon YXJ DS. PN2222ABU now shows 33,980 in LCSC stock.
- New column `jlc_assembly` in EXPLORATION-BOM.csv. Modules stay owner-bought and plug-in. Open: BME680 breakout maker; Q1 lead spread; XIAO socket height vs case.

## E-13 (9 Dec 2026 ~3 PM PT, checks only, no CAD change)
- Gate 2 run on the owner's PC with KiCad 10.0.7 (8/9 not installed). Summary `checks/KICAD10-ERC-DRC-R37.md`. New finding: U6 pads (KiCad 7 SOT-363 copy) shorter than TI LM66100 land pattern (0.9 x 0.4, rows 2.2 mm). 3D model added in `3d/` (simple stand-ins).

## E-14 (9 Dec 2026 ~3:10 PM PT, owner asked for 0 warnings; bookkeeping only, COPPER UNCHANGED)
- Cleaned source: source/aqs-pcb-v3.0-rc1-cleanup-source.zip (scripts/cleanup_r37.py). KiCad 10.0.7: DRC 0/0/0 parity; ERC 0 warnings + 1 intentional error (U6 ST). Details checks/KICAD10-ERC-DRC-R37.md. Review Gerbers not re-exported (copper identical; only net-name attributes would differ).
