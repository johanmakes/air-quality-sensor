#!/usr/bin/env python3
"""AQS v2.1 ENGINEERING CANDIDATE - power calculations (Dec 9, 2026).

ENGINEERING CANDIDATE - NOT APPROVED FOR MANUFACTURING OR POWER-UP.
Nothing here is a measurement. Every input carries a label:
  DS     manufacturer datasheet (document named in REFERENCES.md)
  MFR    manufacturer web page / module schematic
  CAD    read from the v2.1 candidate KiCad files
  CALC   computed here
  ASSUME engineering assumption (a reviewer must confirm or replace it)
  UNKNOWN the documents do not give it; no number is substituted
This script replaces calc/aqs_power_calc.py from the v2.0 proposal. Corrections against that
script are listed in section 0 and printed. Run: python3 -I aqs_v21_calc.py
"""
import math


def h(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)


h("0. CORRECTIONS AGAINST THE v2.0 PROPOSAL SCRIPT (aqs_power_calc.py)")
for c in [
    "C-1 LP38692 accuracy: v2.0 used +/-5 % at VIN 5.135-5.42 V. DS gives that accuracy only for"
    " VIN >= VOUT + 1 V (6.0 V). With the proposed boost the LDO never meets that condition, so the"
    " 4.75-5.25 V output bound does not apply at all. (DS SNVS322)",
    "C-2 LP38692 dropout: v2.0 interpolated linearly between 0.1 A and 1 A. That is not a conservative"
    " bound (no DS curve guarantees linearity). A resistive model through the 1 A max point (0.8 ohm)"
    " or a 1 ohm model gives 5V as low as 4.48-4.62 V at 0.65 A, below the PMS5003/AHCT125 4.5 V minimum"
    " at the 1 ohm point. Printed in section 6.",
    "C-3 LP38692 fault bound: v2.0 claimed 5V <= 5.25 V when the boost runs to OVP. With VIN 5.5-6.0 V"
    " the VIN >= VOUT+1 V condition again fails, and the transient response is given only as plots."
    " The bound is not guaranteed.",
    "C-4 Start-up: v2.0 section 9 reused the v1.4 path resistance (with Q2/Q5) for the v2.0 path."
    " Recomputed here for the v2.1 path (section 7).",
    "C-5 Boost current limit: v2.0 never checked whether the boost can deliver the M2 peak. TPS610333"
    " valley limit 1.55 A min is DS only at VIN 3.6 V; section 3 shows the margin and what is UNKNOWN.",
    "C-6 Load budget: buzzer now uses the PUI product-page figure (MFR), M4 recomputed at 5.0 V;"
    " new mode M2b uses 196 mA OLED full-on (Waveshare 2.42in module, MFR) - the old 20-60 mA OLED"
    " ASSUME was likely far too low. PMS in-rush stays UNKNOWN.",
    "C-8 (v2.1 self-correction) U4 headroom was first computed with the CELL voltage as U4 VIN. The real VIN"
    " is the BAT node after about 0.24 ohm of path resistance; section 3 now uses it. Headroom dropped from"
    " +20 % to +3 % (M2, 3.0 V cell); M2b is negative below about a 3.4 V cell.",
    "C-7 v1.4 calc_v14.py / cutoff.py model the TL431 cut-off and the 715k/100k divider. Both are removed"
    " in v2.1, so those scripts no longer describe the candidate (kept unchanged in the v1.4 zip).",
]:
    print(" ", c)

# ---------------------------------------------------------------------------
h("1. TPS610333 (U4) FIXED 5 V BOOST - DS SLVSGI6D")
VO_MIN, VO_TYP, VO_MAX = 4.93, 5.00, 5.07   # DS: FB tied to VIN, VIN < VOUT, PWM mode
OVP = (5.50, 5.75, 6.00)                     # DS: VOUT rising, 0.11 V hysteresis, no response time
ILIM_V = (1.55, 1.85, 2.25)                  # DS: valley current limit, specified at VIN 3.6 V, VOUT 5 V
FSW = (2.0e6, 2.8e6)                         # DS: switching frequency range used (min / max)
L_NOM = 1.0e-6                               # CAD: L1 XEL4020-102ME
L_TOL = 0.20                                 # DS (Coilcraft): +/-20 %
L_RANGE = (L_NOM * (1 - L_TOL), L_NOM * (1 + L_TOL))
print(f"VOUT {VO_MIN}/{VO_TYP}/{VO_MAX} V (DS; needs FB=VIN, MODE high = forced PWM, VIN < VOUT)")
print("CAD check: U4 pin 5 FB, pin 3 MODE, pin 2 EN, pins 1 VIN -> BAT; pin 4 PG -> GND")
print(f"OVP {OVP[0]}/{OVP[1]}/{OVP[2]} V, response time UNKNOWN (DS gives none)")
print(f"Valley current limit {ILIM_V} A at VIN 3.6 V only (DS); at VIN 3.0 V: UNKNOWN")
print(f"L1 1.0 uH +/-20 % -> {L_RANGE[0]*1e6:.2f}-{L_RANGE[1]*1e6:.2f} uH; DS effective L range 0.33-1.3 uH: inside")
print("Light load: PWM forced, so the 4.93-5.07 V bound applies at all loads (DS); light-load"
      " efficiency cost UNKNOWN (DS curves typical only)")

