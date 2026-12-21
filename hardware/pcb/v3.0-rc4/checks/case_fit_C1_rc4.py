import cadquery as cq
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
D="/mnt/project-files/case/v4.1/out/"
lid=cq.importers.importStep(D+"aqs-case-v4.1-lid.step").val()
base=cq.importers.importStep(D+"aqs-case-v4.1-base.step").val()
Z0=4.5+23.2+1.6
for H in (11.0,12.0):
  for x in (40.0,40.3):
    cyl=cq.Workplane("XY").workplane(offset=Z0).center(x,70-63.4).circle(2.5+0.25).extrude(H).val()  # +0.25 sleeve tolerance
    res=[]
    for n,s in (("lid",lid),("base",base)):
        d=BRepExtrema_DistShapeShape(cyl.wrapped,s.wrapped); d.Perform(); res.append(f"{n} {d.Value():.2f}")
    print(f"H={H} C1 x={x}: min dist", res)
