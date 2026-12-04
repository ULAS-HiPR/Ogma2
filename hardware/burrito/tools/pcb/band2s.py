"""Flight band search: U201 turned 180 (its fire pins face the pyro band), then every other island in a sampled
order takes the legal spot that hugs the band's forward or aft line and sits nearest its placed pins.
The smallest aft line that fits wins.  python3 band2s.py Y0 Y1 STEP NORDERS SEED TAG"""
import sys, json, math, random
sys.argv = [sys.argv[0], 'plan_all.json'] + sys.argv[1:]
sys.path.insert(0, '.')
import numpy as np
import band2g as G
from tess import compose
from isl import crt_at

import os
CXS = [float(v) for v in os.environ.get('CXS', '8.6,12.6,16.6,20.6,24.6').split(',')]
EDGE_MIN = float(os.environ.get('EDGE_MIN', 10.0)); HOLE_MIN = float(os.environ.get('HOLE_MIN', 10.0))
def drop(b, I, R, yb, first_x=None):
    try: X, Y, bb = b.candidates(I, R, True)
    except ValueError: return None
    k = Y + bb[3] <= yb + 1e-6; X, Y = X[k], Y[k]
    if first_x is not None: k = np.abs(X + bb[0] - first_x) < 0.051; X, Y = X[k], Y[k]
    if len(X) == 0: return None
    ok = np.ones(len(X), bool)
    for r in I.poses:
        x, y, rot = compose(I.poses[r], R, 0, 0); bx = crt_at(G.P[r], x, y, rot).bounds
        if r in G.SENS:
            ok &= (X + bx[0] >= EDGE_MIN) & (X + bx[2] <= 60.0 - EDGE_MIN)
            for h in G.HOLES: ok &= G.pt_dist(X, Y, bx, h) >= HOLE_MIN
            for f in b.fixed.values(): ok &= G.rect_dist(X, Y, bx, f) >= 10.0
            if r == 'U3304': ok &= np.minimum(*[G.pt_dist(X, Y, bx, h) for h in G.HOLES]) <= 15.0
            if r == 'U3701': ok &= X + bx[2] <= 30.0                         # magnetometer on the side away from the armed-rail corridor
        if r == 'J2301':
            for q, qb in b.sens.items(): ok &= G.rect_dist(X, Y, bx, qb) >= 10.0
            ok &= (X + bx[0] <= 10.0) | (X + bx[2] >= 50.0)          # Tag-Connect within 10 mm of a long edge
    X, Y = X[ok], Y[ok]
    if len(X) == 0: return None
    th = math.radians(R); c, sn = math.cos(th), math.sin(th)
    cost = 1.0 * (Y + bb[3]) + 0.3 * (Y + bb[1])                     # gravity forward, against the pyro band
    for n, (x, y) in I.pads:
        tg = b.portpts.get(n, [])
        if not tg: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        cost = cost + 0.15 * np.min([np.abs(px - qx) + np.abs(py - qy) for qx, qy in tg], axis=0)
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])

def run(isl, order, yb, core_x):
    b = G.fresh(); b.sens = {}; plc = {}
    # the comms band's plugs and Tag-Connect, where they land once that band closes up to this one's aft line
    for r in ('J4201', 'J4601', 'J4501', 'J4401'):
        p = G.P[r]; x0, y0, x1, y1 = crt_at(p, p.x, p.y, p.rot).bounds; dy = yb - 45.2
        b.fixed[r] = (x0, y0 + dy, x1, y1 + dy)
    for n in order:
        I = isl[n]
        Rs = [180] if n == 'core' else ([0, 180] if n in ('st', 'tdk') else [0, 90, 180, 270])
        if n == 'tdk' and 'st' in plc: Rs = [plc['st'][0]]                  # IMUs share one orientation
        if n == 'st' and 'tdk' in plc: Rs = [plc['tdk'][0]]
        cands = [c for c in (drop(b, I, R, yb, core_x if n == 'core' else None) for R in Rs) if c]
        if not cands: return None
        c, R, X, Y = min(cands); b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
        for r in I.poses:
            x, y, rot = compose(I.poses[r], R, X, Y)
            if r in G.SENS: b.sens[r] = crt_at(G.P[r], x, y, rot).bounds
            if r == 'J2301': b.fixed['J2301'] = crt_at(G.P[r], x, y, rot).bounds
    return plc

if __name__ == '__main__':
    y0, y1, st, no, seed, tag = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    random.seed(seed)
    isl = {n: G.mk(n) for n in G.names}
    sens = ['mag', 'te', 'tdk', 'st', 'bmp']
    big = ['nor', 'reset', 'mux', 'rail']
    small = ['vbat', 'rmem', 'strobe', 'pa']
    orders = [['hg'] + sens + big + small] + [['hg'] + random.sample(sens, len(sens)) + random.sample(big, len(big)) + small for _ in range(no)]
    out = []; yb = y0
    while yb <= y1 + 1e-6:
        found = []
        for cx in CXS:
            for o in orders:
                plc = run(isl, ['core'] + o, yb, cx)
                if plc: found.append((cx, o, plc))
        print(f'aft line {yb:.1f}: {len(found)} fit', flush=True)
        if found:
            for cx, o, plc in found[:6]: out.append(dict(yb=yb, core_x=float(cx), order=o, place={k: list(v) for k, v in plc.items()}))
            break
        yb += st
    json.dump(out, open(f'band2s_{tag}.json', 'w'))
