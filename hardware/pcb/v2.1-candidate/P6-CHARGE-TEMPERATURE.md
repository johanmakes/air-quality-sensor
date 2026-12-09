# P6: charge-temperature protection — analysis

**ENGINEERING CANDIDATE — NOT APPROVED FOR MANUFACTURING OR POWER-UP**

Analysis only. No CAD, BOM or firmware change. Labels: DS / MFR / CAD / CALC / ASSUME / UNKNOWN. Nothing here is TEST. **The battery pack must not be opened or modified**; nothing below proposes that.

**Requirement P6:** charging is inhibited by hardware outside the pack's charge temperature range. **Status: NOT MET.**

## 1. Sources

| Ref | Document | Used for |
|---|---|---|
| S7 | TI **SLUS810N** (BQ24072/3/4/5/9, rev N, Oct 2021), §7 Table 7-1, §8.5 "Battery-Pack NTC Monitor", §9.3.5.6, §9.3.6, §10.2.2.3 | TS thresholds, TS behaviour, TMR, CE |
| S8 | Adafruit `Adafruit-BQ24074-PCB`, `Adafruit_BQ24074.sch` (repo root, master; Eagle 9.6.2), read as XML net list on 9 Dec. The repo also has a `REV_B` folder (not read); which revision ships is UNKNOWN | #4755 TS/TMR/CE wiring |
| S9 | Adafruit learn guide "Adafruit BQ24074 Universal USB/DC/Solar Charger Breakout" (pinouts) | Exposed pins, THERM jumper text |
| S16 | PKCELL "Li-Polymer Battery Technology Specification" LP-803860 2000 mAh with PCM, doc QA.S.0228 Edit A, 2014-06-03 (Mouser copy) | Charge temperature |
| S34 | Adafruit product page 2011 (Lithium Ion Battery 3.7 V 2000 mAh) | Leads, thermistor |

## 1a. REV_B re-check

The repository was cloned (shallow, HEAD 844404b, 19 May 2021). **`REV_B` is an empty file (0 bytes, git blob e69de29…), not a folder of design files.** So the only design files are the root `Adafruit_BQ24074.sch` / `.brd`; the schematic is byte-identical to the one read earlier. The board file was also read: THERM net = BQ24074 pad 1 (TS), JP3.9, THERM jumper pad 2; N$9 = jumper pad 1 and R10 10 k; R10 pad 2 to GND; THERM jumper package `SOLDERJUMPER_CLOSEDWIRE` (closed by default); !CE = pad 4, JP3.7, R8 10 k to GND; BQ24074 pad 14 on GND. The board's revision text is the unfilled `>REV` attribute. **Whether a #4755 bought today matches these files is UNKNOWN** (no revision marking was read from a physical board; none exists).

## 2. Facts

### 2.1 #4755 TS implementation (MFR, Eagle net list)

| Net | Connections | Meaning |
|---|---|---|
| THERM | BQ24074 **TS** — THERM jumper pad 2 — header **JP3 pin 9** ("THERM" pin) | TS is exposed on the header |
| N$9 | THERM jumper pad 1 — **R10 10 kΩ** — GND | Default: jumper closed, so **TS = fixed 10 kΩ to GND** |
| GND | includes BQ24074 **TMR** | **TMR grounded → all safety timers disabled** (DS Table 7-1: "Connect TMR to VSS to disable all safety timers") |
| !CE | BQ24074 CE — **R8 10 kΩ to GND** — header JP3 pin 7 | Charging **enabled by default**; CE is exposed |
| BATT (JST) | pin 1 GND, pin 2 VLIPO | **2-pin** battery connector; no thermistor contact |

The guide (S9) says the same: THERM is an "optional external NTC thermistor input"; to use it, cut the THERM jumper and connect a 10 kΩ NTC "in the battery pack". The guide's wording "connects the thermistor input to ground" is read here as "to ground through R10 10 kΩ" (the net list shows R10 in series) — MFR text vs MFR CAD, CAD used.

### 2.2 Pack (#2011, PKCELL LP-803860)

