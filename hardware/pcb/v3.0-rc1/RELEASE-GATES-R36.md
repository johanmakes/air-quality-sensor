# v3.0-rc1 release gates (round 36, 9 Dec 2026): NOT FOR MANUFACTURE · NOT VALIDATED

Nothing has been built, powered or measured. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN; **no TEST results**. Passing a gate means the check described was done on the CAD files. It does **not** mean the board is safe, correct or approved. **The order decision belongs to the owner.**

## Gate summary
| # | Gate | Result |
|---|---|---|
| 1 | Freeze v3.0 as the only candidate | **DONE.** v3.0-rc1 is the only active candidate. v1.4 and v2.1 are frozen and inactive. Full log in `CHANGELOG.md` (E-1…E-10) |
| 2 | KiCad 8/9 ERC | **RUN on KiCad 10.0.7** (owner PC; 8/9 not installed). ERC: 1 error = U6 ST to GND, intended per TI pin table ("Connect to GND if not required") → exclusion proposed; 8 library-copy warnings. DRC: 0 clearance/edge/courtyard/unconnected; 284 warnings (library-copy, net-name prefix, Note field, 9 BOM-exclude flags). **New finding: U6 SOT-363 pads shorter than TI land pattern** (minor; fix needs agreement). Details `checks/KICAD10-ERC-DRC-R37.md` |
| 3 | Full DRC review | **PASS (KiCad 7).** 0 violations, 0 unconnected, with every "ignore" rule raised to warning (`checks/DRC-all-checks.txt`). Rules reviewed in §3 |
| 4 | Fab DFM viewer on the exact Gerbers | **READY, NOT RUN.** Gerbers are in `review-gerbers/` (marked REVIEW ONLY). Uploading them to JLCPCB's viewer sends the design to an outside service, so **it needs the owner's OK** |
| 5 | Gerbers vs board | **PASS.** Layers, 90 × 70 mm outline, PTH 122 / NPTH 4 holes by size, copper fills on both layers (`checks/gerber_vs_board-output.txt`) |
| 6 | Stencil and assembly | **PASS with notes.** TI stencil (DS p.74) read and paste reduced to match; "2X (1.75)" reconciled; polarity list in §6 |
| 7 | BOM with exact MPN + LCSC | **DONE with gaps.** All 16 SMD lines have an exact MPN and an LCSC number. Every THT part, header and socket now has an exact MPN in stock at LCSC (for JLC assembly, owner choice). Modules are bought separately. Remaining gap: BME680 breakout maker not chosen |
| 8 | Custom/critical footprints vs maker drawings | **PASS** for U5 RPW (TI), U1 XIAO (Seeed library copy) and J1 (GCT drawing). U6 SC-70 not re-read this round |
| 9 | Case v4 confirmed vs assumed | **DONE (draft stays a draft):** §9 |
| 10 | Final risk register | **DONE:** §10. Every item stays OPEN |
| 11 | Release identity | **DONE:** §11 |

## 3. DRC review (KiCad 7.0.11)
- **Rules:** min clearance 0.20; net classes Default 0.25 / 0.3 mm, Power 0.25 / 1.0 mm; U5 courtyard 0.15 mm (custom rule, TI pad gap 0.20); copper-to-edge 0.40; min track 0.20; min via 0.6 / 0.3 drill; annular ≥ 0.10; hole-to-hole 0.25.
- **As built:** narrowest track 0.20 mm; smallest via 0.6 / 0.3 (three post-route GND stitches); all others 0.8 / 0.4.
- **Ignored categories re-enabled for this review:** missing courtyard, PTH/NPTH in courtyard, footprint type mismatch. Still 0.
- **Silk, mask and paste:** silk overlap, silk over copper and solder-mask bridge all 0.
- **Custom rule:** GND pads may resolve with one thermal spoke.
- **Fab limits:** not checked against the chosen fab's published capabilities (gate 4).
- DRC 0 is **not** proof of electrical correctness.

## 6. Stencil and assembly
- **TI stencil, RPW0010A (DS SLVSFC9C p.74, 4225183/A):** 0.100 mm stencil; pads 1/4/7/10 at 93 %, pads 5/6 at 82 % (TI splits 5/6 into two apertures).
  - CAD now uses paste margins −0.008 mm (corners, ≈ 93 %) and −0.025 mm (5/6, ≈ 82 %, one aperture each).
  - Single vs split aperture for 5/6 is a difference from TI's example. Recorded, not resolved.
