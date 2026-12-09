"""X3 / X6 / X11 worst-case numbers (CALC). Labels: DS datasheet, MFR maker page, ASSUME guess. Not a test."""
import math
VF_LMBR, ETA = 0.60, 0.85                       # MFR listing; ASSUME
I5 = 0.305; I3 = 0.420                          # M2 board 5V loads; 3V3 (#938 40 mA ASSUME)
R24 = 0.0842                                    # ohm/m 24 AWG copper table (CALC basis)
def solve(vb, rc, rb):
    v = vb
    for _ in range(60):
        v = vb - (3.3*I3/(ETA*(v-VF_LMBR)) + I5)*rc
    return v, v - I5*rb, 3.3*I3/(ETA*(v-VF_LMBR)) + I5
print("== X3: 1 m 24 AWG (VBUS+GND = 2 m), no requirement relaxed")
print("contacts/copper ASSUME (no DS): bank USB-A pair, XIAO USB-C pair + VBUS copper, header+socket pair, board traces")
fuses = {"0251002 2 A": 0.0473, "0251001 1 A": 0.128, "0251.750 0.75 A": 0.175}   # MFR cold R (Littelfuse 251, extract)
contact = {"best": (0.020, 0.030, 0.010, 0.010), "mid": (0.030, 0.060, 0.020, 0.020), "worst": (0.050, 0.100, 0.030, 0.030)}
RON = 0.079                                     # TPS22918 DS max -40..105 C
for vb in (4.75, 5.00):
    for cn, (rbk, rx, rh, rt) in contact.items():
        for fn, rf in fuses.items():
            rc = 2*1.0*R24 + rbk + rx
            rb = rh + rt + rf + RON
            vbus, v5, it = solve(vb, rc, rb)
            flag = "PASS" if v5 >= 4.5 else "FAIL"
            print(f" bank {vb:.2f} contacts {cn:5s} fuse {fn:16s}: pin14 {it*1000:.0f} mA, VBUS {vbus:.3f}, board 5V {v5:.3f} V {flag} (margin {1000*(v5-4.5):+.0f} mV)")
print("\n== X6: hot-plug ringing, 2nd-order step model (CALC; L and XIAO C are ASSUME)")
for L in (0.5e-6, 1.0e-6, 2.0e-6):             # cable loop inductance for 1 m: ASSUME
    for C in (2e-6, 5e-6):                      # C ahead of switch: XIAO C10 1 uF + unknown + our CIN 1 uF
        R = 2*R24 + 0.05 + 0.06                  # cable + mid contacts (ASSUME)
        z = R/2*math.sqrt(C/L)
        os = math.exp(-math.pi*z/math.sqrt(1-z*z)) if z < 1 else 0.0
        print(f" L {L*1e6:.1f} uH C {C*1e6:.0f} uF R {R:.2f} ohm: zeta {z:.2f}, overshoot {os*100:.0f} % -> peak {5.25*(1+os):.2f} V from a 5.25 V bank; snubber for zeta~0.7 needs R ~{math.sqrt(L/C):.2f} ohm and C >= {4*C*1e6:.0f} uF (total ahead of switch would exceed 10 uF: {'YES' if 5*C > 10e-6 else 'no'})")
print("Lossless bound: 2 x 5.25 = 10.5 V. XIAO VUSB abs 6.0 V (Seeed DS), TPS22918 VIN abs 6 V (DS).")
print("\n== X6: TPS22918 start-up, CT 2200 pF, bulk 100 uF")
for ct_tol in (0.95, 1.05):                      # C0G +/-5 % ASSUME
    for k in (0.7, 1.3):                          # SR formula spread: typ only in DS -> +/-30 % ASSUME
        tr = (0.55*2200*ct_tol + 30)*5.0*1e-6*k
        for cb in (80e-6, 120e-6):                # 100 uF +/-20 % (ASSUME, part not chosen; DC-bias derating ignored = upper bound)
            print(f" CT x{ct_tol:.2f}, SR x{k:.1f}: tR {tr*1e3:.2f} ms, C {cb*1e6:.0f} uF -> inrush {cb*5/tr*1000:.0f} mA + load current during ramp (<= {I5*1000:.0f} mA)")
print("\n== X11: fuse vs bank OCP vs TPS22918 (DS IMAX 2 A at 70 C; IPLS 2.5 A <300 us 2 %)")
for name, i2t in (("0251001 1 A", 0.256), ("0251002 2 A", 0.405)):
    for ifault in (2.0, 3.0, 5.0):
        print(f" {name} melting I2t {i2t} A2s (MFR nominal): at {ifault:.0f} A pre-arc ~{1000*i2t/ifault**2:.0f} ms (adiabatic estimate; real time longer at low overload)")
print(" TPS22918 IPLS window is 0.3 ms -> no Pico fuse protects it above 2.5 A. Needs bank OCP <= 2 A (documented) or a current-limited switch.")
print("\n== X3: bank minimum needed, worst contacts, 1 m 24 AWG")
rc = 2*R24 + 0.05 + 0.10
for fn, rf in (("0251002 2 A", 0.0473), ("0251001 1 A", 0.128)):
    rb = 0.03 + 0.03 + rf + RON
    lo, hi = 4.5, 5.2
    for _ in range(50):
        m = (lo + hi)/2
        if solve(m, rc, rb)[1] < 4.5: lo = m
        else: hi = m
    print(f" fuse {fn}: bank must stay >= {hi:.3f} V at ~0.72 A")
