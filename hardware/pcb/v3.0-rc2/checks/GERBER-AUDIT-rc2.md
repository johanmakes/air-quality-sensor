# Gerber audit v3.0-rc2 (review-jlc zip; KiCad 7.0.11 export; REVIEW ONLY)
- Layers present (X2 FileFunction): Copper L1 Top, Copper L2 Bot, Soldermask Top/Bot, Paste Top/Bot, Legend Top/Bot, Profile (Edge.Cuts). Complete for a 2-layer board.
- Drills: PTH tools 0.3 / 0.4 / 0.8 / 1.0 mm (122 hits); NPTH 3.2 mm (4 hits, M3 holes); drill maps for both; job file.
- Outline: 90.0 x 70.0 mm (X 100-190, Y 100-170), 2 mm corner radii, closed (KiCad board polygon OK, 1 outline). Two internal slots, 1.6 mm wide: vertical X161.2-162.8 Y154.2-168.8 and horizontal X165.2-188.8 Y149.7-151.3 (present in rc1 and rc2; purpose and mechanical impact not independently validated).
- U6 jog and JP3/JP4 strips: present in F_Cu as in checks/ROUND-40-VERIFICATION.md.
- Solder-mask alignment and the fab's interpretation of these files are UNVERIFIED until the JLC DFM viewer review (Gate 4). Mask exported with 0 expansion (fab adds its own).
- Gerber to PCB: same export source; copper items spot-checked at U6/JP3/JP4 by coordinate.
