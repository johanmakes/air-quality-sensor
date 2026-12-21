"""Round 35 X11: independent backup if U5 fails IN-OUT short. CALC from DS tables; charger OCP UNKNOWN.
Fuse data: Littelfuse 466 series DS (rev 05/18/15): nominal cold R, opening 100 % >= 4 h, 200 % <= 5 s, 300 % <= 0.2 s,
re-rate 0.75 for continuous use and x0.80 at 70 C (DS example) -> 0.60 at 70 C; 60 C taken as 0.65 (ASSUME, between curve points).
Normal worst load 0.866 A (x3_full_r35). Fault: U5 shorted + a 5V-side short -> current = charger OCP (UNKNOWN; Type-C 3 A
source may limit anywhere above 3 A, fold back, or hiccup). Opening between 100 % and 200 % is NOT specified by the DS."""
fuses = [("0466001.5 (1.5 A)", 1.5, 0.046), ("0466002 (2 A)", 2.0, 0.030), ("0466003 (3 A)", 3.0, 0.019)]
I_norm = 0.866
print("Fuse | continuous limit at 60 C (0.65x) | normal 0.866 A ok? | opens <= 5 s at | opens <= 0.2 s at | X3 extra drop")
for n, r, rc in fuses:
    print(f"{n} | {0.65*r:.2f} A | {'yes' if 0.65*r >= I_norm else 'NO'} | >= {2*r:.1f} A | >= {3*r:.1f} A | {I_norm*rc*1000:.0f} mV (nominal R)")
print("\nCoordination with U5 (normal case): U5 limits at ILIM 1.80-2.20 A then turns off (fast response, ITIMER open) and auto-retries")
print("every ~110 ms (DS), so the average fuse current in a limited overload is far below 1.5 A (CALC) -> fuse not expected to open.")
print("Backup effectiveness (U5 shorted): a fuse only opens if the charger delivers >= 200 % of rating for 5 s.")
for n, r, rc in fuses:
    print(f"  {n}: needs a source that holds >= {2*r:.1f} A; a 3 A USB-C charger that limits at 3.0-3.5 A would {'open it' if 2*r <= 3.0 else 'NOT reliably open it'} (OCP UNKNOWN)")
print("\nOVP crowbar idea (fuse + SCR/zener crowbar on VBUS_F, NOT in CAD):")
print("  - Ahead of U5 the plug-in ring reaches 5.75-7.56 V (x6_ring_r34) -> a crowbar set below ~6 V would fire on normal plug-in (nuisance).")
print("  - Behind U5 (on 5V) the ring is blocked in normal use; it only matters when U5 is shorted, where 110 uF on 5V damps the ring.")
print("  - It must then carry the charger's short-circuit current until the fuse opens; with an unknown/fold-back OCP the fuse may never open")
print("    and the crowbar must survive indefinitely (e.g. 3 A x ~1 V = ~3 W): needs a part rated for that; none chosen.")
