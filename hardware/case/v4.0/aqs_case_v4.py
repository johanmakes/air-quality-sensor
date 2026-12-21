"""
Air Quality Sensor - 3D printed case v4.0 DRAFT (base + lid) for the v3.0 USB-C EXPLORATION board.
NOT FOR PRINTING AS A FINAL PART: board v3.0 is NOT APPROVED and NOT FOR MANUFACTURE.

v4.0 (Dec 9) changes from v3.3:
- Waveshare 3.5in capacitive touch LCD (SKU 29318) covers most of the front: module 92.44 x 61.00 mm,
  active area 73.44 x 48.96 mm (MFR wiki). Window = active area + 0.5 mm per side.
- No buttons (plunger removed), no status LED (light pipe removed), no battery/TP4056/MT3608/rocker switch.
- New opening in the front wall for J1 (power-only USB-C) with a support rib above the receptacle (X12).
- The XIAO's own USB-C is CLOSED by the case (X1 mitigation: reach it only by removing the lid; remove JP1 first).
- Face vents and buzzer holes moved to the side walls (the screen covers the face).
Values are tagged VERIFIED (maker document or KiCad) or ASSUME. Every ASSUME must be measured on the real part.

CadQuery script. Run:  python aqs_case_v4.py  [path/to/board.step]   -> writes ./out
Coordinates: board x to the right, y down from the board's top-left corner, via pcb(x, y).
Board top edge (XIAO, y = 0) is at the BACK of the case; J1 (y = 67) is at the FRONT. +Z is up.
"""
import os
import sys
import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- board (VERIFIED: KiCad v3.0 exploration)
PCB_W, PCB_H, PCB_T = 90.0, 70.0, 1.6
HOLES = [(3.5, 3.5), (86.5, 3.5), (3.5, 66.5), (86.5, 66.5)]   # M3


def pcb(x, y):
    return (x, PCB_H - y)


WALL, FLOOR, LID_T = 2.4, 4.5, 2.0
R_OUT, TOP_ROUND, BOTTOM_ROUND, REVEAL = 9.0, 3.0, 2.0, 0.8
# v4: side gaps grown so the 92.44 mm module fits with 0.78 mm per side (was 0.8 / 2.5)
GAP_LEFT, GAP_RIGHT, GAP_BACK, GAP_FRONT = 2.0, 2.0, 1.0, 2.5
LOW = 23.2                      # floor -> board underside (PMS5003 21 mm, MFR)
Z_PB = FLOOR + LOW
Z0 = Z_PB + PCB_T

# ---------------------------------------------------------------- display (Waveshare 3.5in cap touch)
DISP_W, DISP_H = 92.44, 61.00               # VERIFIED (MFR wiki)
ACT_W, ACT_H = 73.44, 48.96                 # VERIFIED (MFR wiki)
ACT_OFF = (0.0, 0.0)                        # ASSUME: active area centred on the module. Read the 2D drawing!
DISP_C = (45.0, 35.0)                       # ASSUME: module centred on the board (board coords)
DISP_T = 5.0                                # ASSUME: module thickness incl. touch glass (2D/3D zip not read)
DISP_BOTTOM = 17.5                          # ASSUME: tallest on-board part (J9 plug ~16.5, XIAO on sockets) + 1 mm
SCREEN = (DISP_C[0] - DISP_W / 2, DISP_C[1] - DISP_H / 2, DISP_C[0] + DISP_W / 2, DISP_C[1] + DISP_H / 2)
WINDOW = (DISP_C[0] + ACT_OFF[0] - ACT_W / 2 - 0.5, DISP_C[1] + ACT_OFF[1] - ACT_H / 2 - 0.5,
          DISP_C[0] + ACT_OFF[0] + ACT_W / 2 + 0.5, DISP_C[1] + ACT_OFF[1] + ACT_H / 2 + 0.5)
HEADROOM = DISP_BOTTOM + DISP_T + 0.3       # board top -> lid ceiling (0.3 mm for foam tape)
Z_CEIL = Z0 + HEADROOM
Z_TOP = Z_CEIL + LID_T
LIP_T, LIP_H, FIT = 1.2, 2.0, 0.25

CX0, CX1 = -GAP_LEFT, PCB_W + GAP_RIGHT
CY0, CY1 = pcb(0, PCB_H + GAP_FRONT)[1], pcb(0, -GAP_BACK)[1]
OX0, OX1, OY0, OY1 = CX0 - WALL, CX1 + WALL, CY0 - WALL, CY1 + WALL
R_IN = 3.0

