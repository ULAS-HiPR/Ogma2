"""Burrito, 3 Dec late: TP1 and TP9 go (GND loops, Seán), TP23 moves inboard, and the power band's left islands move off
the left edge, rigidly with their copper (turned 0/90/180/270 about their own centre), keeping clear two silk blocks:
the name and ID box (left, by H5) and the logo strip (right, by H6).
python3 repack2.py IN OUT MARGIN ISLAND[,ISLAND...] [SEEDS]"""
import sys, re, json, itertools, math, random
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
MOVE = sys.argv[4].split(',')
NSEED = int(sys.argv[5]) if len(sys.argv) > 5 else 0
AFT = 126.95
NAME = box(10.9, 83.4, 21.4, 91.6)          # BURRITO, R1.0, the ID box
LOGO = box(47.8, 82.0, 51.6, 101.0)         # the HiPR logo, upright
TP23_AT = (54.6, 97.4)
s, P = load(IN)
for a, b in sorted((P[r].span for r in ('TP1', 'TP9') if r in P), reverse=True): s = s[:a] + s[b:]
open('_rp.kicad_pcb', 'w').write(s); s, P = load('_rp.kicad_pcb')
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
cu = []
for kind, lst in (('seg', segs), ('via', vias)):
    for m in lst:
        g = cu_of(m, kind); cu.append((kind, m, crt_all[tree.nearest(g)][0], g))
I = islands()
owner = {r: n for n in MOVE for r in I[n] if r in P}
def geo_of(refs):
    g = []
    for r in refs:
        p = P[r]
        if re.fullmatch(r'H\d+', r): g.append(Point(p.x, p.y).buffer(4.0, 32)); continue
        c = crt_at(p, p.x, p.y, p.rot); g.append(c.buffer(0.5, join_style=2) if is_son(p.fp) else c)
    return g
mov = {n: unary_union(geo_of([r for r in I[n] if r in P]) + [g.buffer(0.1) for k, m, o, g in cu if owner.get(o) == n]) for n in MOVE}
piv = {n: ((mov[n].bounds[0] + mov[n].bounds[2]) / 2, (mov[n].bounds[1] + mov[n].bounds[3]) / 2) for n in MOVE}
def turned(n, R):                                       # the island turned by R (KiCad sense) about its pivot
    return affinity.rotate(mov[n], -R, origin=piv[n])
# TP23 goes where Seán asked: a little inboard, beside the logo strip
TP23 = P['TP23']; tp_dx, tp_dy = TP23_AT[0] - TP23.x, TP23_AT[1] - TP23.y
fixed = geo_of([r for r in onb if r not in owner and r != 'TP23']) + [g.buffer(0.1) for k, m, o, g in cu if o not in owner]
fixed.append(affinity.translate(crt_at(TP23, TP23.x, TP23.y, TP23.rot), tp_dx, tp_dy))
c = Canvas(0, 60, 60, AFT, 0.1)
occ0 = c.raster(unary_union([g for g in fixed if g.bounds[3] > 60] + [NAME, LOGO])) > 0.5
b = int(M / 0.1); edge = np.zeros_like(occ0); edge[:, :b] = True; edge[:, -int(0.4 / 0.1):] = True; edge[-int(0.4 / 0.1):, :] = True
NR = netrefs(P)
def ports(n):
    rs = set(I[n]); out = []
    for r in rs:
        if r not in P: continue
        for pd in pads_at(P[r], P[r].x, P[r].y, P[r].rot):
            if pd['net'] and pd['net'] not in PLANE and NR.get(pd['net'], set()) - rs: out.append((pd['net'], pd['g'].centroid.coords[0]))
    return out
PORTS = {n: ports(n) for n in MOVE}
def tgt(net, placed):
    pts = []
    for r in NR.get(net, ()):
        if r not in P: continue
        o = owner.get(r)
        if o is not None and o not in placed: continue
        for pd in pads_at(P[r], P[r].x, P[r].y, P[r].rot):
            if pd['net'] != net: continue
            x, y = pd['g'].centroid.coords[0]
            if o is not None: x, y = xform(o, placed[o], x, y)
            pts.append((x, y))
    return pts
