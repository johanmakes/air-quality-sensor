import sys, cadquery as cq
sys.path.insert(0, "/mnt/project-files/case/v4.2")
import aqs_case_v42 as C
STEP="/mnt/project-files/pcb/v3.0-usb-candidate/3d/aqs-v3.0-rc1-assembled.step"
base = cq.importers.importStep("/mnt/project-files/case/v4.2/out/aqs-case-v4.2-base.step")
lid = cq.importers.importStep("/mnt/project-files/case/v4.2/out/aqs-case-v4.2-lid.step")
P = C.check_parts(STEP)
pcb=[];parts=[];mods=[]
for n,w in P.items():
    if not n.startswith("board STEP"): continue
    s=w.val(); b=s.BoundingBox()
    (pcb if b.xlen>80 else (mods if b.zmax-C.Z_PB>12 else parts)).append(s)
def ex(lst,n,dz=0):
    c=cq.Compound.makeCompound(lst).translate(cq.Vector(0,0,dz)); cq.exporters.export(cq.Workplane().add(c),n+".stl",tolerance=0.05,angularTolerance=0.2)
g=lambda *names:[P[k].val() for k in names]
disp=g("Display glass+LCD (MFR 6.33)","Display rear PCB + parts + standoffs (MFR 10.31 total)")
W=C.WINDOW; zf=C.Z0+C.DISP_BOTTOM+C.DISP_T
glass=[C.bbox(W[0]+0.5,W[1]+0.5,W[2]-0.5,W[3]-0.5,zf-0.02,zf+0.01).val()]
pms=g("PMS5003 (DS)")
bme=g("BME68X board 27x20 (MFR)","BME68X front parts/sensor (ASSUME 1.5)","BME68X PH2.0 socket overhang (ASSUME 4 x 6)")
ant=g("Wi-Fi FPC antenna 37.4x17.5 (MFR)")
for e,suf in ((0,""),(1,"_x")):
    ex([base.val()],"base"+suf); ex([lid.val()],"lid"+suf,68*e)
    ex(pcb,"pcb"+suf,14*e); ex(parts,"parts"+suf,14*e); ex(mods,"mods"+suf,14*e)
    ex(disp,"disp"+suf,36*e); ex(glass,"glass"+suf,36*e); ex(pms,"pms"+suf); ex(bme,"bme"+suf); ex(ant,"ant"+suf,68*e)
for X,tag in ((C.J1_X,"secA"),(70.0,"secB"),(22.0,"secC")):
    cut=cq.Workplane("XY").box(200,200,200,centered=(False,True,True)).translate((X,0,0))
    for nm,w in (("base",base),("lid",lid)):
        cq.exporters.export(w.intersect(cut),f"{nm}_{tag}.stl",tolerance=0.03,angularTolerance=0.1)
    for nm,lst in (("pcb",pcb),("parts",parts),("mods",mods),("disp",disp),("pms",pms),("bme",bme),("ant",ant)):
        c=cq.Workplane().add(cq.Compound.makeCompound(lst)).intersect(cut)
        try: cq.exporters.export(c,f"{nm}_{tag}.stl",tolerance=0.05,angularTolerance=0.2)
        except Exception as ex_: open(f"{nm}_{tag}.stl","w").write("solid e\nendsolid e\n")
print("ok", C.Z_TOP)
