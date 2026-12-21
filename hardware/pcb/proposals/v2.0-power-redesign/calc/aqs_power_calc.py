#!/usr/bin/env python3
"""AQS power calculations for the v1.4 audit and the v2.0 proposal (Dec 9, 2026).

Every input is labelled DS (datasheet), MFR (manufacturer page), CAD (v1.4 files),
or ASSUME (assumption). Nothing here is a measurement. Run: python3 -I aqs_power_calc.py
"""
import math

def h(t):
    print("\n" + "=" * 78 + "\n" + t + "\n" + "=" * 78)

# ---------------------------------------------------------------------------
# 1. Load budget (currents in A at the stated rail)
# ---------------------------------------------------------------------------
h("1. LOAD BUDGET")
# 3V3 rail (XIAO SGM6029 output)
L3 = {
 # name: (typ_continuous, peak, source)
 "ESP32-S3 Wi-Fi connected, idle/modem-sleep": (0.100, None, "MFR Seeed wiki: Wi-Fi active 100 mA (supply voltage not stated)"),
 "ESP32-S3 TX burst 802.11b 21 dBm": (None, 0.340, "DS ESP32-S3 v2.2 Table 5-7: 340 mA peak"),
 "XIAO board overhead (flash, LED, regulator Iq)": (0.010, 0.020, "ASSUME"),
 "OLED SSD1309 2.42in module": (0.020, 0.060, "ASSUME (module datasheet UNKNOWN)"),
 "BME680 incl. gas heater": (0.001, 0.018, "DS BST-BME680-DS001-09: heater 12/13 mA, 17/18 mA first ms"),
 "I2C pull-ups, button, R5": (0.0005, 0.002, "CALC from CAD resistor values"),
}
i3_typ = 0.100 + 0.010 + 0.020 + 0.001 + 0.0005
i3_pk = 0.340 + 0.020 + 0.060 + 0.018 + 0.002
print(f"3V3 typical continuous {i3_typ*1000:.0f} mA, peak {i3_pk*1000:.0f} mA")
print("  ESP32-S3 DS Table 5-2: VDD3P3 3.0/3.3/3.6 V; single supply should give >= 500 mA (note 4)")

# 5 V rail loads other than the XIAO
L5 = {
 "PMS5003": (0.100, 0.100, "DS Plantower V2.3: active <= 100 mA (max used as typ too)"),
 "PMS5003 fan start-up extra": (0.0, 0.100, "ASSUME (in-rush not specified: UNKNOWN)"),
 "MiCS5524 breakout heater": (0.035, 0.035, "MFR Adafruit 3199: heater 25-35 mA"),
 "SK6812 LED": (0.005, 0.037, "DS Opsco SK6812-012 B/1: 12 mA/channel version; 3 ch white + ~1 mA IC (ASSUME)"),
 "Buzzer AI-1223-TWT-5V-2-R": (0.0, 0.030, "ASSUME (PUI sheet not retrieved: UNKNOWN)"),
 "SN74AHCT125": (0.0015, 0.003, "DS SCLS264R: ICC 20 uA + dICC 1.5 mA max per input at 3.4 V"),
}
for k, (t, p, s) in L5.items():
    print(f"  5V {k:40s} typ {t*1000:5.1f} mA  peak {p*1000:5.1f} mA  [{s}]")

def xiao_in(i3, v5, eta, vf1, vf2):
    """Current drawn by the XIAO from the 5V rail (buck input current)."""
    vin = v5 - vf1 - vf2
    return 3.3 * i3 / (eta * vin), vin

# SGM6029 efficiency not read (typical curves only): ASSUME 0.85-0.90
for label, i3, eta in (("typ", i3_typ, 0.88), ("peak", i3_pk, 0.85)):
    ix, vin = xiao_in(i3, 4.85, eta, 0.40 if label == "peak" else 0.30, 0.60)
    print(f"XIAO 5V-pin current ({label}): {ix*1000:.0f} mA (SGM VIN {vin:.2f} V, eta {eta} ASSUME)")

ixt, _ = xiao_in(i3_typ, 4.85, 0.88, 0.30, 0.60)
ixp, _ = xiao_in(i3_pk, 4.85, 0.85, 0.40, 0.60)
modes = {
 "M1 all-on continuous (PMS, MiCS, OLED, Wi-Fi idle, LED dim)": ixt + 0.100 + 0.035 + 0.005 + 0.0015,
 "M2 peak (TX burst + LED white + buzzer + PMS start)": ixp + 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003,
 "M3 peak without fan start (TX + LED white + buzzer)": ixp + 0.100 + 0.035 + 0.037 + 0.030 + 0.003,
 "M4 duty-cycled low power (PMS sleep, Wi-Fi off, OLED dim)": 3.3 * (0.030 + 0.010 + 0.010) / (0.80 * 3.95) + 0.0002 + 0.035 + 0.001,
}
for k, v in modes.items():
    print(f"{k:62s} {v*1000:6.0f} mA at 5V")
