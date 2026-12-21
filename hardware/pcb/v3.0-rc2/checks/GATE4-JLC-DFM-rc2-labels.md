# Gate 4: JLCPCB online DFM review of v3.0-rc2 (labels), Dec 9 2026 ~7:30 PM PT (TEST, JLC tool)
Zip uploaded by the owner (file picker) after sign-in: aqs-v3.0-rc2-labels-gerbers-REVIEW-ONLY-NOT-FOR-MANUFACTURE.zip (sha256 fc6b27a9..ee0a). Nothing saved to cart, ordered or paid.
JLC: "Detected 2 layer board of 70x90mm" - layers 2, 90x70 mm, outline OK. Top/bottom silk legible, clear of pads (back warning block clear of J10).
## DFM rows with RED (JLC free check)
1. THT to SMD: 16 red, limit 2.03 mm, closest 1.25-2.0 mm (mostly J9 header pins vs JP6/JP7/JP8 jumpers, plus some header pads near small pads). IMPORTANT: the owner chose JLC to assemble ALL parts incl. THT, so this matters for JLC THT soldering (wave/selective), not only hand soldering. OPEN: ask JLC / check their THT assembly rules; options are hand-solder J9, or move JP6-JP8.
2. Solder mask opening exposing trace: 1 red, 0.05 mm vs 0.08 mm limit, at U5 (TPS259470A, top). OPEN: design look needed (mask expansion or trace move near U5).
3. Silkscreen to pad: 1 red (0.08 vs 0.13 mm) near JP4; 14 orange at 0.14 mm. JLC normally clips silk; cosmetic.
4. Silkscreen to hole: 7 red (silk over 0.4 mm vias, e.g. between C5 and R5). Cosmetic (silk clipped).
Orange only: soldermask bridge 3, mask opening multiple segments 4, silk line width 100, PTH without pad 8 (to identify: likely the 1.6 mm slots or mounting holes), pad spacing 4, trace spacing 2.
Screenshots (15) on the owner's PC: C:\Users\johan\Projects\aqs-v3.0-rc2\jlc-dfm-review\
Gate 4 status: PCB fabrication DFM shows no blocking error; items 1 and 2 OPEN before any real PCBA order. Not a validation of the design.
