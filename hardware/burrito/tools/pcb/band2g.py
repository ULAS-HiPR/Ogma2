"""Flight band, guided: each island gets a turn (or none: try all) and a target top-left corner, and takes the legal
spot nearest it. Everything outside the band (pyro parts and copper above, comms below, H3/H4 with a 4 mm keep-out)
blocks. Hard limits from the layout brief: the six LGA sensors >= 10 mm from hole centres, from the long edges, from
J6601 and J2301; the ADXL375 within 15 mm of a hole centre.  python3 band2g.py PLAN.json OUT.json"""
import sys, json, math, re
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString
from isl import load, netrefs, crt_at, PLANE, OX, OY
from tess import Isl, Band, compose
BASE = 'out3.kicad_pcb'
s, P = load(BASE); NR = netrefs(P)
TOP, BOT, EDGEW = 10.0, 45.2, 0.3
PLAN = json.load(open(sys.argv[1])) if len(sys.argv) > 1 and sys.argv[1].endswith('.json') else {'steps': []}
names = [st[0] for st in PLAN['steps']] or ['mcu', 'reset', 'nor', 'st', 'tdk', 'hg', 'bmp', 'te', 'mag', 'rail', 'mux']
D = {n: json.load(open(f'fl_{n}.json')) for n in names}
inband = set().union(*[set(D[n]['best'][1]) for n in names])
SENS = {'U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701'}
HOLES = [(P[h].x, P[h].y) for h in ('H3', 'H4')]
def glob_of(refs):
    rs = set(refs); tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
def mk(n):
    poses = D[n]['best'][1]
    return Isl(n, P, {r: tuple(v) for r, v in poses.items()}, glob_of(poses))
def fresh():
    b = Band(TOP, BOT, edge=EDGEW)
    for r, p in P.items():
        if r in inband: continue
        g = crt_at(p, p.x, p.y, p.rot)
        if g.bounds[3] < TOP or g.bounds[1] > BOT: continue
        b.occ = np.maximum(b.occ, b.c.raster(g))
    for hx, hy in HOLES: b.occ = np.maximum(b.occ, b.c.raster(Point(hx, hy).buffer(4.0, 32)))
    t = open(BASE).read()                                    # island copper already drawn above (pyro) blocks too
    for m in re.finditer(r'\(segment\s*\(start ([\d.\-]+) ([\d.\-]+)\)\s*\(end ([\d.\-]+) ([\d.\-]+)\)\s*\(width ([\d.]+)\)', t):
        x0, y0, x1, y1, w = [float(v) for v in m.groups()]
        if max(y0, y1) - OY < TOP or min(y0, y1) - OY > BOT: continue
        b.occ = np.maximum(b.occ, b.c.raster(LineString([(x0 - OX, y0 - OY), (x1 - OX, y1 - OY)]).buffer(w / 2 + 0.2)))
    for m in re.finditer(r'\(via\s*\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', t):
        x, y, d = float(m.group(1)) - OX, float(m.group(2)) - OY, float(m.group(3))
        if TOP - 1 < y < BOT + 1: b.occ = np.maximum(b.occ, b.c.raster(Point(x, y).buffer(d / 2 + 0.2, 12)))
    b.fixed = {'J6601': crt_at(P['J6601'], P['J6601'].x, P['J6601'].y, P['J6601'].rot).bounds}
    return b
def rect_dist(X, Y, bx, r):
    """Distance from rectangles bx (offset by X, Y) to rectangle r."""
    dx = np.maximum(0, np.maximum(r[0] - (X + bx[2]), (X + bx[0]) - r[2]))
    dy = np.maximum(0, np.maximum(r[1] - (Y + bx[3]), (Y + bx[1]) - r[3]))
    return np.hypot(dx, dy)
def pt_dist(X, Y, bx, p):
    dx = np.maximum(0, np.maximum((X + bx[0]) - p[0], p[0] - (X + bx[2])))
    dy = np.maximum(0, np.maximum((Y + bx[1]) - p[1], p[1] - (Y + bx[3])))
    return np.hypot(dx, dy)
def gdrop(b, I, R, tx, ty, why=None):
    try: X, Y, bb = b.candidates(I, R, True)
    except ValueError: return None
    if len(X) == 0: return None
    ok = np.ones(len(X), bool)
    for r in I.poses:
        x, y, rot = compose(I.poses[r], R, 0, 0); bx = crt_at(P[r], x, y, rot).bounds
        if r in SENS:
            ok &= (X + bx[0] >= 10.0) & (X + bx[2] <= 50.0)
            for h in HOLES: ok &= pt_dist(X, Y, bx, h) >= 10.0
            for f in b.fixed.values(): ok &= rect_dist(X, Y, bx, f) >= 10.0
            if r == 'U3304': ok &= np.minimum(*[pt_dist(X, Y, bx, h) for h in HOLES]) <= 15.0
        if r == 'J2301':                                   # sensors placed earlier keep 10 mm from the Tag-Connect
            for q, qb in b.sens.items(): ok &= rect_dist(X, Y, bx, qb) >= 10.0
    if len(X) and I.name in ('st', 'tdk', 'hg', 'bmp', 'te', 'mag') and 'J2301' in b.fixed:
        pass
    X, Y = X[ok], Y[ok]
    if len(X) == 0: return None
    if tx is None:                                         # no target: nearest its pins already placed, a little forward
        th = math.radians(R); c, sn = math.cos(th), math.sin(th)
        cost = 0.2 * (Y + bb[3])
        for n, (x, y) in I.pads:
            tg = b.portpts.get(n, [])
            if not tg: continue
            px, py = X + x * c + y * sn, Y - x * sn + y * c
            cost = cost + np.min([np.abs(px - qx) + np.abs(py - qy) for qx, qy in tg], axis=0)
    else:
        cost = np.abs(X + bb[0] - tx) + np.abs(Y + bb[1] - ty)
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])
if __name__ == '__main__':
    plan = PLAN                                           # {"steps": [[name, R or null, tx or null, ty], ...]}
    isl = {n: mk(n) for n in names}
    b = fresh(); b.sens = {}; plc = {}
    for n, R, tx, ty in plan['steps']:
        I = isl[n]; Rs = [R] if R is not None else [0, 90, 180, 270]
        cands = [c for c in (gdrop(b, I, r, tx, ty) for r in Rs) if c]
        if not cands: print('no room for', n); sys.exit(1)
        c, R_, X, Y = min(cands); b.add_fixed(I, R_, X, Y); plc[n] = (R_, X, Y)
        for r in I.poses:
            x, y, rot = compose(I.poses[r], R_, X, Y)
            if r in SENS: b.sens[r] = crt_at(P[r], x, y, rot).bounds
            if r == 'J2301': b.fixed['J2301'] = crt_at(P[r], x, y, rot).bounds
        g = I.at(R_, X, Y, 'crt').bounds
        print(f'{n:6s} R {R_:3d} courtyards x {g[0]:5.2f}-{g[2]:5.2f} y {g[1]:5.2f}-{g[3]:5.2f} off {c:.2f}')
    bot = max(isl[n].at(*plc[n], 'crt').bounds[3] for n in plc)
    print(f'band aft edge {bot:.2f}')
    json.dump(dict(poses={n: D[n]['best'][1] for n in plc}, place={k: list(v) for k, v in plc.items()}, bot=bot), open(sys.argv[2], 'w'))
