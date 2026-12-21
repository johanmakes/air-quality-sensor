"""Round 32 voltage budget, option b' with U6 LM66100 and 1.0 mm 5V copper. CALC only.
Labels: cable = copper table (gauge/length ASSUME; no cable DS gives VBUS R); contacts ASSUME; traces CAD
(trace_resistance.py, 1 oz ASSUME); RON TPS22918 79 mOhm (DS max -40..105 C); LM66100 RON 120 mOhm (DS max -40..125 C,
VIN 5 V); LMBR4010 0.60 V (MFR listing, If unstated); SGM6029 eta 0.85 (ASSUME); SGM6029 needs VIN >= 3.41 V (CALC from DS).
Loads M2: 5V = PMS 100 + PMS fan start 100 (ASSUME) + MiCS 35 + buzzer 30 + AHCT 3 = 268 mA (LED removed).
3V3 = 380 mA (v2.1 M2 without the #938) + display 63 mA (Waveshare FAQ, MFR) or 120 mA (ASSUME high)."""
R_AWG = {24: 0.0842, 22: 0.0530, 20: 0.0333}
I5 = 0.268
R_J1_F1, R_F1_U5, RON_U5 = 0.0071, 0.0042, 0.079
R_LOAD = {"PMS5003 (min 4.5)": (0.0472, 4.5), "MiCS (min UNKNOWN)": (0.0539, None), "AHCT125 (min 4.5)": (0.0290, 4.5), "Buzzer (min 3.0)": (0.0245, 3.0)}
R_U5_U6, RON_U6, R_U6_JP, R_JP, R_JP_P14, R_XIAO_CU = 0.030, 0.120, 0.0033, 0.020, 0.0139, 0.030  # U5->U6 hand estimate from CAD (~60 mm of 1.0 mm track; T-junction not modelled by the script), DS, CAD, ASSUME, CAD, ASSUME
VF_LMBR, ETA = 0.60, 0.85
fuses = {"2 A Pico 0.047": 0.0473, "1 A Pico 0.128": 0.128}
contacts = {"best": 0.04, "mid": 0.07, "worst": 0.11}   # charger plug pair + J1 pair (ASSUME)
def run(vs, L, awg, rcon, rf, i3):
    rc = 2*L*R_AWG[awg] + rcon + R_J1_F1 + rf + R_F1_U5 + RON_U5
    v5 = vs
    for _ in range(80):
        vx = v5 - 0.5*(R_U5_U6 + RON_U6 + R_U6_JP + R_JP + R_JP_P14 + R_XIAO_CU) - VF_LMBR
        ix = 3.3*i3/(ETA*vx)
        v5 = vs - (I5 + ix)*rc
    rx = R_U5_U6 + RON_U6 + R_U6_JP + R_JP + R_JP_P14 + R_XIAO_CU
    vin = v5 - ix*rx - VF_LMBR
    return v5, I5 + ix, ix, vin
out = []
for i3, tag in ((0.443, "display 63 mA MFR"), (0.500, "display 120 mA ASSUME")):
    out.append(f"\n== 3V3 load {i3*1000:.0f} mA ({tag})")
    for vs in (4.75, 4.90, 5.00):
        for L, awg in ((0.5, 24), (1.0, 24), (1.0, 20)):
            for cn, rcon in contacts.items():
                for fn, rf in fuses.items():
                    v5, it, ix, vin = run(vs, L, awg, rcon, rf, i3)
                    worst = min(v5 - I5*r for (r, m) in R_LOAD.values() if m == 4.5)
                    ok5 = worst >= 4.5; okx = vin >= 3.41
                    out.append(f"src {vs:.2f} cable {L} m {awg} AWG contacts {cn:5s} fuse {fn:15s}: I {it*1000:.0f} mA (XIAO {ix*1000:.0f}) | "
                               f"5V@U5 {v5:.3f} | PMS/AHCT worst {worst:.3f} {'PASS' if ok5 else 'FAIL'} ({1000*(worst-4.5):+.0f} mV) | "
                               f"SGM6029 VIN {vin:.2f} {'PASS' if okx else 'FAIL'} ({1000*(vin-3.41):+.0f} mV)")
print("\n".join(out))
