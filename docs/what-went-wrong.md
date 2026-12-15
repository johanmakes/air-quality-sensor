# What went wrong (and why)

This is a running log of every problem I found, why it happened and what I changed. It gets updated every time the design changes. Nothing has been built yet, so every problem here was caught on paper, in reviews of the design files, before it could cost a board or damage a part.

**How to read each entry:**
- **Problem:** what was wrong.
- **Why it happened:** the root cause.
- **Fix:** what I changed, and in which version.
- **Lesson:** what I'd do differently from the start.

---

## PCB v1 (first carrier board)

### The slide power switch was too weak
- **Problem:** the on-board slide switch (SW1) was rated 0.3 A, but the device draws about 0.43 A on average, with higher peaks.
- **Why it happened:** I picked a small switch to fit the board before adding up the current. The PMS5003 fan, the MiCS-5524 heater and the boost converter's losses add up fast.
- **Fix:** v1.1 removed SW1. A panel rocker on J3 (NKK CWT12AAS1, 4 A at 30 V DC) is now the only power switch.
- **Lesson:** add up every load's current before choosing any part in the power path.

### The battery would last hours, not days
- **Problem:** the first plan said "about 3 days" of battery. The calculation says about 7 hours running continuously (3000 mAh pack).
- **Why it happened:** the estimate assumed the sensors would sleep most of the time. The particle sensor fan and the gas sensor heater are the big loads.
- **Fix:** docs corrected. The firmware will need to sleep the PMS5003 and switch off the MiCS heater between readings. Real battery life still has to be measured.
- **Lesson:** do a power budget with real datasheet currents before promising a battery life.

### The gas sensor heater was on at power-up
- **Problem:** the MiCS-5524 heater turns **off** when its enable pin is high, so with nothing driving it, the heater ran at boot and in sleep.
- **Why it happened:** the enable logic is the opposite of what I expected, and the pin needs 5 V logic while the ESP32 runs at 3.3 V.
- **Fix:** a pull-up keeps the heater off by default, and a 74AHCT125 buffer level-shifts the control signal.
- **Lesson:** read the breakout board's schematic, not just the sensor's datasheet.

### Other v1 issues
- A solder jumper pair (JP1/JP2) put 3.3 V and GND only 0.3 mm apart. Removed in v1.1; the OLED is wired by name instead.
- The 1N5817 diode I chose was discontinued by one maker. Switched to the onsemi 1N5817G.
- The two big capacitors stood 11 mm tall and would hit the screen. They are now laid flat.

## PCB v1.1 (added protection)

### A reversed battery plus USB could cook the board
- **Problem:** v1.1 added two MOSFETs (Q2, Q5) to block a reversed battery. But with a reversed, partly discharged battery (2.4–3.1 V) **and** USB plugged in, both could turn half on, passing about 1 A and turning about 7 W into heat.
- **Why it happened:** I checked the "battery reversed" case and the "USB plugged in" case separately, not together. The worst case needed the lowest guaranteed MOSFET threshold voltages.
- **Fix:** v1.2 added Q6 with R24/R25 as an interlock that holds Q2 off when the battery is reversed.
- **Lesson:** test fault cases in combination, and use the datasheet's minimum and maximum values, not the typical ones.

### The over-voltage cut-off fails "on"
- **Problem:** if a resistor in the cut-off circuit fails, the circuit fails toward ON. It stops protecting instead of cutting power.
- **Why it happened:** the circuit is designed to be on by default, so most failures leave it on.
- **Fix:** v1.4 added a second, independent over-voltage stop inside the new boost chip. See below for why that still isn't enough.

## PCB v1.2

### The boost module could run away
- **Problem:** the MT3608 boost module has a small trimmer. If the trimmer fails open, the output voltage can climb with no real limit, possibly past the 40 V rating of the cut-off MOSFET.
- **Why it happened:** cheap modules have no output over-voltage protection, and the trimmer is a weak point.
- **Fix:** v1.3 tried to clamp it (below). v1.4 replaced the module entirely.

