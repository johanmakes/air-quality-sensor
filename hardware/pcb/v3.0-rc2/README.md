# AQS carrier PCB v3.0-rc2 candidate (Dec 10, 2026)

**NOT FOR MANUFACTURE. NOT VALIDATED. Nothing has been built, powered or tested.**
v3.0-rc1 stays frozen in `../v3.0-usb-candidate/` and `../v3.0-rc1-FROZEN-2026-12-09/`. This folder is a separate revision.

## What changed from rc1 (agreed by design review, rounds 37-39)
| ID | Change | Evidence |
|---|---|---|
| P1 | U6 LM66100 pads 0.65x0.40 at x=+-0.95 -> **0.9x0.4 at x=+-1.10**; courtyard x +-1.6 -> +-1.8. Mask/paste 1:1. | TI LM66100 DS Rev A, DCK0006A land pattern + stencil, drawing 4214835/D 11/2024 (DS) |
| P1 | /5V 1.0 mm riser beside U6 moved from x=136.758 to x=136.50, joined to the unchanged diagonal by a 0.258 mm jog (1.0 mm wide). Needed because the old riser would touch the bigger GND pad 2; first try (moving the diagonal end) failed DRC by 0.0245 mm against an SDA via, so the diagonal was kept. | CAD |
| P2b | J10: 1x6 female socket -> **1x6 male header XFCN PZ254V-11-06P (LCSC C492405)**, same pads (1.7 / drill 1.0). Silk labels 3V3 GND SDA SCL ADR CS. | LCSC listing Dec 10 (103,680 in stock) |
| P2b | JP3 bridged 2-3 (BME_P3 -> SDA) and JP4 bridged 1-2 (BME_P4 -> SCL) by a copper strip (net-tie footprints). | Waveshare BME68X schematic: PH2.0 pin order VCC GND SDA SCL ADDR CS (MFR) |

BME680 module: **Waveshare BME68X Environmental Sensor** (BME680 version), connected with its supplied PH2.0 6-pin to female Dupont cable. Do not plug the module's 4-hole edge straight into J10: that reverses power (found on paper, round 37).

## Checks (CAD, KiCad 7.0.11 in the container)
- DRC: 0 violations, 0 unconnected, 0 footprint errors (`checks/DRC-KiCad7-rc2.txt`). DRC is not proof of electrical correctness.
- Schematic/PCB parity: 182 pads, 0 mismatches. ERC-lite: 0 errors.
- Copper diff vs rc1: only U6 pads, J10/JP3/JP4 footprints (same pad positions/nets) and the two /5V track pieces (`checks/COPPER-DIFF-rc1-to-rc2.txt`).
- Close-up renders of U6 and J10/JP3/JP4: `renders/`.
- KiCad 10.0.7 ERC/DRC on the owner's PC: NOT yet rerun for rc2.

## Still OPEN (not closed by rc2)
X1 back-feed, X1-D/R27, R11/PMS RX, X3 minimum voltage, X6 transients, X11 backup protection, display current/interface, J1/R26 ratings, loose-Dupont wrong-order risk (labels + continuity check reduce it, nothing prevents it), Q1 lead forming by JLC (ASSUME), case mount for the 27x20 BME module (not designed yet; needs a dimensioned proposal), Gate 4 JLC DFM report (owner upload).

## Files
- `BOM-v3.0-rc2.csv` (rc1 BOM with J10/JP3/JP4 rows updated)
- `source/aqs-pcb-v3.0-rc2-source.zip` (kicad/ + scripts/; `scripts/rc2_changes.py` makes rc2 from rc1, steps: u6 j10 jp3 jp4 final fixdiag)
- `review-jlc/` REVIEW-ONLY Gerber zip + JLC BOM/CPL (NOT FOR MANUFACTURE, no order)
- `BME68X-CASE-MOUNT-PROPOSAL.md` (proposal only)
