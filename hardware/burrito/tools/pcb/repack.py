"""Burrito, 3 Dec late: TP1 and TP9 go (GND loops, Seán), TP23 moves inboard, and the power band's left islands
(ldo_c, limit, armsense) move right, off the left edge, rigidly with their copper.  python3 repack.py IN OUT MARGIN"""
import sys, re, json, itertools, math
sys.path.insert(0, '.')
import numpy as np
from scipy.signal import fftconvolve
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from isl import load, crt_at, pads_at, is_son, OX, OY, Canvas, netrefs, PLANE
from islmap import islands
import writer
from writer import fmt
IN, OUT, M = sys.argv[1], sys.argv[2], float(sys.argv[3])
s, P = load(IN); AFT = 126.95
# ---- delete TP1, TP9 ------------------------------------------------------------------------------------------------
for a, b in sorted((P[r].span for r in ('TP1', 'TP9')), reverse=True):
    s = s[:a] + s[b:]
open('_rp.kicad_pcb', 'w').write(s); s, P = load('_rp.kicad_pcb')
assert 'TP1' not in P and 'TP9' not in P
# ---- copper, by owner ----------------------------------------------------------------------------------------------
segs = [m for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S)]
vias = [m for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S)]
def cu_of(m, kind):
    b = m.group(1)
    if kind == 'seg':
        a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b); e = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b); w = float(re.search(r'\(width ([\d.]+)\)', b).group(1))
        return LineString([(float(a.group(1)) - OX, float(a.group(2)) - OY), (float(e.group(1)) - OX, float(e.group(2)) - OY)]).buffer(w / 2)
    a = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b); d = float(re.search(r'\(size ([\d.]+)\)', b).group(1))
    return Point(float(a.group(1)) - OX, float(a.group(2)) - OY).buffer(d / 2, 12)
onb = [r for r, p in P.items() if 0 <= p.x <= 60 and 0 <= p.y <= AFT]
crt_all = [(r, crt_at(P[r], P[r].x, P[r].y, P[r].rot)) for r in onb]
tree = STRtree([g for _, g in crt_all])
cu = []                                   # (kind, match, owner ref, geom)
for kind, lst in (('seg', segs), ('via', vias)):
    for m in lst:
        g = cu_of(m, kind); cu.append((kind, m, crt_all[tree.nearest(g)][0], g))
# ---- islands that move -----------------------------------------------------------------------------------------------
I = islands(); MOVE = ['ldo_c', 'limit', 'armsense', 'tp23']
I['tp23'] = ['TP23']
owner = {r: n for n in MOVE for r in I[n] if r in P}
def geo_of(refs):
    g = []
    for r in refs:
        p = P[r]
        if re.fullmatch(r'H\d+', r): g.append(Point(p.x, p.y).buffer(4.0, 32)); continue
        c = crt_at(p, p.x, p.y, p.rot); g.append(c.buffer(0.5, join_style=2) if is_son(p.fp) else c)
    return g
mov = {n: unary_union(geo_of([r for r in I[n] if r in P]) + [g.buffer(0.1) for k, m, o, g in cu if owner.get(o) == n]) for n in MOVE}
fixed = geo_of([r for r in onb if r not in owner]) + [g.buffer(0.1) for k, m, o, g in cu if o not in owner]
c = Canvas(0, 84, 60, AFT, 0.1)
occ = c.raster(unary_union([g for g in fixed if g.bounds[3] > 84])) > 0.5
NR = netrefs(P)
def ports(n):
    rs = set(I[n]); out = []
    for r in rs:
        if r not in P: continue
        for pd in pads_at(P[r], P[r].x, P[r].y, P[r].rot):
            if pd['net'] and pd['net'] not in PLANE and NR.get(pd['net'], set()) - rs: out.append((pd['net'], pd['g'].centroid.coords[0]))
    return out
def others_pts(net, excl):
    return [pd['g'].centroid.coords[0] for r in NR.get(net, ()) if r in P and r not in excl for pd in pads_at(P[r], P[r].x, P[r].y, P[r].rot) if pd['net'] == net]
def place(n, occ, xmin, xmax=60.0, wmove=1.0):
    g = mov[n]; b = g.bounds
    loc = Canvas(b[0] - 0.1, b[1] - 0.1, b[2] + 0.1, b[3] + 0.1, 0.1); k = loc.raster(g) > 0.5
    hit = fftconvolve(occ.astype(np.float32), k[::-1, ::-1].astype(np.float32), mode='valid') > 0.5
    A, B = np.nonzero(~hit)
    # translation (dx, dy) that puts the kernel's corner at (c.x0 + B*res, c.y0 + A*res)
    dx = c.x0 + B * c.res - loc.x0; dy = c.y0 + A * c.res - loc.y0
    ok = (b[0] + dx >= xmin - 1e-6) & (b[2] + dx <= xmax + 1e-6) & (b[1] + dy >= 84) & (b[3] + dy <= AFT - 0.4)
    dx, dy = dx[ok], dy[ok]
    if not len(dx): return None
    cost = wmove * (np.abs(dx) + np.abs(dy))
    ex = set(I[n])
    for net, (x, y) in ports(n):
        tg = others_pts(net, ex)
        if tg: cost = cost + 0.3 * np.min([np.abs(x + dx - tx) + np.abs(y + dy - ty) for tx, ty in tg], axis=0)
    i = int(np.argmin(cost)); return float(cost[i]), float(dx[i]), float(dy[i])
best = None
for order in itertools.permutations(['ldo_c', 'limit', 'armsense']):
    o = occ.copy(); res = {}; tot = 0
    for n in list(order) + ['tp23']:
        r = place(n, o, M if n != 'tp23' else 0.0, 56.5 if n == 'tp23' else 60.0)
        if r is None: res = None; break
        cst, dx, dy = r; res[n] = (dx, dy); tot += cst
        o = o | (c.raster(affinity.translate(mov[n], dx, dy)) > 0.5)
    if res and (best is None or tot < best[0]): best = (tot, order, res)
if best is None: print('no fit at margin', M); sys.exit(1)
print('margin', M, 'order', best[1], {k: (round(v[0], 2), round(v[1], 2)) for k, v in best[2].items()}, 'cost', round(best[0], 1))
# ---- write ---------------------------------------------------------------------------------------------------------
pose = {}
for n, (dx, dy) in best[2].items():
    for r in I[n]:
        if r in P: pose[r] = (P[r].x + dx, P[r].y + dy, P[r].rot)
t, nmoved = writer.apply(s, pose)
def mv(block, dx, dy):
    return re.sub(r'\((start|end|at) ([\d.\-]+) ([\d.\-]+)\)', lambda q: f'({q.group(1)} {fmt(float(q.group(2)) + dx)} {fmt(float(q.group(3)) + dy)})', block)
for kind, m, o, g in cu:
    n = owner.get(o)
    if n is None: continue
    dx, dy = best[2][n]; blk = m.group(0); assert t.count(blk) == 1; t = t.replace(blk, mv(blk, dx, dy))
open(OUT, 'w').write(t)
json.dump({n: list(v) for n, v in best[2].items()}, open('repack_report.json', 'w'))
print('moved', nmoved, 'footprints;', sum(1 for k, m, o, g in cu if o in owner), 'copper items')