print("Previous assumption: 270 mA average, 670 mA peak (v1.4 reports, ASSUME)")

# ---------------------------------------------------------------------------
# 2. Battery current
# ---------------------------------------------------------------------------
h("2. BATTERY CURRENT (CALC)")
# path resistances (ohm)
R_F1 = 0.0473                      # DS Littelfuse 251 cold resistance
R_Q2 = 0.085 * 1.3                 # DS AO3401A 85 mOhm max at -2.5 V, x1.3 hot (ASSUME)
R_Q5 = 0.048 * 1.3                 # DS AO3400A 48 mOhm max at 2.5 V, x1.3 hot
R_BQ = 0.050                       # BQ24074 BAT-OUT FET: ASSUME 50 mOhm (value not read)
R_W = 0.060                        # wiring + 3 connectors + switch: ASSUME
R_v14 = R_F1 + R_Q2 + R_Q5 + R_BQ + R_W
R_B2 = R_F1 + R_BQ + R_W + 0.02    # no Q2/Q5; +20 mOhm for the module's own JST (ASSUME)
print(f"Path R: v1.4 {R_v14*1000:.0f} mOhm; v2.0 (pack on #4755) {R_B2*1000:.0f} mOhm")

def ibat(p_in, vcell, r):
    d = vcell ** 2 - 4 * r * p_in
    if d < 0:
        return float('nan')
    return (vcell - math.sqrt(d)) / (2 * r)

eta_boost = (0.88, 0.92)   # ASSUME from TI typical (94 % at 3.6->5 V 1.5 A, features list)
rows = []
for mode, i5 in modes.items():
    for arch, v5, extra, r in (("v1.4  4.85 V boost", 4.85, 1.0, R_v14),
                               ("v2.0  5.28 V boost + LDO 5.0", 5.28, 1.0, R_B2)):
        # in v2.0 the load sees 5.0 V but the boost delivers the same current at 5.28 V (LDO)
        p5 = v5 * i5
        for vc in (3.0, 3.3, 3.7):
            ia = ibat(p5 / eta_boost[0], vc, r)
            ib = ibat(p5 / eta_boost[1], vc, r)
            rows.append((mode[:3], arch, vc, min(ia, ib), max(ia, ib)))
for m, a, vc, lo, hi in rows:
    print(f"{m} {a:30s} cell {vc:.1f} V: {lo:.2f}-{hi:.2f} A")

# ---------------------------------------------------------------------------
# 3. Fuse F1
# ---------------------------------------------------------------------------
h("3. FUSE F1 Littelfuse 0251002 (DS rev 09/26/24)")
I_der = 2.0 * 0.75
print("Continuous rating after the 25 % standard derating: 1.50 A (temperature re-rating NOT read: UNKNOWN)")
for m, a, vc, lo, hi in rows:
    if vc == 3.0:
        print(f"  {m} {a:30s} at 3.0 V: {hi:.2f} A = {hi/I_der*100:.0f} % of 1.5 A")
print("Peak (M2/M3) is a burst of ms length; fuse heating follows I^2 t / RMS, not the instantaneous peak:")
for ip, t in ((1.6, 0.010), (1.6, 0.050), (1.6, 0.5)):
    print(f"  {ip} A for {t*1000:.0f} ms: I2t {ip*ip*t:.3f} A2s vs nominal melting I2t 0.405 A2s ({ip*ip*t/0.405*100:.1f} %)")
print("  Littelfuse gives no pulse-cycling derating and no clearing I2t for the 251: UNKNOWN")

# ---------------------------------------------------------------------------
# 4. Q2 / Q5 (v1.4 only)
# ---------------------------------------------------------------------------
h("4. Q2/Q5 DISSIPATION (v1.4, CALC)")
for m, a, vc, lo, hi in rows:
    if a.startswith("v1.4") and vc == 3.0:
        p2 = hi * hi * R_Q2; p5_ = hi * hi * R_Q5
        print(f"  {m}: I {hi:.2f} A  Q2 {p2*1000:.0f} mW -> +{p2*250:.0f} to +{p2*400:.0f} C (RthJA 250-400 ASSUME);"
              f" Q5 {p5_*1000:.0f} mW")
