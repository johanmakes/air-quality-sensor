"""Blender scene: AQS v3.0-rc1 as a JLCPCB white-mask board.
env: FINISH=hasl|enig  MODE=bare|assembled|modules  VIEW=hero|top|bottom|close|low  OUT=png  SAMPLES  RESX RESY
Board geometry, holes, part positions and pad/silk/mask artwork come from the KiCad board.
Part bodies are KiCad library 3D models (kicad-packages3d 7.0.11); plug-in modules are simple stand-ins."""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix

E = os.environ
FINISH = E.get("FINISH", "hasl"); MODE = E.get("MODE", "bare"); VIEW = E.get("VIEW", "hero")
OUT = E["OUT"]; SAMPLES = int(E.get("SAMPLES", "96"))
RX, RY = int(E.get("RESX", "1800")), int(E.get("RESY", "1350"))
J = json.load(open("/home/user/w/board.json"))
TEX = "/home/user/w/tex/"
MD = "/usr/share/kicad/3dmodels/"
T = 1.6
DNP = {"D3", "D4", "F1"}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def X(x): return x - 100.0
def Y(y): return 170.0 - y


# ------------------------------------------------------------------ materials
def principled(name, col, metal=0.0, rough=0.4, spec=0.5, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.08
    return m


def srgb(c):
    return tuple(((v / 255) ** 2.2) for v in c)


def board_mat(side):
    pre = TEX + f"{side}_{FINISH}_"
    m = bpy.data.materials.new(f"mask_{side}"); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; Lk = nt.links
    b = N["Principled BSDF"]
    uv = N.new("ShaderNodeTexCoord")

    def img(sfx, non_color):
        n = N.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(pre + sfx + ".png")
        if non_color:
            n.image.colorspace_settings.name = "Non-Color"
        n.interpolation = "Cubic"
        Lk.new(uv.outputs["UV"], n.inputs["Vector"])
        return n
    Lk.new(img("base", False).outputs["Color"], b.inputs["Base Color"])
    Lk.new(img("metal", True).outputs["Color"], b.inputs["Metallic"])
    Lk.new(img("rough", True).outputs["Color"], b.inputs["Roughness"])
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35; bump.inputs["Distance"].default_value = 0.04
    Lk.new(img("height", True).outputs["Color"], bump.inputs["Height"])
    Lk.new(bump.outputs["Normal"], b.inputs["Normal"])
    # solder mask is a thin glossy lacquer: a light clear coat, plus a little subsurface for the white ink
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Subsurface Weight"].default_value = 0.05
    b.inputs["Subsurface Radius"].default_value = (0.4, 0.4, 0.3)
    return m


M_TOP, M_BOT = board_mat("F"), board_mat("B")
M_BARREL = principled("barrel", srgb((196, 199, 203)) if FINISH == "hasl" else srgb((222, 182, 104)), 1.0, 0.3)
M_EDGE = principled("fr4_edge", srgb((222, 214, 182)), 0.0, 0.55)
M_SOLDER = principled("solder", srgb((200, 202, 206)), 1.0, 0.22)

# ------------------------------------------------------------------ board
cu = bpy.data.curves.new("pcb", "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"
cu.extrude = T / 2; cu.resolution_u = 1


def poly(pts):
    s = cu.splines.new("POLY"); s.points.add(len(pts) - 1)
    for p, (x, y) in zip(s.points, pts):
        p.co = (x, y, 0, 1)
    s.use_cyclic_u = True


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


r = 2.0
outer = (arc(88, 2, r, -90, 0, 12) + arc(88, 68, r, 0, 90, 12) + arc(2, 68, r, 90, 180, 12) + arc(2, 2, r, 180, 270, 12))
poly(outer)
# slots (Edge.Cuts): y=150.5 x 166..188, x=162 y 155..168, width 1.6
sx0, sx1, sy = X(166), X(188), Y(150.5)
poly(arc(sx1, sy, 0.8, -90, 90, 16) + arc(sx0, sy, 0.8, 90, 270, 16))
vx, vy0, vy1 = X(162), Y(155), Y(168)
poly(arc(vx, vy1, 0.8, 180, 360, 16) + arc(vx, vy0, 0.8, 0, 180, 16))
for x, y, d, plated, ref in J["holes"]:
    n = 48 if d > 2 else (28 if d > 0.6 else 16)
    poly(arc(X(x), Y(y), d / 2, 0, 360, n)[:-1])
ob = bpy.data.objects.new("PCB", cu); sc.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.convert(target="MESH")
ob = bpy.context.view_layer.objects.active
ob.location.z = T / 2
bpy.ops.object.transform_apply(location=True)
me = ob.data
for mm in (M_TOP, M_BOT, M_BARREL, M_EDGE):
    me.materials.append(mm)
bm = bmesh.new(); bm.from_mesh(me)
uvl = bm.loops.layers.uv.new("UV")
plated = [(X(x), Y(y), d / 2) for x, y, d, p, ref in J["holes"] if p]
for f in bm.faces:
    nz = f.normal.z
    c = f.calc_center_median()
    if nz > 0.5:
        f.material_index = 0
    elif nz < -0.5:
        f.material_index = 1
    else:
        f.material_index = 3
        for hx, hy, hr in plated:
            if abs(c.x - hx) < hr + 0.05 and abs(c.y - hy) < hr + 0.05:
                f.material_index = 2; break
    for l in f.loops:
        l[uvl].uv = (l.vert.co.x / 90.0, l.vert.co.y / 70.0)
    f.smooth = False
bm.to_mesh(me); bm.free()
while len(me.uv_layers) > 1:
    me.uv_layers.remove(me.uv_layers[0])
me.uv_layers[0].active = True; me.uv_layers[0].active_render = True
root = bpy.data.objects.new("ROOT", None); sc.collection.objects.link(root)
ob.parent = root

# ------------------------------------------------------------------ parts (KiCad library models)
cache = {}


def load_model(path):
    if path in cache:
        return cache[path]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.x3d(filepath=path, axis_forward="Y", axis_up="Z")
    new = [o for o in bpy.data.objects if o not in before]
    new_names = [o.name for o in new]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for nm_ in new_names:
        e = bpy.data.objects.get(nm_)
        if e is not None and e != o:
            bpy.data.objects.remove(e)
    o.data.transform(Matrix.Scale(2.54, 4))  # KiCad VRML unit = 0.1 inch
    for mt in o.data.materials:
        if mt.get("fixed"):
            continue
        mt["fixed"] = 1
        mt.use_nodes = True
        b = mt.node_tree.nodes.get("Principled BSDF")
        if not b:
            continue
        nm = mt.name.upper()
        bc = b.inputs["Base Color"].default_value
        b.inputs["Base Color"].default_value = (bc[0] ** 2.2, bc[1] ** 2.2, bc[2] ** 2.2, 1)  # VRML colours are sRGB
        if any(k in nm for k in ("PIN", "MET", "LEAD", "SILVER", "TIN", "GOLD")):
            b.inputs["Metallic"].default_value = 1.0; b.inputs["Roughness"].default_value = 0.28
        else:
            b.inputs["Roughness"].default_value = 0.45
    data = o.data
    bpy.data.objects.remove(o)
    cache[path] = data
    return data


def place(data, name, x, y, rot, off=(0, 0, 0), z=T, extra_rot=None):
    o = bpy.data.objects.new(name, data); sc.collection.objects.link(o)
    m = Matrix.Translation((X(x), Y(y), z)) @ Matrix.Rotation(math.radians(rot), 4, "Z") @ Matrix.Translation(off)
    if extra_rot:
        m = m @ extra_rot
    o.matrix_world = m
    o.parent = root
    return o


if MODE in ("assembled", "modules"):
    for f in J["fps"]:
        if f["ref"] in DNP:
            continue
        for mdl in f["models"]:
            p = mdl["file"].replace("${KICAD6_3DMODEL_DIR}/", MD).replace("${KICAD7_3DMODEL_DIR}/", MD)
            assert not any(mdl["rot"]) and mdl["scale"] == [1, 1, 1], f["ref"]
            place(load_model(p), f["ref"], f["x"], f["y"], f["rot"], tuple(mdl["off"]))
    # render-only stand-ins for footprints that have no library model
    sock = load_model(MD + "Connector_PinSocket_2.54mm.3dshapes/PinSocket_1x07_P2.54mm_Vertical.wrl")
    place(sock, "U1a", 148.38, 104.38, 0); place(sock, "U1b", 163.62, 104.38, 0)
    place(load_model(MD + "Package_DFN_QFN.3dshapes/Texas_RUN0010A_WQFN-10_2x2mm_P0.5mm.wrl"), "U5", 133.0, 162.2, 0)
    # solder cones under every plated THT pad (bottom side) and thin solder on top of THT pads
    import bmesh as _b
    cone = bpy.data.meshes.new("cone"); bm2 = _b.new()
    _b.ops.create_cone(bm2, cap_ends=True, segments=20, radius1=0.75, radius2=0.25, depth=0.7)
    bm2.to_mesh(cone); bm2.free(); cone.materials.append(M_SOLDER)
    for x, y, d, p, ref in J["holes"]:
        if p and ref != "via" and ref not in DNP and not ref.startswith(("H", "TP")):
            o = bpy.data.objects.new("sj", cone); sc.collection.objects.link(o)
            o.location = (X(x), Y(y), -0.35); o.rotation_euler = (math.pi, 0, 0); o.parent = root
            o.scale = (min(1.0, (d + 0.6) / 1.5),) * 2 + (1,)

if MODE == "modules":
    def box(name, mat, x0, y0, z0, x1, y1, z1, bevel=0.15):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object; o.name = name
        o.scale = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))
        o.location = ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
        bpy.ops.object.transform_apply(scale=True)
        if bevel:
            md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 2
        o.data.materials.append(mat); o.parent = root
        return o
    MZ = T + 8.5 + 2.5  # socket 8.5 + module header plastic 2.5 (ASSUME)
    blue = principled("mod_blue", srgb((22, 60, 120)), 0, 0.35, coat=0.3)
    black_pcb = principled("mod_black", srgb((20, 20, 22)), 0, 0.35, coat=0.3)
    purple = principled("mod_purple", srgb((70, 30, 100)), 0, 0.35, coat=0.3)
    shield = principled("shield", srgb((200, 202, 206)), 1, 0.25)
    hdr = load_model(MD + "Connector_PinHeader_2.54mm.3dshapes/PinHeader_1x07_P2.54mm_Vertical.wrl")
    # XIAO ESP32S3: 21 x 17.8 mm (Seeed), USB-C toward the board top edge
    cx, cy = X(156), Y(112)
    box("xiao", blue, cx - 8.9, cy - 10.5, MZ, cx + 8.9, cy + 10.5, MZ + 1.0, 0.3)
    box("xiao_shield", shield, cx - 6.5, cy - 8.5, MZ + 1.0, cx + 6.5, cy + 3.5, MZ + 3.0, 0.2)
    box("xiao_usb", shield, cx - 4.5, cy + 10.5 - 7.3, MZ + 1.0, cx + 4.5, cy + 10.9, MZ + 4.2, 0.6)
    for xx in (148.38, 163.62):
        place(hdr, "xh", xx, 119.62, 0, z=MZ, extra_rot=Matrix.Rotation(math.pi, 4, "X"))
    # MiCS5524 breakout (Adafruit 3199): outline ASSUMED, as earlier case work
    box("mics", blue, X(166.0), Y(119.2), MZ, X(186.3), Y(106.5), MZ + 1.6, 0.3)
    bpy.ops.mesh.primitive_cylinder_add(radius=2.6, depth=2.2, location=(X(173), Y(113), MZ + 1.6 + 1.1))
    o = bpy.context.active_object; o.data.materials.append(shield); o.parent = root
    # BME680 6-pin breakout (maker not chosen): generic outline ASSUMED
    box("bme", purple, X(166.4), Y(167.3), MZ, X(183.3), Y(152.5), MZ + 1.6, 0.3)
    box("bme_chip", shield, X(173.4), Y(161.0), MZ + 1.6, X(176.4), Y(158.0), MZ + 2.5, 0.1)

