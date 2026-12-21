# Which of my USB-C chargers can I use? (plain checklist)

This is for **later**, when a board exists. The v3.0 board is an exploration design. It has not been built, and nothing should be plugged into it yet.

## Part 1: what you can check yourself on the charger's label

Look at the small print on the charger.

| # | Check | Good | Not good |
|---|---|---|---|
| A4 | The label lists a **5V** output | "5V⎓3A" or "5V⎓2A" or more | 5V output under 1.5 A, or no 5V line at all |
| A4+ | Current at 5V | **2 A or more** preferred; at least 1.5 A | Under 1.5 A |
| A8 | Safety mark | UL / ETL / CSA (US), or CE + UKCA with a brand name you recognise | No mark, no brand, or an unknown brand |
| — | Brand | A known brand (Apple, Anker, Samsung, Google, etc.) | Unbranded or no-name |
| — | Condition | No cracks, no burn marks, cable plug not loose | Any damage: don't use it |
| A10 | Port | A USB-C port (the board's input is USB-C) | Using a USB-A-to-C cable is OK only if the label shows 5V on that port |

## Part 2: things the charger makers do NOT publish (stay UNKNOWN)

These cannot be checked from the label. They are **not** marked as passed.

| # | What it is | Status |
|---|---|---|
| A1 | Highest voltage the charger ever puts out at 5V (needs ≤ 5.25 V) | UNKNOWN for every brand checked (Apple publishes none of these) |
| A2 | Lowest voltage under load (our board needs **5.0 V at 0.8 A**) | UNKNOWN. Our calculation **fails** at the USB minimum (4.75 V), is only just OK at 4.9 V (+1 mV, not counted as a pass), and passes at 5.0 V |
| A3 | Spikes when plugging in or when the load changes | UNKNOWN |
| A6 | At what current it shuts off on a short circuit | UNKNOWN |
| A7 | Whether, and at what voltage, it protects against its own over-voltage | UNKNOWN |

## Part 3: rules

- Use **one** of your branded USB-C chargers with a short cable from a known brand.

## Part 4: which cable (nothing needs ordering yet)

| Good | Avoid |
|---|---|
| USB-C to USB-C, known brand | No-name cables |
| **0.5 m is best**, 1 m at most | Anything longer than 1 m |
| Rated **3 A** (often printed as "60 W") | Thin "charge-only" or 0.5 A cables |
| Thicker cable (20–24 AWG power wires if stated) | Coiled or very thin cables |

Why: the cable's resistance is part of the voltage budget. A short, thick cable is one of the few things that helps when the charger is at the low end.
- **Never** plug a computer into the XIAO's own USB-C while the board is powered and the **JP1** jumper is fitted. Remove JP1 first, or take the XIAO out of its sockets.
- A "fast charger" (PD) is OK: our board asks only for plain 5 V and has no way to ask for more. "Quick Charge" needs the data pins, which our input does not have.
- None of this makes the board approved or safe to power. It only narrows down which charger is the best candidate.
