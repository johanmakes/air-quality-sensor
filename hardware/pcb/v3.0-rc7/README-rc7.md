# AQS v3.0-rc7: owner's chosen order revision (Dec 14, 2026, 1:28 PM PT)
NOT electrically validated. NOT approved. No qualified electrical review (owner has no reviewer).
- rc7 = rc6 + D3 Littelfuse SMAJ6.0CA (LCSC C80275; VBUS_IN TVS before the eFuse) + D4 Nexperia PESD5V0S2BT (LCSC C49338; CC1/CC2 ESD). Copper identical to rc6; BOM, CPL and silk text changed.
- Master files on the owner's PC: C:\Users\johan\Projects\aqs-v3.0-rc7 (jlc files, jlc-preview screenshots, docs\MODULES-AND-WIRING.md, docs\REVIEW-PACK.md, firmware\aqs\aqs.ino uncompiled).
- PC report: JLC DFM 0 red; JLC assembly preview OK after a D4 rotation fix in the CPL.
- DS checks : PESD5V0S2BT pins 1 K1, 2 K2, 3 common = footprint; VRWM 5 V, IRM 5 nA, Cd 35-45 pF. SMAJ6.0CA VR 6.0 V, VBR 6.67-7.37 V, VC 10.3 V @ 38.8 A, IR <= 800 uA @ VR; eFuse IN abs 28 V.
- review round 59: did NOT agree ("10.3 V not a guaranteed clamp at every transient; OVLO response/TVS-short failure need analysis"). Owner chose rc7 on the decision card anyway, after being told this.
- All rc6 open risks still apply (v3.0-rc6-candidate/README-AND-OPEN-RISKS-rc6.md), except that D3/D4 are now fitted. New: a sustained >6.7 V source makes D3 conduct hard and may fail it short.
