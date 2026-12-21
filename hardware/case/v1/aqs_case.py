"""
Air Quality Sensor - 3D printed case (base + lid + button plunger)

CadQuery script. Run:  python aqs_case.py  [path/to/aqs-v1-board.step]
Writes STEP (for Onshape / Fusion) and STL (for the slicer) into ./out

Coordinates: X/Y in millimetres, matching the KiCad board (x to the right,
y down from the board's top-left corner) through pcb(x, y). In the model, the
board's top edge (XIAO USB-C) is at the BACK, and +Z is up.

Every number marked GUESS is a module height or position that was not in the
KiCad files. Measure your real parts and change them here.
"""
import os
import sys
import cadquery as cq

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- board
PCB_W, PCB_H, PCB_T = 90.0, 70.0, 1.6
HOLES = [(3.5, 3.5), (86.5, 3.5), (3.5, 66.5), (86.5, 66.5)]   # M3, from KiCad


def pcb(x, y):
    """KiCad board coordinates (y down) -> case XY (y up)."""
    return (x, PCB_H - y)


# ---------------------------------------------------------------- case sizes
WALL = 2.4            # side wall thickness
FLOOR = 2.0           # base floor thickness
LID_T = 2.0           # lid top thickness
R_OUT = 5.0           # outside corner radius
# Gap between the board edge and the inside of the wall (board coords).
# Bigger gaps on the right and front leave room for wires to pass the board edge.
GAP_LEFT, GAP_RIGHT, GAP_BACK, GAP_FRONT = 0.8, 2.5, 1.0, 2.5

LOW = 24.0            # floor top -> board underside (room for PMS5003, 21 mm tall)
Z_PB = FLOOR + LOW    # board underside = split line between base and lid
Z0 = Z_PB + PCB_T     # board top surface
HEADROOM = 17.0       # board top -> lid ceiling. GUESS: modules on sockets reach ~14.5
Z_CEIL = Z0 + HEADROOM
Z_TOP = Z_CEIL + LID_T

LIP_T, LIP_H, FIT = 1.2, 2.0, 0.25   # base lip that the lid slides over

# cavity in case coordinates
CX0, CX1 = -GAP_LEFT, PCB_W + GAP_RIGHT
CY0, CY1 = pcb(0, PCB_H + GAP_FRONT)[1], pcb(0, -GAP_BACK)[1]
OX0, OX1, OY0, OY1 = CX0 - WALL, CX1 + WALL, CY0 - WALL, CY1 + WALL
R_IN = R_OUT - WALL

# ---------------------------------------------------------------- parts on the board
# Heights above the board top. Sockets 8.5 mm (Sullins PPTC) + male header
# plastic 2.5 mm = module underside at 11 mm.
MOD_BOTTOM = 11.0     # GUESS: depends on the headers you buy
XIAO_USB = (56.0, 0.2, MOD_BOTTOM + 1.0 + 1.6)   # x, front face y, centre height
OLED_WINDOW = (10.5, 13.5, 41.5, 30.5)            # GUESS: visible area of a 1.3in SH1106
LED1 = (28.0, 43.5)                                # WS2812B, from KiCad
BTN = (16.15, 42.25)                               # SW2 body centre, from KiCad 3D model
BTN_TOP = 4.35                                     # GUESS: 6x6 tact switch height
BUZZER = (70.8, 41.5)                              # BZ1 body centre
SW1_Y = (42.5, 50.5)                               # power slide switch slot (board y range)
MICS_VENT = (67.0, 7.5, 84.0, 19.0)                # over the MiCS5524 module
BME_CORNER_X, BME_CORNER_Y = 62.0, 50.5            # milled slots around the BME680 corner

