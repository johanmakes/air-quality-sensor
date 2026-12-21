"""Round 32 X6 ring at J1 (CALC, 2nd-order step model; L ASSUME, contact R ASSUME, ceramic derating ASSUME).
C ahead of U5 = C15 1 uF X7R (eff. 0.6-1.0 uF ASSUME) + D3 placeholder (~0.1-0.2 nF, negligible) + U5 VIN pin."""
import math
for L_cab, awg_r in ((0.5, 0.0842), (1.0, 0.0842), (1.0, 0.0333)):
    R = 2*L_cab*awg_r + 0.07
    for Ceff in (0.6e-6, 1.0e-6):
        for Lh in (0.5e-6*L_cab/1.0 + 0.2e-6, 1.0e-6*L_cab + 0.2e-6, 2.0e-6*L_cab + 0.2e-6):
            z = R/2*math.sqrt(Ceff/Lh); os = math.exp(-math.pi*z/math.sqrt(1-z*z)) if z < 1 else 0
            print(f"cable {L_cab} m R {R:.3f} ohm C {Ceff*1e6:.1f} uF L {Lh*1e6:.2f} uH: zeta {z:.2f} overshoot {100*os:.0f} % peak from 5.00 V {5*(1+os):.2f} V, 5.25 V {5.25*(1+os):.2f} V")
print("Pins on VBUS_IN/VBUS_F at plug-in: U5 VIN (abs 6 V DS), U5 ON via R18 10k (ON abs not read; VIH max 5.5 V rec. DS), C15 (25 V), J1 (48 V distributor).")
print("U5 is off for tON ~1.95 ms typ (DS, CT 1 nF): 5V loads, U6 (abs 6 V), XIAO are not on the first edge.")
