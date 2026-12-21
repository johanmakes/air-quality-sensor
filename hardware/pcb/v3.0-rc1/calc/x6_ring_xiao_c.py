"""X6 ring re-check with the XIAO's own capacitance (CALC; second-order step model, lossless diode, ASSUME L).
XIAO v1.4 schematic (MFR screenshot, values to confirm in PDF): C10 1 uF on VBUS; C3 2.2 uF + C4 4.7 uF on VIN behind
LMBR4010 (they charge through the diode at plug-in, so they load the ring on the way up). Our board: C15 1 uF.
Ceramic DC-bias derating is UNKNOWN: effective C taken as 50-100 % (ASSUME)."""
import math
R = 2*0.0842 + 0.05 + 0.06        # 1 m 24 AWG loop + mid contacts (ASSUME)
for cfac in (0.5, 1.0):
    C = (1.0 + 2.2 + 4.7 + 1.0) * 1e-6 * cfac
    for L in (0.5e-6, 1e-6, 2e-6):
        z = R/2*math.sqrt(C/L); os = math.exp(-math.pi*z/math.sqrt(1-z*z)) if z < 1 else 0
        print(f"C_eff {C*1e6:4.1f} uF  L {L*1e6:.1f} uH  zeta {z:.2f}  overshoot {100*os:3.0f} %  peak from 5.00 V {5*(1+os):.2f} V, from 5.25 V {5.25*(1+os):.2f} V")
print("Without our board (no C15): same ring at the XIAO, C lower by 1 uF -> slightly less damped. The ring exists for any XIAO on any cable.")
