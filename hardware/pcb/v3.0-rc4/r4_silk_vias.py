# rc4: silkscreen-only fixes for JLC "silkscreen to hole" (3 vias). No copper change.
import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1])
FP={fp.GetReference():fp for fp in b.GetFootprints()}
MM=lambda v:int(round(v*1e6)); P=lambda x,y:pcbnew.VECTOR2I(MM(x),MM(y))
def silk(ref):
    return [it for it in FP[ref].GraphicalItems() if it.GetLayerName()=='F.Silkscreen' and isinstance(it,pcbnew.FP_SHAPE)]
def seg(ref,a,c):
    for it in silk(ref):
        s,e=(round(it.GetStart().x/1e6,3),round(it.GetStart().y/1e6,3)),(round(it.GetEnd().x/1e6,3),round(it.GetEnd().y/1e6,3))
        if (s,e)==(a,c) or (s,e)==(c,a): return it
    raise SystemExit('silk seg not found %s %s %s'%(ref,a,c))
def setseg(it,a,c): it.SetStart(P(*a)); it.SetEnd(P(*c)); it.SetLocalCoord()
# U5 bottom-right corner mark (GND via at 134.6,163.7)
setseg(seg('U5',(134.35,163.55),(134.0,163.55)),(134.15,163.55),(134.0,163.55))
setseg(seg('U5',(134.35,163.55),(134.35,163.2)),(134.35,163.35),(134.35,163.2))
# R5 body outline left edge x 158.23 -> 158.5 (SCL via at 158.039,132.879)
setseg(seg('R5',(158.23,127.81),(158.23,134.35)),(158.5,127.81),(158.5,134.35))
setseg(seg('R5',(160.97,127.81),(158.23,127.81)),(160.97,127.81),(158.5,127.81))
setseg(seg('R5',(158.23,134.35),(160.97,134.35)),(158.5,134.35),(160.97,134.35))
# JP3 reference text left 0.8 mm (SDA via at 184.219,152.825)
t=FP['JP3'].Reference(); p=t.GetPosition(); t.SetPosition(pcbnew.VECTOR2I(p.x-MM(0.8),p.y))
b.Save(sys.argv[1]); print('done')