# ---------------------------------------------------------------------------
h("2. LOAD BUDGET (currents at the rail named)")
# 3V3 rail, from the XIAO's SGM6029 buck
i3 = {
    "ESP32-S3 Wi-Fi connected idle": (0.100, None, "MFR Seeed wiki 100 mA (supply not stated)"),
    "ESP32-S3 TX 802.11b 21 dBm": (None, 0.340, "DS ESP32-S3 v2.2 Tbl 5-7 340 mA peak"),
    "XIAO overhead": (0.010, 0.020, "ASSUME"),
    "OLED SSD1309 2.42in": (0.020, 0.060, "ASSUME - our module UNKNOWN (see M2b: Waveshare 2.42in 196 mA full-on, MFR)"),
    "BME680 incl. heater": (0.001, 0.018, "DS BST-BME680-DS001"),
    "pull-ups, button": (0.0005, 0.002, "CALC from CAD values"),
}
I3_TYP = 0.100 + 0.010 + 0.020 + 0.001 + 0.0005
I3_PK = 0.340 + 0.020 + 0.060 + 0.018 + 0.002
for k, (t, p, s) in i3.items():
    print(f"  3V3 {k:32s} typ {'' if t is None else f'{t*1000:5.1f}':>5} mA  peak {'' if p is None else f'{p*1000:5.1f}':>5} mA  [{s}]")
print(f"  3V3 total: typical {I3_TYP*1000:.0f} mA, peak {I3_PK*1000:.0f} mA")
i5 = {
    "PMS5003 active": (0.100, 0.100, "DS Plantower: <= 100 mA"),
    "PMS5003 fan start extra": (0.0, 0.100, "ASSUME - in-rush UNKNOWN"),
    "MiCS5524 heater": (0.035, 0.035, "MFR Adafruit 3199: 25-35 mA"),
    "SK6812 (white, 3 ch)": (0.005, 0.037, "DS Opsco SK6812: 12 mA/ch + IC (ASSUME 1 mA)"),
    "Buzzer AI-1223-TWT-5V": (0.0, 0.030, "MFR PUI page: <= 30 mA at 5 V"),
    "SN74AHCT125": (0.0015, 0.003, "DS SCLS264: dICC 1.5 mA max per input at 3.4 V"),
}
for k, (t, p, s) in i5.items():
    print(f"  5V  {k:32s} typ {t*1000:5.1f} mA  peak {p*1000:5.1f} mA  [{s}]")


def xiao_in(i3a, v5, eta, vf_d1, vf_x):
    vin = v5 - vf_d1 - vf_x
    return 3.3 * i3a / (eta * vin), vin


# D1 1N5817 (DS <= 0.45 V at 1 A); XIAO internal diode LMBR4010 0.6 V ASSUME worst
ixt, _ = xiao_in(I3_TYP, VO_MIN, 0.88, 0.30, 0.60)
ixp, _ = xiao_in(I3_PK, VO_MIN, 0.85, 0.45, 0.60)
# M2b: OLED all pixels on. Waveshare 2.42in SSD1309 module wiki: ~196 mA full-on at 3.3 V (MFR, read by
# the review-loop thread). Our generic module is unidentified: ASSUME similar until documented/measured.
I3_PK_OLED = I3_PK - 0.060 + 0.196
ixpo, _ = xiao_in(I3_PK_OLED, VO_MIN, 0.85, 0.45, 0.60)
MODES = {
    "M1 all on, continuous": ixt + 0.100 + 0.035 + 0.005 + 0.0015,
    "M2 worst peak (TX + LED white + buzzer + PMS start)": ixp + 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003,
    "M2b M2 with OLED full-on (196 mA, MFR Waveshare)": ixpo + 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003,
    "M3 peak without fan start": ixp + 0.100 + 0.035 + 0.037 + 0.030 + 0.003,
    "M4 duty-cycled low power (PMS sleep, Wi-Fi off)": 3.3 * 0.050 / (0.80 * 3.9) + 0.0002 + 0.035 + 0.001,
}
for k, v in MODES.items():
    print(f"  {k:52s} {v*1000:6.0f} mA at 5V (CALC; eta of SGM6029 0.85-0.88 ASSUME)")

# ---------------------------------------------------------------------------
h("3. CAN U4 DELIVER M2 / M2b? (DS SLVSGI6D sec 8.3.4 Eq.2: IOUT = (1-D)(ILIM + dI/2))")
M2 = MODES["M2 worst peak (TX + LED white + buzzer + PMS start)"]
M2B = MODES["M2b M2 with OLED full-on (196 mA, MFR Waveshare)"]
# CORRECTION (Dec 9, after v2.1 first issue): U4's VIN is the BAT node, i.e. the cell voltage MINUS the
# drop across PCM + BQ24074 FET + wiring + F1 + switch at the battery current. The first v2.1 issue used
# the cell voltage as VIN and over-stated the headroom. Path resistance from section 5 (mostly ASSUME).
_R = 0.0473 + 0.050 + 0.020 + 0.060 + 0.060