def xform(n, pl, x, y):
    R, dx, dy = pl; px, py = piv[n]; th = math.radians(R); cs, sn = math.cos(th), math.sin(th)
    u, v = x - px, y - py
    return px + u * cs + v * sn + dx, py - u * sn + v * cs + dy
def place(n, occ, placed):
    best = None
    for R in (0, 90, 180, 270):
        g = turned(n, R); bb = g.bounds
        loc = Canvas(bb[0] - 0.1, bb[1] - 0.1, bb[2] + 0.1, bb[3] + 0.1, 0.1); k = (loc.raster(g) > 0.5).astype(np.float32)
        hit = fftconvolve((occ | edge).astype(np.float32), k[::-1, ::-1], mode='valid') > 0.5
        A, B = np.nonzero(~hit)
        dx = c.x0 + B * c.res - loc.x0; dy = c.y0 + A * c.res - loc.y0
        ok = (bb[1] + dy >= 82.0) & (bb[3] + dy <= AFT)
        dx, dy = dx[ok], dy[ok]
        if not len(dx): continue
        cost = 0.5 * (np.abs(dx) + np.abs(dy)) + (0.0 if R == 0 else 2.0)
        for net, (x, y) in PORTS[n]:
            tg = tgt(net, placed)
            if not tg: continue
            px, py = xform(n, (R, 0, 0), x, y)
            cost = cost + 0.3 * np.min([np.abs(px + dx - tx) + np.abs(py + dy - ty) for tx, ty in tg], axis=0)
        i = int(np.argmin(cost))
        if best is None or cost[i] < best[0]: best = (float(cost[i]), R, float(dx[i]), float(dy[i]))
    return best
orders = list(itertools.permutations(MOVE)) if len(MOVE) <= 5 else []
random.seed(1)
for _ in range(NSEED): o = MOVE[:]; random.shuffle(o); orders.append(tuple(o))
best = None
for order in orders:
    o = occ0.copy(); res = {}; tot = 0
    for n in order:
        r = place(n, o, res)
        if r is None: res = None; break
        cst, R, dx, dy = r; res[n] = (R, dx, dy); tot += cst
        o = o | (c.raster(affinity.translate(turned(n, R), dx, dy)) > 0.5)
    if res and (best is None or tot < best[0]): best = (tot, order, res)
if best is None: print('no fit at margin', M, MOVE); sys.exit(1)
print('margin', M, 'order', best[1], {k: (v[0], round(v[1], 2), round(v[2], 2)) for k, v in best[2].items()}, 'cost', round(best[0], 1))
# ---- write ---------------------------------------------------------------------------------------------------------
pose = {'TP23': (TP23_AT[0], TP23_AT[1], TP23.rot)}
for n, pl in best[2].items():
    for r in I[n]:
        if r in P:
            x, y = xform(n, pl, P[r].x, P[r].y); pose[r] = (x, y, (P[r].rot + pl[0]) % 360)
t, nmoved = writer.apply(s, pose)
def mv(block, n, pl):
    def f(q):
        x, y = xform(n, pl, float(q.group(2)) - OX, float(q.group(3)) - OY)
        return f'({q.group(1)} {fmt(x + OX)} {fmt(y + OY)})'
    return re.sub(r'\((start|end|at|mid) ([\d.\-]+) ([\d.\-]+)\)', f, block)
for kind, m, o, g in cu:
    n = owner.get(o)
    if n is None: continue
    blk = m.group(0); assert t.count(blk) == 1; t = t.replace(blk, mv(blk, n, best[2][n]))
open(OUT, 'w').write(t)
json.dump(dict(margin=M, move={n: list(v) for n, v in best[2].items()}, pivots=piv, tp23=TP23_AT), open('repack_report.json', 'w'))
print('moved', nmoved, 'footprints;', sum(1 for k, m, o, g in cu if o in owner), 'copper items')
