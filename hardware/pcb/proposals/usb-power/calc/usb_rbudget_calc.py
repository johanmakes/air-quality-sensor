"""Round 24: explicit input resistance budget and board 5V at M2 (CALC; labelled inputs). Nothing measured."""
# Copper wire resistance per conductor (standard annealed copper tables, 20 C; CALC basis)
AWG_OHM_PER_M = {20: 0.0333, 22: 0.0530, 24: 0.0842, 26: 0.134, 28: 0.213}
cases = {
 #            conn_board conn_bank  cable_AWG len_m  protect   traces
 "low":      (0.020,     0.020,     20,       0.5,   0.0473,   0.010),  # 0251002 fuse cold 47.3 mOhm (DS S11)
 "nominal":  (0.040,     0.030,     24,       1.0,   0.100,    0.020),  # PTC hold R ASSUME 0.1
 "high":     (0.080,     0.050,     28,       1.0,   0.250,    0.030),  # PTC ASSUME 0.25, cheap 28 AWG cable
}
labels = "connector contacts round trip ASSUME (connector DS not read); cable = 2 conductors x length (CALC from AWG table, gauge ASSUME); protection: fuse DS / PTC ASSUME; traces ASSUME"
I_M2_NOM = 0.718   # usb_power_calc.py at 5.00 V
I3_PK = 0.420
def i_m2(v5):  # XIAO branch rises as board 5V falls (D1 0.45 V DS max, LMBR4010 0.6 V MFR listing, eta 0.85 ASSUME)
    vin = v5 - 0.45 - 0.60
    return 3.3 * I3_PK / (0.85 * vin) + (0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003)
print(labels)
for vbank in (4.75, 5.00):
    for k, (cb, ck, awg, L, prot, tr) in cases.items():
        r = cb + ck + 2 * L * AWG_OHM_PER_M[awg] + prot + tr
        v5 = vbank
        for _ in range(20):
            v5 = vbank - i_m2(v5) * r
        print(f"bank {vbank:.2f} V | {k:8s} R_total {r:.3f} ohm (cable {awg} AWG {L} m = {2*L*AWG_OHM_PER_M[awg]:.3f}) "
              f"-> M2 {i_m2(v5)*1000:.0f} mA, board 5V {v5:.2f} V, XIAO regulator input {v5-1.05:.2f} V")
# required R for 4.5 V at M2
for vbank in (4.75, 4.90, 5.00):
    i = i_m2(4.5)
    print(f"bank {vbank:.2f} V: R_total must be <= {(vbank-4.5)/i:.3f} ohm for board 5V >= 4.50 V at M2 ({i*1000:.0f} mA) [preliminary CALC target]")