def _ibat(p_in, vcell, r):
    d = vcell ** 2 - 4 * r * p_in
    return float("nan") if d < 0 else (vcell - math.sqrt(d)) / (2 * r)


def _cap(vin, eta):
    d = 1 - vin * eta / VO_MAX
    return min((1 - d) * (ILIM_V[0] + vin * d / (L * f) / 2) for L in L_RANGE for f in FSW)


for name, load in (("M2", M2), ("M2b", M2B)):
    for vc in (3.0, 3.2, 3.3, 3.5, 3.7):
        eta = 0.85
        i = _ibat(VO_MAX * load / eta, vc, _R)
        vb = vc - i * _R
        c = _cap(vb, eta)
        print(f"  {name:3s} cell {vc:.1f} V: Ibat {i:.2f} A, BAT node {vb:.2f} V, U4 capability {c:.2f} A vs"
              f" {load:.3f} A -> margin {(c/load-1)*100:+.0f} %")
print("  ILIM 1.55 A min and fSW 2.0-2.8 MHz are DS values at VIN 3.6 V only; at a 2.5-3.4 V BAT node: UNKNOWN (ASSUME same)")
print("  eta 0.85 ASSUME (DS curves typical). Negative margin = 5V falls below regulation (P2 brown-out), not over-voltage.")
print("  Result: M2 has +3 % at a 3.0 V cell; M2b (OLED full-on) has NEGATIVE margin below about a 3.4 V cell.")
print("  Firmware low-battery cut-off from VBAT_ADC (which measures the BAT node) keeps the device inside the")
print("  analysed range but is an operating limit, not protection.")

h("3b. CURRENT BREAKDOWN PER MODE (U4 VIN = BAT node) - equations shown")
print("Equations (boost in CCM, losses lumped into eta):")
print("  I_in = I_L,avg = VOUT * IOUT / (eta * VIN)          (input = battery current through F1)")
print("  BAT node: VIN = Vcell - I_in * R_path  (solved together; R_path 0.237 ohm, mostly ASSUME)")
print("  D = 1 - VIN * eta / VOUT;  dI_L = VIN * D / (L * fSW)")
print("  I_L,valley = I_L,avg - dI_L/2;  I_L,peak = I_L,avg + dI_L/2")
print("  U4 limits when I_L,valley reaches ILIM_valley (DS 1.55/1.85/2.25 A, only at VIN 3.6 V)")
print("  VOUT 5.07 V (DS max, worst for current), eta 0.85 (ASSUME), L 0.8-1.2 uH, fSW 2.0-2.8 MHz (DS at 3.6 V)")
for name, load in (("M1", MODES["M1 all on, continuous"]), ("M2", M2), ("M2b", M2B)):
    for vc in (3.0, 3.3, 3.7, 4.2):
        eta = 0.85
        i = _ibat(VO_MAX * load / eta, vc, _R)
        vb = vc - i * _R
        d = 1 - vb * eta / VO_MAX
        dis = [vb * d / (L * f) for L in L_RANGE for f in FSW]
        vmin, vmax = i - max(dis) / 2, i - min(dis) / 2
        pmin, pmax = i + min(dis) / 2, i + max(dis) / 2
        flag = ("  valley > 1.55 A: U4 in current limit -> 5V sags" if vmin > ILIM_V[0] else
                "  valley may reach 1.55 A: U4 may limit" if vmax > ILIM_V[0] else "")
        print(f"  {name:3s} cell {vc:.1f} V: IOUT {load:.3f} A | BAT node {vb:.2f} V | I_in(avg) {i:.2f} A |"
              f" valley {vmin:.2f}-{vmax:.2f} A | peak {pmin:.2f}-{pmax:.2f} A{flag}")
print("  Negative valley values (M1) mean the inductor current reverses each cycle: normal in forced PWM.")
print("  If U4 reaches its limit, the real I_in is set by the limit, not by the load; 5V then falls.")
print("  ILIM below VIN 3.6 V is NOT specified (no ILIM-vs-VIN plot in DS 7.6): limiting of battery")
print("  current by U4 at low battery is UNPROVEN, not a hardware cap.")

# ---------------------------------------------------------------------------
h("4. FAULT: FB-to-VIN connection opens (single fault, P1)")
print("DS: TPS610333 FB must be tied to VIN. Behaviour with FB open: UNKNOWN (no internal pull documented).")
print("Worst case assumed: regulation lost, output rises until OVP stops switching.")
COUT_EFF = (15e-6, 40e-6)   # ASSUME: 10 uF 0805 + 4 x 22 uF 1206 X5R at ~6 V after DC bias; range for review
for v_ovp in OVP:
    for L in (L_RANGE[1],):
        for c in COUT_EFF:
            ipk = ILIM_V[2] + 3.0 * (1 - 3.0 / v_ovp) / (L_RANGE[0] * FSW[0])
            e_ov = math.sqrt(v_ovp ** 2 + L * ipk ** 2 / c)
            print(f"  OVP {v_ovp:.2f} V, C {c*1e6:.0f} uF, L {L*1e6:.1f} uH, IL peak {ipk:.2f} A ->"
                  f" stored-energy overshoot to {e_ov:.2f} V (plus UNKNOWN comparator delay)")