- **"2X (1.75)" reconciled:** each corner L-pad spans y −1.20 to −0.55 (bar 0.6 × 0.3 plus tab). Centre ±0.875, so pad 1 ↔ pad 4 centre spacing = 1.75. This matches the CAD.
- **Paste:** every SMD pad has paste except solder jumpers and test points (intentional). THT parts have no paste (hand-soldered).
- **Orientation/polarity to check at assembly:**
  - U5 pin 1 (dot, top-left);
  - U6 pin 1;
  - U2 DIP pin 1;
  - C1 electrolytic (+);
  - D2 1N4148 cathode band;
  - Q1 TO-92 flat side;
  - BZ1 (+);
  - U1 XIAO USB end toward the board edge marker;
  - J1 orientation set by its pegs.
- D3, D4 and F1 are **not fitted**.

## 7. BOM (SMD and THT lines; LCSC stock as shown on lcsc.com 9 Dec 2026, no prices recorded)
| Ref | MPN | LCSC | Stock seen |
|---|---|---|---|
| U5 | TI TPS259470ARPWR | C3662799 | 4,843 |
| U6 | TI LM66100DCKR | C2869734 | 42,175 |
| J1 | GCT USB4135-GF-A | C5438410 | 8,386 |
| R18 390k | UNI-ROYAL 0603WAF3903T5E | C23150 | 62,000 |
| R22 150k | UNI-ROYAL 0603WAF1503T5E | C22807 | 450,100 |
| R23 374k | UNI-ROYAL 0603WAF3743T5E | C25815 | 4,000 |
| R24 100k | UNI-ROYAL 0603WAF1003T5E | C25803 | 10,134,300 |
| R25 1.65k | UNI-ROYAL 0603WAF1651T5E | C22845 | 8,200 |
| R27 10k | UNI-ROYAL 0603WAF1002T5E | C25804 | 9,603,600 |
| R19/R20 5.1k | UNI-ROYAL 0603WAF5101T5E | C23186 | 9,361,400 |
| R26 1Ω | YAGEO AC0805FR-071RL | C144579 | 127,100 (pulse rating UNKNOWN) |
| C15 1µF 25V X7R | Samsung CL21B105KAFNNNE | C116352 | 22,250 |
| C19 4.7µF 25V X7R | Samsung CL21B475KAFNNNE | C98195 | 20,560 |
| C17 10µF 25V X5R | Samsung CL21A106KAYNNNE | C15850 | 1,940,820 |
| C16 3.3nF 50V C0G | TDK C1608C0G1H332JT000N | C342849 | 1,270 (first choices CL10C332JB8NNNC and 0603CG332J500NT showed 0) |

- **Not found in stock:** UNI-ROYAL 0805W8F100KT5E (1 Ω) showed 0, so the YAGEO part was used.
- **THT lines, updated 9 Dec 2026 ~2 PM PT for the owner's choice "JLC solders all parts" (lcsc.com read 9 Dec, no prices recorded). Every line below is in stock at LCSC, so JLC standard assembly can fit it:**

