"""Gate 5: compare exported Gerbers/drill with the KiCad board. CAD-vs-CAD consistency only (not a fab DFM)."""
import sys, re, os, glob, collections, pcbnew
G, PCB = sys.argv[1], sys.argv[2]
b = pcbnew.LoadBoard(PCB)
mm = pcbnew.ToMM
ok = True
def chk(cond, msg):
    global ok; ok &= bool(cond); print(("PASS " if cond else "FAIL ") + msg)
# 1 layers
need = ["F_Cu.gtl", "B_Cu.gbl", "F_Mask.gts", "B_Mask.gbs", "F_Silkscreen.gto", "B_Silkscreen.gbo", "F_Paste.gtp", "Edge_Cuts.gm1"]
for n in need: chk(os.path.exists(os.path.join(G, "aqs-" + n)), f"layer file present: {n}")
chk(b.GetCopperLayerCount() == 2, f"board copper layers = {b.GetCopperLayerCount()} (2 expected)")
# 2 outline extents
def extents(fn):
    s = open(fn).read(); fmt = re.search(r"%FSLAX(\d)(\d)Y", s); dec = int(fmt.group(2))
    xs, ys = [], []
    for m in re.finditer(r"^X(-?\d+)Y(-?\d+)", s, re.M): xs.append(int(m.group(1)) / 10**dec); ys.append(int(m.group(2)) / 10**dec)
    return min(xs), min(ys), max(xs), max(ys)
ex = extents(os.path.join(G, "aqs-Edge_Cuts.gm1"))
bb = b.GetBoardEdgesBoundingBox()
w_g, h_g = ex[2] - ex[0], ex[3] - ex[1]; w_b, h_b = mm(bb.GetWidth()), mm(bb.GetHeight())
chk(abs(w_g - w_b) < 0.2 and abs(h_g - h_b) < 0.2, f"outline {w_g:.2f} x {h_g:.2f} mm (Gerber, line centres) vs board {w_b:.2f} x {h_b:.2f} mm (incl. line width)")
# 3 drills
def drills(fn):
    s = open(fn).read(); tools = {}; cur = None; cnt = collections.Counter()
    for line in s.splitlines():
        m = re.match(r"T(\d+)C([\d.]+)", line)
        if m: tools[m.group(1)] = float(m.group(2)); continue
        m = re.match(r"T(\d+)$", line)
        if m: cur = m.group(1); continue
        if line.startswith("X") or line.startswith("Y") or line.startswith("G85"): cnt[tools.get(cur)] += 1
        elif re.match(r"^G0[01]", line) or line.startswith("M15"): pass
    return cnt
pth = drills(os.path.join(G, "aqs-PTH.drl")); npth = drills(os.path.join(G, "aqs-NPTH.drl"))
bp = collections.Counter(); bn = collections.Counter()
for f in b.GetFootprints():
    for p in f.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: bp[round(mm(p.GetDrillSize().x), 3)] += 1
        elif p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH: bn[round(mm(p.GetDrillSize().x), 3)] += 1
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA": bp[round(mm(t.GetDrillValue()), 3)] += 1
print("PTH drill file:", dict(pth), " board PTH pads+vias:", dict(bp))
print("NPTH drill file:", dict(npth), " board NPTH pads:", dict(bn))
chk(sum(pth.values()) == sum(bp.values()), f"PTH hole count {sum(pth.values())} = board {sum(bp.values())} (slots counted once)")
chk(sum(npth.values()) == sum(bn.values()), f"NPTH hole count {sum(npth.values())} = board {sum(bn.values())}")
# 4 planes: filled zones present in copper Gerbers as regions
for n, lay in (("F_Cu.gtl", pcbnew.F_Cu), ("B_Cu.gbl", pcbnew.B_Cu)):
    s = open(os.path.join(G, "aqs-" + n)).read(); regions = s.count("G36")
    zones = [z for z in b.Zones() if z.IsOnLayer(lay) and z.IsFilled()]
    chk(regions > 0 and len(zones) > 0, f"{n}: {regions} filled regions (G36), {len(zones)} filled zone(s) on the board")
# 5 smallest features
print("Board min track width:", min(mm(t.GetWidth()) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"), "mm;",
      "min via drill:", min(mm(t.GetDrillValue()) for t in b.GetTracks() if t.GetClass() == "PCB_VIA"), "mm;",
      "min via diameter:", min(mm(t.GetWidth()) for t in b.GetTracks() if t.GetClass() == "PCB_VIA"), "mm")
print("RESULT:", "ALL PASS" if ok else "SOME FAIL")
