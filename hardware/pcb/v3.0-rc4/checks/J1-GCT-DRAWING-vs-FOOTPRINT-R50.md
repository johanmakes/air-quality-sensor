# J1 GCT USB4135-GF-A: maker drawing vs KiCad footprint (round 50, 2026-12-14)
Source [DS/MFR]: GCT drawing USB4135, sheet 1/2, "Type C Receptacle, Horizontal, SMT, For Power Charging Only", drawing date 21 Jan 2022, Revision A2, rev date 13/09/24, units mm, read at gct.co/files/drawings/usb4135.pdf in Chrome (screenshot zoom; container download refused by proxy).
NOTE: this drawing's spec block says Voltage Rating 48 V DC; the earlier R36 record said 20 V from a GCT spec Rev A3. The two GCT documents disagree; the lower value (20 V) stays the design assumption. Our max input is far below both.

| Item | GCT drawing | KiCad footprint (rc4 board) | Result |
|---|---|---|---|
| Signal pad order | B12 B9 A5 B5 A9 A12 | B12 117.25, B9 118.48, A5 119.50, B5 120.50, A9 121.52, A12 122.75 | match |
| Signal pad span | outer 5.50, 3.04, centre pair 1.00 | 5.50, 3.04, 1.00 | match [CAD] |
| Signal pad height | 1.20 | (R36 check: 1.20) | match |
| Shell pad pitch (x) | 10.25 | 114.875 -> 125.125 = 10.25 | match |
| Shell pad rows (y) | 3.58 | 164.123 -> 167.702 = 3.579 | match |
| Shell pad width | 4x 1.80 | (R36: 1.80) | match |
| Shell pad heights | front 2x 1.35, rear 2x 1.50 | not re-measured this round | OPEN (minor) |
| Body width | 8.94 | F.Fab 115.48-124.52 = 9.04 | fab line 0.1 wider (line width/draw) - OK |
| Body length | side view 6.90 +/-0.15; bottom view 6.78 lead-to-front | F.Fab 163.6-170.6 = 7.0 | within ~0.1-0.2 [CALC] |
| Mating direction | drawing: signal leads at the rear of the body, receptacle opening at the opposite (front) face (top view + bottom view + mating view) | signal pads inboard (y 164.07), body front at y 170.6 past board edge 170.05 | opening faces the board edge [DS + CAD] |
| Overhang past board edge | not specified by GCT | 0.55 mm (fab outline) | design choice; case v4.1 J1 pocket made for it |
| Enclosure clearance | n/a | case v4.1 has a 13.0 x 7.2 overmold pocket at J1, front gap 1.0 | unchanged since v4.1 (draft, not printed) |

Conclusion: the footprint matches the GCT recommended layout on every dimension checked, and the drawing places the opening on the side away from the signal pads, which on our board is the board edge [DS+CAD]. The only J1 question left is JLC's placement reference: JLC drew J1's outline ~1.7 mm past the edge (CAD body: 0.55 mm). That ~1.15 mm difference is close to the 1.215 mm between the body centre (CPL it2) and the all-pad centre, so JLC may reference pad centre. Test: CPL it3 = it2 with J1 Y -167.100 -> -165.885 (pad centre); compare overhang in the preview. Choose the file whose preview overhang is ~0.5 mm.

Lifecycle [MFR: ti.com product pages, 2026-12-14]: SN74AHCT125 ACTIVE; TPS25947 (family of TPS259470A, DS SLVSFC9 Rev C) ACTIVE; LM66100 ACTIVE (DS Rev A). Product-level status; orderable-part status (N/RPWR/DCKR) not opened.
