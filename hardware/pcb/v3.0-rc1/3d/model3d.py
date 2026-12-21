"""AQS v3.0-rc1 simple 3D model (board + parts + modules) from the KiCad board data.
Shapes are SIMPLE STAND-INS (boxes/cylinders) sized from footprints and maker sizes where known;
they are not maker 3D models. Run with the cadquery venv:  python model3d.py /tmp/board3d.json OUTDIR
Writes: board-white.step, assembled.step, and per-colour STL groups for rendering.
"""
import json, math, os, sys
import cadquery as cq

J = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)
T = 1.6  # board thickness (KiCad)


def X(x): return x - 100.0
def Y(y): return 170.0 - y


FP = {f["ref"]: f for f in J["fps"]}
DNP = {"D3", "D4", "F1"}  # not fitted

groups = {}  # colour -> list of solids


def add(col, wp):
    groups.setdefault(col, []).append(wp)


def box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0), centered=False).translate((min(x0, x1), min(y0, y1), min(z0, z1)))


def cylz(cx, cy, z0, h, r):
    return cq.Workplane("XY").circle(r).extrude(h).translate((cx, cy, z0))


def cyl_axis(p0, p1, r):
    (x0, y0, z0), (x1, y1, z1) = p0, p1
    L = math.dist(p0, p1)
    d = cq.Vector(x1 - x0, y1 - y0, z1 - z0).normalized()
    return cq.Workplane(cq.Plane(origin=(x0, y0, z0), xDir=d.cross(cq.Vector(0, 0, 1)) if abs(d.z) < 0.9 else cq.Vector(1, 0, 0), normal=d)).circle(r).extrude(L)


# ------------------------------------------------------------------ board
outline = (cq.Workplane("XY").rect(90, 70).extrude(T).translate((45, 35, 0))
           .edges("|Z").fillet(2.0))
# slots (Edge.Cuts): horizontal y 149.7-151.3, x 166-188; vertical x 161.2-162.8, y 155-168
outline = outline.cut(cq.Workplane("XY").slot2D(22 + 1.6, 1.6, 0).extrude(T + 2).translate((X(177), Y(150.5), -1)))
outline = outline.cut(cq.Workplane("XY").slot2D(13 + 1.6, 1.6, 90).extrude(T + 2).translate((X(162), Y(161.5), -1)))
holes = []
for f in J["fps"]:
    for (num, px, py, dx, dy, sx, sy, attr, shape) in f["pads"]:
        if dx > 0:
            holes.append((X(px), Y(py), dx))
pts = {}
for hx, hy, d in holes:
    pts.setdefault(round(d, 2), []).append((hx, hy))
for d, pl in pts.items():
    outline = outline.cut(cq.Workplane("XY").pushPoints(pl).circle(d / 2).extrude(T + 2).translate((0, 0, -1)))
BOARD = outline

# pads (top) as thin gold rings / squares
for f in J["fps"]:
    if f["ref"] in DNP or f["ref"].startswith("H"):
        continue
    for (num, px, py, dx, dy, sx, sy, attr, shape) in f["pads"]:
        cx, cy = X(px), Y(py)
        if dx > 0:
            ring = cylz(cx, cy, T, 0.04, max(sx, sy) / 2).cut(cylz(cx, cy, T - 0.1, 0.3, dx / 2))
            add("gold", ring)
        elif f["ref"].startswith(("TP", "JP")):
            add("gold", box(cx - sx / 2, cy - sy / 2, T, cx + sx / 2, cy + sy / 2, T + 0.04))


def pad_xy(ref):
    return [(X(p[1]), Y(p[2])) for p in FP[ref]["pads"]]


def mid(ref):
    pp = pad_xy(ref)
    return (sum(p[0] for p in pp) / len(pp), sum(p[1] for p in pp) / len(pp))


