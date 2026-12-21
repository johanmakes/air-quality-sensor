import pcbnew, json, sys
b = pcbnew.LoadBoard(sys.argv[1]); mm = pcbnew.ToMM
out = {"holes": [], "fps": []}
for f in b.GetFootprints():
    ms = []
    for m in f.Models():
        ms.append({"file": m.m_Filename, "off": [m.m_Offset.x, m.m_Offset.y, m.m_Offset.z],
                   "rot": [m.m_Rotation.x, m.m_Rotation.y, m.m_Rotation.z], "scale": [m.m_Scale.x, m.m_Scale.y, m.m_Scale.z], "show": m.m_Show})
    pads = []
    for p in f.Pads():
        pads.append([p.GetNumber(), mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetDrillSize().x) if p.HasHole() else 0, int(p.GetAttribute())])
        if p.HasHole():
            out["holes"].append([mm(p.GetPosition().x), mm(p.GetPosition().y), mm(p.GetDrillSize().x), p.GetAttribute() != 3, f.GetReference()])
    out["fps"].append({"ref": f.GetReference(), "fp": str(f.GetFPID().GetLibItemName()), "x": mm(f.GetPosition().x), "y": mm(f.GetPosition().y),
                       "rot": f.GetOrientationDegrees(), "bottom": f.IsFlipped(), "models": ms, "pads": pads, "value": f.GetValue()})
for t in b.GetTracks():
    if t.GetClass() == "PCB_VIA":
        out["holes"].append([mm(t.GetPosition().x), mm(t.GetPosition().y), mm(t.GetDrillValue()), True, "via"])
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(out["holes"]), len(out["fps"]))
