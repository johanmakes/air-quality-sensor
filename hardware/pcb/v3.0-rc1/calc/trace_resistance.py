"""CAD-derived DC resistance of the v3.0 input/5V copper (CALC). Copper 35 um (1 oz, ASSUME: fab default),
rho 1.72e-8 ohm*m at 20 C (copper table), via 0.4 mm drill: 1 mOhm each (ASSUME). Shortest path on track graph.
Usage: python3 trace_resistance.py <board.kicad_pcb>"""
import sys, heapq, collections, pcbnew
RHO, T, RVIA = 1.72e-8, 35e-6, 0.001
b = pcbnew.LoadBoard(sys.argv[1])
def key(p, layer): return (round(pcbnew.ToMM(p.x), 2), round(pcbnew.ToMM(p.y), 2), layer)
G = collections.defaultdict(list)
def edge(a, c, r): G[a].append((c, r)); G[c].append((a, r))
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        a, c = key(t.GetPosition(), "F"), key(t.GetPosition(), "B")
        edge(a, c, RVIA); G[a]; continue
    lay = "F" if t.GetLayer() == pcbnew.F_Cu else "B"
    r = RHO * pcbnew.ToMM(t.GetLength())*1e-3 / (pcbnew.ToMM(t.GetWidth())*1e-3 * T)
    edge(key(t.GetStart(), lay), key(t.GetEnd(), lay), r)
# NOTE: T-junctions (a track ending mid-way on another) are not modelled; such paths show "nan" and are estimated by hand.
def pad_nodes(ref, num):
    p = [q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber() == num][0]
    out = []
    for n in list(G):
        x, y, l = n
        if p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))): out.append(n)
    return out
# pad copper joins every track end inside it (both layers for THT pads): 0 ohm (ASSUME)
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNetname() not in ("VBUS_IN", "VBUS_F", "5V", "XIAO_D", "XIAO_5V"): continue
        hit = [n for n in list(G) if p.HitTest(pcbnew.VECTOR2I(pcbnew.FromMM(n[0]), pcbnew.FromMM(n[1])))
               and (n[2] == "F" if p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD else True)]
        for x in hit[1:]: edge(hit[0], x, 0.0)
def R(a, c):
    src, dst = pad_nodes(*a), set(pad_nodes(*c))
    d = {s: 0.0 for s in src}; h = [(0.0, s) for s in src]
    while h:
        r, n = heapq.heappop(h)
        if n in dst: return r
        if r > d.get(n, 9): continue
        for m, w in G[n]:
            if r + w < d.get(m, 9): d[m] = r + w; heapq.heappush(h, (r + w, m))
    return float("nan")
pairs = [("VBUS_IN J1.A9 -> F1", ("J1", "A9"), ("F1", "1")),
         ("VBUS_IN J1.B9 -> F1", ("J1", "B9"), ("F1", "1")),
         ("VBUS_IN J1.A9 -> D3 (clamp)", ("J1", "A9"), ("D3", "2")),
         ("VBUS_F F1 -> U5 VIN", ("F1", "2"), ("U5", "1")),
         ("5V U5 -> J8 PMS5003", ("U5", "6"), ("J8", "1")),
         ("5V U5 -> J5 MiCS", ("U5", "6"), ("J5", "1")),
         ("5V U5 -> BZ1", ("U5", "6"), ("BZ1", "1")),
         ("5V U5 -> U2 AHCT125", ("U5", "6"), ("U2", "14")),
         ("5V U5 -> C1 bulk", ("U5", "6"), ("C1", "1")),
         ("5V U5 -> U6 VIN", ("U5", "6"), ("U6", "1")),
         ("XIAO_D U6 VOUT -> JP1.1", ("U6", "6"), ("JP1", "1")),
         ("XIAO_5V JP1.2 -> XIAO pin 14", ("JP1", "2"), ("U1", "14"))]
for name, a, c in pairs:
    print(f"{name:32s} {R(a, c)*1000:6.1f} mOhm")
print("GND return: both layers are poured GND; its resistance is not computed here (UNKNOWN, small vs traces: ASSUME).")
