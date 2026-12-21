"""
Air Quality Sensor - 3D printed case v4.1 DRAFT (base + lid) for board v3.0-rc1 (USB-C, 90 x 70 mm).
NOT A FINAL PART: board v3.0-rc1 is an exploration board, NOT APPROVED. Test-print before trusting any fit.

v4.1 (Dec 9) changes from v4.0 (see README.md):
- Fit check runs against the real board model pcb/v3.0-usb-candidate/3d/aqs-v3.0-rc1-assembled.step
  (part positions from KiCad; part bodies are simple stand-ins) instead of hand-placed blocks.
- Display raised 17.5 -> 21.0 mm above the board: the J9 display cable (Dupont housings, top ~16.5 mm)
  needs room to bend under the screen. Case 3.5 mm thicker.
- J1 USB-C: v4.0's 1.2 mm recess was too shallow for the plug to reach the receptacle (mouth 4.6 mm
  inside the outer wall). Now: front gap 2.5 -> 1.0 mm and a full-depth pocket for the plug overmold,
  so the overmold reaches the receptacle face and the pocket walls take side loads (X12).
- Face vents: a row of slots above and below the screen (beside the display module, not over it),
  so air rises through the case when it hangs on the wall. Display ledges became 4 short tabs so they
  do not block that air path.
- J9 moved in the fit check to where the board has it (row along the back edge, x 8.7..34.7, y 7.5).
Values are tagged VERIFIED (maker document / KiCad / board STEP) or ASSUME. Every ASSUME must be measured.

CadQuery 2.x. Run:  python aqs_case_v41.py [path/to/aqs-v3.0-rc1-assembled.step]   -> writes ./out
Board coords: x right, y DOWN from the board's top-left corner (the XIAO edge), via pcb(x, y).
Board y = 0 (XIAO) is the BACK of the case = UP when wall-mounted; J1 (y = 70) is the FRONT = DOWN.
"""
import os
import sys
import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- board (VERIFIED: KiCad / board STEP)
PCB_W, PCB_H, PCB_T = 90.0, 70.0, 1.6
HOLES = [(3.5, 3.5), (86.5, 3.5), (3.5, 66.5), (86.5, 66.5)]   # M3


def pcb(x, y):
    return (x, PCB_H - y)


WALL, FLOOR, LID_T = 2.4, 4.5, 2.0
R_OUT, TOP_ROUND, BOTTOM_ROUND, REVEAL = 9.0, 3.0, 2.0, 0.8
GAP_LEFT, GAP_RIGHT, GAP_BACK, GAP_FRONT = 2.0, 2.0, 1.0, 1.0     # v4.1: front 2.5 -> 1.0 (J1 reach)
LOW = 23.2                      # floor -> board underside (PMS5003 21 mm, DS, + 2.2)
Z_PB = FLOOR + LOW              # board underside = base/lid seam
Z0 = Z_PB + PCB_T               # board top

# ---------------------------------------------------------------- display (Waveshare 3.5in capacitive touch LCD)
DISP_W, DISP_H = 92.44, 61.00               # VERIFIED (MFR wiki)
ACT_W, ACT_H = 73.44, 48.96                 # VERIFIED (MFR wiki)
ACT_OFF = (0.0, 0.0)                        # ASSUME: active area centred on the module (2D drawing not read)
DISP_C = (45.0, 35.0)                       # design choice: module centred on the board
DISP_T = 5.0                                # ASSUME: module thickness incl. touch glass
DUPONT_TOP = 2.5 + 14.0                     # ASSUME: header plastic 2.5 (board STEP) + Dupont housing 14
BEND = 4.5                                  # ASSUME: room for 26-28 AWG jumper wires to bend 90 deg
DISP_BOTTOM = DUPONT_TOP + BEND             # 21.0 mm above the board top (v4.0: 17.5)
SCREEN = (DISP_C[0] - DISP_W / 2, DISP_C[1] - DISP_H / 2, DISP_C[0] + DISP_W / 2, DISP_C[1] + DISP_H / 2)
WINDOW = (DISP_C[0] + ACT_OFF[0] - ACT_W / 2 - 0.5, DISP_C[1] + ACT_OFF[1] - ACT_H / 2 - 0.5,
          DISP_C[0] + ACT_OFF[0] + ACT_W / 2 + 0.5, DISP_C[1] + ACT_OFF[1] + ACT_H / 2 + 0.5)