| Ref | MPN | LCSC | Stock seen | Fit check |
|---|---|---|---|---|
| U2 | TI SN74AHCT125N (DIP-14) | C354152 | 1,726 | DIP-14 W7.62, drill 0.8 |
| Q1 | onsemi PN2222ABU (E-B-C) | C896866 | 33,980 | Straight 1.27 mm leads; footprint TO-92 Inline **Wide** (2.54 mm) → leads spread at assembly (ASSUME JLC does this; confirm in their part-placement check) |
| D2 | Vishay 1N4148-TAP (DO-35) | C917479 | 14,260 | 7.62 mm horizontal |
| C1 100 µF 16 V | Rubycon 16YXJ100M5X11 | C108735 | 162,010 | DS (YXJ): D5 → F = 2.0 mm, d = 0.5 mm = footprint P2.00, drill 0.8. Height up to 12.5 mm |
| C4/C5/C7/C18 100 nF | Vishay K104K15X7RF53L2 (50 V X7R) | C1620173 | 23,425 | P = 2.5 mm per LCSC listing (maker DS not read) |
| R3/R4/R5/R17/R21 100k | YAGEO MFR-25FBF52-100K | C1364475 | 14,200 | DIN0207 10.16 mm |
| R9/R11 1k | YAGEO MFR-25FBF52-1K | C1364484 | 14,820 | same |
| R10/R12/R15/R16 10k | YAGEO MFR-25FTE52-10K (1 %, 250 mW) | C172967 | 49,500 | same (replaces out-of-stock MFR-25FBF52-10K) |
| R13/R14 4.7k | YAGEO MFR-25FTE52-4K7 | C173023 | 178,250 | same (replaces out-of-stock FBF52) |
| BZ1 | Huaneng TMB12A05 | C96093 | 136,195 | Maker spec (2023-11-07): rated 5 V, 3–7 V, ≤ 30 mA, Ø12 × 9.5 mm, pins 7.6 ± 0.2 mm Ø0.6, "+" marked = footprint pad 1 (drill 1.0) |
| JP1 | XFCN PZ254V-11-02P + jumper cap (owner fits) | C492401 | 350,900 | 2.54 mm |
| J8 | XFCN PZ254V-11-08P | C492407 | 279,870 | 2.54 mm |
| J9 | XFCN PZ254V-11-11P | C2840011 | 17,840 | 2.54 mm |
| J5 | BOOMELE 2.54-1*4P (female) | C2718488 | 117,660 | 2.54 mm |
| J10 | BOOMELE 2.54-1*6P (female) | C40877 | 89,670 | 2.54 mm |
| U1 sockets | 2 × SHOU HAN PM2.54-1x7PZZ-H8.5 (female, 8.5 mm) | C54876729 | 11,200 | rows 15.24 mm apart; 8.5 mm height changes the XIAO height ASSUMED in case v4 |

- **Bought separately and plugged in by the owner (not JLC):** U1 Seeed XIAO ESP32S3 (needs its own pin headers soldered unless a pre-soldered version is bought); J5 Adafruit 3199 (header strip included, owner solders it); J8 PMS5003 + cable; J9 Waveshare SKU 29318 + its cable; J10 BME680 breakout (maker not chosen; check its pin order against J10/JP3/JP4).
- The earlier picks (YAGEO MFR-25FBF52-10K/4K7, TDK FG18 disc C) were out of stock and are replaced above.

