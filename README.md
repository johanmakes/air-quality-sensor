# Lynwood Air Quality Sensor

A low-cost, wall-mounted air quality monitor for homes and classrooms in Lynwood, California. It measures dust and smoke, gas and VOCs, temperature and humidity, estimates mold and mildew risk, and shows everything on its own touchscreen, so it works without Wi-Fi or an app.

A personal engineering project: custom PCB, 3D-printed case and firmware, designed around what people in my neighborhood said they need.

![Case v4.2 on the wall (render)](images/case-v4.2-on-wall.png)

> **Project status (December 15, 2026): about to order boards.**
> - The custom PCB is at **v3.0-rc8**, powered from a USB-C wall charger (no battery). It passes KiCad 10 ERC/DRC and JLCPCB's online DFM check, and it's the version I'm ordering, assembled by JLCPCB.
> - The firmware (**v0.1.4**) compiles and its logic tests pass on a PC. The case (**v4.2**) is designed in CAD.
> - **Nothing has been built, powered or tested yet.** Every number comes from datasheets, CAD or calculations, not measurements. No qualified engineer has reviewed the board.

---

## The problem

People in my neighborhood breathe air they can't see: traffic and freeway pollution, smoke, cooking fumes, and damp rooms where mold grows. Commercial air monitors that measure several of these at once cost well over $100, and most only show readings in a phone app.

**Problem statement (draft):** Lynwood families and classrooms have no affordable way to see when the air around them is unhealthy, so they can't act before it affects their breathing.

## What my neighbors said

In December 2026, 11 students and a teacher at my school in Lynwood were interviewed about the air where they live and study. What came up:

| What came up | How many | What it means for the design |
|---|---|---|
| It has to be **affordable** | 4 of 12 | Target parts budget of about $70-80 per device (the first prototype costs more, see below) |
| An **early warning** before bad air causes coughing or breathing trouble | Several, including the main user | Live readings with color-coded levels on the screen and a buzzer alarm |
| Keeping a **pet bird** safe (birds are very sensitive to fumes) | 1 | Gas/VOC sensing and an alarm |
| Detecting **mold and mildew** in a damp room | The teacher | Humidity + temperature tracking and a mold-risk estimate |

**The main user** is a student who coughs when the air is bad. Their need (an early warning at home) covers the most of what came up in the interviews. A longer, dated follow-up interview with them is planned.

*Names of the people interviewed are kept out of this public repository on purpose.*

## What it does

- **Particles (PM1.0 / PM2.5 / PM10):** dust, smoke, pollen (PMS5003 laser sensor), with a US AQI (EPA 2024 table) and a smoke-spike alarm
- **Gas:** carbon monoxide, propane, methane, alcohol and other reducing gases, compared with the room's learned clean-air level (MiCS5524 metal-oxide sensor; no ppm, can't tell the gases apart)
- **VOCs, air quality index (IAQ 0-500), estimated CO2, temperature, humidity, pressure** (BME688 with Bosch BSEC2)
- **Mold and mildew risk:** LOW / WATCH / HIGH from how many of the last 24 hours were damp. An *estimate*, not a spore count
- **3.5 in touchscreen** with Home / Details / Mold / Settings tabs. **No physical buttons**
- **Buzzer alarm** for BAD / DANGER air. Tap to mute for an hour; a red ALARM banner stays on screen while muted. Test alarm button in Settings
- **Wi-Fi without the internet:** the sensor makes its own hotspot. On first boot the screen shows a **login QR code**; scanning it joins the phone and opens the sensor's web page (live readings, 24 h graph, CSV download, PIN-protected settings). It can also join home Wi-Fi
- **Updates over Wi-Fi** (OTA)
- **USB-C powered** from a phone charger; wall-mounted on two keyholes
- It's an educational monitor, **not** a certified smoke or CO alarm

## How it's built