# ---------------------------------------------------------------- J1 power-only USB-C (front wall)
J1_X = 20.0                                 # VERIFIED (KiCad)
J1_BODY = (8.94, 7.3, 3.26)                 # ASSUME: width, depth, height of a USB-C receptacle (GCT drawing not read)
J1_CZ = 1.63                                # ASSUME: mouth centre above the board top (top-mount)
J1_HOLE = (9.6, 3.9)                        # receptacle mouth + 0.3 mm per side
J1_PLUG = (12.6, 7.0, 1.2)                  # ASSUME: plug overmold clearance recess (w, h, depth into the wall)

MOD_BOTTOM = 11.0                           # ASSUME (sockets + headers), as v3.3
BUZZER = (64.5, 42.3)                       # VERIFIED (KiCad BZ1)
PMS = dict(L=50.0, W=38.0, H=21.0)          # VERIFIED (Plantower DS)
PMS_X0 = CX1 - 0.5 - PMS["W"]
PMS_Y = (9.0, 59.0)
KEYHOLE_X = (16.0, 76.0)
KEYHOLE_Y = 14.0
TEXT_POS = (45.0, 2.2)                      # small label in the back margin above the window


# ================================================================ helpers
def rrect(x0, y0, x1, y1, r, z0, z1):
    w, h = x1 - x0, y1 - y0
    s = (cq.Workplane("XY").workplane(offset=z0)
         .center((x0 + x1) / 2, (y0 + y1) / 2).rect(w, h).extrude(z1 - z0))
    if r > 0:
        s = s.edges("|Z").fillet(min(r, w / 2 - 0.01, h / 2 - 0.01))
    return s


def box(x0, y0, z0, x1, y1, z1):
    return (cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False)
            .translate((x0, y0, z0)))