print("  M1 is the realistic continuous case; M2/M3 are bursts (thermal time constant of SOT-23 on")
print("  small copper is seconds, so ms bursts add little: CALC reasoning, ZthJA curve not applied numerically)")

h("4b. Q2 PULSE (BATT_POS short, v1.4)")
for i in (6.0, 8.0, 10.0):
    for rds in (0.060 * 1.3, 0.085 * 1.3):
        print(f"  {i:4.1f} A, Rds {rds*1000:.0f} mOhm: P {i*i*rds:5.1f} W")
print("  F1 opening: 300 % (6 A) <= 300 ms? no: 275 % <= 300 ms, 400 % (8 A) <= 30 ms, 1000 % <= 4 ms (DS)")
print("  AO3401A Fig 10 single-pulse rating (read by eye, TA 25 C, 1 in2 2 oz): ~17 W at 10 ms, ~9 W at 30 ms, ~4 W at 100 ms")
print("  -> 8-10 A for up to 30 ms (4-11 W) is at or above the curve on AOS's own test board: NOT within margin")

# ---------------------------------------------------------------------------
# 5. Boost and LDO set points (v2.0)
# ---------------------------------------------------------------------------
h("5. BOOST AND LDO SET POINTS")
def vout(vfb, rt, rb):
    return vfb * (1 + rt / rb)
for name, rt in (("v1.4 R26 715k", 715e3), ("v2.0 R26 787k", 787e3)):
    vmin = vout(0.580, rt * 0.999, 100e3 * 1.001)
    vnom = vout(0.595, rt, 100e3)
    vmax = vout(0.610, rt * 1.001, 100e3 * 0.999)
    print(f"{name}/R27 100k 0.1 %: {vmin:.3f} / {vnom:.3f} / {vmax:.3f} V (DS VFB 580/595/610 mV)")
print("Ripple: earlier CALC <= ~21 mV p-p at 0.67 A with 15-32 uF; adds about +/-11 mV")
print("v2.0 boost max incl. ripple: 5.42 + 0.011 = 5.43 V < 5.5 V (SK6812/PMS5003 limit): margin ~70 mV")
print("TPS61023 recommended VOUT 2.2-5.5 V (DS): 5.43 V max is inside")

# LP38692MP-5.0: accuracy +/-5 % over -40..125 C (DS SNVS322M) when VIN >= VOUT + 1 V
# dropout 45/100 mV at 0.1 A, 450/800 mV at 1 A (typ/max, DS); linear interpolation in I (ASSUME)
def drop(i, which):
    a = {"typ": (0.045, 0.450), "max": (0.100, 0.800)}[which]
    return a[0] + (a[1] - a[0]) * (i - 0.1) / 0.9
for i in (0.25, 0.50, 0.65):
    vin_min = 5.135
    print(f"LDO at {i*1000:.0f} mA: dropout typ {drop(i,'typ')*1000:.0f} mV, max {drop(i,'max')*1000:.0f} mV;"
          f" 5V min = min(4.75, {vin_min:.3f} - dropout) = {min(4.75, vin_min-drop(i,'max')):.2f} V")
print("Loads: PMS5003 4.5-5.5 V; SN74AHCT125 4.5-5.5 V; SK6812 3.7-5.5 V (DS) -> 4.60 V min passes")
print("LDO steady-state max output 5.25 V (+5 %): below 5.5 V. Line-transient: plots only (typical): UNKNOWN")

# ---------------------------------------------------------------------------
# 6. XIAO margin
# ---------------------------------------------------------------------------
h("6. XIAO SUPPLY MARGIN")
R_hs = 0.310; R_L = 0.10     # DS SGM6029 high-side 310 mOhm max; XIAO inductor DCR ASSUME 0.1 ohm
for arch, v5min in (("v1.4 (5V min 4.62 V at peak, earlier CALC)", 4.62), ("v2.0 (LDO, worst 4.60 V)", 4.60),
                    ("v2.0 (LDO in regulation, 4.75 V)", 4.75)):
    for i3 in (0.125, 0.44):
        vf1 = 0.45 if i3 > 0.3 else 0.35   # DS 1N5817 <= 0.45 V at 1 A; 0.35 ASSUME at 0.13 A
        vf2 = 0.60                         # LMBR4010 listing value, current not stated: ASSUME worst
        vin = v5min - vf1 - vf2
        vout_ = vin - i3 * (R_hs + R_L)
        print(f"  {arch:44s} I3V3 {i3*1000:3.0f} mA: SGM VIN {vin:.2f} V, 3V3 at 100 % duty {min(3.3,vout_):.2f} V,"
              f" margin to 3.0 V DS min {vout_-3.0:+.2f} V, to 3.3 V {vout_-3.3:+.2f} V")