| Part | Choice | Why |
|---|---|---|
| Microcontroller | Seeed **XIAO ESP32-S3** | Tiny, Wi-Fi + Bluetooth, plugs into a socket |
| Particle sensor | **PMS5003** | Accurate for the price |
| Gas sensor | Adafruit **MiCS5524** (#3199) | Lower power than MQ-series sensors; heater can be switched off |
| Environment sensor | **BME688** breakout | Temperature, humidity, pressure and VOC in one; mounted at its own intake vent |
| Screen | **Waveshare 3.5 in capacitive touch LCD** (ST7796S + FT6336U) | Covers most of the front, readable across a room, replaces buttons |
| Power | **USB-C wall charger** → TI **TPS259470A** eFuse (under/over-voltage cut-off, ~2 A limit) → TI **LM66100** ideal diode → XIAO | No lithium battery to make safe; chargers people already own |
| Board | Custom 2-layer PCB, 90 × 70 mm (KiCad 10), assembled by JLCPCB | Everything plugs into one board, almost no hand soldering |
| Case | 3D-printed, 98.8 × 76.8 × 59.9 mm (CadQuery, opens in Onshape) | Wall-mounted, lots of vents |
| Firmware | C++ (Arduino core on PlatformIO), LovyanGFX, Bosch BSEC2 | See [firmware/v0.1.4](firmware/v0.1.4/README.md) |

Details: [docs/hardware.md](docs/hardware.md) · [docs/case.md](docs/case.md) · [docs/design-history.md](docs/design-history.md) · [docs/what-went-wrong.md](docs/what-went-wrong.md)

| Case v4.2, exploded (render) |
|---|
| ![Exploded case](images/case-v4.2-exploded.png) |

## PCB status

The current board is **v3.0-rc8** ([hardware/pcb/v3.0-rc8](hardware/pcb/v3.0-rc8/README.md)). It replaced the battery-powered v1.4 and v2.1 designs, which I retired after the reviews kept finding safety problems I couldn't close with a guaranteed datasheet number (over-voltage if one solder joint fails, no battery temperature check). Powering from USB-C removed the whole lithium side.

- KiCad 10: ERC 1 intended item, DRC 0 errors. JLCPCB DFM: 0 danger. Assembly preview: every part on its pads.
- JLCPCB quote: 5 assembled boards for about $105 before shipping.
- **Known open risks** (listed in the board README): the board doesn't read the charger's USB-C current advertisement, a weak charger or long cable can sag the 5 V rail, there's no backup fuse, and plugging a computer into the XIAO needs jumper JP1 removed first.
- **First test when the boards arrive:** unpowered checks, then power with a USB-C meter in line and confirm 5 V stays at 4.9 V or more under load ([bring-up plan](firmware/v0.1.4/docs/BRING-UP-TEST.md)).

How every version got here: [docs/design-history.md](docs/design-history.md) · what went wrong in each one: [docs/what-went-wrong.md](docs/what-went-wrong.md)

## Repository layout

```
README.md                  this page
docs/
  hardware.md              electronics overview (current board + the retired v1.4)
  case.md                  3D-printed case: versions, printing, assembly
  design-history.md        every PCB, case and firmware version, why it changed, and links to each folder
  user-research.md         interview summary and design requirements
  design-review-v1.4.md    design review of the retired v1.4 board
  what-went-wrong.md       every problem found so far, why it happened, how it was fixed
hardware/
  pcb/v3.0-rc8/            CURRENT board: KiCad 10 project, Gerbers, JLC BOM/CPL, checks, wiring guide
  pcb/v3.0-rc1 ... rc7/     earlier USB-C boards, step by step
  pcb/proposals/           the v2.0 power redesign and the USB-C power study
  pcb/v2.1-candidate/      retired battery design (kept for history)
  pcb/v1.0 ... v1.4/       retired battery designs (kept for history)
  case/v4.2/               CURRENT case: STEP (Onshape), STL (printing), CadQuery source, renders
  case/v4.0, v4.1/         earlier cases for the USB-C board
  case/v1 ... v3.3/        older cases for the battery board
firmware/
  v0.1.4/                  CURRENT: PlatformIO project, prebuilt .bin files, flashing guide, bring-up test, flowchart
  v0.1.0 ... v0.1.5/       every other firmware version (see docs/design-history.md)
images/                    pictures used in this README
```

## Build plan and timeline

| Date | Milestone |
|---|---|
| Dec 2026 | Interviews, sensors chosen; PCB v1 → v3.0-rc8, case v1 → v4.2, firmware v0.1.2 |
| Dec 2026 | Order rc8 boards (JLCPCB assembly) and the modules |
| Jan 2027 | First working prototype: bring-up test, measure the 5 V rail, test-print the case |
| Feb 2027 | Fix what the first boards show (a regulated 5 V stage only if the supply proves to be a problem); tune firmware thresholds |
| Spring 2027 | Field testing in homes and classrooms, data and write-up |

**Cost:** the parts target was $70-80 per device. With an assembled custom board and the bigger touchscreen, the first prototype costs more: roughly $155-200 per device in total.

## Roadmap

- [x] Neighborhood interviews and main user
- [x] Sensor selection
- [x] Custom PCB design (v1 → v1.4 → v2.1 → v3.0-rc8) with design reviews
- [x] Switch from battery to USB-C power
- [x] 3D-printed case design (v1 → v4.2)
- [x] Firmware: sensors, touchscreen, alarm, mold-risk estimate, login QR + web page, OTA updates
- [x] Firmware flowchart and commented code
- [ ] Order rc8 boards and modules
- [ ] Bring-up test and 5 V measurements
- [ ] Print and fit the case
- [ ] Tune screen, touch and gas thresholds on real hardware
- [ ] Test against a reference monitor; user testing with the main user
- [ ] Write-up with test results and graphs

## Credits

- Designed by Johan ([@johanmakes](https://github.com/johanmakes))
- I used AI tools as a guide while building this: to explain concepts, compare parts, help generate and check design files, and review my designs. I made the design decisions and am responsible for the result
- Thanks to the students and teacher in Lynwood who shared what they need

## License

Not chosen yet. Until a license is added, all rights are reserved by the author.
