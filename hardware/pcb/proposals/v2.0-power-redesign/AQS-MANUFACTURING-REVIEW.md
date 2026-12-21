# AQS Manufacturing Review (v1.4 release and v2.0 proposal)

Date: 9 Dec 2026. This is a review of files only. Nothing was ordered, and no JLC page was used for an order.

**A clean CAD check does not mean the board is correct or works (user rule 6).**

---

## 1. What the v1.4 release contains (CAD)

| Item | File | State |
|---|---|---|
| Gerbers + drill | `pcb/v1.4/E-manufacturing/` | F.Cu 189 / B.Cu 141 pads, 165 drills; they match the PCB |
| JLC BOM | `E-manufacturing/` | LCSC: C919459, C19191618, C15850, C12891, C2849082, C328419, C351674, C328422, C15127, C146287, C20917, C82045, C25803, C21190, C5378720 |
| JLC CPL | `E-manufacturing/` | U4 0°, L1 0°, C9 270°, C10/C11 0°, R26 270°, R27 180°, R18/R19 270°, Q2 270°, Q3 180°, Q5 270°, Q6 180°, R24/R25 90°, LED1 180° |
| DRC | `F-validation/` | 0 errors. Re-run 9 Dec in KiCad 7.0.11 |
| Schematic ↔ PCB | `F-validation/` | 189 matched, 0 unmatched |
| ERC | — | **Not run in KiCad 8/9** |
| Checksums | `SHA256SUMS-v1.4.txt` | 26/26 OK, before and after this review |

---

## 2. Findings

| # | Finding | Severity | Evidence | Action |
|---|---|---|---|---|
| M1 | ERC has not been run in a current KiCad | Major | — | The student runs ERC in KiCad 8/9 and explains every item |
| M2 | SK6812 pin numbering (Opsco: 1 GND, 2 DIN, 3 VDD, 4 DOUT) differs from the WS2812B footprint (1 VDD, 2 NC, 3 GND, 4 DIN). **The physical corners match.** | Major | DS [S8], CAD | In the JLC preview, the LED's chamfer/GND corner must sit on board pad 3 (bottom-right, chamfer mark). v2.0: dedicated footprint (D-9) |
| M3 | U4 CPL rotation 0° breaks the "+180°" pattern of the other SOT parts | Major | CAD | Check pin 1 (FB) in the preview: top-left in KiCad, at (30.26, 57.5) |
| M4 | SK6812 pad dimensions not readable in the available sheet | Minor | UNKNOWN | Get the Opsco drawing at full resolution; compare it with the WS2812B land |
| M5 | XEL4020 land not compared with Coilcraft's recommended land | Minor | UNKNOWN | Compare by eye |
| M6 | U4 SOT-563 at 0.5 mm pitch: hand soldering is not realistic | Info | CAD | It must be JLC-assembled (it already is) |
| M7 | Boost placement does not follow TI Fig 10-1 | Major | DS [S1], CAD | v2.0 D-1 |
| M8 | THT parts (TL431, 2N3906, axial resistors, electrolytics, DIP-14, headers, fuse) are hand-soldered by the student | Info | CAD | A soldering checklist with polarity marks: C1/C2 (−), D1/D2 band, BZ1 +, U2 notch, F1 (non-polar) |
| M9 | Silkscreen carries an event name and other names | Info | CAD | Decide the v2.0 silkscreen text |
| M10 | DRC ran without the KiCad libraries (61 lib-path warnings) | Minor | CAD | Re-run with libraries in KiCad 8/9 together with ERC |
| M11 | No fabrication notes for thickness, finish or copper weight in the release | Minor | CAD | State them: 1.6 mm, 1 oz is what the calculations assume (ASSUME) |
| M12 | 0.1 % resistors from RESI: Extended parts at JLC (likely) | Info | Earlier JLC page, not re-checked | Count Extended part types in the quote |

---

## 3. Footprint and pin checklist (must be done by eye; neither ticked nor marked done here)

| Part | What to compare | Source to use |
|---|---|---|
| U4 TPS61023 DRL | Pin 1 FB top-left; pins 2/3 BAT; 4 GND, 5 SW, 6 VOUT on the right; 0.67 × 0.3 mm pads | TI SLVSF14B pin and land drawings |
| L1 XEL4020 | Pad size and spacing | Coilcraft XEL4020 datasheet |
| LED1 SK6812 | Corners: VDD TL, DIN TR, GND BR (chamfer), DOUT BL | Opsco SK6812-012 B/1 |
| U5 LP38692MP-5.0 (v2.0) | Pin table, tab connection, EN pin | TI SNVS322M (**not recorded here**) |
| C10–C13 | 1206 land | Samsung |
| J2 wire pads | Pad diameter for the chosen wire gauge | — |

---

## 4. v2.0 manufacturing implications (proposal only)

- **Removed from JLC assembly:** Q2, Q3, Q5, Q6, R18, R19, R24, R25. This drops Q3 and Q6 as Extended part types.
- **Added to JLC assembly:**
  - U5 (C28191);
  - C12, C13 (C12891, the same type as C10/C11);
  - C14 (part not selected);
  - R26 787k 0.1 % (LCSC number **UNKNOWN**).
- **Removed THT:** J1, U3, Q4, R20–R23, C8.
- **Moved:** F1, to the CHG_OUT area.
- **Region re-placed and re-routed:** the boost area (about 12 × 10 mm) and the freed cut-off area.
- **Required checks before any v2.0 order:**
  1. DRC with libraries.
  2. ERC in KiCad 8/9.
  3. Schematic ↔ PCB.
  4. Gerber/drill counts.
  5. JLC preview of every SMD part, with screenshots.
  6. The engineer's sign-off on the power section.

---

## 5. Manufacturing readiness

| Item | Result |
|---|---|
| v1.4 | **Not ready for manufacturing.** Power-section redesign required (see the audit, section 6). |
| v2.0 | **Not designed yet.** The proposal is ready for independent engineering review only. A manufacturing review can start only after an approved v2.0 exists in its own folder and the checks in section 4 have been done. |
