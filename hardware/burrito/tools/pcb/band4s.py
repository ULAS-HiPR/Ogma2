"""CAN·port band: islands drop forward against the comms band; J501/J502 keep the left edge, J102 the right edge;
H5/H6 stay (4 mm keep-out); the sounder keeps 40 mm from the magnetometer. Orders sampled; the shallowest wins.
python3 band4s.py BASE NORDERS SEED OUT.json"""
import sys, json, math, random, re
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString
from isl import load, netrefs, crt_at, PLANE, OX, OY
from tess import Isl, Band, compose
BASE = sys.argv[1]
s, P = load(BASE)
from labels import add_labels
add_labels(P); NR = netrefs(P)
TOP, BOT, EDGEW = 60.0, 106.0, 0.3
names = ['can1', 'can2', 'ext', 'canpwr', 'buzz', 'leds', 'h5', 'h6']
D = {n: json.load(open(f'cn_{n}.json')) for n in names if n not in ('h5', 'h6')}
inband = set().union(*[set(D[n]['best'][1]) for n in D]) | {'H5', 'H6'}
HOLES = [(P[h].x, P[h].y) for h in ('H5', 'H6')]
MAG = P['U3701'].x, P['U3701'].y
def glob_of(refs):
    rs = set(refs); tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
def mk(n):
    if n in ('h5', 'h6'):                             # the hole rides with the band; 4 mm keep-out, x stays
        ref = n.upper(); I = Isl(n, P, {ref: (0.0, 0.0, 0.0)}, set(), fixed_rot=0)
        I.crt = Point(0, 0).buffer(4.0, 32); I.shape = I.crt; I.alw = None; I.pads = []
        return I
    poses = D[n]['best'][1]
    return Isl(n, P, {r: tuple(v) for r, v in poses.items()}, glob_of(poses), fixed_rot=(0 if n in ('can1', 'can2', 'ext') else None))
EDGE = {'can1': ('J501', 'x0'), 'can2': ('J502', 'x0'), 'ext': ('J102', 'x1')}
EDGEV = {k: crt_at(P[r], P[r].x, P[r].y, P[r].rot).bounds[0 if side == 'x0' else 2] for k, (r, side) in EDGE.items()}
HOLEX = {'h5': P['H5'].x, 'h6': P['H6'].x}
MOVE_HOLES = True
def fresh():
    b = Band(TOP, BOT, edge=EDGEW)
    for r, p in P.items():
        if r in inband or r in ('H5', 'H6'): continue
        if r.startswith('H') and r[1:].isdigit() and r in ('H5', 'H6'): continue
        g = crt_at(p, p.x, p.y, p.rot)
        if g.bounds[3] < TOP or g.bounds[1] > BOT: continue
        b.occ = np.maximum(b.occ, b.c.raster(g))
    if not MOVE_HOLES:
        for hx, hy in HOLES: b.occ = np.maximum(b.occ, b.c.raster(Point(hx, hy).buffer(4.0, 32)))
    t = open(BASE).read()
    for m in re.finditer(r'\(segment\s*\(start ([\d.\-]+) ([\d.\-]+)\)\s*\(end ([\d.\-]+) ([\d.\-]+)\)\s*\(width ([\d.]+)\)', t):
        x0, y0, x1, y1, w = [float(v) for v in m.groups()]
        if max(y0, y1) - OY < TOP or min(y0, y1) - OY > BOT: continue
        b.occ = np.maximum(b.occ, b.c.raster(LineString([(x0 - OX, y0 - OY), (x1 - OX, y1 - OY)]).buffer(w / 2 + 0.2)))
    for m in re.finditer(r'\(via\s*\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', t):
        x, y, d = float(m.group(1)) - OX, float(m.group(2)) - OY, float(m.group(3))
        if TOP - 1 < y < BOT + 1: b.occ = np.maximum(b.occ, b.c.raster(Point(x, y).buffer(d / 2 + 0.2, 12)))
    return b
def drop(b, I, R):
    try: X, Y, bb = b.candidates(I, R, True)
    except ValueError: return None
    if I.name in EDGE:
        ref, side = EDGE[I.name]; x, y, rot = compose(I.poses[ref], R, 0, 0); g = crt_at(P[ref], x, y, rot).bounds
        e = X + (g[0] if side == 'x0' else g[2]); k = np.abs(e - EDGEV[I.name]) < 0.051; X, Y = X[k], Y[k]
    if I.name in HOLEX:
        k = np.abs(X - HOLEX[I.name]) < 0.051; X, Y = X[k], Y[k]
    if len(X) == 0: return None
    if I.name == 'buzz':
        x, y, rot = compose(I.poses['BZ9001'], R, 0, 0)
        k = np.hypot(X + x - MAG[0], Y + y - MAG[1]) >= 40.0; X, Y = X[k], Y[k]
        if len(X) == 0: return None
    th = math.radians(R); c, sn = math.cos(th), math.sin(th)
    cost = 1.0 * (Y + bb[3]) + 0.3 * (Y + bb[1])
    for n, (x, y) in I.pads:
        tg = b.portpts.get(n, [])
        if not tg: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        cost = cost + 0.15 * np.min([np.abs(px - qx) + np.abs(py - qy) for qx, qy in tg], axis=0)
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])
def run(isl, order):
    b = fresh(); plc = {}
    for n in order:
        I = isl[n]
        cands = [c for c in (drop(b, I, R) for R in I.rots) if c]
        if not cands: return None
        c, R, X, Y = min(cands); b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
    bot = max(isl[n].at(*plc[n], 'crt').bounds[3] for n in plc if n not in ('h5', 'h6'))   # the holes ride the corners
    top = min(isl[n].at(*plc[n], 'crt').bounds[1] for n in plc)
    return bot, top, plc
if __name__ == '__main__':
    random.seed(int(sys.argv[3])); isl = {n: mk(n) for n in names}
    rest = ['canpwr', 'buzz', 'leds']
    orders = []
    for f in (['can2', 'can1', 'ext', 'h5', 'h6'], ['h5', 'h6', 'can2', 'can1', 'ext'], ['can2', 'can1', 'h5', 'ext', 'h6'],
              ['ext', 'h6', 'can2', 'can1', 'h5']):
        orders.append(f + rest)
        for _ in range(int(sys.argv[2])): orders.append(f + random.sample(rest, 3))
    out = []
    for o in orders:
        r = run(isl, o)
        if r: out.append(dict(bot=r[0], top=r[1], order=o, place={k: list(v) for k, v in r[2].items()}))
    out.sort(key=lambda d: d['bot'])
    for d in out[:5]: print(round(d['top'], 2), round(d['bot'], 2), d['order'])
    json.dump(out, open(sys.argv[4], 'w'))