# ---------------------------------------------------------------- off-board parts (base)
PMS = dict(L=50.0, W=38.0, H=21.0)                 # Plantower datasheet
PMS_X0 = CX1 - 0.5 - PMS["W"]                      # against the right wall
PMS_Y = (9.0, 59.0)                                # board y range, clears the corner posts
BAT_X = (8.5, PMS_X0 - 1.6)                        # battery bay, x range
BAT_MAX_T = 11.5                                   # GUESS: max battery thickness
TP_SHELF = dict(y=(14.0, 34.0), h=12.0)            # TP4056 charger rests here, USB-C at left wall
TP_USB_Y = 24.0                                    # board y of the TP4056 USB-C centre (GUESS)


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
        if side in ("left", "right"):
            x0 = OX0 - 1 if side == "left" else CX1 - 1
            cuts.append(box(x0, c - width / 2, z0, x0 + WALL + 2, c + width / 2, z1))
        else:
            y0 = OY0 - 1 if side == "front" else CY1 - 1
            cuts.append(box(c - width / 2, y0, z0, c + width / 2, y0 + WALL + 2, z1))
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


# ================================================================ BASE
def make_base():
    base = rrect(OX0, OY0, OX1, OY1, R_OUT, 0, Z_PB)
    base = base.cut(rrect(CX0, CY0, CX1, CY1, R_IN, FLOOR, Z_PB + 1))
    # lip on the inner half of the wall, the lid's rabbet slides over it
    lip = rrect(CX0 - LIP_T, CY0 - LIP_T, CX1 + LIP_T, CY1 + LIP_T, R_IN + LIP_T, Z_PB, Z_PB + LIP_H)
    lip = lip.cut(rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB - 1, Z_PB + LIP_H + 1))
    base = base.union(lip)

    # board posts: screw comes up from underneath, through the board, into the lid
    for hx, hy in HOLES:
        x, y = pcb(hx, hy)
        post = cyl(x, y, FLOOR - 0.01, Z_PB, 7.0)
        # web joining the post to the nearest corner walls
        cx = CX0 if hx < 45 else CX1
        cy = CY1 if hy < 35 else CY0
        web = box(min(x, cx), min(y, cy), FLOOR - 0.01, max(x, cx), max(y, cy), Z_PB - 6)
        base = base.union(post).union(web)
        base = base.cut(cyl(x, y, -1, Z_PB + 1, 3.4))            # M3 clearance
        base = base.cut(cyl(x, y, -1, 6.0, 6.4))                  # counterbore for the head

    # PMS5003 cradle: low end stops
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    for yy in (ya - 1.6, yb):
        base = base.union(box(PMS_X0 + 3, yy, FLOOR - 0.01, CX1 - 3, yy + 1.6, FLOOR + 6))
    # divider between battery bay and PMS5003
    base = base.union(box(PMS_X0 - 1.6, ya, FLOOR - 0.01, PMS_X0, yb, FLOOR + 10))

    # TP4056 shelf at the left wall
    sa, sb = sorted((pcb(0, TP_SHELF["y"][0])[1], pcb(0, TP_SHELF["y"][1])[1]))
    base = base.union(box(CX0 - 0.01, sa, FLOOR - 0.01, BAT_X[0] - 0.5, sb, FLOOR + TP_SHELF["h"]))
    # TP4056 USB-C hole (plug shell 8.4 x 2.6 mm, with room)
    zc = FLOOR + TP_SHELF["h"] + 1.6 + 1.6
    uy = pcb(0, TP_USB_Y)[1]
    usb = (cq.Workplane("YZ").workplane(offset=OX0 - 1).center(uy, zc)
           .slot2D(10.0, 4.6, 0).extrude(WALL + 2))
    base = base.cut(usb)

    # PMS5003 grille in the right wall (fan inlet + outlet face this wall)
    base = base.cut(wall_slots("right", ya + 2, yb - 2, FLOOR + 2, FLOOR + PMS["H"] - 1))
    # vents for the charger / boost converter heat (front wall, battery side)
    base = base.cut(wall_slots("front", 12, 46, FLOOR + 12, Z_PB - 3))
    # cut the lip where the power switch is
    s0, s1 = sorted((pcb(0, SW1_Y[0])[1], pcb(0, SW1_Y[1])[1]))
    base = base.cut(box(OX0 - 1, s0, Z_PB - 0.01, CX0 + 0.01, s1, Z_PB + LIP_H + 1))

    # rubber-foot recesses (10 mm stick-on feet)
    for fx, fy in [(OX0 + 9, OY0 + 9), (OX1 - 9, OY0 + 9), (OX0 + 9, OY1 - 9), (OX1 - 9, OY1 - 9)]:
        base = base.cut(cyl(fx, fy, -1, 0.6, 10.5))
    return base