for c in COUT_EFF:
    s = 1.3 / c / 1e6
    print(f"  Per microsecond of OVP delay, with ~1.3 A into {c*1e6:.0f} uF: +{s:.3f} V/us (CALC);"
          " delay is UNKNOWN")
print("Result: 5V can reach >= 5.5 V and up to ~6.1 V + delay term. SK6812 abs max 5.5 V (DS Opsco),")
print("PMS5003 5.5 V max (DS), AHCT125 7 V abs max (DS), XIAO 5V input: UNKNOWN abs max.")
print("=> P1 (no single fault raises 5V above 5.5 V) is NOT MET by the v2.1 candidate. UNRESOLVED.")
print("Compared with v1.4: same OVP ceiling, but no external divider (two resistor faults removed) and")
print("the inductor current is bounded by a DS maximum (2.25 A valley) instead of no maximum (TPS61023).")

h("4b. OPTION C2 (not in CAD): LTC4365 OV disconnect after U4")
for c in (100e-6, 220e-6, 500e-6):
    s = 1.3 / c / 1e6
    t = 2.0 + 4.0
    print(f"  C {c*1e6:.0f} uF: {s*1000:.1f} mV/us; 2 us tFAULT + 4 us gate off = {t:.0f} us -> rise {s*t*1000:.0f} mV")
print("  LTC4365 tFAULT max is DS-specified at VIN=VOUT=12 V, not 5 V: response at 5 V UNKNOWN -> not proven.")

# ---------------------------------------------------------------------------
h("5. BATTERY CURRENT AND FUSE F1 (path: pack PCM -> #4755 BQ24074 -> OUT -> J2 -> F1 -> J3 -> BAT)")
R_F1 = 0.0473        # DS Littelfuse 251 2 A cold resistance
R_BQ = 0.050         # ASSUME: BQ24074 BAT-OUT FET (value not read in DS)
R_JST = 0.020        # ASSUME: #4755 BATT JST
R_W = 0.060          # ASSUME: wires, J2, J3 switch, traces
R_PCM = 0.060        # ASSUME: pack PCM FETs (PCM data UNKNOWN)
R_PATH = R_F1 + R_BQ + R_JST + R_W + R_PCM
print(f"Path resistance (ex. cell): {R_PATH*1000:.0f} mOhm (mostly ASSUME)")


def ibat(p_in, vcell, r):
    d = vcell ** 2 - 4 * r * p_in
    return float("nan") if d < 0 else (vcell - math.sqrt(d)) / (2 * r)


for k, i in MODES.items():
    for vc in (3.0, 3.7):
        p = VO_MAX * i
        a = ibat(p / 0.92, vc, R_PATH)
        b = ibat(p / 0.85, vc, R_PATH)
        print(f"  {k.split()[0]} cell {vc:.1f} V: {a:.2f}-{b:.2f} A (eta 0.85-0.92 ASSUME, DS curves typical)")
i_m1 = ibat(VO_MAX * MODES["M1 all on, continuous"] / 0.85, 3.0, R_PATH)
i_m2 = ibat(VO_MAX * M2 / 0.85, 3.0, R_PATH)
i_m2b = ibat(VO_MAX * M2B / 0.85, 3.0, R_PATH)
print(f"F1 2 A, 75 % rule -> 1.5 A continuous (temperature re-rating UNKNOWN): M1 {i_m1/1.5*100:.0f} %,"
      f" M2 peak {i_m2/1.5*100:.0f} %, M2b peak {i_m2b/1.5*100:.0f} % (bursts; ms)")
print(f"F1 dissipation M1: {i_m1**2*R_F1*1000:.0f} mW (cold R, CALC)")
print("F1 opening on a short: DS 400 % (8 A) <= 30 ms; BQ24074 battery-path short protection acts first"
      " (DS VO(SC2)/ISC with 250 us deglitch; trip current 2-6 A estimated, CALC) - coordination NOT proven")
print("F1 does NOT protect: pack -> #4755 wiring and BQ24074 (outside board; PCM is the only protection there).")