### Smaller v1.2 issues
- Swapping the battery + and − wires at the charger pads (J2) is not protected by anything on the board.
- A sustained 1.5 A load would overheat the reverse-protection MOSFET, because the copper around it is too small to spread the heat.

## PCB v1.3 (fuse + clamp)

### The clamp diode was the wrong kind of part
- **Problem:** v1.3 added a P6KE7.5A TVS diode to clamp the boost output and a 2 A fuse to blow if it conducted. A second review showed the TVS would have to absorb 3–14 W continuously, but it can only shed about 2 W on this board.
- **Why it happened:** a TVS diode is made to absorb short spikes, not a steady fault. I used a pulse part as a DC clamp.
- **Also wrong:** I wrote that the fuse would open in ≤ 4 ms. The real fault current (2–11 A) doesn't support that, and the fuse's behaviour between 2 and 4 A isn't guaranteed. That claim was withdrawn.
- **Fix:** v1.4 removed the TVS and the MT3608. Protection now comes from parts with datasheet guarantees.
- **Lesson:** check a protection part's continuous power rating, not just its voltage. Don't stack protection onto a module that has none. Replace the module.

## PCB v1.4 (TI boost chip, Adafruit charger and battery)

v1.4 swapped the generic modules for parts with real datasheets: a TI TPS61023 boost on the board, the Adafruit #4755 charger and the Adafruit #2011 protected battery. The review still put it on **engineering hold**. Details are in [design-review-v1.4.md](design-review-v1.4.md).

### The boost layout doesn't match TI's reference
- **Problem:** the inductor sits beside the chip, so the output-capacitor current returns through vias. TI's layout keeps it on the top layer.
- **Why it happened:** I placed parts where they fit before checking TI's layout figure.
- **Fix (planned):** re-place L1, C10 and C11 to copy TI's layout.
- **Lesson:** for any switching regulator, start the layout from the datasheet's layout example.

### No part promises how fast it reacts
- **Problem:** none of the over-voltage parts gives a maximum response time, so a worst-case spike (modelled at 5.4–6.1 V) can't be proven to stay under the LED's 5.5 V limit.
- **Why it happened:** a datasheet "typical" value isn't a guarantee, and I needed a guarantee.
- **Fix (planned for v1.4, later dropped):** an eFuse with over-voltage lockout and extra output capacitance. In v2.1 I checked nine options, including eFuses; none guarantees its reaction time at 5 V, so this is now a must-fix for v2.2 (see the status page).

### The battery's own protection is a mystery
- **Problem:** the exact trip settings of the pack's protection chip aren't published, and the board has no defined way to recharge a pack whose protection has tripped.
- **Fix (planned):** recover a tripped pack with a standalone charger, and have the firmware shut down at 3.3 V or above. Find or measure the real settings.

## PCB v2.0 plan → v2.1 candidate (retired, never built)

v2.1 is an engineering candidate, not a finished board. Details are in [hardware/pcb/v2.1-candidate](../hardware/pcb/v2.1-candidate/README.md).

### The LDO plan (v2.0) didn't guarantee what I said it did
- **Problem:** v2.0 put an LP38692 5.0 V regulator after a 5.3 V boost. The idea was that it would keep 5V at or below 5.25 V even if the boost failed.
- **Why it happened:** the regulator's ±5 % accuracy only applies when its input is at least 1 V above its output, which means 6 V. My boost only gave it 5.1–5.4 V, so the guarantee never applied. I also estimated its voltage drop by drawing a straight line between two datasheet points. That isn't a bound, and a careful estimate drops 5V to 4.48 V, below what the dust sensor needs.
- **Fix:** dropped the LDO. Used a fixed 5 V boost chip (TI TPS610333) whose output is guaranteed at 4.93–5.07 V and whose current limit has a maximum.
- **Lesson:** read the test conditions printed next to every spec. A spec only counts if my circuit meets its conditions.

