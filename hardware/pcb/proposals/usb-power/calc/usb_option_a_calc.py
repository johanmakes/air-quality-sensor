"""Round 25: worst-case budget for option (a): bank -> XIAO USB-C -> VBUS (pin 14) -> our board loads. CALC; labelled."""
AWG = {20: 0.0333, 24: 0.0842, 28: 0.213}   # ohm/m per conductor, copper tables (CALC basis)
I5_LOADS = 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003   # board 5V M2 loads (v2.1 budget: DS/MFR/ASSUME)
I3_PK = 0.420                                             # 3V3 M2 with #938 40 mA ASSUME
VF_LMBR = 0.60                                            # MFR listing, If unstated
def i_xiao(vbus):  # SGM6029 eta 0.85 ASSUME
    return 3.3 * I3_PK / (0.85 * (vbus - VF_LMBR))
cases = {  # (cable AWG, len, bank conn, XIAO conn+VBUS copper, header+socket, board trace, fuse, load switch)
  "low":     (20, 0.5, 0.020, 0.030, 0.010, 0.010, 0.0473, 0.052),
  "nominal": (24, 1.0, 0.030, 0.060, 0.020, 0.020, 0.0473, 0.059),
  "high":    (28, 1.0, 0.050, 0.100, 0.030, 0.030, 0.0473, 0.080),
}
print("labels: cable CALC (gauge ASSUME); connectors, XIAO VBUS copper, header, traces ASSUME; fuse 0251002 cold DS; load switch TPS22918 RON 52 typ / 59 max 25C DS, 80 high ASSUME (temperature)")
for vb in (4.75, 5.00):
    for k, (awg, L, rbk, rx, rh, rt, rf, rsw) in cases.items():
        r_common = 2 * L * AWG[awg] + rbk + rx          # carries XIAO + board load current
        r_board = rh + rt + rf + rsw                     # carries board load current only
        vbus = vb
        for _ in range(30):
            vbus = vb - (i_xiao(vbus) + I5_LOADS) * r_common
        v5 = vbus - I5_LOADS * r_board
        print(f"bank {vb:.2f} | {k:7s} total via pin14 {(i_xiao(vbus)+I5_LOADS)*1000:.0f} mA "
              f"(XIAO {i_xiao(vbus)*1000:.0f}, loads {I5_LOADS*1000:.0f}); VBUS at XIAO {vbus:.2f} V; board 5V loads {v5:.2f} V; "
              f"SGM6029 VIN {vbus-VF_LMBR:.2f} V")
print("SGM6029 (REV.A.1): RDS(on) high side 310 mOhm max at VIN 3.6 V; 3V3 -2 pct = 3.234 V; for regulation VIN >= 3.234 + 0.42*(0.31+0.10 L DCR ASSUME) = %.2f V" % (3.234 + 0.42*0.41))