# ---------------------------------------------------------------------------
h("5a. ROUND 7: BATTERY-TO-U4 PATH RESISTANCE, ELEMENT BY ELEMENT (cell terminal -> U4 VIN, plus GND return)")
print("'Cell voltage' below = loaded cell terminal voltage INSIDE the pack PCM. The cell's own internal")
print("resistance is NOT in R_path (it is already in the cell voltage). BAT node = U4 VIN = what VBAT_ADC sees.")
# (element, low, nominal, high [ohm], label, source / condition)
PATH = [
    ("Pack PCM FETs (2 x N-FET, + leads)", 0.040, 0.060, 0.100, "ASSUME",
     "#2011 PCM part/RDS(on) not published: UNKNOWN; 8205-class dual FET assumed"),
    ("#4755 BATT JST-PH (+ and - contacts)", 0.010, 0.020, 0.040, "ASSUME",
     "JST PH contact resistance not read for this report"),
    ("BQ24074 BAT->OUT FET", 0.050, 0.050, 0.100, "DS/CALC",
     "SLUS810K VDO(BAT-OUT) 50 typ / 100 max mV at IOUT 1 A, VIN 0 V, VBAT > 3 V, TJ 0-125 C -> /1 A;"
     " no MIN; below VBAT 3 V UNKNOWN"),
    ("#4755 board copper OUT + GND", 0.005, 0.010, 0.020, "ASSUME", "Adafruit layout not measured"),
    ("Wires #4755 -> J2 (OUT + GND)", 0.017, 0.017, 0.040, "CALC/ASSUME",
     "24 AWG 84.2 mOhm/m x 2 x 10 cm (lengths ASSUME); high = 26 AWG 2 x 15 cm"),
    ("J2 header contacts (OUT + GND)", 0.010, 0.020, 0.040, "ASSUME", "2.54 mm header/socket, not read"),
    ("PCB copper CHG_OUT+CHG_F+BAT (J2.3->F1->J3->U4)", 0.031, 0.031, 0.040, "CAD/CALC",
     "shortest routed path: CHG_OUT 4.2 + CHG_F 9.7 + BAT J3.2->U4 VIN 16.5 + via 0.7 mOhm,"
     " 1 oz, 25 C; high = +30 % (hot copper, plating tolerance) ASSUME"),
    ("J3 header contacts (to switch and back)", 0.010, 0.020, 0.040, "ASSUME", "2 contacts, not read"),
    ("Switch wires (2 x 5 cm)", 0.008, 0.008, 0.015, "CALC/ASSUME", "24 AWG, lengths ASSUME"),
    ("NKK CWT12AAS1 contacts", 0.005, 0.010, 0.020, "MFR", "Series CW sheet: 20 mOhm max (initial/after-life not stated)"),
    ("F1 Littelfuse 0251002", 0.047, 0.047, 0.071, "DS/ASSUME",
     "47.3 mOhm cold (DS); hot resistance not in DS -> +50 % ASSUME"),
    ("GND return: board plane + via + #4755 GND", 0.002, 0.003, 0.005, "ASSUME", "plane not extracted"),
]
RP = [sum(p[k] for p in PATH) for k in (1, 2, 3)]
print(f"  {'element':48s} {'low':>6s} {'nom':>6s} {'high':>6s}  label        source / condition")
for e, lo, no, hi, lab, src in PATH:
    print(f"  {e:48s} {lo*1e3:6.0f} {no*1e3:6.0f} {hi*1e3:6.0f}  {lab:12s} {src}")
print(f"  {'TOTAL R_path (mOhm)':48s} {RP[0]*1e3:6.0f} {RP[1]*1e3:6.0f} {RP[2]*1e3:6.0f}")
print("  => The 237 mOhm used in sections 3/3b/5 is close to the LOW bound, not a conservative value.")
print("     DS-backed share of the high bound: BQ FET 100 + F1 47 (cold) = 147 mOhm; the rest is CALC/ASSUME.")

h("5b. ROUND 7: U4 VIN (BAT node) vs CELL, per mode and per R_path bound (eta 0.85 ASSUME, VOUT 5.07 V)")
for name, load in (("M1", MODES["M1 all on, continuous"]), ("M2", M2), ("M2b", M2B)):
    for vc in (3.0, 3.3, 3.5, 3.7, 4.2):
        row = []
        for r in RP:
            i = _ibat(VO_MAX * load / 0.85, vc, r)
            if i != i:
                row.append("   collapse (no solution)       ")
                continue
            vb = vc - i * r
            c = _cap(vb, 0.85)
            row.append(f"Ib {i:.2f} A BAT {vb:.2f} V m {(c/load-1)*100:+4.0f} %")
        print(f"  {name:3s} cell {vc:.1f} V | " + " | ".join(row))
print("  collapse = no steady solution: Vcell^2/(4 R_path) < input power, the path cannot deliver the load; 5V falls.")
print("  columns: R_path low / nominal / high. m = U4 capability margin (ILIM 1.55 A DS at 3.6 V only, ASSUME")
print("  the same below 3.6 V: UNPROVEN). Negative m = 5V sags (brown-out), not an over-voltage.")


def vb_min(load, eta=0.85):
    lo, hi = 2.0, 4.5
    for _ in range(60):
        mid = (lo + hi) / 2
        if _cap(mid, eta) >= load:
            hi = mid
        else:
            lo = mid
    return hi


def cell_for_vb(vb, load, r, eta=0.85):
    i = VO_MAX * load / (eta * vb)
    return vb + i * r, i


print("  Minimum BAT node for zero margin (does NOT depend on R_path; set by U4 + eta + ILIM assumption):")
for name, load in (("M2", M2), ("M2b", M2B)):
    v = vb_min(load)
    cells = []
    for r in RP:
        c, i = cell_for_vb(v, load, r)
        cells.append(f"{c:.2f} V")
    print(f"    {name:3s}: BAT node >= {v:.2f} V; equivalent cell = {' / '.join(cells)} (R low/nom/high);"
          f" I_in at that point {VO_MAX*load/(0.85*v):.2f} A")