HEADROOM = DISP_BOTTOM + DISP_T + 0.3       # 0.3 mm for foam tape between glass and lid
Z_CEIL = Z0 + HEADROOM
Z_TOP = Z_CEIL + LID_T
Z_UNDER = Z0 + DISP_BOTTOM - 0.3            # supports stop here (display rests on them)
LIP_T, LIP_H, FIT = 1.2, 2.0, 0.25

CX0, CX1 = -GAP_LEFT, PCB_W + GAP_RIGHT
CY0, CY1 = pcb(0, PCB_H + GAP_FRONT)[1], pcb(0, -GAP_BACK)[1]
OX0, OX1, OY0, OY1 = CX0 - WALL, CX1 + WALL, CY0 - WALL, CY1 + WALL
R_IN = 3.0

# ---------------------------------------------------------------- J1 GCT USB4135-GF-A (power-only USB-C, front edge)
J1_X = 20.0                                 # VERIFIED (KiCad, board STEP x 15.5..24.5)
J1_BODY = (8.94, 7.3, 3.26)                 # width VERIFIED (GCT drawing); depth/height ASSUME (board STEP stand-in)
J1_MOUTH_Y = 70.3                           # board y of the receptacle face (board STEP stand-in: 0.3 past the edge)
J1_CZ = 1.63                                # ASSUME: mouth centre above the board top
J1_POCKET = (13.0, 7.2)                     # USB-C plug overmold max 12.35 x 6.5 (USB Type-C spec, ASSUME not re-read) + clearance

PMS = dict(L=50.0, W=38.0, H=21.0)          # VERIFIED (Plantower DS)
PMS_X0 = CX1 - 0.5 - PMS["W"]
PMS_Y = (9.0, 59.0)
KEYHOLE_X = (16.0, 76.0)
KEYHOLE_Y = 14.0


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


def bbox(xa, ya, xb, yb, z0, z1):
    """Box from board coords (any corner order) and absolute z."""
    a, b = pcb(xa, ya), pcb(xb, yb)
    return box(min(a[0], b[0]), min(a[1], b[1]), z0, max(a[0], b[0]), max(a[1], b[1]), z1)


def cyl(x, y, z0, z1, d):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def slot(x0, y0, x1, y1, z0, z1):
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


