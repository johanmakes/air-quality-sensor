"""USB power-bank architecture budget (proposal). CALC only; inputs labelled. Nothing measured."""
# 3V3 loads (same evidence as v2.1 calc/aqs_v21_calc.py, OLED replaced by Adafruit #938)
OLED_TYP = 0.025   # MFR Adafruit 938 page "~25 mA in practice"
OLED_PK  = 0.040   # MFR "~40 mA on average" - NOT a maximum; full-on UNKNOWN (ASSUME 40 mA)
I3_TYP = 0.100 + 0.010 + OLED_TYP + 0.001 + 0.0005    # Wi-Fi idle MFR, XIAO ASSUME, BME680 DS, pull-ups CALC
I3_PK  = 0.340 + 0.020 + OLED_PK + 0.018 + 0.002      # TX DS 340 mA
I5_M1 = 0.100 + 0.035 + 0.005 + 0.0015                # PMS DS, MiCS MFR, SK6812 DS/ASSUME, AHCT DS
I5_M2 = 0.100 + 0.100 + 0.035 + 0.037 + 0.030 + 0.003 # + fan start ASSUME, LED white, buzzer MFR
VF_D1 = (0.30, 0.45)   # 1N5817 DS (typ-ish at low I / <=0.45 V at 1 A)
VF_X = 0.60            # XIAO internal diode ASSUME worst (as v2.1 calc)
def xiao_in(i3, v5, eta, vf):
    vin = v5 - vf - VF_X
    return 3.3 * i3 / (eta * vin)
print("Board 5V source: USB bank, VBUS 4.75-5.25 V at the source (USB 2.0 spec, not re-read: ASSUME)")
R_CABLE = (0.10, 0.30)  # round-trip cable + connectors, ASSUME (1 m cable; real value UNKNOWN)
R_PTC = (0.05, 0.15)    # fuse/PTC hold resistance, ASSUME (part not chosen)
for name, i3, i5, eta, vf in [("M1 all on", I3_TYP, I5_M1, 0.88, VF_D1[0]), ("M2 peak", I3_PK, I5_M2, 0.85, VF_D1[1])]:
    # iterate: XIAO input current depends on board 5V
    v5 = 4.75
    for _ in range(5):
        it = xiao_in(i3, v5, eta, vf) + i5
        v5 = 4.75 - it * (R_CABLE[1] + R_PTC[1])
    i_nom = xiao_in(i3, 5.0, eta, vf) + i5
    print(f"{name}: 3V3 {i3*1000:.0f} mA; 5V current {i_nom*1000:.0f} mA at 5.00 V, {it*1000:.0f} mA at worst;"
          f" board 5V worst {v5:.2f} V (bank 4.75 V, R {R_CABLE[1]+R_PTC[1]:.2f} ohm); "
          f"best-case drop {i_nom*(R_CABLE[0]+R_PTC[0]):.2f} V")
i_m1 = xiao_in(I3_TYP, 5.0, 0.88, VF_D1[0]) + I5_M1
p_m1 = 5.0 * i_m1
print(f"M1 power at 5 V: {p_m1:.2f} W")
for mah in (5000, 10000, 20000):
    for eff in (0.80, 0.90):
        wh = 3.7 * mah / 1000 * eff
        print(f"  bank {mah} mAh (3.7 V cell rating) x {eff:.2f} (ASSUME) = {wh:.1f} Wh -> M1 {wh/p_m1:.1f} h")
print("M4 low-power mode (v2.1 calc): about 89 mA at 5 V -> below many banks' auto-off thresholds? UNKNOWN per bank")
