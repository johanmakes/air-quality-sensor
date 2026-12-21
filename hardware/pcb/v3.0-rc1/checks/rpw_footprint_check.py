"""Pad-by-pad check of aqs:TI_RPW0010A against the TI land pattern example (TPS25947 DS SLVSFC9C, p.73,
drawing 4225163/A 08/2019) as read on 9 Dec 2026. Dimensions in parentheses on the drawing are reference values.
Drawing values used (all mm): side pads 8X length 0.6; pads 2/3/8/9 4X 0.25 tall; corner bars 4X 0.3 tall;
row spacing 4X 0.475 (corner to inner) and inner rows at +/-0.225 (4X (0.225) from PKG CL); side-pad centre span
(1.8) -> x +/-0.9; corner tab centre span (1.45) -> x +/-0.725, tab width 4X (0.25); long pads 2X width (0.3),
centres 2X (0.25) from CL, overall height 2X (2.4); corner L height from bar top to edge 4X (0.65); radius (R0.05);
mask: non-solder-mask-defined, 0.05 max all around. Pin 1 top-left (package outline p.72: pin 1 ID corner)."""
import re, itertools, sys
fp = open(sys.argv[1]).read()
pads = [(m[0], float(m[1]), float(m[2]), float(m[3]), float(m[4]), float(m[5]))
        for m in re.findall(r'\(pad "(\d+)" smd roundrect \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\).*?\(solder_mask_margin ([\d.]+)\)', fp)]
rect = lambda p: (p[1]-p[3]/2, p[2]-p[4]/2, p[1]+p[3]/2, p[2]+p[4]/2)
ok = True
def chk(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); ok &= cond
E = 1e-6
by = {}
for p in pads: by.setdefault(p[0], []).append(rect(p))
chk("10 pin numbers 1..10 present", sorted(by, key=int) == [str(i) for i in range(1, 11)])
def bbox(n):
    r = by[n]; return (min(a[0] for a in r), min(a[1] for a in r), max(a[2] for a in r), max(a[3] for a in r))
# side pads 2,3,8,9: 0.6 x 0.25 at x +/-0.9, y +/-0.225
for n, sx, sy in (("2", -1, -1), ("3", -1, 1), ("8", 1, 1), ("9", 1, -1)):
    b = bbox(n)
    chk(f"pin {n}: 0.6 x 0.25 centred ({0.9*sx:+.3f}, {0.225*sy:+.3f})",
        abs(b[2]-b[0]-0.6) < E and abs(b[3]-b[1]-0.25) < E and abs((b[0]+b[2])/2-0.9*sx) < E and abs((b[1]+b[3])/2-0.225*sy) < E)
# corner L pins: bar 0.6 x 0.3 centred (+/-0.9, +/-0.70); tab 0.25 wide centred x +/-0.725 reaching y +/-1.2; L height 0.65
for n, sx, sy in (("1", -1, -1), ("4", -1, 1), ("7", 1, 1), ("10", 1, -1)):
    r = by[n]
    bar = [a for a in r if abs(a[2]-a[0]-0.6) < E]; tab = [a for a in r if abs(a[2]-a[0]-0.25) < E]
    cb = bar and abs((bar[0][0]+bar[0][2])/2-0.9*sx) < E and abs((bar[0][1]+bar[0][3])/2-0.70*sy) < E and abs(bar[0][3]-bar[0][1]-0.3) < E
    outer = max(abs(tab[0][1]), abs(tab[0][3])) if tab else 0
    inner_bar = min(abs(bar[0][1]), abs(bar[0][3])) if bar else 0
    ct = tab and abs((tab[0][0]+tab[0][2])/2-0.725*sx) < E and abs(outer-1.2) < E and abs(outer-inner_bar-0.65) < E
    chk(f"pin {n}: L = bar 0.6x0.3 at ({0.9*sx:+.2f},{0.70*sy:+.2f}) + tab 0.25 wide at x {0.725*sx:+.3f} to |y| 1.2, L height 0.65", bool(cb and ct))
for n, sx in (("5", -1), ("6", 1)):
    b = bbox(n)
    chk(f"pin {n}: 0.3 x 2.4 centred x {0.25*sx:+.2f}", abs(b[2]-b[0]-0.3) < E and abs(b[3]-b[1]-2.4) < E and abs((b[0]+b[2])/2-0.25*sx) < E)
chk("pin 1 is top-left (x<0, y<0 in KiCad y-down = top view)", bbox("1")[0] < 0 and bbox("1")[1] < 0)
chk("pin order: 1-4 left top->bottom, 5/6 centre, 7-10 right bottom->top",
    bbox("1")[1] < bbox("2")[1] < bbox("3")[1] < bbox("4")[1] and bbox("7")[3] > bbox("8")[3] > bbox("9")[3] > bbox("10")[3] and bbox("5")[0] < bbox("6")[0])
gmin = 9
for (na, ra), (nb, rb) in itertools.combinations([(p[0], rect(p)) for p in pads], 2):
    if na == nb: continue
    dx = max(rb[0]-ra[2], ra[0]-rb[2], 0); dy = max(rb[1]-ra[3], ra[1]-rb[3], 0)
    gmin = min(gmin, (dx*dx+dy*dy) ** 0.5)
chk(f"min copper gap between different pins = {gmin:.3f} mm (drawing 0.2)", abs(gmin-0.2) < 1e-3)
chk("solder mask margin <= 0.05 (NSMD) on every pad", all(p[5] <= 0.05 for p in pads))
chk(f"mask web between pads = {gmin-2*max(p[5] for p in pads):.2f} mm (fab minimum to confirm)", True)
crt = [float(x) for x in re.findall(r'\(start ([-\d.]+) [-\d.]+\) \(end [-\d.]+ [-\d.]+\) \(stroke \(width 0.05\)', fp)]
chk(f"courtyard +/-{max(abs(c) for c in crt):.2f} >= pads +/-1.2 + 0.25", max(abs(c) for c in crt) >= 1.45 - E)
chk("no exposed pad (drawing shows none)", not any(p[3] > 0.6+E and p[4] > 0.6+E for p in pads))
print("RESULT:", "ALL PASS" if ok else "FAILURES")
print("NOT CHECKED: stencil/paste (DS p.74 not read; paste = pad); pad-to-package outline vs the p.72 terminal sizes (L 0.3-0.5) "
      "beyond the land pattern; this compares the KiCad file with the drawing values as READ, it cannot catch a misreading of the drawing.")
