"""Round 35 X3 full worst case. CALC only, no measurement.
Source: USB vSafe5V min 4.75 V (USB Type-C R1.3 Table 4-3 note: vSinkPD_min = vNew - 750 mV, i.e. 500 mV VBUS + 250 mV GND IR drop).
Cable: USB Type-C R1.3 s4.4.1: max IR drop VBUS 500 mV, GND 250 mV at the cable's max rated current, INCLUDING the
mated contacts at each end -> a compliant 3 A cable is <= 0.250 ohm loop (VBUS+GND) incl. contacts (spec limit, not typical).
The spec limit is at the cable's temperature in use (taken as already covering temperature: ASSUME).
Board: J1->U5 copper 13.3 mOhm (CAD trace calc) + round-34 hand trace ~3 mOhm, x1.137 at 60 C.
U5 RON 45 mOhm max (DS, -40..125 C). Optional F1 fuse (Littelfuse 466 nominal cold R, DS rev 05/18/15; max not given).
5V loads 268 mA nominal (M2), x1.1; 3V3 load 500 mA x1.1 through U6 (120 mOhm max) / JP1 / XIAO (LMBR4010 0.60 V) /
SGM6029 eff 0.85 (ASSUME); distribution U5 -> J8 PMS 47.2 mOhm (CAD) x1.137.
Requirement: >= 4.50 V at PMS5003 (DS min 4.5 V)."""
def run(vs, rloop, rfuse=0.0, kcu=1.137, kl=1.1, i3=0.500, r_dist=0.0472, r_board=0.0163, ron=0.045):
    I5 = 0.268 * kl; i3 *= kl
    rc = rloop + r_board * kcu + rfuse + ron
    rx = (0.030 + 0.0033 + 0.0139) * kcu + 0.120 + 0.020 + 0.030 * kcu
    v5 = vs
    for _ in range(100):
        ix = 3.3 * i3 / (0.85 * (v5 - 0.5 * rx - 0.60)); v5 = vs - (I5 + ix) * rc
    return v5 - I5 * r_dist * kcu, I5 + ix
def need_vs(rloop, **k):
    lo, hi = 4.0, 6.0
    for _ in range(60):
        m = (lo + hi) / 2
        if run(m, rloop, **k)[0] >= 4.5: hi = m
        else: lo = m
    return hi
print("Case | V at PMS (>=4.50) | margin | total I | source min needed")
cases = [
 ("Spec limits: 4.75 V source, 3 A Type-C cable at its 0.250 ohm IR-drop limit, no fuse", dict(vs=4.75, rloop=0.250)),
 ("Same + F1 = 466 1.5 A (0.046 ohm nominal)", dict(vs=4.75, rloop=0.250, rfuse=0.046)),
 ("Same + F1 = 466 2 A (0.030 ohm nominal)", dict(vs=4.75, rloop=0.250, rfuse=0.030)),
 ("Same + F1 = 466 3 A (0.019 ohm nominal)", dict(vs=4.75, rloop=0.250, rfuse=0.019)),
 ("Round-34 ASSUME cable 0.5 m 24 AWG + 0.11 ohm contacts (=0.206 ohm at 60 C)", dict(vs=4.75, rloop=0.0842*1.137+0.11)),
 ("Spec limits, 3V3 peak 350 mA instead of 500 (load reduction)", dict(vs=4.75, rloop=0.250, i3=0.350)),
 ("Spec limits, board copper halved (dist 23.6, board 8 mOhm)", dict(vs=4.75, rloop=0.250, r_dist=0.0236, r_board=0.008)),
]
for name, k in cases:
    vs = k.pop("vs"); rl = k["rloop"]; rest = {a: b for a, b in k.items() if a != "rloop"}
    v, it = run(vs, rl, **rest)
    print(f"{name} | {v:.3f} V | {1000*(v-4.5):+.0f} mV | {it*1000:.0f} mA | {need_vs(rl, **rest):.3f} V")
print("\nCopper-only gains at 0.86 A (CALC): board J1->U5 16.3 mOhm -> 8: ~8 mV; U5->PMS 47.2 -> 23.6 mOhm at 0.29 A: ~8 mV.")
print("The J1 snubber R26 is a shunt branch (VBUS_IN-R26-C19-GND); it carries no DC load current, so it is not in the series path.")
