# Display options: smaller OLED modules (round 9)

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

- **Date:** 9 Dec 2026.
- **Status:** documentation only. The CAD still has the 2.42 in SSD1309 on J9 (7-pin cable header, I²C, fed from 3V3).
- **Numbers:** `calc/aqs_v21_calc.py` §5f. All currents are manufacturer "about" figures (MFR, typical). **No module has a guaranteed maximum current.**

## 1. Candidates (primary manufacturer pages)

| Module | Driver, pixels | Input voltage | Full-on current at 3.3 V | Interface | Outline / active area | On-board regulator, level shift |
|---|---|---|---|---|---|---|
| Waveshare 2.42 in OLED Module (**current CAD**) | SSD1309, 128×64 | 3.3 / 5 V | **~196 mA** (7.3 mA off) | 4-wire SPI default, I²C by resistors | 61.5 × 39.5 / 55.0 × 27.5 mm | not stated |
| Waveshare 1.51 in transparent OLED | — | — | ~171 mA | — | — | — |
| **Waveshare 1.3 inch OLED (B)** | SH1106, 128×64, blue | 3.3 / 5 V | **~29 mA** (1.0 mA off): FAQ figure for "1.3inch OLED"; applying it to model (B) is ASSUME | 3/4-wire SPI or I²C | 40.5 × 37.5 / 29.4 × 14.7 mm | not stated (UNKNOWN: read the schematic) |
| Adafruit #938 1.3" 128×64 | SSD1306, 128×64, white | 3–5 V (3.3 V regulator on board) | Full-on **not stated**. Page gives "~40 mA on average" and also "~25 mA in practice". | I²C default (0x3C/0x3D), SPI by jumpers | PCB 35.6 × 33 mm / screen 34.5 × 23 mm | **Yes**, regulator and level shifting (MFR) |
| Waveshare 0.96 inch OLED | SSD1315, 128×64 | 3.3 / 5 V | **~25 mA** (1.5 mA off) | SPI default, I²C (0x3C/0x3D) | 26 × 26 / 21.7 × 11.2 mm | not stated |

**Sources (MFR):**
- Waveshare 2.42 in wiki; 0.96 in wiki FAQ (a list of full-on currents for 0.95, 0.96, 1.3, 1.51 and 2.42 in modules).
- Waveshare 1.3inch OLED (B) product page.
- Adafruit product 938.
- The Waveshare 1.3 (B) wiki page could not be read in this pass (the fetch service's rate limit).

## 2. Budget per candidate (M2 peak with the OLED fully lit)

| Module | 3V3 peak | 5V peak | Zero-margin BAT node | Cell needed (R nom / assumed high-case) |
|---|---|---|---|---|
| 2.42 in (current) | 576 mA | 881 mA | 2.97 V | 3.49 / 3.91 V |
| 1.51 in | 551 mA | 856 mA | 2.88 V | 3.41 / 3.82 V |
| Adafruit #938 (40 mA) | 420 mA | 725 mA | 2.45 V | 2.97 / 3.39 V |
| Waveshare 1.3 (B) (29 mA) | 409 mA | 714 mA | 2.42 V | 2.94 / 3.35 V |
| Waveshare 0.96 (25 mA) | 405 mA | 710 mA | 2.40 V | 2.92 / 3.34 V |

Assumptions and notes:
- η 0.85 (ASSUME). ILIM below 3.6 V is UNPROVEN.
- At zero margin the battery current is about 1.77 A for every module: U4's assumed limit, not a property of the module. F1 is then at 118 % of 1.5 A (NOT COORDINATED).
- 3V3 peak vs the XIAO SGM6029 (0.6 A or 1 A variant UNKNOWN): 576 mA with the current module is close to a 0.6 A limit, while about 410 mA leaves room.
- With any module of about 40 mA or less, "all pixels lit" is **below** the 60 mA OLED peak already assumed in M2. **The M2b case disappears**, and the worst case becomes M2. The 3.6 V gate (§6.4 of `PATH-RESISTANCE.md`) then covers every screen content. The OLED ≤ 30 % rule is no longer needed for current.

## 3. Recommendation

**Decision:** the **Adafruit #938** is agreed over the Waveshare 1.3 (B). It has a documented regulator, level shifting, auto-reset and I²C default, plus open CAD files. Its ~40 mA is an **average, not a maximum**, so M2b is **not** claimed gone until the full-on current is confirmed. The change set is in `proposals/PROPOSAL-OLED-938-J9-CASE.md` (proposal only). The text below is the earlier provisional recommendation, kept for the record.

### Earlier recommendation (superseded)

**Waveshare 1.3 inch OLED (B), SH1106, run on I²C at 3.3 V.**
- It has the lowest documented full-on current of the readable 1.3 in modules (~29 mA, MFR).
- A 128×64 screen still fits the readings and a login QR code (a version-2 QR code at 2 px per module is 50 px).
- Its active area is 29 × 15 mm, about half the 2.42 in width. Whether that is readable at wall distance is a user decision.

**Fallback:** Adafruit #938. It has a documented regulator and level shifting and defaults to I²C, but no full-on figure: ASSUME 40 mA.

**Before any change (register M-21):**
1. Confirm that the ~29 mA FAQ figure applies to model (B), and read its schematic for a regulator and for I²C selection (resistor moves, address, and whether RES needs our R/C).
2. Map its 7-pin order to J9. Today J9 is 1 GND, 2 3V3, 3 SCL, 4 SDA, 5 RES, …. Change the J9 pin map only in the CAD, and only with agreement.
3. Change the case lid cut-out (case v3.2 is sized for 2.42 in) and the mounting holes.
4. Update the firmware driver (SH1106 instead of SSD1309; column offset 2).
5. Re-run DRC and ERC-lite if J9 changes.

None of these numbers is a measurement. Each module's real current depends on contrast and pixel count.
