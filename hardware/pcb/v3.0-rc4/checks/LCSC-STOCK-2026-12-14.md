# LCSC stock refresh for the rc4 BOM (2026-12-14, ~05:10 UTC) [MFR: lcsc.com product pages via search, read in Chrome]
Stock figures as LCSC showed them at that moment ("In-Stock"); they change hourly. No prices recorded. Lifecycle status (active/NRND) NOT read: LCSC pages don't state it clearly; check the maker page for U2, U5, U6 before ordering (UNKNOWN).

| Ref | LCSC | Part shown by LCSC | In-Stock |
|---|---|---|---|
| BZ1 | C96093 | Huaneng TMB12A05 | 96,165 |
| C1 | C108735 | Rubycon 16YXJ100M5X11 | 151,320 |
| C15 | C116352 | Samsung CL21B105KAFNNNE | 379,200 |
| C16 | C342849 | TDK C1608C0G1H332JT000N | 1,260 (min order 10) |
| C17 | C15850 | Samsung CL21A106KAYNNNE | 1,606,440 |
| C19 | C98195 | Samsung CL21B475KAFNNNE | 256,400 |
| C4,C5,C7,C18 | C1620173 | Vishay K104K15X7RF53L2 | 23,150 |
| D2 | C917479 | Vishay 1N4148-TAP | 14,180 |
| J1 | C5438410 | GCT USB4135-GF-A | 8,395 |
| J10 | C492405 | XFCN PZ254V-11-06P | 110,940 |
| J5 | C2718488 | BOOMELE 2.54-1*4P socket | 111,880 |
| J8 | C492407 | XFCN PZ254V-11-08P | 275,270 |
| J9 | C2840011 | XFCN PZ254V-11-11P | 17,960 |
| JP1 | C492401 | XFCN PZ254V-11-02P | 338,550 |
| Q1 | C896866 | onsemi PN2222ABU | 33,680 (9 Dec note said 0 own stock; now shows in stock) |
| R10,R12,R15,R16 | C172967 | YAGEO MFR-25FTE52-10K | 45,000 |
| R13,R14 | C173023 | YAGEO MFR-25FTE52-4K7 | 178,100 |
| R17,R21,R3,R4,R5 | C1364475 | YAGEO MFR-25FBF52-100K | 13,750 |
| R9,R11 | C1364484 | YAGEO MFR-25FBF52-1K | 14,460 |
| R18 | C23150 | UNI-ROYAL 0603WAF3903T5E | 38,000 |
| R19,R20 | C23186 | UNI-ROYAL 0603WAF5101T5E | 8,679,900 |
| R22 | C22807 | UNI-ROYAL 0603WAF1503T5E | 651,100 |
| R23 | C25815 | UNI-ROYAL 0603WAF3743T5E | 3,300 |
| R24 | C25803 | UNI-ROYAL 0603WAF1003T5E | 9,161,100 |
| R25 | C22845 | UNI-ROYAL 0603WAF1651T5E | 2,000 |
| R26 | C144579 | YAGEO AC0805FR-071RL | 119,500 |
| R27 | C25804 | UNI-ROYAL 0603WAF1002T5E | 5,204,200 |
| U1 socket | C54876729 | SHOU HAN PM2.54-1x7PZZ-H8.5 (x2 per board) | 11,070 |
| U2 | C354152 | TI SN74AHCT125N | 894 |
| U5 | C3662799 | TI TPS259470ARPWR | 1,278 |
| U6 | C2869734 | TI LM66100DCKR | 39,515 |

Result: all 31 BOM LCSC numbers show stock > 0 today. The 9 Dec 0-stock lines were already replaced in the BOM (10k/4.7k axial now MFR-25FTE52, 100 nF disc now Vishay K104K15X7RF53L2). No substitution proposed.
Notes / OPEN:
- LCSC stock is not JLC assembly-library stock (JLC may need "global sourcing" or consignment for some THT parts); the JLC BOM-match step shows that.
- BOM text issues for JLC matching: U1 LCSC field "C54876729 (x2)" and U5 comment "orderable suffix not confirmed" (LCSC page = TPS259470ARPWR, which is the part number used since rc1).
- Modules (XIAO, PMS5003, MiCS5524 Adafruit 3199, Waveshare 3.5in display, Waveshare BME68X) are not LCSC parts; not checked today.