- **2 leads, 2-pin JST-PH; no thermistor.** Adafruit: "Like most lipos, the batteries we sell do not have thermistors built-in" (MFR S34). The PKCELL drawing section lists only "+" and "−" (MFR S16). **Verified: no third wire.**
- The PKCELL drawing also lists "R5402N101KD". This is **ASSUME** to be the code of the PCM protection IC (Ricoh R5402N series family naming), **not** a thermistor; not verified from a Ricoh document.
- **Charge temperature 0–45 °C** (MFR S16, "Charge: 0~45 °C"). Discharge −20–60 °C. Quick charge 1C max; standard 0.2C.

### 2.3 BQ24074 TS (DS, SLUS810N §8.5, §9.3.6)

| Parameter | MIN | TYP | MAX | Condition |
|---|---|---|---|---|
| ITS (bias current) | 72 µA | 75 µA | 78 µA | VIN > UVLO and VIN > VBAT + VIN(DT) |
| VHOT | 270 mV | 300 mV | 330 mV | charging, VTS falling |
| VHYS(HOT) | — | 30 mV | — | |
| VCOLD | 2000 mV | 2100 mV | 2200 mV | charging, VTS rising |
| VHYS(COLD) | — | 300 mV | — | |
| tDGL(TS) | — | 50 ms | — | fault to charger disable |

- Outside the window, charging is **suspended** (timers hold), then resumes (DS §9.3.6). /CHG stays low.
- DS footnote: the nominal trip points correspond to **0 °C and 50 °C** with a 10 kΩ NTC (Vishay type 2). DS §9.3.6: the 103AT-2 allowed range is 0–50 °C. Extending the range uses Rs/Rp (Fig 9-9).
- For applications without TS monitoring, the DS says to connect **10 kΩ from TS to VSS** "to keep TS at a valid level so charging continues". TS disable (VDIS(TS)) exists only on BQ24072/73.
- No JEITA (no stepped current/voltage) is described.
- OUT behaviour during a TS fault: not stated (UNKNOWN).

## 3. What the fixed 10 kΩ does (CALC)

VTS = ITS × 10 kΩ = **0.71–0.79 V** (72 µA × 9.9 kΩ to 78 µA × 10.1 kΩ; resistor ±1 % ASSUME). This is always between VHOT max 0.33 V and VCOLD min 2.0 V. **TS is permanently "in range": the charger never suspends for temperature.** This is the DS-intended way to *disable* temperature monitoring, not a protection. With the timers also off (TMR grounded), the only charge-termination mechanisms are the BQ24074 voltage regulation/termination and the pack PCM over-charge cut-off (PCM thresholds UNKNOWN, M-7).

**Fixed 10 kΩ: temperature monitoring disabled; charging-temperature protection not provided. P6 NOT MET** (expected; confirmed).

## 4. Can an NTC on TS meet 0–45 °C? (CALC — PRELIMINARY)

**Preliminary:** these thermistor numbers use an ideal B-equation NTC, exclude NTC R25/B tolerance, self-heating, wiring and thermal coupling, and have not been reviewed. They show a direction, not a design value.

Plain 10 kΩ NTC on TS (no network), trip temperatures from the DS MIN/TYP/MAX:

| NTC B value | Hot trip (charge stops) | Cold trip |
|---|---|---|
| 3435 K | **46.7 / 50.8 / 55.2 °C** | 2.5 / 0.5 / −1.4 °C |
| 3950 K | **43.7 / 47.2 / 51.0 °C** | 5.2 / 3.5 / 1.8 °C |

(NTC R25 and B tolerances not included: they widen the spread.)

- With B 3435 the hot trip is above 45 °C even at its best case, and the cold trip can be below 0 °C.
- **Window argument:** to guarantee both "stopped by 45 °C" and "stopped below 0 °C" with all IC tolerances, the network resistance must satisfy R(0 °C) ≥ VCOLD,max/ITS,min = 30.6 kΩ and R(45 °C) ≤ VHOT,min/ITS,max = 3.46 kΩ, a ratio of **≥ 8.83**. A series or parallel resistor (Rs/Rp) only **compresses** the ratio. A 10 kΩ B3435 NTC gives 5.92. So the NTC itself would need **B ≥ about 4200 K** with zero margin before NTC tolerance. **Not shown to be achievable**; a candidate part would have to be found and its tolerances included (UNKNOWN).
- Even if the electrical window closed, the NTC would sit **outside** the pack (the pack has none and must not be opened). Thermal coupling, lag and gradient between the NTC and the cell are **UNKNOWN**; no datasheet bounds them.