### The plan never matched the CAD files
- **Problem:** the v2.0 documents described a design that was never drawn. The KiCad files were still v1.4.
- **Fix:** v2.1 changes are in the schematic and PCB, checked by DRC and by a script that compares the schematic with the PCB pin by pin.
- **Lesson:** a design isn't changed until the design files are changed.

### I guessed the screen's current
- **Problem:** I assumed the OLED draws 20–60 mA. A comparable 2.42 in module is documented at about 196 mA with every pixel on. That pushes the worst-case peak to the limit of the boost chip, the battery (2 A) and the fuse when the battery is low.
- **Fix (planned):** pick a screen module with a published current, and keep the lit area small.
- **Lesson:** every load in a power budget needs a source. A guess should be labelled as a guess and checked first.

### I used the wrong voltage for the boost chip's input
- **Problem:** I worked out how much current the boost chip can deliver using the battery's own voltage. But the chip sees the battery voltage minus the drop across the battery's protection, the charger, the wires, the fuse and the switch (about 0.24 Ω). At 1.7–2.1 A that drop is 0.4–0.5 V.
- **Fix:** recalculated. The headroom at a low battery fell from +20 % to +3 %. With the screen fully lit, the boost can't keep up below about 3.4 V on the battery, so the 5 V rail would sag.
- **Lesson:** use the voltage at the chip's own pin, under load. The next version has to cut the peak load or the path resistance, or use a stronger boost.

