# Lynwood Air Quality Sensor

A low-cost, battery-powered, wall-mounted air quality monitor for homes and classrooms in Lynwood, California. It measures dust and smoke, gas and VOCs, temperature and humidity, estimates mold and mildew risk, and shows everything on its own screen, so it works without Wi-Fi.

A personal engineering project: custom PCB, 3D-printed case and (coming) firmware, designed around what people in my neighborhood said they need.

![Case on the wall (render)](images/case-on-wall.png)

> **Project status (December 2026): design stage.**
> - The custom PCB (v1.4) and the 3D-printed case (v3.3) are designed in CAD.
> - **Nothing has been ordered, built, powered or tested yet.** Every number below comes from datasheets or calculations, not measurements.
> - The PCB is on an **engineering hold**: a design review found three issues to fix before ordering (see [PCB status](#pcb-status)).

---

## The problem

People in my neighborhood breathe air they can't see: traffic and freeway pollution, smoke, cooking fumes, and damp rooms where mold grows. Commercial air monitors that measure several of these at once cost well over $100, and most only show readings in a phone app.

**Problem statement (draft):** Lynwood families and classrooms have no affordable way to see when the air around them is unhealthy, so they can't act before it affects their breathing.

## What my neighbors said

In December 2026, 11 students and a teacher at my school in Lynwood were interviewed about the air where they live and study. What came up:

| What came up | How many | What it means for the design |
|---|---|---|
| It has to be **affordable** | 4 of 12 | Target parts budget of about $70-80 per device (the first prototype costs more, see below) |
| An **early warning** before bad air causes coughing or breathing trouble | Several, including the main user | Live readings, a color status light and a buzzer alarm |
| Keeping a **pet bird** safe (birds are very sensitive to fumes) | 1 | Gas/VOC sensing and an alarm |
| Detecting **mold and mildew** in a damp room | The teacher | Humidity + temperature tracking and a mold-risk estimate |

**The main user** is a student who coughs when the air is bad. Their need (an early warning at home) covers the most of what came up in the interviews. A longer, dated follow-up interview with them is planned.

*Names of the people interviewed are kept out of this public repository on purpose.*

## What it does

- **Particles (PM1.0 / PM2.5 / PM10):** dust, smoke, pollen (PMS5003 laser sensor)
- **Gas:** carbon monoxide, alcohol, VOCs and other reducing gases (MiCS-5524 metal-oxide sensor)
- **VOC / air quality index, temperature, humidity, pressure** (BME680)
- **Mold and mildew risk:** an *estimate*, not a spore count. Risk rises when humidity stays above about 70 % at 20-30 °C, especially with rising VOCs
- **2.42 in OLED screen** with live readings, no phone needed
- **Status light** (RGB LED) and **buzzer alarm**; the **MUTE** button silences it
- **One-time login QR code:** shown on first boot so the owner can join the device's own Wi-Fi hotspot and open its setup page. Holding MUTE for 10 s shows it again (planned firmware)
- **Battery powered** with USB-C charging, so it can go anywhere on a wall
- **Wall mount:** two keyhole slots, vents laid out so air comes in at the bottom and leaves at the top

## How it's built

| Part | Choice | Why |
|---|---|---|
| Microcontroller | Seeed **XIAO ESP32-S3** | Tiny, Wi-Fi + Bluetooth, low power |
| Particle sensor | **PMS5003** (generic) | Accurate for the price |
| Gas sensor | Adafruit **MiCS-5524** (#3199) | Lower power than MQ-series sensors; heater can be switched off |
| Environment sensor | Adafruit **BME680** (#3660) | Temperature, humidity, pressure and VOC in one |
| Screen | **2.42 in SSD1309 OLED**, 128 × 64, I2C | Big and readable from across a room |
| Battery | Adafruit **#2011** protected LiPo, 3.7 V 2000 mAh | Has its own protection circuit |
| Charger | Adafruit **#4755** USB-C charger (TI BQ24074) | Charges while running (load sharing). On this module the safety timers are disabled and the temperature input is tied to a fixed resistor, so temperature monitoring is disabled and charging-temperature protection is not provided |
| 5 V supply | TI **TPS61023** boost converter on the PCB, 4.85 V | Fixed output with built-in over-voltage stop |
| Board | Custom 2-layer PCB, 90 × 70 mm (KiCad) | Everything plugs into one board |
| Case | 3D-printed PLA/PETG, 98 × 78 × 48 mm | Designed in CadQuery, opens in Onshape |

Details: [docs/hardware.md](docs/hardware.md) · [docs/case.md](docs/case.md) · [docs/design-history.md](docs/design-history.md) · [docs/what-went-wrong.md](docs/what-went-wrong.md)

| PCB v1.4, top (render from Gerbers) | Case, exploded |
|---|---|
| ![PCB top](images/pcb-v1.4-top.png) | ![Exploded case](images/case-exploded.png) |

## PCB status

The newest design is the **v2.1 engineering candidate** ([hardware/pcb/v2.1-candidate](hardware/pcb/v2.1-candidate/README.md)): a fixed 5 V boost chip, and the battery moved onto the charger module. It is not approved and must not be built or powered. The current status and the must-fix list for the next board (v2.2) are in [AQS-STATUS-AND-REQUIREMENTS.md](hardware/pcb/v2.1-candidate/AQS-STATUS-AND-REQUIREMENTS.md). The last complete board package is **v1.4**. On paper: DRC has 0 errors, the schematic matches the PCB, the Gerbers match the board, and the 5 V rail calculates to 4.72-4.98 V.

**Must-fix before any v2.2 board (all still open):**

1. **Over-voltage on 5V:** if one solder joint on the boost chip fails, 5V may rise to about 6 V, above two parts' 5.5 V limit. No protection part guarantees its reaction time at 5 V.
2. **Battery reading backup:** a single failed resistor can make the battery reading wrong; an independent second measurement is needed.
3. **Boost chip layout:** the feedback link must not run under the chip between two ground pads.
4. **Charging temperature:** the charger does not check battery temperature; the next board needs hardware that stops charging outside 0–45 °C or when the sensor is broken.

Other open items: fuse sizing against peak current, the boost chip's current limit at low battery, two footprint re-checks, a real ERC in KiCad 8/9, and a JLCPCB preview.

**The v2.1 candidate is not approved to be built, powered or charged.** No qualified reviewer has checked it.

(v1.4 was put on an engineering hold on Dec 9 for its boost layout, over-voltage and battery-protection evidence; v2.1 replaced its power section.)

Full review: [docs/design-review-v1.4.md](docs/design-review-v1.4.md) · what went wrong in every version: [docs/what-went-wrong.md](docs/what-went-wrong.md) · verdict table: [hardware/pcb/v1.4/VERDICT-v1.4.md](hardware/pcb/v1.4/VERDICT-v1.4.md)

## Repository layout

```
README.md                  this page
docs/
  hardware.md              electronics, wiring, power path, pinout
  case.md                  3D-printed case: versions, printing, assembly
  design-history.md        every PCB and case version and why it changed
  user-research.md         interview summary and design requirements
  design-review-v1.4.md    latest design review: findings and fixes
  what-went-wrong.md       every problem found so far, why it happened, how it was fixed
hardware/
  pcb/v1.4/                schematic PDF, 3D model (STEP), BOM, Gerbers, JLC files, KiCad source
  pcb/v2.1-candidate/      engineering candidate: reworked power section, analysis, KiCad source (no Gerbers)
  case/v3.3/               current case (1.3 in screen); v3.2 kept
  case/v3.2/               STEP (for Onshape), STL (for printing), CadQuery source, renders
images/                    pictures used in this README
```

## Build plan and timeline

| Date | Milestone |
|---|---|
| Dec 2026 | Interviews done, sensors chosen, PCB v1 → v1.4 and case v1 → v3.3 designed |
| Before ordering | Fix the three review findings, ERC, professional review of the power circuit |
| Jan 2027 | First working prototype (breadboard version kept as a backup) |
| Feb 2027 | Second PCB revision if the first board needs fixes; firmware and testing |
| Spring 2027 | Field testing in homes and classrooms, data and write-up |

**Cost:** the parts target was $70-80 per device. The first prototype, with a custom PCB, rushed shipping and spare boards, is expected to cost about $115-135.

## Roadmap

- [x] Neighborhood interviews and main user
- [x] Sensor selection
- [x] Custom PCB design (v1 → v1.4) with design reviews
- [x] 3D-printed case design (v1 → v3.3)
- [x] Rework the power section (v2.1 candidate)
- [ ] Close the v2.1 open items (over-voltage single fault, screen current, charge temperature)
- [ ] Design v2.2 to meet the four must-fix requirements
- [ ] Update the case for the Adafruit #4755 charger
- [ ] Professional review, then order PCBs
- [ ] Firmware: sensor readings, screen, alarm, mold-risk estimate, login QR + setup page
- [ ] Firmware flowchart and fully commented code
- [ ] Test against a reference monitor; user testing with the main user
- [ ] Measure real battery life (current estimate: hours, not days)
- [ ] Write-up with test results and graphs

## Credits

- Designed by Johan ([@johanmakes](https://github.com/johanmakes))
- I used AI tools as a guide while building this: to explain concepts, compare parts, help generate and check design files, and review my designs. I made the design decisions and am responsible for the result
- Thanks to the students and teacher in Lynwood who shared what they need

## License

Not chosen yet. Until a license is added, all rights are reserved by the author.