## 5. Architectures that do not modify the pack (comparison only, none selected)

| # | Architecture | How | Strength | Weaknesses / unknowns | Meets P6 from DS? |
|---|---|---|---|---|---|
| T1 | **Board/pack-adjacent NTC on #4755 TS** | Cut the THERM jumper (MFR-documented), wire an NTC (taped to the pack outside, or on the PCB) to JP3.9 THERM | Hardware; uses the charger's own TS; no new IC | Window not closable with a common NTC (§4); thermal coupling UNKNOWN; adds a wire and a module modification (jumper cut on the #4755, not the pack); TS pin is not on our J2 today (J2 carries only GND/OUT) | **No** (not shown) |
| T2 | **Different charger with a TS input designed for a wider/JEITA window**, on the board or as a module | Replace the #4755 | Could give guaranteed thresholds matched to 0–45 °C | Large change; part not identified; the off-pack NTC coupling problem remains | **UNKNOWN** — no part read |
| T3 | **Firmware gates /CE** using the BME680 (case air) or another sensor | Drive #4755 CE (JP3.7) high to stop charging | Flexible thresholds | **Firmware is not protection** (binding rule P8). /CE defaults **low via R8 10 kΩ**, so whenever the XIAO is off (switch J3 off, brown-out, crash, boot) **charging continues**: USB charging happens with the board switched off. BME680 measures case air, not the cell. **No free GPIO** (M-20). CE is not on J2 | **No** |
| T4 | **Hardware comparator on an NTC driving /CE** (independent of firmware) | NTC + reference + comparator; output pulls CE high outside 0–45 °C | Thresholds set by our own parts (can be chosen with guaranteed specs) | Needs a supply that exists while charging with the switch off (e.g., from VBUS/OUT on the module side), a wire to CE, and its own failure analysis (fail-safe direction must be "charge off"); thermal coupling UNKNOWN | **Not yet** — design not done |
| T5 | **Charge only below a limited current** (e.g., 0.5 A jumper) | Lower self-heating | Reduces heat | Does not sense temperature | **No** (mitigation only) |

## 6. Blockers

1. No thermistor in the pack (MFR); the pack must not be modified, so any sensor is external and its coupling is UNKNOWN.
2. BQ24074 fixed window (DS) cannot be matched to 0–45 °C with a common NTC and guaranteed IC tolerances (CALC §4).
3. TS and CE are not wired to our board (J2 = nc, GND, OUT, GND); no free GPIO.
4. Charging runs whenever USB is present, including with the board switched off, so anything firmware-based is absent exactly when charging is unattended.
5. Timers are disabled on the module (TMR grounded); this is a separate open item (FAULT-ANALYSIS §7 #1) and is not fixed by any T-option.

## 7. Decision (9 Dec): option (a) taken

P6 is recorded as mandatory v2.2 requirement **V22-4**: hardware, firmware-independent charge-temperature protection that defaults to charge-OFF when the temperature is invalid or outside 0–45 °C. P6 stays **NOT MET**. No v2.2 CAD is started. With the fixed 10 kΩ on TS, **temperature monitoring is disabled; charging-temperature protection is not provided.**

### Options as offered before the decision

Choose one, after review:
- **(a)** Record **P6 as a mandatory v2.2 requirement** (V22-4) with "hardware, firmware-independent, fail-safe to charge-off" as the acceptance criterion, and continue with T4 (comparator on CE) and T2 (charger with suitable TS) as investigations only; or
- **(b)** Keep P6 OPEN for v2.1 with no architecture direction yet.

Either way P6 stays **NOT MET**, the candidate is unchanged, and no charging or power-up is recommended.