### My guess for the battery wiring resistance was too optimistic
- **Problem:** I used 0.237 Ω for everything between the battery cell and the boost chip. When I listed every part of that path (battery protection switches, connectors, wires, the charger chip's battery switch, the fuse, the power switch and the board copper), the total came out at 0.235 Ω at best, about 0.30 Ω typical and 0.53 Ω worst case.
- **Why:** Most of the original number was a guess, and I had not counted every connector contact or the ground return. The charger chip's datasheet allows up to 100 mV drop at 1 A in its battery switch (0.1 Ω), which is twice what I guessed.
- **Fix:** No board change. A new page (`PATH-RESISTANCE.md`) lists each part with its source. With the worst-case wiring, the firmware has to stop the big current bursts (Wi-Fi, buzzer, LED, fan start) once the battery reads below about 3.6 V at light load, not 3.4 V. The screen must never be fully lit.
- **Lesson:** Add up a power path part by part, ground return included, and treat any piece without a datasheet number as an unknown range, not one number.

### The battery reading isn't the battery voltage
- **Problem:** my low-battery limit assumed the board's battery reading equals the battery's own voltage. It doesn't. The reading is taken after the wiring drop, so it reads lower while the sensors run. And the ESP32-S3's ADC is only promised to ±50 mV at the range this needs, which is about ±0.1 V on the battery once the divider halves it. With the resistor tolerances and things nobody specifies (temperature, Wi-Fi noise), the error could reach about ±0.2 V.
- **Why:** I had treated the measurement as exact and never checked the ADC's accuracy in Espressif's documents. The 5 ms filter on the input also hides short Wi-Fi bursts, so a "check during the peak" rule doesn't see them.
- **Fix:** no board change. The firmware checks *before* turning on a big load, using a reading taken while only the sensors run. The limit is 3.6 V, or 3.7 V if the load during the reading is unknown. I also wrote down that if the lower divider resistor breaks, the reading goes high and nothing notices.
- **Lesson:** a measurement needs its own error budget, and what a sensor is told to watch can matter as much as the number.

### The big screen uses more power than everything else in a burst
- **Problem:** the 2.42 inch OLED draws about 196 mA with every pixel lit (Waveshare's own figure). That is more than the Wi-Fi radio's average and forced a rule that the screen must never be mostly lit. Also, if the lower battery-sense resistor ever breaks, the battery reading goes high and the low-battery check never trips.
- **Why:** I picked the screen for size before I checked its current, and I only checked the battery-sense circuit for the normal case, not for a broken part.
- **Fix:** nothing changed on the board yet. I compared smaller screens with published currents: a 1.3 inch module is about 29 mA fully lit, which would remove the worst-case load completely. The broken-resistor case is written down as an open risk, with two ways to add a second, independent battery reading.
- **Lesson:** check a part's worst-case current before choosing it for looks, and ask "what does this read if a part breaks?" for every sensor.

### The smaller screen's power supply is just under its chip's minimum
- **Problem:** I switched to the Adafruit 1.3 inch screen to cut the power use. Its controller's datasheet wants at least 3.3 V on the pin that powers its internal voltage booster. The module's own regulator feeds that pin about 3.26–3.29 V from my 3.3 V rail, and only 3.25–3.35 V even from 5 V.
- **Why:** the module ties the booster's supply to its regulator output, and the regulator is only ±1.5 % accurate. Adafruit sells it for 3 V systems, but that isn't the same as the chip's datasheet guaranteeing it.
- **Fix:** I changed only the labels next to the screen connector (now "GND VIN SCL SDA nc nc nc": four wires) and the case window (case v3.3). The board's copper is unchanged. The voltage issue is written down as "not verified, display may be dim or not work". It is not a safety problem.
- **Lesson:** "works with 3 V" on a product page isn't a spec. Check the chip's datasheet minimum against what the module really supplies.

### The schematic notes still described the old board
- **Problem:** after the power changes, the schematic's text notes still said "leave the charger's battery socket empty". That is the opposite of the new design.
- **Fix:** regenerated the notes and title block for v2.1.
- **Lesson:** after a change, search every file (notes, silkscreen, BOM) for the old design's words.

### Still not solved
- If the boost chip's feedback pin loses its connection, 5V could reach about 6 V. Two parts are rated 5.5 V. No protection part guarantees a fast enough reaction at 5 V, so this stays open.
  - **Why it is still open (Dec 9):** I compared nine ways to stop it (over-voltage switches, crowbar, LDO, a different boost chip, shutting the boost off). Every datasheet gives the reaction time only as a typical value or at a different voltage, so none of them is guaranteed fast enough here. See `hardware/pcb/v2.1-candidate/P1B-OV-OPTIONS.md`.
  - **Lesson:** a protection part is only proven when its datasheet guarantees the timing at your voltage. "Typical 1 µs" is not a guarantee.
  - **Decision (Dec 9):** this is now a must-fix for the next board (v2.2). I am not treating it as an acceptable risk for a prototype, and the board is not to be powered.
  - **What the boost chip's datasheet says:** the feedback pin must be tied to the input for 5 V. It does not say what happens if that joint breaks, or if solder bridges it to the ground pin next to it. My trace runs under the chip between two ground pads, about 0.2 mm away. A next-board idea is to route it outward instead.

### Screen header labelled "nc" on pins that are connected
- **Problem:** the silkscreen said "nc" on J9 pins 5–7, but those pins are wired (screen reset and ground).
- **Why:** I meant "no wire to the screen", but "nc" normally means "not connected".
- **Fix:** changed the three labels to "--". Text only; the copper did not change.
- **Lesson:** use labels that mean the same thing to everyone who reads the board.
- The charger module doesn't check battery temperature, and its safety timers are off.
  - **Why (Dec 9):** the charger chip can watch a thermistor, but the module wires that input to a plain 10k resistor, which tells the chip "temperature is always fine". My battery has only two wires and no thermistor, and I won't open it.
  - **Why a simple fix doesn't work:** with a normal 10k thermistor the chip stops charging somewhere between about 47 and 55 °C, but the battery is only rated for charging up to 45 °C. Doing it in firmware doesn't help either, because the battery still charges from USB when the board is switched off.
  - **Lesson:** "has a thermistor input" doesn't mean "is protected". Check what it's wired to and whether its limits match the battery's. Details: `hardware/pcb/v2.1-candidate/P6-CHARGE-TEMPERATURE.md`.
- The boost chip's feedback link runs under the chip between two ground pads, so a solder bridge there is possible. The next board must route it outward (listed in `V2.2-REQUIREMENTS.md`).
- I removed the board's reverse-battery protection. The battery is keyed and should stay inside the case, but that isn't a protection circuit.

### Why I'm moving to a store-bought power bank (Dec 9)
- **Problem:** after many paper reviews, my own battery, charger and boost section still had four must-fix problems (over-voltage if one joint fails, battery reading backup, boost layout, charging temperature) and no part that closes the first one with a guaranteed spec.
- **Why:** building a safe lithium power system means proving every fault case, and the parts I can get don't publish the numbers needed.
- **Fix (proposal only):** power the board from a certified USB power bank through a USB-C input on my board, and remove the battery, charger and boost. See `hardware/pcb/proposals/usb-power/`. Nothing has been redesigned yet.
- **New things to check:** the bank must hold its voltage under load (my calculation shows the 5 V can sag below 4.5 V with a long cable), must not switch off at low current, and the cable needs strain relief.
- **Lesson:** sometimes the safest design is to use a finished, certified product for the risky part.

### USB power plan, rev 4 (Dec 9)
- **Problem:** I planned to feed the board through its own USB-C input, but the XIAO's 5V pin is wired straight to its USB-C power line. With a computer plugged into the XIAO, the bank could push current back into the computer.
- **Why:** I assumed the 5V pin sat behind a diode. The XIAO schematic shows it does not.
- **Fix (proposal only):** the bank now plugs into the XIAO's own USB-C, and my board takes 5 V from the XIAO's 5V pin through a soft-start switch. I wrote a bank checklist (documented max 5.25 V, overshoot data, current, protections, certification) and limited the capacitance ahead of the switch.
- **Still open:** nobody publishes a current rating for the XIAO's USB-C connector; the load switch has no current limit, so the fuse choice matters more; the surge diode I picked clamps above what the parts can take, so it is only an energy absorber, not over-voltage protection; and a thin 1 m cable still drops the 5 V below 4.5 V. Dimming the LED in software barely helps (about 0.04 V).
- **Lesson:** check the module's real schematic before designing around a pin, and don't count a part as "protection" unless its clamp is below what it protects.

### USB power plan, rev 5 (Dec 9)
- **Problem:** my checklist for a "good" power bank asks for things no power bank maker publishes: voltage tolerance, overshoot, and the current and voltage at which its protection trips.
- **Why:** consumer power banks are sold on capacity and port wattage. Their spec sheets just say "over-voltage protection: yes" with no numbers.
- **Also found:** with a 1 m, 24 AWG cable, my 5 V rail can drop below 4.5 V if the source only gives the USB minimum (4.75 V). Plugging in a cable can also make the voltage ring well above 6 V in my model. The surge diode and the soft-start switch don't stop either problem, and a fuse is far too slow to protect the switch.
- **Fix (proposal only):** I wrote down three options: keep the bank and add a protection chip on my board, use a wall adapter that has a real datasheet, or accept the risk. I haven't chosen yet.
- **Lesson:** before relying on a bought product for safety, check whether its maker actually publishes the numbers you need.

## PCB v3.0: USB-C power, rc1 → rc8 (Dec 9-14)

### The power bank plan didn't survive contact with real power banks
- **Problem:** I planned to run the sensor from a power bank, but no power bank maker publishes the numbers my checklist needed (voltage tolerance, overshoot, where its protection trips).
- **Why:** power banks are sold on capacity, not on output specs.
- **Fix:** I already own several USB-C wall chargers, so the board got its own USB-C input (J1) and runs from a wall charger. The battery, charger module and boost converter are gone for good.
- **Lesson:** design around something you can actually buy and check, not an ideal part.

### A simple load switch couldn't protect the board
- **Problem:** the first USB-C version used a soft-start load switch (TPS22918). It has no current limit and no thermal shutdown, a fuse is far too slow to protect it, and my model showed the voltage ringing above its 6 V limit when a cable is plugged in.
- **Fix:** replaced it with a TI **TPS259470A eFuse**: 28 V-rated input, adjustable under/over-voltage cut-off, a ~2 A current limit and a slow turn-on. Added a 1 Ω + 4.7 µF snubber at the connector.
- **Lesson:** "soft-start" is not "protection". Check what a part does when things go wrong, not just when they go right.

### The XIAO's 5 V pin is wired straight to its USB-C
- **Problem:** with a computer plugged into the XIAO and the board powered, the two supplies are tied together.
- **Why:** the XIAO schematic shows no diode between its USB-C power and its 5V pin.
- **Fix:** a TI **LM66100 ideal diode** feeds the XIAO, plus a removable jumper (JP1) and a silkscreen warning: "Remove JP1 before using the XIAO USB". Firmware updates go over Wi-Fi so the USB port isn't needed.
- **Still open:** the ideal diode lets up to about 1 A flow the wrong way before it blocks, so the jumper rule is a procedure, not a circuit.

### I wired the particle sensor's data line straight into the XIAO
- **Problem:** I thought a 1k resistor protected the PMS5003's TX line, but that resistor was on the other wire (XIAO TX → PMS RX).
- **Fix:** added R27 (10k) on PMS TX → XIAO RX, so the sensor can't push much current into an unpowered XIAO.
- **Lesson:** trace every wire on the netlist instead of trusting what I remember drawing.

### The board house found problems my checks didn't
- **Problem:** JLCPCB's online DFM check flagged 25 red items on rc2: through-hole pads too close to SMD parts, silkscreen over via holes, and solder mask exposing a trace.
- **Fix:** rc3 moved JP3-JP8, C1 and R27 slightly and rerouted one 5 V trace; rc4 shortened silkscreen lines and moved a label. Red items went 25 → 10 → 0.
- **Lesson:** run the manufacturer's own check early, not just KiCad's DRC.

### The placement file put through-hole parts in the wrong place
- **Problem:** in JLC's assembly preview, the through-hole parts were offset and some chips were rotated.
- **Why:** KiCad uses pin 1 as the origin for through-hole footprints, while JLC uses the pad centre, and JLC's rotation for a few packages differs from KiCad's.
- **Fix:** an adjusted placement file (pad centres, U2/U6 rotated, the XIAO split into two socket rows). 45 of 45 placements now line up in the preview.
- **Lesson:** always look at the assembly preview part by part before paying.

### The display jumpers would have needed soldering
- **Problem:** I left the screen backlight and touch connections (JP6-JP8) as open solder jumpers because I didn't know the module's details yet. That would mean soldering on the finished board.
- **Fix:** I checked Waveshare's schematic and wiki (3.3 V backlight, touch on the shared I2C bus) and closed them in copper (rc5).
- **Lesson:** decide early whether you can solder; it changes the design.

### The particle sensor's reset pin was floating
- **Problem:** the PMS5003 RESET pin was left unconnected.
- **Why:** Plantower's datasheet (Fig. 3) shows RESET pulled up; floating, it could reset the sensor at random.
- **Fix:** R28 10k from RESET to 3.3 V (rc6).

### No surge or ESD protection on the USB-C input
- **Problem:** the TVS and ESD parts were placeholders that were never chosen.
- **Fix:** fitted D3 (SMAJ6.0CA TVS on VBUS) and D4 (PESD5V0S2BT on the CC lines) in rc7.
- **Still open:** the TVS only starts conducting around 6.7 V and clamps at about 10 V, so it absorbs spikes but doesn't hold the voltage below the parts' 6 V rating. A charger stuck above about 6.7 V could make it fail.

### The eFuse had no capacitor at its input
- **Problem:** the only input capacitor (C15) was 18.6 mm away, next to the connector.
- **Why:** TI's datasheet (section 8.4.1) recommends at least 0.1 µF placed right at the IN and GND pins in every application. I found it during a trace-by-trace layout review.
- **Fix:** C20 100 nF right next to the eFuse (rc8). The first via I placed sat under a silkscreen label, so I moved it.
- **Lesson:** read the layout section of every power chip's datasheet, not just the electrical tables.

### Still not solved on rc8
- The board doesn't read how much current the USB-C charger offers (no spare pin for it), and its peak draw is above the 0.5 A USB default. I use USB-C chargers and C-to-C cables only.
- A weak charger plus a long cable can drop 5 V below what the PMS5003 needs. If that happens on the real board: shorter 3 A cable, then a different charger, and only then a regulated 5 V stage in a later revision.
- There's no backup fuse; the eFuse is the only over-current protection.
- Nobody qualified has reviewed the board. It is what I'm ordering, not something I've proven.

## Firmware v0.1.0 → v0.1.2 (Dec 14)

### Muting the alarm hid the alarm
- **Problem:** in v0.1.0, muting turned off the sound and the alarm display.
- **Fix:** mute now only silences the buzzer; a red ALARM banner stays on every page. Added a Test alarm button.

### A reboot in dirty air could hide a gas leak
- **Problem:** the gas sensor learns a "clean air" baseline after it starts. If it restarted in polluted air, it would learn the polluted air as normal.
- **Fix:** the baseline is saved to flash every 6 h, only while the air is clean, and checked for a sensible range before it's used.

### One stuck sensor could freeze everything
- **Fix:** a 50 ms I2C timeout and a 60 s watchdog.

### Still not solved
- None of it has run on real hardware. The screen colour order, touch direction and gas thresholds are guesses to tune when the boards arrive.

## Case

| Version | Problem | Why | Fix |
|---|---|---|---|
| v1 → v2 | Looked boxy; no way to hang it | First version was a fit test | Rounded shape, keyhole wall mount |
| v2 → v3 | Too thick on the wall | The screen position added depth | Moved the screen front-left beside them: 7 mm thinner (48 mm) |
| v3 → v3.1 | Slot for a switch that no longer existed | PCB v1.1 removed SW1 | Slot closed |
| v3.1 → v3.2 | Rocker switch hole the wrong size | Changed to the NKK switch, which needs a 19.2 × 6.8 mm cut-out and a thin panel | Resized the hole, thinned the wall to 1.6 mm |
| v3.2 (open) | Still has the bay for the old TP4056 charger | PCB v1.4 changed to the Adafruit #4755 charger and a smaller battery | Next case version |
| v3.3 → v4.0 | Built for the old 2.42 in OLED and a battery | The board changed to USB-C power and a 3.5 in touchscreen | New case around a 3.5 in window, USB-C opening at the bottom, no buttons or switch |
| v4.0 → v4.1 | A USB-C plug couldn't reach the connector; the screen sat 1 mm above the display wires | v4.0 was never checked against the real board model; the connector face sat 4.6 mm inside the wall | Fit check against the board's 3D model (0 clashes), full-depth pocket for the plug, screen raised to 21 mm, vent rows above and below the screen |
| v4.1 → v4.2 | Screen modelled as a 5 mm block; BME sensor in the wrong place; no spot for the Wi-Fi antenna | I hadn't read the display's size drawing; the BME breakout moved off the board; the XIAO S3 needs an external antenna | Real display sizes from Waveshare's drawing, screen held on 4 pads, BME688 mounted upright by a front intake, antenna holder on the back wall |

## Process problems

- **Some datasheet drawings were never checked by eye (v1.4, retired).** A few part footprints (Q2, Q3, Q5, SK6812, L1) still need a visual check against their drawings.
- **Nothing is tested.** All numbers are calculations or CAD checks. v1.4 and v2.1 are retired. rc8 is the board I'm ordering, but it still hasn't had a qualified person's review.
- **ERC never run in KiCad 8/9 (v1.x/v2.x):** solved. The v3.0 boards were checked in KiCad 10 (1 intended ERC item, 0 DRC errors).
- **Too many revisions in one day.** rc4 to rc8 all happened on Dec 14. Each one fixed something real, but next time I'd do the full layout and datasheet review *before* freezing a release candidate.