# ------------------------------------------------------------------ JLC-soldered parts
for ref, f in FP.items():
    if ref in DNP:
        continue
    fp = f["fp"]
    pp = pad_xy(ref)
    if fp.startswith("R_Axial"):
        a, b = pp[0], pp[1]
        z = T + 1.25
        d = (b[0] - a[0], b[1] - a[1]); L = math.hypot(*d); u = (d[0] / L, d[1] / L)
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        p0 = (c[0] - u[0] * 3.15, c[1] - u[1] * 3.15, z); p1 = (c[0] + u[0] * 3.15, c[1] + u[1] * 3.15, z)
        add("resistor", cyl_axis(p0, p1, 1.2))
        for e, s in ((a, p0), (b, p1)):
            add("lead", cyl_axis((e[0], e[1], T), (e[0], e[1], z), 0.3))
            add("lead", cyl_axis((e[0], e[1], z), (s[0], s[1], z), 0.3))
    elif fp.startswith("D_DO-35"):
        a, b = pp[0], pp[1]; z = T + 1.0
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        add("glass", cyl_axis((c[0] - 2.0, c[1], z), (c[0] + 2.0, c[1], z), 0.95))
        add("black", cyl_axis((c[0] - 2.0, c[1], z), (c[0] - 1.5, c[1], z), 0.97))  # cathode band (pad 1 = K)
        for e in (a, b):
            add("lead", cyl_axis((e[0], e[1], T), (e[0], e[1], z), 0.25))
        add("lead", cyl_axis((a[0], a[1], z), (b[0], b[1], z), 0.25))
    elif fp.startswith("C_Disc"):
        c = mid(ref); a, b = pp[0], pp[1]
        ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        disc = (cq.Workplane("XZ").circle(2.0).extrude(1.25, both=True)
                .rotate((0, 0, 0), (0, 0, 1), ang).translate((c[0], c[1], T + 3.0)))
        add("ceramic", disc)
    elif fp.startswith("CP_Radial"):
        c = mid(ref)
        add("ecap", cylz(c[0], c[1], T + 0.5, 11.0, 2.5))
        add("silver", cylz(c[0], c[1], T + 11.5, 0.05, 2.2))
    elif fp.startswith("TO-92"):
        c = mid(ref)
        body = cylz(c[0], c[1], T + 3.0, 4.6, 2.4).intersect(box(c[0] - 3, c[1] - 1.6, T + 2.9, c[0] + 3, c[1] + 3, T + 7.8))
        add("black", body)
        for e in pp:
            add("lead", cyl_axis((e[0], e[1], T), (c[0] + (e[0] - c[0]) * 0.5, c[1], T + 3.0), 0.25))
    elif fp.startswith("DIP-14"):
        xs = [p[0] for p in pp]; ys = [p[1] for p in pp]
        add("black", box(min(xs) + 0.9, min(ys) - 1.3, T + 0.5, max(xs) - 0.9, max(ys) + 1.3, T + 3.8))
        for e in pp:
            add("lead", box(e[0] - 0.25, e[1] - 0.25, T, e[0] + 0.25, e[1] + 0.25, T + 1.5))
    elif fp.startswith("Buzzer"):
        c = mid(ref)
        add("black", cylz(c[0], c[1], T, 9.5, 6.0).cut(cylz(c[0], c[1], T + 8.0, 2, 1.0)))
    elif fp.startswith("PinHeader") or fp.startswith("PinSocket") or fp.startswith("XIAO"):
        if fp.startswith("XIAO"):
            rows = [[p for p in pp if p[0] < mid(ref)[0]], [p for p in pp if p[0] > mid(ref)[0]]]
            female = True
        else:
            rows = [pp]; female = fp.startswith("PinSocket")
        for row in rows:
            xs = [p[0] for p in row]; ys = [p[1] for p in row]
            h = 8.5 if female else 2.5
            add("black", box(min(xs) - 1.27, min(ys) - 1.27, T, max(xs) + 1.27, max(ys) + 1.27, T + h))
            if not female:
                for e in row:
                    add("gold", box(e[0] - 0.32, e[1] - 0.32, T, e[0] + 0.32, e[1] + 0.32, T + 2.5 + 6.0))
    elif fp.startswith("USB_C"):
        # GCT USB4135 body 8.94 wide (MFR); depth/height ASSUME; mouth at the board edge
        add("silver", box(X(120) - 4.47, 0.0 - 0.3, T, X(120) + 4.47, 7.0, T + 3.26))
    elif fp.startswith(("R_0603", "C_0603", "R_0805", "C_0805", "SOT-363", "TI_RPW")):
        sz = {"R_0603": (1.6, 0.8, 0.45, "black"), "C_0603": (1.6, 0.8, 0.8, "ceramic"),
              "R_0805": (2.0, 1.25, 0.5, "black"), "C_0805": (2.0, 1.25, 1.0, "ceramic"),
              "SOT-363": (2.0, 1.25, 1.0, "black"), "TI_RPW": (2.0, 2.0, 0.75, "black")}
        k = next(k for k in sz if fp.startswith(k))
        l, w, h, col = sz[k]
        if abs(f["rot"]) % 180 == 90:
            l, w = w, l
        cx, cy = X(f["x"]), Y(f["y"])
        add(col, box(cx - l / 2, cy - w / 2, T, cx + l / 2, cy + w / 2, T + h))