h("5c. ROUND 7: FIRMWARE LOW-BATTERY THRESHOLDS - LOAD MANAGEMENT ONLY, NOT PROTECTION")
print("VBAT_ADC (R1/R2 100 k 1 %) measures the BAT node, i.e. AFTER the path drop. ADC accuracy UNKNOWN for")
print("this XIAO; ASSUME +/-50 mV after calibration plus 2 % divider ratio error worst case.")
ERR = lambda v: 0.05 + 0.02 * v
for name, load in (("M2", M2), ("M2b", M2B)):
    v = vb_min(load)
    print(f"  {name}: to keep margin >= 0 when the reading is taken DURING the peak: threshold >= {v + ERR(v):.2f} V"
          f" (BAT node {v:.2f} V + error {ERR(v)*1e3:.0f} mV)")
    for r in RP:
        c, i = cell_for_vb(v, load, r)
        print(f"     reading at light load (~cell): threshold >= {c + ERR(c):.2f} V for R_path {r*1e3:.0f} mOhm")
print("  Candidate thresholds 3.4 V / 3.5 V (light-load reading) evaluated:")
for thr in (3.4, 3.5):
    for name, load in (("M2", M2), ("M2b", M2B)):
        v = vb_min(load)
        ok = []
        for r in RP:
            c, _ = cell_for_vb(v, load, r)
            ok.append("covers" if thr - ERR(thr) >= c else "does NOT cover")
        print(f"    {thr:.1f} V vs {name}: R low {ok[0]}, nom {ok[1]}, high {ok[2]}")
print("  These thresholds only reduce the chance of a 5V sag under the assumed load set. They do not limit")
print("  current, do not act if firmware hangs, and are not hardware protection. The PCM remains the only")
print("  over-discharge protection; the BQ24074 and F1 are the only over-current elements (F1 NOT COORDINATED).")

# ---------------------------------------------------------------------------
h("5d. ROUND 8: BATTERY MEASUREMENT MODEL BEHIND THE LOW-BATTERY GATE (load management only)")
print("Sense circuit (CAD, scripts/design.py): BAT -- R1 100k -- VBAT_ADC -- R2 100k -- GND; C3 100 nF VBAT_ADC-GND.")
print("VBAT_ADC -> XIAO D1 = GPIO2 = ADC1_CH1 (ADC1: usable while Wi-Fi runs; ADC2 is shared with Wi-Fi).")
print("R1/R2: YAGEO MFR-25FBF52-100K, 1 % (BOM). TCR not read -> ASSUME +/-100 ppm/C each. C3: TDK FG18X7R1H104KNT06, X7R +/-10 %.")
print("It measures the BAT node (U4 VIN), after the whole R_path drop - not the cell.")
K = 0.5
ratio_err = (1 - K) * (0.01 + 0.01)            # worst-case ratio error from two 1 % resistors
tcr_err = (1 - K) * (2 * 100e-6) * 20          # +/-20 C from 25 C, opposite TCR (ASSUME)
tau = (100e3 * 100e3 / 200e3) * 100e-9
print(f"  Divider ratio 0.500; ratio error {ratio_err*100:.1f} % (CALC, 1 %); TCR drift {tcr_err*100:.2f} % (ASSUME TCR)")
print(f"  Filter: tau = (R1||R2) * C3 = {tau*1e3:.1f} ms (C3 +/-10 % -> {tau*0.9e3:.1f}-{tau*1.1e3:.1f} ms)")
print("  ADC input at BAT 3.0-4.2 V: 1.50-2.10 V -> needs ATTEN3 (DB_12). ATTEN2 range ends at 1.6 V (DS).")
ADC_ERR = 0.050
print("  ESP32-S3 ADC calibrated total error, ATTEN3 (0-2900 mV): +/-50 mV (DS: Espressif ESP32-S3-PICO-1 datasheet")
print("  v1.1 Table 3-6, same ESP32-S3 die; conditions of that table not stated; Table 3-5 INL/DNL at 25 C, Wi-Fi off,")
print("  100 nF on the pin). Error over temperature, supply and with Wi-Fi on: NOT SPECIFIED -> UNKNOWN.")
print("  ASSUME extra +/-25 mV at the pin for 0-45 C, supply and Wi-Fi noise (to be measured).")
ADC_EXTRA = 0.025
LEAK = 0.005   # ASSUME: pin leakage x 50 k Thevenin (pin leakage at ADC input not read)
for vb in (3.0, 3.6, 4.2):
    e_adc = ADC_ERR / K
    e_ratio = vb * (ratio_err + tcr_err)
    e_extra = ADC_EXTRA / K
    tot_ds = e_adc + e_ratio + LEAK
    tot = tot_ds + e_extra
    print(f"  at BAT {vb:.1f} V: ADC {e_adc*1e3:.0f} + divider {e_ratio*1e3:.0f} + leakage {LEAK*1e3:.0f} mV"
          f" = {tot_ds*1e3:.0f} mV (DS/CALC + small ASSUME); + temp/Wi-Fi {e_extra*1e3:.0f} mV (ASSUME) = {tot*1e3:.0f} mV")
E_TOT = ADC_ERR / K + 3.6 * (ratio_err + tcr_err) + LEAK + ADC_EXTRA / K
print(f"  Worst-case measurement error used below: +/-{E_TOT*1e3:.0f} mV at the BAT node (linear sum, not RSS).")
print("  Calibration: a one-point bench calibration of each unit against a meter would cut the ADC+divider")
print("  terms; until it is done the full error applies.")