## 8. Footprints vs maker drawings
| Part | Drawing | Result |
|---|---|---|
| U5 RPW0010A | TI SLVSFC9C p.73 land pattern + p.74 stencil | Pad-by-pad PASS (`checks/rpw_footprint_check-output.txt`) |
| U1 XIAO ESP32S3 | Seeed "XIAO-ESP32S3-DIP" footprint (third-party copy of Seeed's KiCad library; Seeed site blocked) | Pins at ±7.62 mm, 2.54 pitch, numbering 1–7 left / 8–14 right: match. Our drill is 1.0 mm (for sockets) vs Seeed's 0.889 (direct solder) |
| J1 GCT USB4135-GF-A | GCT drawing USB4135.pdf, "Recommended PCB Layout" | Order B12 B9 A5 B5 A9 A12; spans 5.50 / 3.04 / 1.00; pad height 1.20; shell pads 1.80 wide, 10.25 and 3.58 spacing: match. Mask/paste not compared |
| U6 SC-70-6 | KiCad standard library | Not re-read against TI DCK this round |

GCT spec (Rev A3, 20/12/24): **20 V DC** rating, VBUS 3 A collectively, LLCR 40 mΩ max initial (MFR). This closes the "J1 voltage rating UNKNOWN" line in X6.

## 9. Case v4 (draft, `/case/v4.0`)
- **Confirmed:** board outline/holes/J1 x position (CAD); display module 92.44 × 61.00 mm and active area 73.44 × 48.96 mm (Waveshare product page, MFR); PMS5003 50 × 38 × 21 mm (DS).
- **Confirmed this round:** J1 body width 8.94 mm (GCT drawing; matches the case ASSUME value).
- **Assumed:**
  - active area centred on the module;
  - module thickness 5.0 mm;
  - display 17.5 mm above the board;
  - display adapter cable (GH1.25 15-pin → 2.54 mm) length and plug height;
  - J1 mouth height 1.63 mm (GCT drawing has the figures, not re-measured here);
  - plug overmold recess;
  - XIAO/MiCS/BME680 heights.
- The case needs a test print before use.

## 10. Final risk register (all OPEN; none is described as resolved)
Severity uses: critical = damage or core function lost; major = start-up, protection or accuracy requirement not met; minor = local/documentation. Confidence: confirmed / conditional / not established. Nothing here is a TEST result.

| ID | Severity · confidence | Failure scenario | Evidence | Consequence | Owner action / future check |
|---|---|---|---|---|---|
| X3 | major · conditional (on source voltage and cable) | Charger at 4.75 V with a USB-spec-limit cable: 4.464 V at the PMS5003 (< 4.5 V DS min) | USB Type-C R1.3 §4.4.1; CALC `calc/x3_full_r35.py` | PMS out of spec (reading/fan errors); AHCT125 too | Use only a source documented ≥ 4.8 V at ≈ 0.9 A (4.784 V CALC; the owner's chargers do not document it), short (≤ 0.5 m) 3 A USB-C cable. Firmware load scheduling is not a guarantee |
| X1 | major · conditional (on JP1 fitted + PC on XIAO USB) | PC plugged into XIAO USB-C with JP1 fitted: the charger back-feeds the PC, or the PC pushes up to IRCB 1 A into 5V | MFR schematic (pin 14 = VBUS); LM66100 DS | PC port or board stress | Procedure: remove JP1 before using XIAO USB; case covers XIAO USB. Hardware isolation not designed |
| X11 | major · conditional (on U5 failing short) | U5 fails IN-OUT short | TPS259470A DS; Littelfuse 466 DS | Loads see source and ring voltage; no backup on a 3 A charger (F1 DNP) | Owner decision; a 1.5 A fuse would cost 40 mV of X3 |
| X6 | major · not established | Plug-in ring 5.75–7.56 V at J1/U5 IN | CALC model only; abs-max comparison | U5 within abs max in the model; not an immunity rating | Measurement on a built board (not planned) |
| X1-D | minor · not established | JP1 removed, charger only: PMS TX drives an unpowered ESP32 pin | R27 10k → ≈ 0.28 mA (CALC); ESP32-S3 DS has no unpowered-pin spec | Phantom powering / pin stress, UNKNOWN | Espressif guidance, or a buffer with Ioff |
| R11 | minor · not established | XIAO on, PMS unpowered: XIAO TX → R11 1k → PMS RX ≈ 2.7 mA | CALC; PMS RX input data UNKNOWN | PMS input stress, UNKNOWN | PMS RX pull-up/VIL from Plantower |
| Display | major · not established | BL polarity/current, touch I²C address, max current, revision unknown | Waveshare product page/wiki/schematic | Wrong BL drive or address clash | JP6/JP7/JP8 stay open until verified |
| J1 / R26 | minor · not established | J1 rated 20 V (MFR, closed); R26 1 Ω pulse energy per plug ≈ 60–65 µJ, rating UNKNOWN | GCT spec; CALC | R26 degradation, UNKNOWN | YAGEO pulse curve |
| Q1 | minor · confirmed (documentation) | A 2N2222 (TO-18/other pinout) substituted for PN2222A | BOM note; onsemi PN2222A pinout E-B-C | Buzzer driver wired wrong | Buy PN2222ABU only (§7) |
| Supply | minor · confirmed (9 Dec stock) | Stock can change before ordering; BME680 maker not chosen; Q1 leads must be spread to 2.54 mm; U1 socket height 8.5 mm vs case ASSUME | lcsc.com, 9 Dec 2026 | Build delay, assembly query from JLC, or case fit issue | Re-check stock at order time; choose BME680 and check pin order; JLC part-placement check; update case XIAO height |
| Process | major · confirmed | KiCad 8/9 ERC not run; fab DFM not run | §2, §4 | Undetected rule issues | Run on the owner's computer / with the owner's OK |

## 11. Release identity
- **Revision:** v3.0-rc1 (exploration), 2026-12-09. Back silk reads "v3.0-rc1 2026-12-09 EXPLORATION / NOT FOR MANUFACTURE / NOT APPROVED, DO NOT POWER".
- **Hashes:** every file in this folder is listed in `SHA256SUMS.txt`. The review Gerber zip hash is in `review-gerbers/GERBER-SHA256.txt`.
- **Not included on purpose:** CPL / pick-and-place file and an order BOM. There is no order package.
