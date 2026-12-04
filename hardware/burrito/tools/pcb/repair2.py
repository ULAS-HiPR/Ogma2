"""Flight band repair: keep every island where band2_final put it, take the rail island out, put the pyro-rail ladder
at the right edge (R8007's armed-rail pad within 5 mm of it, by the corridor) and the other two ladders by the ADC pins,
without moving the band's aft line.  python3 repair2.py OUT.json"""
import sys, json, math
old = json.load(open('band2_final.json'))
names = [n for n in old['place'] if n != 'rail'] + ['railp', 'railv']
json.dump({'steps': [[n, None, None, 0] for n in names]}, open('plan_repair.json', 'w'))
sys.argv = [sys.argv[0], 'plan_repair.json', sys.argv[1]]
sys.path.insert(0, '.')
import numpy as np
import band2g as G
from tess import compose
from isl import crt_at, pads_at
AFT = 43.9
b = G.fresh(); b.sens = {}
isl = {n: G.mk(n) for n in names}
plc = {}
MOVE = {'rail', 'bmp'}
for r in ('J4201', 'J4601', 'J4501', 'J4401'):                 # comms plugs where they land once comms closes up
    p = G.P[r]; x0, y0, x1, y1 = crt_at(p, p.x, p.y, p.rot).bounds; dy = 44.0 - 45.2
    b.fixed[r] = (x0, y0 + dy, x1, y1 + dy)
for n, (R, X, Y) in old['place'].items():
    if n in MOVE: continue
    b.add_fixed(isl[n], R, X, Y); plc[n] = (R, X, Y)
def place(n, extra):
    I = isl[n]; best = None
    for R in (0, 90, 180, 270):
        try: X, Y, bb = b.candidates(I, R, True)
        except ValueError: continue
        k = Y + bb[3] <= AFT + 1e-6; X, Y = X[k], Y[k]
        if len(X) == 0: continue
        th = math.radians(R); c, sn = math.cos(th), math.sin(th)
        ok, cost = extra(I, R, X, Y, c, sn)
        X, Y, cost = X[ok], Y[ok], cost[ok]
        if len(X) == 0: continue
        for m, (x, y) in I.pads:                      # nearest its pins already placed
            tg = b.portpts.get(m, [])
            if not tg: continue
            px, py = X + x * c + y * sn, Y - x * sn + y * c
            cost = cost + np.min([np.abs(px - qx) + np.abs(py - qy) for qx, qy in tg], axis=0)
        k = int(np.argmin(cost))
        if best is None or cost[k] < best[0]: best = (cost[k], R, float(X[k]), float(Y[k]))
    if best is None: print('no room for', n); sys.exit(1)
    _, R, X, Y = best; b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
    g = I.at(R, X, Y, 'crt').bounds
    print(f'{n}: R {R} courtyards x {g[0]:.2f}-{g[2]:.2f} y {g[1]:.2f}-{g[3]:.2f}')
def armed_edge(I, R, X, Y, c, sn):
    pz = I.poses['R8007']; x, y, rot = compose(pz, R, 0, 0)
    pd = [q for q in pads_at(G.P['R8007'], x, y, rot) if q['net'] == 'RECOVERY_ARMED_VBAT'][0]
    px = X + pd['g'].centroid.coords[0][0]
    return px >= 55.0, np.zeros(len(X))
def sensor_ok(I, R, X, Y, c, sn):
    ok = np.ones(len(X), bool)
    for r in I.poses:
        x, y, rot = compose(I.poses[r], R, 0, 0); bx = crt_at(G.P[r], x, y, rot).bounds
        if r in G.SENS:
            for h in G.HOLES: ok &= G.pt_dist(X, Y, bx, h) >= 3.6
            for f in b.fixed.values(): ok &= G.rect_dist(X, Y, bx, f) >= 10.0
    return ok, np.zeros(len(X))
place('railp', armed_edge)
place('bmp', sensor_ok)
place('railv', lambda I, R, X, Y, c, sn: (np.ones(len(X), bool), np.zeros(len(X))))
poses = {n: G.D[n]['best'][1] for n in plc}
json.dump(dict(poses=poses, place={k: list(v) for k, v in plc.items()}), open(sys.argv[2], 'w'))