print("  Light-load reading is NOT the cell: in M1 the reading = cell - I_M1 * R_path.")
I_M1 = MODES["M1 all on, continuous"]
worst_thr = 0
for r, lab in zip(RP, ("low", "nom", "high")):
    vb_need = vb_min(M2)
    cell_need, _ = cell_for_vb(vb_need, M2, r)
    i1 = _ibat(VO_MAX * I_M1 / 0.85, cell_need, r)
    read_m1 = cell_need - i1 * r
    thr = read_m1 + E_TOT
    worst_thr = max(worst_thr, thr)
    print(f"    R {lab:4s} {r*1e3:3.0f} mOhm: M2 needs cell {cell_need:.2f} V; at that cell the M1 reading is"
          f" {read_m1:.2f} V -> gate >= {thr:.2f} V (reading + error)")
print(f"  Conservative gate for M2 events (covers all three R cases, M1 reading): >= {worst_thr:.2f} V -> use 3.6 V")
c_hi, _ = cell_for_vb(vb_min(M2), M2, RP[2])
print(f"  If the sample is taken at NO load (reading = cell): gate >= {c_hi + E_TOT:.2f} V (R high). So the 3.6 V gate")
print("  is valid only when the sample is taken in the M1 baseline state (sensors on, no peak event); a sample")
print("  at a lighter or unknown load needs >= 3.7 V. Firmware must fix the load state at the sample.")
print("  with 0.1 V hysteresis (re-enable at 3.7 V). M2b: forbidden at every reading (OLED rule).")
print("  Earlier round-7 figure 3.57 V assumed the light-load reading equals the cell and a smaller error;")
print("  this section replaces it.")

h("5e. ROUND 8: SAMPLING DELAY, FILTERING AND LOAD TRANSIENTS")
for tb in (0.5e-3, 1e-3, 5e-3, 25e-3, 100e-3):
    frac = 1 - math.exp(-tb / tau)
    print(f"  Step lasting {tb*1e3:5.1f} ms: filtered reading shows {frac*100:5.1f} % of the BAT-node drop")
print("  => Wi-Fi TX bursts (sub-ms to few ms, ASSUME) are mostly hidden by the 5 ms filter. A 'sample during the")
print("     peak' rule (D8 3.2 V) is therefore NOT reliable for TX; it is valid only for steps > ~25 ms (5 tau),")
print("     e.g. the PMS fan start (duration UNKNOWN). The gate must be a PRE-CHECK before enabling a peak event.")
print("  Firmware model (proposed): sample every 1 s, 16-sample average, at least 25 ms after any load change;")
print("  check the gate before Wi-Fi TX, LED white, buzzer, PMS start. Cell voltage changes slowly (minutes),")
print("  so the 1 s period adds no meaningful error. Response time to a crossing: <= 1 s + one task cycle.")
print("  Limits: firmware hang, ADC fault, R1 open (reads 0 V -> fail-safe: treat < 2.5 V reading as 'sensor")
print("  fault, run M1 only') or R2 open (reads ~BAT clamped by the pin: reads HIGH -> NOT fail-safe; UNDETECTED).")
print("  None of this is hardware protection: PCM = over-discharge, BQ24074 + F1 = over-current (F1 NOT COORDINATED),")
print("  TPS610333 ILIM below 3.6 V UNPROVEN.")

# ---------------------------------------------------------------------------
h("5f. ROUND 9: DISPLAY CANDIDATES - 3V3 RAIL AND FULL BUDGET (documentation only; CAD unchanged)")
print("Full-on current = all pixels lit at 3.3 V; manufacturer 'about' figures (MFR, typical, no guaranteed max).")
OLEDS = [
    ("Waveshare 2.42in SSD1309 (current CAD)", 0.196, "MFR Waveshare wiki FAQ: ~196 mA full on / 7.3 mA off"),
    ("Waveshare 1.51in transparent", 0.171, "MFR Waveshare FAQ: ~171 mA full on"),
    ("Adafruit #938 1.3in SSD1306", 0.040, "MFR Adafruit: ~40 mA 'on average' (also '~25 mA'); full-on NOT stated"),
    ("Waveshare 1.3in OLED (B) SH1106", 0.029, "MFR Waveshare FAQ '1.3inch OLED' ~29 mA full on (mapping to (B) ASSUME)"),
    ("Waveshare 0.96in SSD1315", 0.025, "MFR Waveshare FAQ: ~25 mA full on / 1.5 mA off"),
]
print(f"  {'module':42s} {'OLED':>6s} {'3V3 pk':>7s} {'5V pk':>7s} | zero-margin BAT | cell needed (R nom / high) | Ibat at that point | F1 % of 1.5 A")
for name, io, src in OLEDS:
    i3p = I3_PK - 0.060 + io
    ix, _ = xiao_in(i3p, VO_MIN, 0.85, 0.45, 0.60)
    load = ix + 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003
    vbz = vb_min(load)
    cn = [cell_for_vb(vbz, load, r)[0] for r in RP[1:]]
    iz = VO_MAX * load / (0.85 * vbz)
    print(f"  {name:42s} {io*1e3:4.0f}mA {i3p*1e3:5.0f}mA {load*1e3:5.0f}mA | {vbz:.2f} V          |"
          f" {cn[0]:.2f} / {cn[1]:.2f} V            | {iz:.2f} A            | {iz/1.5*100:.0f} %")
    print(f"      source: {src}")