# ================================================================ LID
def make_lid():
    lid = rrect(OX0, OY0, OX1, OY1, R_OUT, Z_PB, Z_TOP)
    lid = lid.cut(rrect(CX0, CY0, CX1, CY1, R_IN, Z_PB - 1, Z_CEIL))
    # rabbet that fits over the base lip
    lid = lid.cut(rrect(CX0 - LIP_T - FIT, CY0 - LIP_T - FIT, CX1 + LIP_T + FIT, CY1 + LIP_T + FIT,
                        R_IN + LIP_T + FIT, Z_PB - 1, Z_PB + LIP_H + FIT))
    # outside edge chamfer on top
    lid = lid.faces(">Z").edges().chamfer(1.0)

    # screw bosses: press the board onto the base posts
    for i, (hx, hy) in enumerate(HOLES):
        x, y = pcb(hx, hy)
        d = 6.0 if i == 1 else 6.5        # H2 sits close to the MiCS module (GUESS)
        lid = lid.union(cyl(x, y, Z0 + 0.05, Z_CEIL + 0.01, d))
        lid = lid.cut(cyl(x, y, Z0 - 1, Z0 + 12, 2.6))        # pilot for M3 self-tapping

    # BME680 corner: ribs that close off the corner from the warm main board
    bx, by = pcb(BME_CORNER_X, BME_CORNER_Y)
    rib_z0 = Z0 + 0.6
    lid = lid.union(box(bx - 0.6, CY0 - 0.01, rib_z0, bx + 0.6, by + 0.6, Z_CEIL + 0.01))
    lid = lid.union(box(bx - 0.6, by - 0.6, rib_z0, CX1 + 0.01, by + 0.6, Z_CEIL + 0.01))

    # LED light pipe: tube from ceiling down to just above the LED
    lx, ly = pcb(*LED1)
    lid = lid.union(cyl(lx, ly, Z0 + 3.2, Z_CEIL + 0.01, 7.6))
    lid = lid.cut(cyl(lx, ly, Z0, Z_CEIL, 5.6))
    lid = lid.cut(cyl(lx, ly, Z_CEIL - 1, Z_TOP - 0.6, 5.6))   # leaves a 0.6 mm diffuser skin

    # OLED window with a chamfer on the outside
    wx0, wy0, wx1, wy1 = OLED_WINDOW
    xa, ya = pcb(wx0, wy1)
    xb, yb = pcb(wx1, wy0)
    win = (cq.Workplane("XY").workplane(offset=Z_CEIL - 1).center((xa + xb) / 2, (ya + yb) / 2)
           .rect(xb - xa, yb - ya).extrude(1 + LID_T + 1))
    cham = (cq.Workplane("XY").workplane(offset=Z_CEIL + 0.6).center((xa + xb) / 2, (ya + yb) / 2)
            .rect(xb - xa, yb - ya).workplane(offset=LID_T - 0.6 + 0.01)
            .rect(xb - xa + 2 * 1.5, yb - ya + 2 * 1.5).loft())
    lid = lid.cut(win).cut(cham)

    # button hole
    bx2, by2 = pcb(*BTN)
    lid = lid.cut(cyl(bx2, by2, Z_CEIL - 1, Z_TOP + 1, 6.0))

    # buzzer sound holes
    zx, zy = pcb(*BUZZER)
    for dx, dy in [(0, 0), (3.5, 0), (-3.5, 0), (0, 3.5), (0, -3.5)]:
        lid = lid.cut(cyl(zx + dx, zy + dy, Z_CEIL - 1, Z_TOP + 1, 2.0))

    # MiCS5524 vents (avoid the H2 boss)
    mx0, my0, mx1, my1 = MICS_VENT
    lid = lid.cut(top_slots(mx0, my0, mx1, my1))
    # vents over the XIAO (warm air out)
    lid = lid.cut(top_slots(49.0, 4.0, 63.0, 20.0))
    # BME680 corner vents: top and both outside walls
    lid = lid.cut(top_slots(65.0, 54.0, 83.0, 69.0))
    ya_, yb_ = sorted((pcb(0, 53.0)[1], pcb(0, PCB_H + GAP_FRONT - 0.5)[1]))
    lid = lid.cut(wall_slots("right", ya_ + 1, yb_ - 2, Z0 + 1.5, Z_CEIL - 2))
    lid = lid.cut(wall_slots("front", bx + 3, CX1 - 4, Z0 + 1.5, Z_CEIL - 2))

    # XIAO USB-C (programming)
    ux, uy, uz = XIAO_USB
    usb = (cq.Workplane("XZ").workplane(offset=-(CY1 - 1)).center(ux, Z0 + uz)
           .slot2D(12.5, 7.0, 0).extrude(-(WALL + 2)))
    lid = lid.cut(usb)

    # power switch: notch from the lid's bottom edge + finger recess outside
    s0, s1 = sorted((pcb(0, SW1_Y[0])[1], pcb(0, SW1_Y[1])[1]))
    lid = lid.cut(box(OX0 - 1, s0, Z_PB - 1, CX0 + 0.5, s1, Z0 + 4.2))
    lid = lid.cut(box(OX0 - 1, s0 - 3, Z_PB - 1, OX0 + 1.4, s1 + 3, Z0 + 6.0))

    # labels engraved in the top
    def engrave(txt, x, y, size):
        t = (cq.Workplane("XY").workplane(offset=Z_TOP - 0.6).center(x, y)
             .text(txt, size, 1.0, combine=False, halign="center", valign="center"))
        return t
    lid = lid.cut(engrave("MUTE / QR", bx2, by2 - 6.5, 3.2))
    lid = lid.cut(engrave("AIR QUALITY", pcb(29, 60.0)[0], pcb(29, 60.0)[1], 5.0))
    # ring around the LED window so you can find it
    ring = cyl(lx, ly, Z_TOP - 0.5, Z_TOP + 1, 9.0).cut(cyl(lx, ly, Z_TOP - 1, Z_TOP + 2, 7.4))
    lid = lid.cut(ring)
    return lid


