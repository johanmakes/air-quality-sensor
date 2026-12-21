# Trace-by-trace layout review (Dec 14, 2026) - review only, NOT validation
Source: rc4 KiCad board (container /home/user/aqs30r4), read with the KiCad 7 python API. rc7 copper = rc6 = rc4 + JP6-8 copper ties + R28 (10k) traces + small GND-island removal, so this covers rc7 except the R28 area.
Board 90.1 x 70.1 mm, 2 layers, GND pour on both layers (~4600 mm2 each). 351 segments, 20 vias (0.8/0.4 and 0.6/0.3).

## Per-net summary (CAD)
- 5V: 1.0 mm main (short 0.3/0.4 mm stubs into U5 OUT and U6 VIN pads, <1.5 mm). VBUS_IN 0.8 mm. VBUS_F 0.5-0.8 mm on the power path (0.25-0.3 mm only to the R18/R23 dividers). XIAO_5V 1.0 mm. XIAO_D 0.8 mm to JP1 (0.3 mm only on the CE tie).
- 3V3: 0.3 mm, 157 mm total; board 3V3 load ~80-100 mA (display 63 mA typ + BME + pull-ups) -> ~6 mV drop (CALC), capacity OK.
- Signals: all 0.3 mm. SPI (SCK 54 mm, MOSI 49 mm) on B.Cu, no vias. I2C 114/135 mm with 3 vias each.
- GND: 5 stitching vias, all near J1/U5; elsewhere the two pours join through THT GND pins (headers, sockets).
- Rule areas: two narrow no-track/no-via slots near (160-189, 149-169) = BME thermal-isolation cuts.

## Findings (severity . confidence)
L1 [minor . confirmed] U5 eFuse has no local input capacitor. C15 (1 uF, the CIN TI suggests in DS SLVSFC9C s8.3.1) sits 18.6 mm from U5 IN (near J1, before JP5). TI layout guidance normally puts CIN close to IN/GND (section text not re-read now). Effect: more inductance between CIN and IN during plug-in/ESD. No copper change proposed (frozen); risk noted.
L2 [minor . confirmed] D3 TVS is 10.9 mm and D4 CC ESD 6.5 mm from J1 pins. ESD parts work best within a few mm of the connector; trace inductance (~1 nH/mm) raises the clamp seen at U5/CC during fast ESD edges. U5 IN abs 28 V gives margin. Note only.
L3 [low . confirmed] MiCS ADC filter C4 is 30 mm from the XIAO ADC pin (it sits at the R3/R4 divider near J5). The node is still low-impedance at the cap; the 30 mm trace can pick up noise -> firmware averaging (already planned).
L4 [low . confirmed] Buzzer flyback D2 is ~20 mm from BZ1 (loop area larger than ideal). The buzzer is an active type with a small inductive kick; acceptable.
L5 [low . confirmed] LCD/TP reset RC caps C7/C18 are 21/37 mm from J9; reset nodes are slow RC, and the module adds 4.7k pull-ups.
L6 [info] TI s8.3.1 also suggests a Schottky OUT->GND for inductive loads; not fitted. OUT has 110 uF of capacitance and no large inductive load -> low risk.
L7 [info, purchasing/case] The XIAO ESP32-S3 uses an EXTERNAL antenna on a U.FL connector (ships with the XIAO). It must be plugged in and mounted in the case away from the GND planes and any metal, or Wi-Fi range will be poor.
No trace found too narrow for its current; no unrouted net (DRC 0 unconnected on PC runs).

## Update after review round 60 + TI DS read
- TI TPS25947 DS SLVSFC9C s8.4.1 Layout Guidelines (read 14 Dec via ti.com document viewer): "For all applications, TI recommends a ceramic decoupling capacitor of 0.1uF or greater between the IN terminal and GND terminal. The optimal placement ... is closest to the IN and GND terminals." => L1 CONFIRMED as a deviation from TI's recommendation. review round 60: must-review before manufacture.
- Fix in progress: rc8 = rc7 + C20 100 nF 0603 X7R at U5 IN/GND (PC folder aqs-v3.0-rc8). Order on HOLD until rc8 passes DFM + preview.
- review round 60 also: L2 (TVS/ESD distance) and GND return paths (only 5 stitching vias, all at J1/U5) deserve review; L7 antenna placement is a case requirement.
