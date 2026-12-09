# Assembly notes, v1.4

**Before anything else:** read REPORT-06 §A. These files are **not ready to order** until items A1–A7 are closed.

## JLCPCB (top side, 16 SMD placements)

| Ref | Part |
|---|---|
| U4 | TPS61023DRLR |
| L1 | XEL4020-102MEC |
| C9 | 10 µF |
| C10, C11 | 22 µF |
| R26 | 715k 0.1 % |
| R27 | 100k 0.1 % |
| R18 | 1.10k 0.1 % |
| R19 | 1.00k 0.1 % |
| Q2 | AO3401A |
| Q3 | Si2319CDS |
| Q5 | AO3400A |
| Q6 | BSS138 |
| R24 | 100k |
| R25 | 1k |
| LED1 | Opsco SK6812 |

**Upload:**
- `aqs-v1.4-gerbers-jlcpcb.zip`
- `jlc-assembly-bom-v1.4.csv`
- `jlc-assembly-cpl-v1.4.csv`

**In JLC's 3D/assembly preview, check every polarised part:**
1. U4's pin-1 dot sits on the board's pin-1 marker (the triangle on the silkscreen, top-left of U4).
2. LED1's corner mark matches pin 1 (top-left pad).
3. Q2, Q3, Q5 and Q6 are oriented as in v1.3.

If one is wrong, change only that line's rotation in the CPL file.

## Hand-soldered parts (as v1.3, except)

- **Gone:** J4 (MT3608 pads), D3 (TVS) and the through-hole R18/R19.
- **Changed values:** R22 is now **10k** and R23 is **100k**.
- **F1** (Littelfuse 0251002.MXL) is in the same holes as v1.3, but it is now in the **battery** line.

## Wiring

| From | To | Notes |
|---|---|---|
| Adafruit #2011 battery plug | **J1** | **J1 only.** Red wire to "+" (pin 2) |
| J2.1 ("B+") | #4755 **LIPO** pad | **Leave the #4755's battery JST empty** |
| J2.2 and J2.4 ("GND") | #4755 **GND** pads | Two wires |
| J2.3 ("OUT") | #4755 **OUT** pad | — |
| J3 (two "SW" holes) | NKK CWT12AAS1 rocker | Common + one outer terminal |

- **Check every J2 wire by continuity before power.** The board does not protect against swapped J2 wires.
- **USB-C for charging and power:** use the #4755's USB-C port, with a supply rated at least 2 A. The XIAO's own USB-C is for programming.

**No adjustment is needed:** there is no trimmer in v1.4.