def face_slots(x0, x1, by0, by1, width=1.8, pitch=3.6, avoid=()):
    """Short slots through the lid top (running front-to-back) beside the display module."""
    cuts = []
    n = int((x1 - x0 - width) // pitch) + 1
    start = (x0 + x1) / 2 - (n - 1) * pitch / 2
    ya, yb = sorted((pcb(0, by0)[1], pcb(0, by1)[1]))
    for i in range(n):
        c = start + i * pitch
        if any(a <= c <= b for a, b in avoid):
            continue
        cuts.append(slot(c - width / 2, ya, c + width / 2, yb, Z_CEIL - 1, Z_TOP + 1))
    return union_all(cuts)


def reveal(z0, z1):
    outer = rrect(OX0 - 1, OY0 - 1, OX1 + 1, OY1 + 1, R_OUT + 1, z0, z1)
    return outer.cut(rrect(OX0 + REVEAL, OY0 + REVEAL, OX1 - REVEAL, OY1 - REVEAL,
                           R_OUT - REVEAL, z0 - 1, z1 + 1))


def j1_cut():
    """Full-depth pocket for the USB-C plug overmold: from outside to 0.2 mm in front of the receptacle face."""
    zc = Z0 + J1_CZ
    y_out = OY0 - 1
    y_stop = pcb(0, J1_MOUTH_Y)[1] - 0.2
    pocket = (cq.Workplane("XZ").workplane(offset=-y_out).center(J1_X, zc)
              .slot2D(J1_POCKET[0], J1_POCKET[1], 0).extrude(-(y_stop - y_out)))
    # small lead-in chamfer at the outer face
    lead = (cq.Workplane("XZ").workplane(offset=-y_out).center(J1_X, zc)
            .slot2D(J1_POCKET[0] + 2.0, J1_POCKET[1] + 2.0, 0).extrude(-(1.0 + 0.6)))
    return pocket.union(lead)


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
        base = base.cut(cyl(x, y, -1, FLOOR + 8.0, 6.4))          # M3 head counterbore from the back
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    for yy in (ya - 1.6, yb):                                      # PMS5003 locating ribs
        base = base.union(box(PMS_X0 + 3, yy, FLOOR - 0.01, CX1 - 3, yy + 1.6, FLOOR + 6))
    base = base.cut(wall_slots("right", ya + 2, yb - 2, FLOOR + 2, FLOOR + PMS["H"] - 1))   # PMS fan in/out
    base = base.cut(wall_slots("left", CY0 + 10, CY1 - 10, FLOOR + 3, Z_PB - 3))
    base = base.cut(wall_slots("back", 8, 50, FLOOR + 3, Z_PB - 3))
    base = base.cut(wall_slots("front", 34, 86, FLOOR + 3, Z_PB - 3))                       # v4.1: bottom intake
    base = base.cut(j1_cut())
    for fx, fy in [(OX0 + 9, OY0 + 9), (OX1 - 9, OY0 + 9), (OX0 + 9, OY1 - 9), (OX1 - 9, OY1 - 9)]:
        base = base.cut(cyl(fx, fy, -1, 0.6, 10.5))               # rubber-foot recesses
    base = base.cut(reveal(Z_PB - REVEAL, Z_PB + 0.01))
    for kx in KEYHOLE_X:                                           # keyholes, slot points UP on the wall
        kx_, ky_ = pcb(kx, KEYHOLE_Y)
        head = cyl(kx_, ky_, -1, 1.8, 8.6)
        shank = (cq.Workplane("XY").workplane(offset=-1).center(kx_, ky_ + 5.0).slot2D(14.2, 4.2, 90).extrude(2.8))
        pocket = (cq.Workplane("XY").workplane(offset=1.8 - 0.01).center(kx_, ky_ + 5.0).slot2D(18.6, 8.6, 90).extrude(2.21))
        for c in (head, shank, pocket):
            base = base.cut(c, clean=False)
    return base


# ================================================================ LID
def make_lid():
    lid = rrect(OX0, OY0, OX1, OY1, R_OUT, Z_PB, Z_TOP).faces(">Z").edges().fillet(TOP_ROUND)
    lid = lid.cut(rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB - 1, Z_CEIL))
    lid = lid.cut(rrect(CX0 - LIP_T - FIT, CY0 - LIP_T - FIT, CX1 + LIP_T + FIT, CY1 + LIP_T + FIT,
                        R_IN + LIP_T + FIT, Z_PB - 1, Z_PB + LIP_H + FIT))
    lid = lid.cut(reveal(Z_PB - 1, Z_PB + REVEAL))
    inner = rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB, Z_TOP)
    # screw bosses (M3 thread-forming, from the back) - also hold the display corners
    for i, (hx, hy) in enumerate(HOLES):
        x, y = pcb(hx, hy)
        cx = CX0 if hx < 45 else CX1
        cy = CY1 if hy < 35 else CY0
        boss = cyl(x, y, Z0 + 0.05, Z_UNDER, 6.5 if hx < 45 else 5.8)   # right bosses thinner: MiCS / BME680 sit close
        web = box(min(x, cx), min(y, cy), Z0 + 4.0, max(x, cx), max(y, cy), Z_UNDER)
        lid = lid.union(boss.union(web).intersect(inner))
        lid = lid.cut(cyl(x, y, Z0 - 1, Z0 + 12, 2.6))
    # display support tabs (v4.0 had full-length ledges; tabs leave the air path beside the display open)
    sy_back, sy_front = SCREEN[1], SCREEN[3]
    for tx in (45.0, 72.0):    # back tabs kept clear of the J9 cable (x 7.7..35.7)
        lid = lid.union(bbox(tx - 4, -GAP_BACK - 0.01, tx + 4, sy_back + 2.0, Z_UNDER - 2.5, Z_UNDER).intersect(inner))
    for tx in (40.0, 65.0):
        lid = lid.union(bbox(tx - 4, sy_front - 2.0, tx + 4, PCB_H + GAP_FRONT + 0.01, Z_UNDER - 2.5, Z_UNDER).intersect(inner))
    # J1 support rib: stops 0.3 mm above the receptacle (plug forces go into the case, X12)
    lid = lid.union(bbox(J1_X - J1_BODY[0] / 2, J1_MOUTH_Y - J1_BODY[1] + 1.0, J1_X + J1_BODY[0] / 2,
                         PCB_H + GAP_FRONT + 0.01, Z0 + J1_BODY[2] + 0.3, Z_UNDER).intersect(inner))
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
    # face vents beside the display: top row (exhaust when on the wall) and bottom row (intake)
    lid = lid.cut(face_slots(9.0, 81.0, 0.2, 3.7))
    lid = lid.cut(face_slots(28.0, 81.0, 66.3, 69.8))   # starts right of the J1 rib (x 15.5..24.5)
    # wall vents (below the display)
    zv0, zv1 = Z0 + 2.0, Z_UNDER - 3.5
    lid = lid.cut(wall_slots("right", pcb(0, 40)[1], pcb(0, 4)[1], zv0, zv1))        # MiCS5524 + buzzer side
    lid = lid.cut(wall_slots("right", pcb(0, 66)[1], pcb(0, 48)[1], zv0, zv1))       # BME680 corner
    lid = lid.cut(wall_slots("back", 66, 86, zv0, zv1))                              # MiCS exhaust (top on wall)
    lid = lid.cut(wall_slots("back", 8, 44, zv0, zv1))                               # J9 / left side exhaust
    lid = lid.cut(wall_slots("front", 34, 86, zv0, zv1))                             # BME intake (bottom on wall)
    lid = lid.cut(wall_slots("left", pcb(0, 58)[1], pcb(0, 12)[1], zv0, zv1))        # cross flow
    # label on the face below the window (reads correctly when wall-mounted)
    t = (cq.Workplane("XY").workplane(offset=Z_TOP - 0.6).center(*pcb(45.0, 63.6))
         .text("AIR QUALITY", 2.4, 1.0, combine=False, halign="center", valign="center"))
    lid = lid.cut(t)
    return lid