board_parts = {k: list(v) for k, v in groups.items()}

# ------------------------------------------------------------------ modules (plug-in, owner-bought) - SIZES PARTLY ASSUMED
MOD_Z = T + 8.5 + 2.5   # socket 8.5 mm (SHOU HAN/BOOMELE H8.5 class) + module header plastic 2.5 mm (ASSUME)
mods = {}


def madd(col, wp):
    mods.setdefault(col, []).append(wp)


# XIAO ESP32S3: 21 x 17.8 mm (Seeed), USB-C toward board top edge
cx, cy = mid("U1")
madd("blue", box(cx - 8.9, cy - 10.5, MOD_Z, cx + 8.9, cy + 10.5, MOD_Z + 1.0))
madd("silver", box(cx - 6.0, cy - 7.5, MOD_Z + 1.0, cx + 6.0, cy + 4.0, MOD_Z + 3.2))
madd("silver", box(cx - 4.5, cy + 10.5 - 7.3, MOD_Z + 1.0, cx + 4.5, cy + 10.8, MOD_Z + 4.2))
for p in pad_xy("U1"):
    madd("gold", box(p[0] - 0.3, p[1] - 0.3, T + 8.5, p[0] + 0.3, p[1] + 0.3, MOD_Z))
# MiCS5524 breakout (Adafruit 3199) - outline as case v4 (ASSUME)
madd("black", box(X(166.0), Y(119.2), MOD_Z, X(186.3), Y(106.5), MOD_Z + 1.6))
madd("silver", box(X(170.0), Y(115.5), MOD_Z + 1.6, X(175.0), Y(110.5), MOD_Z + 3.0))
# BME680 6-pin breakout (maker not chosen) - generic 6-pin board above J10 (ASSUME)
madd("purple", box(X(166.4), Y(167.3), MOD_Z, X(183.3), Y(152.5), MOD_Z + 1.6))
madd("silver", box(X(173.4), Y(161.0), MOD_Z + 1.6, X(176.4), Y(158.0), MOD_Z + 2.5))
# Display: Waveshare 3.5in 92.44 x 61.00 (MFR), centred on the board, 17.5 mm above (ASSUME), 5 mm thick (ASSUME)
DZ = T + 17.5
madd("blue", box(45 - 46.22, 35 - 30.5, DZ, 45 + 46.22, 35 + 30.5, DZ + 1.6))
madd("silver", box(45 - 41.0, 35 - 27.5, DZ + 1.6, 45 + 41.0, 35 + 27.5, DZ + 4.0))
madd("glass_black", box(45 - 43.0, 35 - 29.5, DZ + 4.0, 45 + 43.0, 35 + 29.5, DZ + 5.0))
madd("screen", box(45 - 36.72, 35 - 24.48, DZ + 5.0, 45 + 36.72, 35 + 24.48, DZ + 5.02))
# display support posts on the 4 mounting holes (case bosses stand in for these)
for hx, hy in ((3.5, 66.5), (86.5, 66.5), (3.5, 3.5), (86.5, 3.5)):
    madd("white_plastic", cylz(hx, hy, T, 17.5, 2.6).cut(cylz(hx, hy, T - 1, 20, 1.6)))