# ---------------------------------------------------------------------------
# 7. Over-voltage race (why no bound exists for detect-and-disconnect schemes)
# ---------------------------------------------------------------------------
h("7. OVER-VOLTAGE RACE (detect-and-disconnect)")
print("dV/dt = I_fault / C_eff. TPS61023 gives no maximum current, so I_fault has no upper bound in any DS.")
for c in (15e-6, 32e-6, 30e-6 + 15e-6, 64e-6):
    for i in (1.5, 3.5, 5.0):
        s = i / c / 1e6
        t_ttl = (5.5 - 5.335) / s
        t_ef = (5.5 - 5.361) / s
        print(f"  C {c*1e6:4.0f} uF, I {i:.1f} A: {s:.3f} V/us -> time to 5.5 V from TL431 max trip {t_ttl:5.2f} us;"
              f" from eFuse max trip {t_ef:5.2f} us")
print("Detector timings: TL431 none; TPS25947 tOVLO 1.2 us typ only; TPS25200 0.6 us 'reference only';")
print("LTC4365 tFAULT 1 typ / 2 us max (12 V, 50 mV overdrive) + gate fast turn-off 2/4 us (2.2 nF)")
print("-> even a guaranteed 2 us detector cannot bound the peak while I_fault is unbounded.")

h("7b. v2.0 LDO ARCHITECTURE UNDER A BOOST FEEDBACK FAULT")
print("Boost output rises to its OVP: 5.5-6.0 V threshold (DS) plus stored-energy overshoot (~0.2 V typ-based).")
print("LP38692 input stays inside 2.7-10 V operating and 12 V abs max (DS): it keeps regulating.")
print("Steady-state 5V bound: <= 5.25 V (DS +5 %). Transient bound: UNKNOWN (DS gives plots only).")
print("Single fault 'LDO pass element short': 5V = boost output <= 5.43 V (DS VFB max, 0.1 % divider).")
print("Double fault (boost FB fault AND LDO short): up to ~6.0-6.2 V, same as v1.4's double fault.")

# ---------------------------------------------------------------------------
# 8. Charger (#4755, BQ24074 SLUS810N, Adafruit Eagle schematic)
# ---------------------------------------------------------------------------
h("8. CHARGER")
for r, name in ((1000, "ISET R9 1k (1A jumper closed)"),):
    print(f"{name}: Ichg = KISET/R = {797/r:.2f}-{975/r:.2f} A (typ {890/r:.2f}) (DS KISET 797/890/975)")
print(f"ILIM R1 1k: Iin = {1500/1000:.2f}-{1720/1000:.2f} A (KILIM 1500/1610/1720) but R1 is below the 1.1 kOhm minimum (DS)")
print("TMR tied to GND -> all safety timers disabled (DS + Eagle netlist)")
print("TS via THERM jumper to fixed 10k -> battery temperature window not monitored (DS + Eagle netlist)")
p_bq = (5.0 - 0.35 - 4.4) * 1.3 + (4.4 - 3.6) * 0.89
print(f"Dissipation USB 5 V, SK34A drop 0.35 V (ASSUME), 1.3 A in, 0.89 A charge at 3.6 V: ~{p_bq:.2f} W")
print("BQ24074 TJ(REG) 125 C thermal regulation reduces charge current (DS); RthJA of the module: UNKNOWN")

# ---------------------------------------------------------------------------
# 9. Start-up
# ---------------------------------------------------------------------------
h("9. START-UP")
tau = R_v14 * 100e-6
print(f"Switch-on into C2 100 uF via {R_v14*1000:.0f} mOhm: tau {tau*1e6:.0f} us; OUT below 0.25 V for < {tau*1e6*0.1:.0f}-{tau*1e6:.0f} us")
print("BQ24074 OUT short detection VO(SC2) 200-300 mV with 250 us deglitch (DS) -> not reached on paper")
print(f"Peak in-rush ~ Vcell/R = {3.7/R_v14:.0f} A for ~{tau*1e6:.0f} us (ASSUME C2 ESR ignored; real ESR lowers it)")
print("TPS61023 pre-charge 200-350 mA while VOUT < 0.4 V; soft start 700 us typ (DS)")
p_ic = 5.28 * 0.65 * (1 / 0.90 - 1) * 0.6
print(f"TPS61023 junction rise at 0.65 A peak (60 % of losses in IC, ASSUME): {p_ic:.2f} W x 142.7 C/W = +{p_ic*142.7:.0f} C (JEDEC RthJA, DS)")
