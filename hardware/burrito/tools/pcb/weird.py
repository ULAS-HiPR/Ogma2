"""weird.py BOARD OUT.json : tracks a person would call weird (D-7Dec.2, D-7Dec.3, D-7Dec.5). Board-local mm (x-103.75, y-50).
Flags 90° bends and V dips (89-134° between legs), acute bends, width steps and branches off any pad or via, segments
off 0/45/90° longer than 0.3 mm, and jogs under 0.25 mm between two bends. A width step whose narrow leg runs straight
into a pad within 1 mm is a neck (D-7Dec.3 c) and is not flagged. Run after every copper pass; no new hits."""
import sys, re, math, json, collections
sys.path.insert(0, '.')
from isl import load, pads_at
from shapely.geometry import Point
OX, OY = 103.75, 50.0
B = sys.argv[1]; s, P = load(B)
segs = []
for m in re.finditer(r'\n\t\((segment|arc)\b(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(round(float(x) - OX, 4), round(float(y) - OY, 4)) for x, y in re.findall(r'\((?:start|end) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
    if m.group(1) == 'segment' and pts[0] != pts[1]: segs.append((n, l, pts[0], pts[1], w))
vias = []
for m in re.finditer(r'\n\t\(via\b(.*?)\n\t\)', s, re.S):
    b = m.group(1); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    x, y = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)', b).groups(); vias.append((n, (round(float(x) - OX, 4), round(float(y) - OY, 4)), float(re.search(r'\(size ([\d.]+)', b).group(1))))
pads = collections.defaultdict(list)
for r, p in P.items():
    for d in pads_at(p, p.x, p.y, p.rot):
        if d['net']: pads[d['net']].append((f"{r}.{d['name']}", d['g'], d['typ']))
K = lambda p: (round(p[0], 3), round(p[1], 3))
nodes = collections.defaultdict(list)       # (net, layer, point) -> [(seg idx, other end)]
for i, (n, l, a, c, w) in enumerate(segs):
    nodes[(n, l, K(a))].append((i, c)); nodes[(n, l, K(c))].append((i, a))
def at_pad(n, l, p, tol=0.0):
    q = Point(p)
    for ref, g, typ in pads[n]:
        if (typ != 'smd' or l == 'F.Cu') and g.buffer(tol).contains(q): return ref
    return None
def at_via(n, p):
    return any(vn == n and math.dist(vp, p) < vd / 2 for vn, vp, vd in vias)
def ang(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
hits = []
for (n, l, p), es in nodes.items():
    pad = at_pad(n, l, p); via = at_via(n, p)
    ws = sorted({segs[i][4] for i, _ in es})
    if len(es) == 2 and not pad and not via:
        (i, o1), (j, o2) = es
        d = abs((ang(p, o1) - ang(p, o2) + 180) % 360 - 180)      # angle between the two legs at the node
        L = min(math.dist(p, o1), math.dist(p, o2))
        if d < 89.0: hits.append(('acute bend', n, l, p, f'{d:.0f}° between legs', ws))
        elif d < 134.0: hits.append(('90° bend', n, l, p, f'{d:.0f}° between legs', ws))
        if len(ws) > 1:
            (i, o1), (j, o2) = es
            nar, o = (i, o1) if segs[i][4] < segs[j][4] else (j, o2)
            if not (at_pad(n, l, o) and math.dist(p, o) <= 1.0 + 1e-6):
                hits.append(('width step mid-run', n, l, p, f'{ws[0]} -> {ws[-1]} mm', ws))
    elif len(es) >= 3 and not pad and not via:
        kind = 'branch, mixed widths' if len(ws) > 1 else 'branch (T)'
        hits.append((kind, n, l, p, f'{len(es)} legs, widths {ws}', ws))
# non-octilinear segments longer than 0.3 mm
for n, l, a, c, w in segs:
    t = ang(a, c) % 45
    if min(t, 45 - t) > 1.0 and math.dist(a, c) > 0.3:
        hits.append(('off-45° segment', n, l, ((a[0]+c[0])/2, (a[1]+c[1])/2), f'{ang(a,c):.0f}°, {math.dist(a,c):.2f} mm', [w]))
# short jogs between two bends
for i, (n, l, a, c, w) in enumerate(segs):
    if math.dist(a, c) < 0.25 and len(nodes[(n, l, K(a))]) == 2 and len(nodes[(n, l, K(c))]) == 2 and not at_pad(n, l, a) and not at_pad(n, l, c) and not at_via(n, a) and not at_via(n, c):
        hits.append(('short jog', n, l, ((a[0]+c[0])/2, (a[1]+c[1])/2), f'{math.dist(a,c):.2f} mm between bends', [w]))
json.dump([dict(kind=k, net=n, layer=l, at=[round(p[0], 2), round(p[1], 2)], what=wh, widths=ws) for k, n, l, p, wh, ws in hits], open(sys.argv[2], 'w'), indent=0)
c = collections.Counter((h[0], h[2]) for h in hits)
for k, v in sorted(c.items()): print(v, k)