# ================================================================ fit-check parts
def check_parts(step_path):
    """Board-mounted parts from the board STEP + case-specific stand-ins (display at the v4.1 height, PMS in its bay,
    cable plugs and the USB-C plug overmold)."""
    parts = {}
    if step_path and os.path.exists(step_path):
        board = cq.importers.importStep(step_path)
        for i, s in enumerate(board.solids().vals()):
            b = s.BoundingBox()
            # skip the STEP's display (z >= 19), its stand-in posts / cables (top > 18) and its PMS (below the board)
            if b.zmax > 18.0 or b.zmin < -0.5:
                continue
            parts[f"board STEP solid {i} ({b.xlen:.0f}x{b.ylen:.0f}x{b.zlen:.1f})"] = \
                cq.Workplane("XY").add(s).translate((0, 0, Z_PB))
    else:
        print("WARNING: board STEP not found; fit check uses stand-ins only")
    parts["Display module (ASSUME T 5.0)"] = bbox(SCREEN[0], SCREEN[1], SCREEN[2], SCREEN[3],
                                                   Z0 + DISP_BOTTOM, Z0 + DISP_BOTTOM + DISP_T)
    parts["J9 Dupont housings (ASSUME 14 mm)"] = bbox(7.7, 6.2, 35.7, 8.8, Z0 + 2.5, Z0 + DUPONT_TOP)
    parts["J9 wire bend zone"] = bbox(7.7, 4.0, 35.7, 8.8, Z0 + DUPONT_TOP, Z0 + DISP_BOTTOM)
    parts["J8 Dupont housings (ASSUME)"] = bbox(86.2, 20.2, 88.8, 40.5, Z0 + 2.5, Z0 + DUPONT_TOP)
    parts["PMS cable round the right edge (ASSUME 1.2 thick)"] = bbox(90.3, 21.0, 91.5, 39.0, FLOOR + PMS["H"] - 2, Z0 + DUPONT_TOP + 2)
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    parts["PMS5003 (DS)"] = box(PMS_X0, ya, FLOOR, PMS_X0 + PMS["W"], yb, FLOOR + PMS["H"])
    zc = Z0 + J1_CZ
    y_face = pcb(0, J1_MOUTH_Y)[1]
    parts["USB-C plug overmold 12.35x6.5 (ASSUME)"] = (cq.Workplane("XZ").workplane(offset=-(OY0 - 12)).center(J1_X, zc)
                                                       .slot2D(12.35, 6.5, 0).extrude(-(y_face - 0.25 - (OY0 - 12))))
    return parts