# ------------------------------------------------------------------ table, lights, camera
lift = 0.0 if MODE == "bare" else 6.0
if VIEW == "bottom":
    root.rotation_euler = (0, math.pi, 0); root.location = (90, 0, T + lift if MODE != "bare" else T)
else:
    root.location = (0, 0, lift)
if MODE != "bare":
    spacer = principled("nylon", srgb((235, 232, 222)), 0, 0.5)
    for hx, hy in ((3.5, 66.5), (86.5, 66.5), (3.5, 3.5), (86.5, 3.5)):
        bx = hx if VIEW != "bottom" else 90 - hx
        bpy.ops.mesh.primitive_cylinder_add(radius=2.75, depth=lift, vertices=6, location=(bx, hy, lift / 2))
        bpy.context.active_object.data.materials.append(spacer)
bpy.ops.mesh.primitive_plane_add(size=2000, location=(45, 35, -0.002))
tab = bpy.context.active_object
tm = principled("table", srgb((205, 207, 210)), 0, 0.55)
tab.data.materials.append(tm)

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
en = w.node_tree.nodes.new("ShaderNodeTexEnvironment")
en.image = bpy.data.images.load("/usr/share/blender/datafiles/studiolights/world/interior.exr")
bg = w.node_tree.nodes["Background"]; bg.inputs["Strength"].default_value = 0.35
w.node_tree.links.new(en.outputs["Color"], bg.inputs["Color"])


