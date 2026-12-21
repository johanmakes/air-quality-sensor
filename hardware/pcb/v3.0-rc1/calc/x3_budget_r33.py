"""Round 33 X3: cut path R. CALC only. Same model/loads as x3_budget_r32.py; changes:
- Input switch: TPS22918 RON 79 mOhm (DS max) vs TPS259470A eFuse RON 45 mOhm (DS SLVSFC9C 6.5 max, 2.7-23 V, 3 A, -40..125 C).
- Fuse: 2 A Pico 47.3 mOhm (MFR cold R) kept as a stand-in, or none (eFuse current limit replaces it; coordination below).
  The 1 A fuse is dropped (128 mOhm; 1 A is too close to the 0.79 A load).
- Cable rule: 0.5 m 24 AWG, or 1 m 20 AWG; 1 m 24 AWG shown for reference (excluded by the proposed rule).
- Contacts 0.04/0.07/0.11 ohm (ASSUME). Display 120 mA (ASSUME high) only: the worse case."""
R_AWG = {24: 0.0842, 20: 0.0333}
I5 = 0.268; I3 = 0.500
R_J1_F1, R_F1_U5 = 0.0071, 0.0042
R_PMS, R_AHCT = 0.0472, 0.0290
RX = 0.030 + 0.120 + 0.0033 + 0.020 + 0.0139 + 0.030
VF_LMBR, ETA = 0.60, 0.85
sw = {"TPS22918 79m": 0.079, "TPS259470A 45m": 0.045}
fuses = {"2A Pico 47m": 0.0473, "no fuse": 0.0}
cables = {"0.5 m 24AWG": (0.5, 24), "1.0 m 20AWG": (1.0, 20), "1.0 m 24AWG (ref)": (1.0, 24)}
contacts = {"best": 0.04, "mid": 0.07, "worst": 0.11}
def run(vs, rc):
    v5 = vs
    for _ in range(80):
        vx = v5 - 0.5*RX - VF_LMBR; ix = 3.3*I3/(ETA*vx); v5 = vs - (I5 + ix)*rc
    return v5, I5 + ix, v5 - ix*RX - VF_LMBR
print("worst-of-contacts margin at PMS/AHCT (needs >= 4.50 V) | SGM6029 VIN (needs >= 3.41 V)")
for vs in (4.75, 4.90, 5.00):
    for sn, rsw in sw.items():
        for fn, rf in fuses.items():
            for cn, (L, awg) in cables.items():
                res = []
                for k, rcon in contacts.items():
                    rc = 2*L*R_AWG[awg] + rcon + R_J1_F1 + rf + R_F1_U5 + rsw
                    v5, it, vin = run(vs, rc)
                    res.append((v5 - I5*max(R_PMS, R_AHCT), vin, it))
                w = min(r[0] for r in res); b = max(r[0] for r in res); sg = min(r[1] for r in res)
                print(f"src {vs:.2f} | {sn:15s} | {fn:11s} | {cn:18s} | 5V loads {w:.3f}..{b:.3f} V (worst {1000*(w-4.5):+4.0f} mV) {'PASS' if w>=4.5 else 'FAIL'} | SGM {sg:.2f} ({1000*(sg-3.41):+.0f} mV) | I {max(r[2] for r in res)*1000:.0f} mA")
