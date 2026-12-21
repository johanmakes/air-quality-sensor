import pcbnew, csv
b=pcbnew.LoadBoard('/home/user/aqs30r4/kicad/aqs.kicad_pcb')
ROT={'U6':90,'U2':90,'J5':90,'J8':90,'J9':90,'J10':90,'JP1':90}   # iteration-1 guesses from preview ("turned 90"); direction UNVERIFIED
out=[]; log=[]
for f in sorted(b.GetFootprints(), key=lambda f:f.GetReference()):
    r=f.GetReference()
    if r[:1]=='H' or r[:2]=='TP' or r in ('JP3','JP4','JP5','JP6','JP7','JP8','F1','D3','D4'): continue
    pads=list(f.Pads()); p=f.GetPosition(); ox,oy=pcbnew.ToMM(p.x),pcbnew.ToMM(p.y); rot=f.GetOrientationDegrees()
    tht=any(pd.GetAttribute()==pcbnew.PAD_ATTRIB_PTH for pd in pads)
    if r=='U1':
        for name,pin_ok in (('U1A',lambda n:int(n)<=7),('U1B',lambda n:int(n)>=8)):
            ps=[pd for pd in pads if pd.GetNumber().isdigit() and pin_ok(pd.GetNumber())]
            xs=[pcbnew.ToMM(q.GetPosition().x) for q in ps]; ys=[pcbnew.ToMM(q.GetPosition().y) for q in ps]
            cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
            out.append([name,f"{cx:.3f}mm",f"{-cy:.3f}mm","Top","90.0"])
            log.append([name,'U1 origin',f"{ox:.3f},{-oy:.3f},{rot:.1f}",f"{cx:.3f},{-cy:.3f},90.0",f"row of {len(ps)} pins; one 1x7 socket per row; rotation guess"])
        continue
    cx,cy=ox,oy
    if tht:
        xs=[pcbnew.ToMM(q.GetPosition().x) for q in pads]; ys=[pcbnew.ToMM(q.GetPosition().y) for q in pads]
        cx=(min(xs)+max(xs))/2; cy=(min(ys)+max(ys))/2
    nr=rot if r not in ROT else (rot+ROT[r]+180)%360-180
    out.append([r,f"{cx:.3f}mm",f"{-cy:.3f}mm","Top",f"{nr:.1f}"])
    if abs(cx-ox)>1e-3 or abs(cy-oy)>1e-3 or nr!=rot:
        why=[]
        if abs(cx-ox)>1e-3 or abs(cy-oy)>1e-3: why.append("THT: origin(pin1)->pad-bbox centre")
        if nr!=rot: why.append(f"rot +{ROT[r]} (preview showed 90 deg turn; direction UNVERIFIED)")
        log.append([r,f"{ox:.3f},{-oy:.3f},{rot:.1f}",'',f"{cx:.3f},{-cy:.3f},{nr:.1f}","; ".join(why)])
with open('/tmp/cpl4/aqs-v3.0-rc4-JLC-CPL-ADJ-it1-REVIEW-ONLY-upload.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["Designator","Mid X","Mid Y","Layer","Rotation"]); w.writerows(out)
with open('/tmp/cpl4/cpl-adj-it1-changes.csv','w',newline='') as fh:
    w=csv.writer(fh); w.writerow(["Ref","original X,Y,rot","note","corrected X,Y,rot","reason"]); w.writerows(log)
print(len(out),"rows;",len(log),"changed")