def area(name, loc, target, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.shape = "DISK"; l.size = size; l.energy = power; l.color = col
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o)
    o.location = loc
    d = Vector(target) - Vector(loc); o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


area("key", (-60, 140, 260), (45, 35, 0), 180, 5.0e5, (1.0, 0.98, 0.95))
area("fill", (220, -60, 160), (45, 35, 0), 220, 1.6e5, (0.95, 0.97, 1.0))
area("rim", (45, 260, 60), (45, 35, 0), 120, 8e4)

cam_d = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.lens = 100; cam_d.sensor_width = 36
views = {
    "hero": ((45 + 120, 35 - 260, 230), (45, 33, 4), 100),
    "low": ((45 + 210, 35 - 230, 95), (47, 36, 9), 100),
    "top": ((45, 35, 420), (45, 35, 0), 100),
    "bottom": ((45, 35, 420), (45, 35, 0), 100),
    "close": ((25 - 20, 0 - 90, 75), (24, 12, 2), 100),
}
loc, tgt, lens = views[VIEW]
cam.location = loc; cam_d.lens = lens
cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
if VIEW in ("top", "bottom"):
    cam_d.type = "ORTHO"; cam_d.ortho_scale = 100
if VIEW == "close":
    cam_d.dof.use_dof = True; cam_d.dof.focus_distance = (Vector(tgt) - Vector(loc)).length; cam_d.dof.aperture_fstop = 8

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMPLES
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = RX, RY
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.film_transparent = False
sc.render.filepath = OUT
bpy.ops.wm.save_as_mainfile(filepath=E["BLEND"])
print("SAVED", E["BLEND"])
