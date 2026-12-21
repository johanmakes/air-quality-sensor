"""Round 34 X3 with tolerances. CALC only. Path as in CAD round 34: J1 -> JP5 (bridged copper, F1 DNP) -> U5 TPS259470A
-> 5V -> loads; 5V -> U6 LM66100 -> JP1 -> XIAO pin 14 -> LMBR4010 -> SGM6029 -> 3V3.
Tolerances: copper (cable + board) at 25 C and at 60 C (+0.393 %/K, ASSUME internal/cable temperature); contact R
0.04 / 0.07 / 0.11 ohm total for 2 mated USB-C pairs (ASSUME: USB-IF contact spec not read); loads nominal M2 and +10 %;
RON U5 45 mOhm max and U6 120 mOhm max are DS maxima over temperature (not scaled again); LMBR4010 0.60 V (MFR).
Also: the largest cable loop resistance (VBUS + GND) that still gives 4.50 V at the 5V loads (cable rule input)."""
R_AWG = {24: 0.0842, 20: 0.0333}
def run(vs, cable_loop, rcon, kcu, kload, i3=0.500):
    I5 = 0.268 * kload; i3 = i3 * kload
    rboard_in = (0.0071 + 0.002 + 0.0042) * kcu          # J1->JP5->U5 copper (JP5 ~2 mOhm ASSUME)
    rc = cable_loop * kcu + rcon + rboard_in + 0.045
    rx = (0.030 + 0.0033 + 0.0139) * kcu + 0.120 + 0.020 + 0.030 * kcu
    v5 = vs
    for _ in range(80):
        ix = 3.3 * i3 / (0.85 * (v5 - 0.5 * rx - 0.60)); v5 = vs - (I5 + ix) * rc
    vl = v5 - I5 * 0.0472 * kcu
    return vl, v5 - ix * rx - 0.60, I5 + ix
print("src | cable | contacts | copper temp | load | 5V loads (>=4.50) | SGM6029 VIN (>=3.41) | I")
for vs in (4.75, 5.00):
    for cn, loop in (("0.5 m 24 AWG", 2 * 0.5 * R_AWG[24]), ("1.0 m 20 AWG", 2 * 1.0 * R_AWG[20])):
        for rcon in (0.04, 0.11):
            for kcu, tn in ((1.0, "25C"), (1 + 0.00393 * 35, "60C")):
                for kl in (1.0, 1.1):
                    vl, vin, it = run(vs, loop, rcon, kcu, kl)
                    print(f"{vs:.2f} | {cn} | {rcon:.2f} | {tn} | x{kl:.1f} | {vl:.3f} ({1000*(vl-4.5):+.0f} mV) {'PASS' if vl>=4.5 else 'FAIL'} | {vin:.2f} ({1000*(vin-3.41):+.0f}) | {it*1000:.0f} mA")
print("\nLargest cable loop R (VBUS+GND, at its operating temperature) for 4.50 V at the loads, contacts 0.11 ohm, copper 60 C, load x1.1:")
for vs in (4.75, 4.90, 5.00):
    lo, hi = 0.0, 2.0
    for _ in range(60):
        m = (lo + hi) / 2
        if run(vs, m, 0.11, 1 + 0.00393 * 35, 1.1)[0] >= 4.5: lo = m
        else: hi = m
    print(f"  source {vs:.2f} V: cable loop <= {lo*1000:.0f} mOhm at 25 C ({lo*1137.6:.0f} at 60 C); 0.5 m 24 AWG = {2*0.5*R_AWG[24]*1000:.0f} mOhm at 25 C")
