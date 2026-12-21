"""Round 33 X6: plug-in ring at J1 with and without an RC snubber (CALC only, nothing measured).
Model: ideal step source Vs -> R (cable both conductors + contacts 0.07 ohm ASSUME) -> L (cable, ASSUME) -> node IN.
At IN: C15 (eff. 0.6-1.0 uF, ASSUME derating) and optional snubber Rs + Cs (Cs eff. 2.5-4.7 uF, ASSUME derating of 4.7 uF 25 V).
U5/eFuse input is assumed off (no load) during the first ring (turn-on delay, DS). RK4 time-step simulation."""
import math
def sim(Vs, R, L, C1, Rs=None, Cs=None, T=60e-6, dt=2e-9):
    i = v = vs_ = 0.0; vmax = 0; dvmax = 0; dvmin = 0; prs_max = 0; ers = 0; imax = 0
    def f(i, v, vc):
        isn = (v - vc)/Rs if Rs else 0.0
        di = (Vs - R*i - v)/L
        dv = (i - isn)/C1
        dvc = isn/Cs if Rs else 0.0
        return di, dv, dvc, isn
    t = 0
    while t < T:
        k1 = f(i, v, vs_); k2 = f(i+dt/2*k1[0], v+dt/2*k1[1], vs_+dt/2*k1[2])
        k3 = f(i+dt/2*k2[0], v+dt/2*k2[1], vs_+dt/2*k2[2]); k4 = f(i+dt*k3[0], v+dt*k3[1], vs_+dt*k3[2])
        i += dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); v += dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); vs_ += dt/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2])
        dvmax = max(dvmax, k1[1]); dvmin = min(dvmin, k1[1]); vmax = max(vmax, v); imax = max(imax, i)
        if Rs:
            p = k1[3]**2*Rs; prs_max = max(prs_max, p); ers += p*dt
        t += dt
    return vmax, (dvmax, dvmin), imax, prs_max, ers
Vs = 5.25
print("Source 5.25 V step (USB-C max 5.5 V would scale peaks by 5.5/5.25 = 1.048).")
for Lc, awg in ((0.5, 0.0842), (1.0, 0.0842), (1.0, 0.0333)):
    R = 2*Lc*awg + 0.07
    for Lh in (0.5e-6*Lc + 0.2e-6, 2.0e-6*Lc + 0.2e-6):
        for C1 in (0.6e-6, 1.0e-6):
            v0, dv0, i0, _, _ = sim(Vs, R, Lh, C1)
            line = f"cable {Lc} m R {R:.3f} L {Lh*1e6:.2f} uH C15 {C1*1e6:.1f} uF | no snubber: peak {v0:.2f} V dV/dt +{dv0[0]/1e6:.1f}/{dv0[1]/1e6:.1f} V/us Ipk {i0:.1f} A"
            for Rs, Cs in ((1.0, 2.5e-6), (1.0, 4.7e-6), (0.5, 4.7e-6), (2.2, 4.7e-6)):
                v1, dv1, i1, p1, e1 = sim(Vs, R, Lh, C1, Rs, Cs)
                line += f" | Rs {Rs} Cs {Cs*1e6:.1f}: {v1:.2f} V, +{dv1[0]/1e6:.1f}/{dv1[1]/1e6:.1f} V/us, Ipk {i1:.1f} A, P_Rs pk {p1:.1f} W, E_Rs {e1*1e6:.0f} uJ"
            print(line)
print("Rs energy per plug-in is about 1/2*Cs*V^2 (65 uJ for 4.7 uF at 5.25 V); no steady dissipation (DC blocked by Cs).")
print("Rs pulse rating: UNKNOWN until a resistor DS is read. Cs/C15 25 V rating vs <= 10.4 V peak: OK (>2x VIN per TPS25947 DS 8.3.1).")
print("Total input C nominal: C15 1 uF + Cs 4.7 uF = 5.7 uF (< 10 uF).")
print("TPS25947 IN abs max: 28 V, rising slew 100 V/us max, falling 10 V/us max (DS SLVSFC9C 6.1). TPS22918 VIN abs max 6 V (DS).")