def cyl(x, y, z0, z1, d):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def slot(x0, y0, x1, y1, z0, z1):
    """Rounded slot along its long side."""
    w, h = x1 - x0, y1 - y0
    return (cq.Workplane("XY").workplane(offset=z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .slot2D(max(w, h), min(w, h), 0 if w >= h else 90).extrude(z1 - z0))


def union_all(shapes):
    out = shapes[0]
    for s in shapes[1:]:
        out = out.union(s)
    return out


def wall_slots(side, a0, a1, z0, z1, width=2.0, pitch=4.0):
    """Vertical vent slots through one side wall. a0..a1 = range along the wall (case coords)."""
    cuts = []
    n = int((a1 - a0 - width) // pitch) + 1
    start = (a0 + a1) / 2 - (n - 1) * pitch / 2
    for i in range(n):
        c = start + i * pitch
        zc, ln = (z0 + z1) / 2, z1 - z0
        if side in ("left", "right"):
            x0 = OX0 - 1 if side == "left" else CX1 - 1
            cuts.append(cq.Workplane("YZ").workplane(offset=x0).center(c, zc)
                        .slot2D(ln, width, 90).extrude(WALL + 2))
        else:
            y0 = OY0 - 1 if side == "front" else CY1 - 1
            cuts.append(cq.Workplane("XZ").workplane(offset=-y0).center(c, zc)
                        .slot2D(ln, width, 90).extrude(-(WALL + 2)))
    return union_all(cuts)


def top_slots(x0, y0, x1, y1, width=2.0, pitch=4.0, avoid=()):
    """Slots through the lid top, running front-to-back (board y)."""
    cuts = []
    n = int((x1 - x0 - width) // pitch) + 1
    start = (x0 + x1) / 2 - (n - 1) * pitch / 2
    for i in range(n):
        c = start + i * pitch
        if any(abs(c - ax) < ar for ax, ar in avoid):
            continue
        ya, yb = sorted((pcb(0, y0)[1], pcb(0, y1)[1]))
        cuts.append(slot(c - width / 2, ya, c + width / 2, yb, Z_CEIL - 1, Z_TOP + 1))
    return union_all(cuts)


def hole_grid(x0, y0, x1, y1, d=2.2, pitch=3.8, avoid=()):
    """Staggered round vent holes through the lid top (board coords)."""
    cuts = []
    rows = int((y1 - y0 - d) // (pitch * 0.866)) + 1
    for r in range(rows):
        yy = y0 + d / 2 + r * pitch * 0.866
        off = pitch / 2 if r % 2 else 0
        xx = x0 + d / 2 + off
        while xx <= x1 - d / 2 + 1e-6:
            if not any((xx - ax) ** 2 + (yy - ay) ** 2 < ar ** 2 for ax, ay, ar in avoid):
                x, y = pcb(xx, yy)
                cuts.append(cyl(x, y, Z_CEIL - 1, Z_TOP + 1, d))
            xx += pitch
    return union_all(cuts)


def reveal(z0, z1):
    """Thin groove around the outside at the seam."""
    outer = rrect(OX0 - 1, OY0 - 1, OX1 + 1, OY1 + 1, R_OUT + 1, z0, z1)
    return outer.cut(rrect(OX0 + REVEAL, OY0 + REVEAL, OX1 - REVEAL, OY1 - REVEAL,
                           R_OUT - REVEAL, z0 - 1, z1 + 1))


# ================================================================ BASE
def make_base():
    base = rrect(OX0, OY0, OX1, OY1, R_OUT, 0, Z_PB).faces("<Z").edges().fillet(BOTTOM_ROUND)
    base = base.cut(rrect(CX0, CY0, CX1, CY1, R_IN, FLOOR, Z_PB + 1))
    lip = rrect(CX0 - LIP_T, CY0 - LIP_T, CX1 + LIP_T, CY1 + LIP_T, R_IN + LIP_T, Z_PB, Z_PB + LIP_H)
    lip = lip.cut(rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB - 1, Z_PB + LIP_H + 1))
    base = base.union(lip)
    for hx, hy in HOLES:
        x, y = pcb(hx, hy)
        post = cyl(x, y, FLOOR - 0.01, Z_PB, 7.0)
        cx = CX0 if hx < 45 else CX1
        cy = CY1 if hy < 35 else CY0
        web = box(min(x, cx), min(y, cy), FLOOR - 0.01, max(x, cx), max(y, cy), Z_PB - 6)
        base = base.union(post).union(web)
        base = base.cut(cyl(x, y, -1, Z_PB + 1, 3.4))
        base = base.cut(cyl(x, y, -1, FLOOR + 8.0, 6.4))
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    for yy in (ya - 1.6, yb):
        base = base.union(box(PMS_X0 + 3, yy, FLOOR - 0.01, CX1 - 3, yy + 1.6, FLOOR + 6))
    base = base.cut(wall_slots("right", ya + 2, yb - 2, FLOOR + 2, FLOOR + PMS["H"] - 1))   # PMS fan in/out
    base = base.cut(wall_slots("left", CY0 + 10, CY1 - 10, FLOOR + 3, Z_PB - 3))
    base = base.cut(wall_slots("back", 8, 50, FLOOR + 3, Z_PB - 3))
    # J1 opening: the bottom part of the mouth reaches below the seam into the base lip
    base = base.cut(j1_cut())
    for fx, fy in [(OX0 + 9, OY0 + 9), (OX1 - 9, OY0 + 9), (OX0 + 9, OY1 - 9), (OX1 - 9, OY1 - 9)]:
        base = base.cut(cyl(fx, fy, -1, 0.6, 10.5))
    base = base.cut(reveal(Z_PB - REVEAL, Z_PB + 0.01))
    for kx in KEYHOLE_X:
        kx_, ky_ = pcb(kx, KEYHOLE_Y)
        head = cyl(kx_, ky_, -1, 1.8, 8.6)
        shank = (cq.Workplane("XY").workplane(offset=-1).center(kx_, ky_ + 5.0).slot2D(14.2, 4.2, 90).extrude(2.8))
        pocket = (cq.Workplane("XY").workplane(offset=1.8 - 0.01).center(kx_, ky_ + 5.0).slot2D(18.6, 8.6, 90).extrude(2.21))
        for c in (head, shank, pocket):
            base = base.cut(c, clean=False)
    return base


def j1_cut():
    """Mouth hole through the front wall + recess for the plug overmold (X12: the wall takes side loads)."""
    zc = Z0 + J1_CZ
    hole = (cq.Workplane("XZ").workplane(offset=-(OY0 - 1)).center(J1_X, zc)
            .slot2D(J1_HOLE[0], J1_HOLE[1], 0).extrude(-(WALL + 2)))
    rec = (cq.Workplane("XZ").workplane(offset=-(OY0 - 1)).center(J1_X, zc)
           .slot2D(J1_PLUG[0], J1_PLUG[1], 0).extrude(-(1 + J1_PLUG[2])))
    return hole.union(rec)


# ================================================================ LID
def make_lid():
    lid = rrect(OX0, OY0, OX1, OY1, R_OUT, Z_PB, Z_TOP).faces(">Z").edges().fillet(TOP_ROUND)
    lid = lid.cut(rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB - 1, Z_CEIL))
    lid = lid.cut(rrect(CX0 - LIP_T - FIT, CY0 - LIP_T - FIT, CX1 + LIP_T + FIT, CY1 + LIP_T + FIT,
                        R_IN + LIP_T + FIT, Z_PB - 1, Z_PB + LIP_H + FIT))
    lid = lid.cut(reveal(Z_PB - 1, Z_PB + REVEAL))
    z_under = Z0 + DISP_BOTTOM - 0.3          # everything below the display stops here
    inner = rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB, Z_TOP)
    # screw bosses: stop under the display, tied to the corner walls by webs (the display rests on them)
    for i, (hx, hy) in enumerate(HOLES):
        x, y = pcb(hx, hy)
        cx = CX0 if hx < 45 else CX1
        cy = CY1 if hy < 35 else CY0
        boss = cyl(x, y, Z0 + 0.05, z_under, 6.0 if i == 1 else 6.5)   # H2 next to the MiCS module (as v3.3)
        web = box(min(x, cx), min(y, cy) if cy > y else cy, Z0 + 4.0, max(x, cx), max(y, cy), z_under)
        lid = lid.union(boss.union(web).intersect(inner))
        lid = lid.cut(cyl(x, y, Z0 - 1, Z0 + 12, 2.6))
    # display ledges along the front and back walls (support from below, foam tape on top)
    sx0, sy1 = pcb(SCREEN[0], SCREEN[1])
    sx1, sy0 = pcb(SCREEN[2], SCREEN[3])
    for (ya, yb) in ((CY0, sy0 + 1.5), (sy1 - 1.5, CY1)):
        lid = lid.union(box(CX0 + 8, ya - 0.01, z_under - 2.0, CX1 - 8, yb, z_under).intersect(inner))
    # J1 support rib: comes down to 0.3 mm above the receptacle so plug forces go into the case (X12)
    jy0 = OY0 + WALL - 0.01
    lid = lid.union(box(J1_X - J1_BODY[0] / 2, jy0, Z0 + J1_BODY[2] + 0.3, J1_X + J1_BODY[0] / 2,
                        jy0 + J1_BODY[1] - 1.0, z_under).intersect(inner))
    lid = lid.cut(j1_cut())
    # window with an outside chamfer
    wx0, wy0, wx1, wy1 = WINDOW
    xa, ya = pcb(wx0, wy1)
    xb, yb = pcb(wx1, wy0)
    win = (cq.Workplane("XY").workplane(offset=Z_CEIL - 1).center((xa + xb) / 2, (ya + yb) / 2)
           .rect(xb - xa, yb - ya).extrude(1 + LID_T + 1))
    cham = (cq.Workplane("XY").workplane(offset=Z_CEIL + 0.6).center((xa + xb) / 2, (ya + yb) / 2)
            .rect(xb - xa, yb - ya).workplane(offset=LID_T - 0.6 + 0.01)
            .rect(xb - xa + 3.0, yb - ya + 3.0).loft())
    lid = lid.cut(win).cut(cham)
    # walls: vents (the face is the screen). MiCS (back-right), BME (front-right), XIAO (back), buzzer.
    zv0, zv1 = Z0 + 2.0, z_under - 1.0
    lid = lid.cut(wall_slots("right", pcb(0, 40)[1], pcb(0, 4)[1], zv0, zv1))        # MiCS + buzzer side
    lid = lid.cut(wall_slots("right", pcb(0, 68)[1], pcb(0, 50)[1], zv0, zv1))       # BME corner
    lid = lid.cut(wall_slots("back", 62, 86, zv0, zv1))                              # MiCS exhaust
    lid = lid.cut(wall_slots("back", 30, 46, zv0, zv1))                              # XIAO heat (clear of its USB-C)
    lid = lid.cut(wall_slots("front", 60, 86, zv0, zv1))                             # BME intake
    lid = lid.cut(wall_slots("left", pcb(0, 50)[1], pcb(0, 20)[1], zv0, zv1))        # cross flow
    t = (cq.Workplane("XY").workplane(offset=Z_TOP - 0.5).center(*pcb(*TEXT_POS))
         .text("AIR QUALITY", 3.0, 1.0, combine=False, halign="center", valign="center"))
    lid = lid.cut(t)
    return lid


# ================================================================ placeholders for the fit check
def placeholders(step_path=None):
    parts = {}
    parts["PCB"] = rrect(0, 0, PCB_W, PCB_H, 2.0, Z_PB, Z0)

    def mod(name, x0, y0, x1, y1, zb, zt):
        a = pcb(x0, y1)
        b = pcb(x1, y0)
        parts[name] = box(a[0], a[1], Z0 + zb, b[0], b[1], Z0 + zt)

    mod("Display module (ASSUME T)", SCREEN[0], SCREEN[1], SCREEN[2], SCREEN[3], DISP_BOTTOM, DISP_BOTTOM + DISP_T)
    mod("J9 Dupont/GH plug (ASSUME)", 7.7, 6.2, 10.3, 33.6, 0, 16.5)
    mod("XIAO (ASSUME)", 47.1, 1.5, 64.9, 22.5, MOD_BOTTOM, MOD_BOTTOM + 1.0)
    mod("XIAO shield+USB (ASSUME)", 51.5, 0.2, 60.5, 16.0, MOD_BOTTOM + 1.0, MOD_BOTTOM + 4.2)
    mod("MiCS5524 module (ASSUME, as v3.3)", 66.0, 6.5, 86.3, 19.2, MOD_BOTTOM, MOD_BOTTOM + 4.0)
    mod("BME680 module (ASSUME, as v3.3)", 64.0, 52.0, 84.0, 63.0, MOD_BOTTOM, MOD_BOTTOM + 2.6)
    mod("Buzzer 12x9.5 (KiCad fp)", BUZZER[0] - 6, BUZZER[1] - 6, BUZZER[0] + 6, BUZZER[1] + 6, 0, 9.5)
    mod("C1 100uF 5x11 (ASSUME)", 37.5, 60.9, 42.5, 65.9, 0, 11.0)
    mod("J1 USB-C body (ASSUME)", J1_X - J1_BODY[0] / 2, PCB_H + 0.6 - J1_BODY[1], J1_X + J1_BODY[0] / 2, PCB_H + 0.6, 0, J1_BODY[2])
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    parts["PMS5003"] = box(PMS_X0, ya, FLOOR, PMS_X0 + PMS["W"], yb, FLOOR + PMS["H"])
    if step_path and os.path.exists(step_path):
        board = cq.importers.importStep(step_path).translate((-100.0, 170.0, Z_PB))
        for i, s in enumerate(board.solids().vals()):
            if s.BoundingBox().xlen > 80:
                continue
            parts[f"board part {i}"] = cq.Workplane("XY").add(s)
    return parts


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else None
    base, lid = make_base(), make_lid()
    for name, shape in [("aqs-case-v4-base", base), ("aqs-case-v4-lid", lid)]:
        cq.exporters.export(shape, os.path.join(OUT, name + ".step"))
    cq.exporters.export(base, os.path.join(OUT, "aqs-case-v4-base.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP)),
                        os.path.join(OUT, "aqs-case-v4-lid.stl"), tolerance=0.02, angularTolerance=0.1)
    parts = placeholders(step)
    assy = cq.Assembly(name="aqs-case-v4-assembly")
    assy.add(base, name="base", color=cq.Color(0.85, 0.85, 0.88))
    assy.add(lid, name="lid", color=cq.Color(0.25, 0.55, 0.85, 0.5))
    for n, p in parts.items():
        assy.add(p, name="".join(ch if ch.isalnum() else "_" for ch in n),
                 color=cq.Color(0.1, 0.5, 0.2) if n == "PCB" else cq.Color(0.6, 0.6, 0.2))
    assy.save(os.path.join(OUT, "aqs-case-v4-assembly.step"))
    print("outside size: %.1f x %.1f x %.1f mm" % (OX1 - OX0, OY1 - OY0, Z_TOP))
    print("display side clearance per side (x): %.2f mm" % (((CX1 - CX0) - DISP_W) / 2))
    print("window (board coords):", tuple(round(v, 2) for v in WINDOW))
    for case_name, c in [("base", base), ("lid", lid)]:
        for n, p in parts.items():
            try:
                v = c.intersect(p).val().Volume()
            except Exception:
                v = 0.0
            if v > 0.01:
                print(f"CLASH {case_name} x {n}: {v:.2f} mm3")
    print("fit check done")
