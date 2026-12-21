import pcbnew, csv, sys
b=pcbnew.LoadBoard(sys.argv[1])
old={r[0]:r for r in csv.reader(open(sys.argv[2])) if r and not r[0].startswith('#') and r[0]!='Designator'}
excl=lambda r: r[:1]=='H' or r[:2]=='TP' or r in ('JP3','JP4','JP5','JP6','JP7','JP8','F1','D3','D4')
rows=[]
for f in b.GetFootprints():
    r=f.GetReference()
    if excl(r): continue
    p=f.GetPosition()
    rows.append([r,f"{pcbnew.ToMM(p.x):.3f}mm",f"{-pcbnew.ToMM(p.y):.3f}mm","Top" if f.GetLayer()==pcbnew.F_Cu else "Bottom",f"{f.GetOrientationDegrees():.1f}"])
rows.sort(key=lambda x:x[0])
with open(sys.argv[3],'w',newline='') as fh:
    fh.write("# REVIEW ONLY - NOT FOR MANUFACTURE - NOT VALIDATED - AQS v3.0-rc4 2026-12-14 - rotations NOT checked against JLC assembly preview\n")
    w=csv.writer(fh); w.writerow(["Designator","Mid X","Mid Y","Layer","Rotation"]); w.writerows(rows)
new={r[0]:r for r in rows}
print("count old/new",len(old),len(new))
for k in sorted(set(old)|set(new)):
    if old.get(k)!=new.get(k): print("DIFF",k,old.get(k),"->",new.get(k))