# PMS5003 50 x 38 x 21 mm (Plantower DS) under the board, as case v4 (board x 52..90, y 9..59)
madd("silver", box(52.0, Y(159.0), -23.2, 90.0, Y(109.0), -2.2))
madd("black", box(56.0, Y(156.0), -23.25, 66.0, Y(146.0), -23.2))
# cables (simple ribbons, ASSUME routing): PMS -> J8, display -> J9
j8 = pad_xy("J8"); j9 = pad_xy("J9")
madd("cable", box(j8[0][0] + 1.3, j8[-1][1] - 1.0, -2.2, j8[0][0] + 2.6, j8[0][1] + 1.0, T + 6.0))
madd("cable", box(j9[0][0] - 1.0, j9[0][1] + 1.3, T + 8.5, j9[-1][0] + 1.0, j9[0][1] + 2.6, DZ))

# ------------------------------------------------------------------ export
def union_all(lst):
    s = lst[0]
    for o in lst[1:]:
        s = s.union(o, clean=False)
    return s


def write_group(prefix, grp):
    for col, lst in grp.items():
        comp = cq.Compound.makeCompound([s for w in lst for s in w.vals()])
        cq.exporters.export(cq.Workplane().add(comp), os.path.join(OUT, f"{prefix}-{col}.stl"), tolerance=0.05, angularTolerance=0.2)


cq.exporters.export(BOARD, os.path.join(OUT, "pcb-board.stl"), tolerance=0.05, angularTolerance=0.2)
write_group("part", board_parts)
write_group("mod", mods)

COL = {"gold": (0.85, 0.65, 0.2), "resistor": (0.35, 0.55, 0.85), "lead": (0.75, 0.75, 0.75), "glass": (0.9, 0.4, 0.3),
       "black": (0.1, 0.1, 0.1), "ceramic": (0.85, 0.6, 0.25), "ecap": (0.1, 0.15, 0.45), "silver": (0.78, 0.78, 0.8),
       "blue": (0.1, 0.35, 0.65), "purple": (0.45, 0.2, 0.55), "glass_black": (0.05, 0.05, 0.07), "screen": (0.12, 0.2, 0.3),
       "white_plastic": (0.93, 0.93, 0.9), "cable": (0.85, 0.85, 0.85)}


def assy(include_mods):
    a = cq.Assembly(name="aqs-v3.0-rc1")
    a.add(BOARD, name="PCB", color=cq.Color(0.95, 0.95, 0.95))
    for col, lst in board_parts.items():
        a.add(cq.Workplane().add(cq.Compound.makeCompound([s for w in lst for s in w.vals()])), name=f"parts-{col}", color=cq.Color(*COL[col]))
    if include_mods:
        for col, lst in mods.items():
            a.add(cq.Workplane().add(cq.Compound.makeCompound([s for w in lst for s in w.vals()])), name=f"modules-{col}", color=cq.Color(*COL[col]))
    return a


assy(False).save(os.path.join(OUT, "aqs-v3.0-rc1-board-white.step"))
assy(True).save(os.path.join(OUT, "aqs-v3.0-rc1-assembled.step"))
json.dump(COL, open(os.path.join(OUT, "colours.json"), "w"))
print("groups", {k: len(v) for k, v in board_parts.items()}, {k: len(v) for k, v in mods.items()})
