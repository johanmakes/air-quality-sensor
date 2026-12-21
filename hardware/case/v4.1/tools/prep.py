import sys, cadquery as cq
sys.path.insert(0, "/mnt/project-files/case/v4.1")
import aqs_case_v41 as C
base = cq.importers.importStep("/mnt/project-files/case/v4.1/out/aqs-case-v4.1-base.step")
lid = cq.importers.importStep("/mnt/project-files/case/v4.1/out/aqs-case-v4.1-lid.step")
board = cq.importers.importStep("/mnt/project-files/pcb/v3.0-usb-candidate/3d/aqs-v3.0-rc1-assembled.step")
pcb=[];parts=[];mods=[]
for s in board.solids().vals():
    b=s.BoundingBox()
    if b.zmax>18 or b.zmin<-0.5: continue
    s=s.translate(cq.Vector(0,0,C.Z_PB))
    (pcb if b.xlen>80 else (mods if b.zmax>12 else parts)).append(s)
def ex(lst,n,dz=0):
    c=cq.Compound.makeCompound(lst).translate(cq.Vector(0,0,dz)); cq.exporters.export(cq.Workplane().add(c),n+".stl",tolerance=0.05,angularTolerance=0.2)
S=C.SCREEN
disp=C.bbox(S[0],S[1],S[2],S[3],C.Z0+C.DISP_BOTTOM,C.Z0+C.DISP_BOTTOM+C.DISP_T-0.05)
W=C.WINDOW
glass=C.bbox(W[0]+0.5,W[1]+0.5,W[2]-0.5,W[3]-0.5,C.Z0+C.DISP_BOTTOM+C.DISP_T-0.05,C.Z0+C.DISP_BOTTOM+C.DISP_T)
ya,yb=sorted((C.pcb(0,C.PMS_Y[0])[1],C.pcb(0,C.PMS_Y[1])[1]))
pms=C.box(C.PMS_X0,ya,C.FLOOR,C.PMS_X0+38,yb,C.FLOOR+21)
for dz,suf in ((0,""),(1,"_x")):
    e=dz
    ex([base.val()],"base"+suf)
    ex([lid.val()],"lid"+suf,68*e)
    ex(pcb,"pcb"+suf,14*e); ex(parts,"parts"+suf,14*e); ex(mods,"mods"+suf,14*e)
    ex([disp.val()],"disp"+suf,34*e); ex([glass.val()],"glass"+suf,34*e)
    ex([pms.val()],"pms"+suf,0)
# section at x = J1_X (USB-C) and at x=70 (sensors)
for X,tag in ((C.J1_X,"secA"),(70.0,"secB")):
    cut=cq.Workplane("XY").box(200,200,200,centered=(False,True,True)).translate((X,0,0))
    for nm,w in (("base",base),("lid",lid)):
        cq.exporters.export(w.intersect(cut),f"{nm}_{tag}.stl",tolerance=0.03,angularTolerance=0.1)
    for nm,lst in (("pcb",pcb),("parts",parts),("mods",mods)):
        c=cq.Workplane().add(cq.Compound.makeCompound(lst)).intersect(cut)
        try: cq.exporters.export(c,f"{nm}_{tag}.stl",tolerance=0.05,angularTolerance=0.2)
        except Exception as ex_: print(nm,tag,ex_)
    cq.exporters.export(disp.intersect(cut),f"disp_{tag}.stl"); cq.exporters.export(pms.intersect(cut),f"pms_{tag}.stl")
print("ok", C.Z_TOP)