print("  Columns: M2 peak (TX + LED white + buzzer + PMS start) with the OLED fully lit. 3V3 pk vs XIAO SGM6029")
print("  0.6 A or 1 A variant (UNKNOWN). eta 0.85 ASSUME; ILIM below 3.6 V UNPROVEN; F1 NOT COORDINATED.")
print("  With a <= 40 mA module, full-on is BELOW the 60 mA OLED peak already assumed in M2, so 'M2b' disappears:")
print("  the worst case becomes M2 itself (or slightly lower). The OLED <= 30 % rule would no longer be needed")
print("  for current (keep it for burn-in/lifetime if wanted).")

# ---------------------------------------------------------------------------
h("6. WHY B2 (LP38692MP-5.0 after a 5.135-5.42 V boost) WAS DROPPED")
for i in (0.25, 0.50, 0.65):
    lin = 0.100 + (0.800 - 0.100) * (i - 0.1) / 0.9
    r08 = 0.8 * i
    r10 = 1.0 * i
    print(f"  {i*1000:.0f} mA: dropout linear {lin:.3f} V, 0.8 ohm model {r08:.3f} V, 1 ohm model {r10:.3f} V ->"
          f" 5V min {5.135-lin:.2f} / {5.135-r08:.2f} / {5.135-r10:.2f} V")
print("  Accuracy +/-5 % needs VIN >= 6.0 V (DS) -> never true here; output when VIN < VOUT+1 V: UNKNOWN")

# ---------------------------------------------------------------------------
h("7. START-UP (switch J3 closes)")
C_BAT = 100e-6 + 10e-6     # CAD: C2 100 uF + C9 10 uF on BAT
R_SW = R_F1 + R_BQ + R_W   # board side of the BQ24074 (ASSUME values above)
tau = R_SW * C_BAT
i0 = 4.2 / R_SW
print(f"BAT caps {C_BAT*1e6:.0f} uF via {R_SW*1000:.0f} mOhm: tau {tau*1e6:.0f} us, i0 <= {i0:.0f} A (ESR ignored),"
      f" I2t {i0**2*tau/2:.4f} A2s vs F1 melting I2t 0.405 A2s")
print("  RC only - cell/PCM/BQ24074 dynamics UNKNOWN; this is NOT a demonstration that start-up is safe.")
print("  BQ24074 OUT short-detect deglitch 250 us (DS) > tau: on paper the in-rush is shorter than the deglitch.")
print("U4: pre-charge while VOUT < VIN: 330 mA typ, max 0.8 or 1.1 A (DS internally inconsistent); soft start 0.86 ms typ")
c5 = 100e-6 + 10e-6 + 4 * 22e-6
print(f"5V caps nominal {c5*1e6:.0f} uF; charge to 5 V in soft start ~{c5*5/0.86e-3:.2f} A average (CALC, typ SS time)")

# ---------------------------------------------------------------------------
h("8. XIAO SUPPLY MARGIN AND BACK-FEED")
R_HS, R_XL = 0.310, 0.10   # DS SGM6029 high-side max; XIAO inductor DCR ASSUME
for i3a in (I3_TYP, I3_PK, I3_PK_OLED):
    vf1 = 0.45 if i3a > 0.3 else 0.35
    vin = VO_MIN - 0.02 - vf1 - 0.60
    vo = vin - i3a * (R_HS + R_XL)
    print(f"  I3V3 {i3a*1000:.0f} mA: SGM VIN {vin:.2f} V, 100 % duty out {vo:.2f} V -> margin to 3.3 V {vo-3.3:+.2f} V")
print("  USB plugged: XIAO_5V from USB; D1 1N5817 blocks USB -> board 5V (reverse leakage DS <= 1 mA at 25 C).")
print("  AHCT125 inputs driven from 3V3 while its VCC (5V) is off: Ioff not specified for SN74AHCT125 (UNKNOWN)")

# ---------------------------------------------------------------------------
h("9. CHARGER (#4755, BQ24074) - informational, module NOT modified")
print(f"ISET 1k (1 A jumper): Ichg {797/1000:.2f}-{975/1000:.2f} A (DS KISET); 0.5 A option per Adafruit (MFR)")
print("ILIM 1k: input limit 1.50-1.72 A (DS KILIM) - but 1k is below DS minimum RILIM 1.1k")
print("TMR to GND: safety timers disabled (DS + MFR Eagle schematic)")
print("TS to fixed 10k via THERM jumper: battery temperature NOT monitored (DS + MFR)")
print("With a 10k NTC the hot threshold is ~47-55 C (CALC from DS VHOT) vs pack 45 C charge limit (MFR): mismatch")
p = (5.0 - 0.35 - 4.4) * 1.3 + (4.4 - 3.0) * 0.975
print(f"Worst dissipation, 1 A jumper, cell 3.0 V: ~{p:.2f} W (VOUT 4.4 V and SK34A 0.35 V ASSUME);"
      " TJ(REG) 125 C thermal regulation (DS) limits it")
print("\nEND - all values CALC/DS/ASSUME/UNKNOWN as labelled; nothing measured.")
