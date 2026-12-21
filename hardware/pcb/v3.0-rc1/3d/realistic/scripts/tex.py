import numpy as np, json, sys
from PIL import Image, ImageFilter
from scipy import ndimage
Image.MAX_IMAGE_PIXELS = None
L = "/home/user/w/lay/"; O = "/home/user/w/tex/"; S = 40
J = json.load(open("/home/user/w/board.json"))
def lay(n):
    im = Image.open(L + n + ".png").convert("L").crop((100*S, 100*S, 190*S, 170*S))
    return np.asarray(im).astype(np.float32) / 255.0  # 1 = white(empty)
H, W = 70*S, 90*S
yy, xx = np.mgrid[0:H, 0:W]
holes = np.zeros((H, W), bool)
for x, y, d, plated, ref in J["holes"]:
    cx, cy, r = (x-100)*S, (y-100)*S, d/2*S
    x0, x1, y0, y1 = int(cx-r-2), int(cx+r+3), int(cy-r-2), int(cy+r+3)
    sub = (xx[y0:y1, x0:x1]-cx)**2 + (yy[y0:y1, x0:x1]-cy)**2 <= r*r
    holes[y0:y1, x0:x1] |= sub
rng = np.random.default_rng(1)
grain = ndimage.gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.2)
grain /= grain.std()
blot = ndimage.gaussian_filter(rng.standard_normal((H//8, W//8)).astype(np.float32), 6)
blot = np.asarray(Image.fromarray(blot/blot.std()).resize((W, H), Image.BICUBIC))
def side(pfx, finish, assembled):
    cu = 1 - lay(pfx + ".Cu"); op = 1 - lay(pfx + ".Mask"); sk = 1 - lay(pfx + ".Silkscreen")
    sk = sk * (1 - np.clip(op*1.5, 0, 1))  # JLC clips silk off pad openings
    sk = ndimage.gaussian_filter(sk, 0.7)
    cu_s = ndimage.gaussian_filter(cu, 1.5)   # copper relief seen through mask, soft edges
    mask_col = np.array([243, 243, 238], np.float32)
    mcu_col = np.array([233, 231, 219], np.float32)
    fin = {"hasl": [196, 199, 203], "enig": [222, 182, 104], "solder": [188, 190, 194]}[finish]
    fin = np.array(fin, np.float32)
    fr4 = np.array([214, 204, 168], np.float32)
    silk_col = np.array([24, 24, 26], np.float32)
    base = mask_col*(1-cu_s[..., None]) + mcu_col*cu_s[..., None]
    base += (grain*1.2 + blot*1.5)[..., None]
    exp_cu = op*cu; exp_bare = op*(1-cu)
    metal_tint = fin + (grain*1.5 if finish != "enig" else grain*1.0)[..., None]
    base = base*(1-op[..., None]) + metal_tint*exp_cu[..., None] + fr4*exp_bare[..., None]
    base = base*(1-sk[..., None]) + silk_col*sk[..., None]
    base[holes] = [40, 38, 30]
    metal = exp_cu.copy(); metal[holes] = 0
    rough = 0.28 + 0.03*blot*(1-op) ; rough = rough*(1-sk) + 0.62*sk
    rough = rough*(1-exp_cu) + (0.3 + 0.02*grain if finish != "enig" else 0.18 + 0.02*grain)*exp_cu
    height = 0.35*cu_s + 0.25*sk - 0.15*op*(1-cu)
    if finish != "enig": height += exp_cu*0.15*ndimage.gaussian_filter(cu, 6)  # HASL dome
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(O + f"{pfx}_{finish}_base.png")
    Image.fromarray((np.clip(metal, 0, 1)*255).astype(np.uint8)).save(O + f"{pfx}_{finish}_metal.png")
    Image.fromarray((np.clip(rough, 0, 1)*255).astype(np.uint8)).save(O + f"{pfx}_{finish}_rough.png")
    Image.fromarray((np.clip(height, 0, 1)*255).astype(np.uint8)).save(O + f"{pfx}_{finish}_height.png")
for pfx in ("F", "B"):
    for fin in ("hasl", "enig"):
        side(pfx, fin, False)
print("ok")
