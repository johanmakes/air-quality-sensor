# PCB v2.1 — engineering candidate

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

This is the reworked power section of the carrier board. Nothing has been built, powered or tested, and no engineer has reviewed it. Every number is a datasheet value, a calculation or an assumption, and each one is labelled.

## What changed from v1.4

- **New boost chip:** TI TPS610333, a fixed 5.0 V part. Its output is guaranteed between 4.93 and 5.07 V and its current limit has a maximum. There is no feedback divider left to fail.
- **Over-voltage cut-off removed:** the TL431 circuit is gone, because none of its parts has a guaranteed reaction time.
- **Battery moved:** the battery now plugs straight into the Adafruit #4755 charger. That gives a tripped battery a defined way to recover through the charger. The trade-off is that the board's reverse-polarity protection is gone.
- **Fuse moved:** F1 now sits in the charger output line, which is the board's only power input.
- **Boost layout redone:** new output capacitors (C12, C13, C14), plus test points TP1–TP3.
- **New LED footprint:** a dedicated footprint numbered the way Opsco numbers the SK6812.

## Still open

- **Single-fault over-voltage (P1b):** if the boost chip's FB pin loses its connection, the 5 V rail could reach about 6 V. Two parts are rated 5.5 V max. No proven fix exists yet.
- **OLED current:** with the whole screen lit, the worst-case peak sits at the limit of the boost, the battery and the fuse when the battery is low.
- **No battery temperature check while charging (P6).**
- **Checks not done yet:** real KiCad 8/9 ERC, JLC preview, and a few footprint drawings.

| File | What |
|---|---|
| `DESIGN-DECISIONS.md` | Why this architecture; why the LDO plan was dropped |
| `CHANGELOG.md` | Every change |
| `POWER-BUDGET.md`, `FAULT-ANALYSIS.md`, `REQUIREMENTS-MATRIX.md` | Analysis |
| `MISSING-INFO-AND-VALIDATION.md` | What is still unknown |
| `UPDATED-BOM.csv`, `schematic-v2.1-candidate.pdf`, `renders/`, `source/`, `calc/`, `checks/` | Design files |

No Gerbers or assembly files exist for v2.1, on purpose.

- `PATH-RESISTANCE.md`: battery-to-boost path resistance by element; low-battery thresholds (load management only).
| `DISPLAY-OPTIONS.md` | Smaller OLED modules, budget per module, provisional recommendation |
| `proposals/PROPOSAL-OLED-938-J9-CASE.md` + cut-out drawing | Change set for the Adafruit #938 screen (J9 wiring, budget, case window). J9 silk/notes and case v3.3 applied |
| `M20-R2-OPEN-ANALYSIS.md` | Battery-sense R2-open analysis: range check catches opens; drift is the residual |
| `P1B-OV-OPTIONS.md` | Single-fault over-voltage options on 5V compared (analysis only; requirement P1b still NOT MET; now a mandatory v2.2 requirement) |
| **`AQS-STATUS-AND-REQUIREMENTS.md`** | **Start here:** where the board stands, the must-fix list for the next board, and what is still unknown |
| `POWER-DIRECTIONS-COMPARISON.md` | Three ways forward for power (store-bought power bank or adapter, a custom v2.2, or waiting for manufacturer answers), compared |
| `P6-CHARGE-TEMPERATURE.md` | Why the charger does not stop charging when the battery is too hot or cold, and the options to fix it on the next board |
| `V2.2-REQUIREMENTS.md` | Must-fix items for the next board revision |
| `P1B-TPS610333-FB-OVP.md` | What the boost chip's datasheet does and does not say about a broken FB connection and over-voltage timing; credible faults; open questions for TI |
