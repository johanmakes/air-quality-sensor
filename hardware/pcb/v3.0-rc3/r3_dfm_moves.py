# rc3 DFM fixes (JLC DFM round 44/45), explicit edits on top of rc2-labels.
# A) JP6/JP7/JP8 down 0.6 mm (drag same-net track endpoints on their pads)
# B) JP3+JP4 right 0.9 mm with their local tracks
# C) C1 right 0.3 mm (drag the 5V track ends on pad 1)
# D) R27 rotated 180 deg and moved to (167.9,115.6); PMS_TX / PMS_TX_MCU rerouted locally
# E) C17 mask/trace: replace the 5V run parallel to C17 pad 1 with a diagonal entry
# KiCad 7 python note: no b.Remove()/b.Add() (they invalidate handles); existing segments are reused.
import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1])
FP={fp.GetReference():fp for fp in b.GetFootprints()}
TR=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
MM=lambda v:int(round(v*1e6)); P=lambda x,y:pcbnew.VECTOR2I(MM(x),MM(y))
def find(net,a,c):
    for t in TR:
        if t.GetNetname()!=net: continue
        s,e=(t.GetStart().x/1e6,t.GetStart().y/1e6),(t.GetEnd().x/1e6,t.GetEnd().y/1e6)
        eq=lambda u,v:abs(u[0]-v[0])<1e-3 and abs(u[1]-v[1])<1e-3
        if (eq(s,a) and eq(e,c)) or (eq(s,c) and eq(e,a)): return t
    raise SystemExit('track not found %s %s %s'%(net,a,c))
def setseg(t,a,c): t.SetStart(P(*a)); t.SetEnd(P(*c))
def drag(ref,dx,dy):
    fp=FP[ref]
    old=[(p.GetNetCode(),p.GetEffectiveShape(pcbnew.F_Cu)) for p in fp.Pads()]
    p0=fp.GetPosition(); fp.SetPosition(pcbnew.VECTOR2I(p0.x+MM(dx),p0.y+MM(dy)))
    for t in TR:
        for net,sh in old:
            if t.GetNetCode()!=net: continue
            for g,s in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
                q=g()
                if sh.Collide(pcbnew.VECTOR2I(q.x,q.y),0): s(pcbnew.VECTOR2I(q.x+MM(dx),q.y+MM(dy)))
# A
for r in ['JP6','JP7','JP8']: drag(r,0,0.6)
# B
for r in ['JP3','JP4']:
    p0=FP[r].GetPosition(); FP[r].SetPosition(pcbnew.VECTOR2I(p0.x+MM(0.9),p0.y))
setseg(find('/SCL',(180.7,159.5),(180.7,154.5)),(181.6,159.5),(181.6,154.5))
setseg(find('/SCL',(180.199,153.999),(180.7,154.5)),(180.199,153.999),(181.6,154.5))
setseg(find('/SDA',(183.3,159.5),(183.3,154.5)),(184.2,159.5),(184.2,154.5))
setseg(find('/SDA',(183.3,153.744),(183.3,154.5)),(184.2,153.744),(184.2,154.5))
setseg(find('/SDA',(184.219,152.825),(183.3,153.744)),(184.219,152.825),(184.2,153.744))
setseg(find('/BME_P3',(182.0,154.5),(182.0,153.348)),(182.9,154.5),(182.9,153.348))
setseg(find('/BME_P3',(182.0,153.348),(181.849,153.197)),(182.9,153.348),(182.749,153.197))
setseg(find('/BME_P3',(181.849,153.197),(178.25,153.197)),(182.749,153.197),(178.25,153.197))
setseg(find('/BME_P4',(182.0,159.5),(182.0,163.25)),(182.9,159.5),(182.0,163.25))
# C
drag('C1',0.3,0)
# D
FP['R27'].SetPosition(P(167.9,115.6)); FP['R27'].SetOrientationDegrees(180)
setseg(find('/PMS_TX',(167.675,116.0),(168.576,115.099)),(168.725,115.6),(169.725,115.099))
setseg(find('/PMS_TX',(168.576,115.099),(172.009,115.099)),(169.725,115.099),(172.009,115.099))
setseg(find('/PMS_TX_MCU',(169.325,116.0),(168.447,116.878)),(167.075,115.6),(166.362,116.313))
setseg(find('/PMS_TX_MCU',(168.447,116.878),(166.362,116.878)),(166.362,116.313),(166.362,116.878))
# E
setseg(find('/5V',(133.25,160.3),(136.6,160.3)),(133.25,160.3),(135.4,160.3))
setseg(find('/5V',(136.6,160.3),(136.6,161.25)),(135.4,160.3),(136.35,161.25))
b.Save(sys.argv[1])
print('done')