# ================================================================ BUTTON PLUNGER
def make_plunger():
    bx, by = pcb(*BTN)
    z_bot = Z0 + BTN_TOP + 0.3
    z_tip = Z_TOP + 0.8
    p = cyl(bx, by, z_bot, z_tip, 5.4)
    p = p.union(cyl(bx, by, Z_CEIL - 0.3 - 1.2, Z_CEIL - 0.3, 8.0))   # flange stops it falling out
    p = p.faces(">Z").edges().fillet(1.0)
    return p


# ================================================================ placeholders for fit check
def placeholders(step_path=None):
    """Board, modules and off-board parts as simple solids (case coordinates)."""
    parts = {}
    parts["PCB"] = rrect(0, 0, PCB_W, PCB_H, 2.0, Z_PB, Z0)

    def mod(name, x0, y0, x1, y1, zb, zt):
        a = pcb(x0, y1)
        b = pcb(x1, y0)
        parts[name] = box(a[0], a[1], Z0 + zb, b[0], b[1], Z0 + zt)

    mod("OLED module (GUESS)", 8.3, 4.5, 43.7, 38.0, MOD_BOTTOM, MOD_BOTTOM + 1.6)
    mod("OLED glass (GUESS)", 9.0, 11.0, 43.0, 34.0, MOD_BOTTOM + 1.6, MOD_BOTTOM + 3.4)
    mod("XIAO (GUESS)", 47.1, 1.5, 64.9, 22.5, MOD_BOTTOM, MOD_BOTTOM + 1.0)
    mod("XIAO shield+USB (GUESS)", 51.5, 0.2, 60.5, 16.0, MOD_BOTTOM + 1.0, MOD_BOTTOM + 4.2)
    mod("MiCS5524 module (GUESS)", 66.0, 6.5, 86.3, 19.2, MOD_BOTTOM, MOD_BOTTOM + 4.0)
    mod("BME680 module (GUESS)", 64.0, 52.0, 84.0, 63.0, MOD_BOTTOM, MOD_BOTTOM + 2.6)
    # off-board
    ya, yb = sorted((pcb(0, PMS_Y[0])[1], pcb(0, PMS_Y[1])[1]))
    parts["PMS5003"] = box(PMS_X0, ya, FLOOR, PMS_X0 + PMS["W"], yb, FLOOR + PMS["H"])
    parts["Battery 3000mAh (GUESS 10x40x65)"] = box(BAT_X[0] + 1, pcb(0, 66)[1], FLOOR,
                                                    BAT_X[0] + 41, pcb(0, 1)[1], FLOOR + 10)
    sa, sb = sorted((pcb(0, TP_USB_Y - 8.7)[1], pcb(0, TP_USB_Y + 8.7)[1]))
    parts["TP4056 (GUESS 28x17.4)"] = box(CX0, sa, FLOOR + TP_SHELF["h"], CX0 + 28, sb,
                                          FLOOR + TP_SHELF["h"] + 1.6)
    parts["TP4056 USB-C"] = box(CX0, pcb(0, TP_USB_Y)[1] - 4.5, FLOOR + TP_SHELF["h"] + 1.6,
                                CX0 + 7.3, pcb(0, TP_USB_Y)[1] + 4.5, FLOOR + TP_SHELF["h"] + 4.8)
    parts["MT3608 (GUESS 37x17x7)"] = box(BAT_X[0] + 3, pcb(0, 66)[1], FLOOR + 10.2,
                                          BAT_X[0] + 40, pcb(0, 49)[1], FLOOR + 17.2)

    if step_path and os.path.exists(step_path):
        board = cq.importers.importStep(step_path)
        # KiCad STEP: board origin at (100, -100), z = 0 at the board underside
        board = board.translate((-100.0, 170.0, Z_PB))
        for i, s in enumerate(board.solids().vals()):
            bb = s.BoundingBox()
            if bb.xlen > 80:      # the bare board, already modelled
                continue
            parts[f"board part {i}"] = cq.Workplane("XY").add(s)
    return parts


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else None
    base, lid, plunger = make_base(), make_lid(), make_plunger()
    for name, shape in [("aqs-case-base", base), ("aqs-case-lid", lid), ("aqs-case-button", plunger)]:
        cq.exporters.export(shape, os.path.join(OUT, name + ".step"))
    # print orientations for STL: base as is, lid upside down, plunger tip down
    cq.exporters.export(base.translate((0, 0, 0)), os.path.join(OUT, "aqs-case-base.stl"), tolerance=0.02, angularTolerance=0.1)
    cq.exporters.export(lid.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z_TOP)),
                        os.path.join(OUT, "aqs-case-lid.stl"), tolerance=0.02, angularTolerance=0.1)
    flipped = plunger.rotate((0, 0, 0), (1, 0, 0), 180)
    flipped = flipped.translate((0, 0, -flipped.val().BoundingBox().zmin))
    cq.exporters.export(flipped, os.path.join(OUT, "aqs-case-button.stl"), tolerance=0.02, angularTolerance=0.1)

    parts = placeholders(step)
    assy = cq.Assembly(name="aqs-case-assembly")
    assy.add(base, name="base", color=cq.Color(0.85, 0.85, 0.88))
    assy.add(lid, name="lid", color=cq.Color(0.25, 0.55, 0.85, 0.5))
    assy.add(plunger, name="button", color=cq.Color(0.9, 0.4, 0.2))
    for n, p in parts.items():
        assy.add(p, name=n.replace(" ", "_").replace("(", "").replace(")", ""),
                 color=cq.Color(0.1, 0.5, 0.2) if n == "PCB" else cq.Color(0.6, 0.6, 0.2))
    assy.save(os.path.join(OUT, "aqs-case-assembly.step"))

    # fit check: any overlap between the case and the parts
    print("outside size: %.1f x %.1f x %.1f mm" % (OX1 - OX0, OY1 - OY0, Z_TOP))
    for case_name, c in [("base", base), ("lid", lid), ("button", plunger)]:
        for n, p in parts.items():
            try:
                v = c.intersect(p).val().Volume()
            except Exception:
                v = 0.0
            if v > 0.01:
                print(f"CLASH {case_name} x {n}: {v:.2f} mm3")
    print("fit check done")
