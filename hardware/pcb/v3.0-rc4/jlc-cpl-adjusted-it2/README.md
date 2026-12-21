# JLC-adjusted CPL, iteration 2 (round 49) - REVIEW ONLY, NOT FOR ORDER
Based on iteration-1 preview [TEST: JLC web preview, judged by eye, offsets < ~0.3 mm not visible]: 42/45 OK; U2 and U6 on pads but turned 180 deg (pin 1 bottom-right instead of top-left); J1 has no JLC 3D model (outline box only).
Change vs it1: U2 and U6 rotation 90 -> -90 (=270). Nothing else. BOM file = it1 BOM (unchanged). rc4 board, original CPL/BOM unchanged.
J1 position: CPL uses the KiCad footprint origin (120.000, -167.100), which is the centre of the F.Fab body outline (y 163.6..170.6, 7.0 mm) [CAD]; the signal pads are 3.03 mm and the all-pad centre 1.2 mm from it. JLC expects body centre, so the CPL value is kept. Body length vs GCT drawing not re-verified here (OPEN, ASSUME); JLC shows no model, so the preview cannot confirm it.
J1 and U1A/U1B BOM lines needed JLC's manual "confirm part" (JLC wording/footprint text differs from our BOM); same LCSC numbers (C5438410, C54876729) confirmed in the draft only. J1 "difficult part" fee $0.03/pc noted [MFR: JLC page].

## Preview result it2 (2026-12-14) [TEST: JLC web preview, judged by eye on screen; offsets < ~0.3 mm not visible]
- 45/45 rows look correct. U2: notch/pin 1 top-left on square pad, body on both rows. U6: pin 1 top-left under the triangle mark. Other 43 unchanged from it1 (OK).
- J1: still outline box only; parallel to board edge, ~1.7 mm past it, covers pads; opening direction NOT confirmable in preview (OPEN).
- JLC drops the manual part confirmations for J1 and U1A/U1B each time files are re-processed; reconfirm before any order (same LCSC numbers).
- PC record: aqs-v3.0-rc4\jlc-cpl-adjusted-it2\PREVIEW-it2.md + screenshots.
