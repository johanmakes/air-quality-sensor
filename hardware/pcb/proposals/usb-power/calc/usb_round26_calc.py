"""(CALC; labelled). Option (a): bank -> XIAO USB-C -> VBUS pin 14 -> [TVS] -> TPS22918 -> board 5V loads.
Not a test. Inputs: DS = datasheet read; MFR = maker page; ASSUME = guess."""
AWG = {20: 0.0333, 24: 0.0842, 28: 0.213}
VF_LMBR = 0.60  # MFR listing
LOADS = {"PMS5003 active": 0.100, "PMS5003 fan start (ASSUME)": 0.100, "MiCS5524 heater": 0.035,
         "SK6812 full white": 0.037, "Buzzer": 0.030, "AHCT125": 0.003}
def i_xiao(vbus, i3):
    return 3.3 * i3 / (0.85 * (vbus - VF_LMBR))  # SGM6029 eta 0.85 ASSUME
cases = {"low": (20, 0.5, 0.020, 0.030, 0.010, 0.010, 0.0473, 0.052),
         "nominal": (24, 1.0, 0.030, 0.060, 0.020, 0.020, 0.0473, 0.059),
         "high": (28, 1.0, 0.050, 0.100, 0.030, 0.030, 0.0473, 0.079)}  # RON 79 mOhm = DS max -40..105 C
scen = {
  "M2 (as rev 3)": (sum(LOADS.values()), 0.420),
  "M2-cap: SK6812 <= 1/3 (13 mA, ASSUME fw)": (sum(LOADS.values()) - 0.037 + 0.013, 0.420),
  "M2-cap + buzzer never with LED/TX (ASSUME fw)": (sum(LOADS.values()) - 0.037 + 0.013 - 0.030, 0.420),
}
print("TPS22918 RON high case now 79 mOhm = DS max at -40..105 C, VIN 5 V (SLVSD76C), replacing 80 ASSUME")
for name, (i5, i3) in scen.items():
    print(f"\n== {name}: board 5V loads {i5*1000:.0f} mA, 3V3 {i3*1000:.0f} mA")
    for vb in (4.75, 5.00):
        for k, (awg, L, rbk, rx, rh, rt, rf, rsw) in cases.items():
            rc = 2 * L * AWG[awg] + rbk + rx
            rb = rh + rt + rf + rsw
            v = vb
            for _ in range(40):
                v = vb - (i_xiao(v, i3) + i5) * rc
            print(f"  bank {vb:.2f} {k:7s} pin14 {1000*(i_xiao(v,i3)+i5):.0f} mA | VBUS {v:.2f} | board 5V {v - i5*rb:.2f} V | SGM VIN {v-VF_LMBR:.2f}")
# inrush behind TPS22918
print("\nInrush behind TPS22918 (DS: tR 2540 us typ at VIN 5 V, CT 1000 pF; SR = 0.55*CT + 30 us/V)")
for ct_pf in (1000, 2200, 4700):
    tr = (0.55 * ct_pf + 30) * 5.0 * 1e-6
    for cl in (47e-6, 100e-6, 200e-6):
        print(f"  CT {ct_pf} pF: tR {tr*1e3:.2f} ms (CALC from SR formula; DS table gives only 1000 pF) | CL {cl*1e6:.0f} uF -> C*dV/dt {cl*5/tr*1000:.0f} mA")
# thermal
for i in (0.305, 0.281, 0.5):
    p = i * i * 0.079
    print(f"TPS22918 at {i*1000:.0f} mA, RON 79 mOhm: {p*1000:.1f} mW -> dT {p*183.2:.1f} C (RthJA 183.2 C/W DS, DBV, JEDEC board not ours)")
print("Fault: TPS22918 has NO current limit / thermal shutdown in SLVSD76C; IMAX 2 A (70 C), IPLS 2.5 A (<300 us, 2 %). A downstream short is limited only by the bank OCP and the fuse: X11.")