if __name__ == "__main__":
    default_step = os.path.join(HERE, "..", "..", "pcb", "v3.0-usb-candidate", "3d", "aqs-v3.0-rc1-assembled.step")
    step = sys.argv[1] if len(sys.argv) > 1 else default_step
    base, lid = make_base(), make_lid()
    for name, shape in [("aqs-case-v4.1-base", base), ("aqs-case-v4.1-lid", lid)]:
        cq.exporters.export(shape, os.path.join(OUT, name + ".step"))
    cq.exporters.export(base, os.path.join(OUT, "aqs-case-v4.1-base.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP)),
                        os.path.join(OUT, "aqs-case-v4.1-lid-print-orientation.stl"), tolerance=0.02, angularTolerance=0.1)
    parts = check_parts(step)
    assy = cq.Assembly(name="aqs-case-v4.1-assembly")
    assy.add(base, name="base", color=cq.Color(0.85, 0.85, 0.88))
    assy.add(lid, name="lid", color=cq.Color(0.25, 0.55, 0.85, 0.5))
    if os.path.exists(step):
        assy.add(cq.importers.importStep(step).translate((0, 0, Z_PB)), name="board_v3_0_rc1", color=cq.Color(0.1, 0.5, 0.2))
    for n in ("Display module (ASSUME T 5.0)", "PMS5003 (DS)"):
        assy.add(parts[n], name="".join(ch if ch.isalnum() else "_" for ch in n), color=cq.Color(0.2, 0.2, 0.25))
    assy.save(os.path.join(OUT, "aqs-case-v4.1-assembly.step"))
    print("outside size: %.1f x %.1f x %.1f mm" % (OX1 - OX0, OY1 - OY0, Z_TOP))
    print("board top z %.2f, display underside z %.2f (%.1f above board), lid ceiling z %.2f" % (Z0, Z0 + DISP_BOTTOM, DISP_BOTTOM, Z_CEIL))
    print("display side clearance per side (x): %.2f mm; front/back gap beside display: %.2f / %.2f mm" % (
        ((CX1 - CX0) - DISP_W) / 2, (PCB_H + GAP_FRONT) - SCREEN[3], SCREEN[1] + GAP_BACK))
    print("window (board coords):", tuple(round(v, 2) for v in WINDOW))
    print("J1 pocket depth from outer face: %.2f mm" % (pcb(0, J1_MOUTH_Y)[1] - 0.2 - OY0))
    print("M3 screw: head seat z %.1f, board top z %.1f -> M3x25 reaches z %.1f (%.1f mm into the lid boss)" % (
        FLOOR + 8.0, Z0, FLOOR + 8.0 + 25, FLOOR + 8.0 + 25 - Z0))
    clashes = 0
    for case_name, c in [("base", base), ("lid", lid)]:
        for n, p in parts.items():
            try:
                v = c.intersect(p).val().Volume()
            except Exception:
                v = 0.0
            if v > 0.01:
                clashes += 1
                print(f"CLASH {case_name} x {n}: {v:.2f} mm3")
    # closest approach of the tallest board parts to the display
    tops = sorted(((p.val().BoundingBox().zmax - Z0, n) for n, p in parts.items() if n.startswith("board STEP")), reverse=True)[:4]
    for zt, n in tops:
        print("tallest board part: %s top %.2f mm above board -> %.2f mm under the display" % (n, zt, DISP_BOTTOM - zt))
    print("checked %d parts, %d clashes" % (len(parts), clashes))
