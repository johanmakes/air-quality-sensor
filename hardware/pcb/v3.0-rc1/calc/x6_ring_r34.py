"""Round 34 X6: ring waveform at U5 IN with the J1 snubber in CAD (R26 1 ohm + C19 4.7 uF; eff. 2.5-4.7 uF ASSUME)
and C15 1 uF (eff. 0.6-1.0 uF ASSUME). Step sources 5.25 V and 5.5 V (USB-C max). Same lumped model as r33.
Reports: peak, max rise/fall slope, time above OVLO thresholds (5.52 V min / 5.89 V max, CALC from DS + 1 % R),
settling time to +/-2 %, peak of EN and OVLO pins (dividers 150k/540k and 100k/474k). One step only:
contact bounce = repeated steps, each like this one if the caps discharge between bounces (worst case)."""
import math
def sim(Vs, R, L, C1, Rs, Cs, T=200e-6, dt=2e-9):
    i = v = vc = 0.0; out = dict(vmax=0, up=0, dn=0, t_ov_min=0, t_ov_max=0, t_settle=0)
    t = 0
    while t < T:
        isn = (v - vc) / Rs
        di = (Vs - R * i - v) / L; dv = (i - isn) / C1; dvc = isn / Cs
        i += di * dt; v += dv * dt; vc += dvc * dt
        out["vmax"] = max(out["vmax"], v); out["up"] = max(out["up"], dv); out["dn"] = min(out["dn"], dv)
        if v > 5.52: out["t_ov_min"] += dt
        if v > 5.89: out["t_ov_max"] += dt
        if abs(v - Vs) > 0.02 * Vs: out["t_settle"] = t
        t += dt
    return out
rows = []
for Vs in (5.25, 5.50):
    for Lc, awg in ((0.5, 0.0842), (1.0, 0.0333)):
        R = 2 * Lc * awg + 0.07
        for Lh in (0.5e-6 * Lc + 0.2e-6, 2.0e-6 * Lc + 0.2e-6):
            for C1 in (0.6e-6, 1.0e-6):
                for Cs in (2.5e-6, 4.7e-6):
                    o = sim(Vs, R, Lh, C1, 1.0, Cs)
                    rows.append((Vs, Lc, Lh, C1, Cs, o))
                    print(f"Vs {Vs} cable {Lc} m L {Lh*1e6:.2f} uH C15 {C1*1e6:.1f} Cs {Cs*1e6:.1f}: peak {o['vmax']:.2f} V, "
                          f"slope +{o['up']/1e6:.1f}/{o['dn']/1e6:.1f} V/us, >5.52 V {o['t_ov_min']*1e6:.1f} us, >5.89 V {o['t_ov_max']*1e6:.1f} us, "
                          f"settle 2 % {o['t_settle']*1e6:.1f} us, EN pin {o['vmax']*150/540:.2f} V, OVLO pin {o['vmax']*100/474:.2f} V")
pk = max(r[5]['vmax'] for r in rows); up = max(r[5]['up'] for r in rows); dn = min(r[5]['dn'] for r in rows)
print(f"\nSUMMARY: peak {min(r[5]['vmax'] for r in rows):.2f}-{pk:.2f} V vs IN abs max 28 V; rise {up/1e6:.1f} V/us vs 100; fall {dn/1e6:.1f} V/us vs -10;"
      f" EN pin max {pk*150/540:.2f} V and OVLO pin max {pk*100/474:.2f} V vs 6.5 V abs; settle <= {max(r[5]['t_settle'] for r in rows)*1e6:.0f} us;"
      f" time above OVLO max threshold <= {max(r[5]['t_ov_max'] for r in rows)*1e6:.1f} us.")
