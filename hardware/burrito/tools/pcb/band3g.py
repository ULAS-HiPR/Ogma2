"""Comms band, guided: each island gets a turn and a target corner (its courtyard's top-left), and takes the legal spot
nearest it under the same keep-clear limits. python3 band3g.py PLAN.json OUT.json"""
import sys, json, math
sys.path.insert(0, '.')
import numpy as np
import band3 as B
from band3b import rf_ok
from tess import compose
from isl import crt_at

def gdrop(b, I, R, tx, ty, D):
    try: X, Y, bb = b.candidates(I, R, True)
    except ValueError: return None
    k = Y + bb[3] <= B.TOP + D + 1e-6; X, Y = X[k], Y[k]
    if I.name in B.EDGE:
        ref, side, v = B.EDGE[I.name]
        x, y, rot = compose(I.poses[ref], R, 0, 0)
        g = crt_at(B.P[ref], x, y, rot).bounds
        e = {'x0': X + g[0], 'x1': X + g[2], 'at': X + x}[side]
        k = np.abs(e - v) < 0.051; X, Y = X[k], Y[k]
    if len(X) == 0: return None
    th = math.radians(R); c, sn = math.cos(th), math.sin(th)
    ok = np.ones(len(X), bool)
    for n, (x, y) in I.pads:
        lim = 11.0 if n in B.USBN else 16.0 if n in B.XTAL else None   # centres: 1 mm for the pads' own size
        if lim is None: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        for sg in b.rf: ok &= B.segdist(px, py, sg) >= lim
    if I.name in ('radio', 'gnss'):
        for (n, (qx, qy)) in b.sens:
            lim = 11.0 if n in B.USBN else 16.0
            for sg in B.rf_segments(I, R, 0, 0): ok &= B.segdist(qx - X, qy - Y, sg) >= lim
    X, Y = X[ok], Y[ok]
    if len(X) == 0: return None
    cost = np.abs(X + bb[0] - tx) + np.abs(Y + bb[1] - (B.TOP + ty))
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])

if __name__ == '__main__':
    plan = json.load(open(sys.argv[1]))        # {"D": 24, "radio": "0/1/0", "gnss": "0/0/0", "steps": [[name, R, tx, ty], ...]}
    isl = {}
    for n in ('usb', 'mcu', 'reset', 'uart', 'rreq', 'core'):
        try: isl[n] = B.mk(n, json.load(open(f'cm_{n}.json'))['best'][1])
        except FileNotFoundError: pass
    isl['radio'] = B.mk('radio', B.D['radio']['variants'][plan['radio']][1]); isl['gnss'] = B.mk('gnss', B.D['gnss']['variants'][plan['gnss']][1])
    b = B.fresh(); b.sens = []; plc = {}
    for n, R, tx, ty in plan['steps']:
        I = isl[n]
        Rs = [R] if R is not None else list(I.rots)
        cands = [c for c in (gdrop(b, I, r, tx, ty, plan['D']) for r in Rs) if c]
        if not cands: print('no room for', n); sys.exit(1)
        c, R_, X, Y = min(cands); b.add_fixed(I, R_, X, Y); plc[n] = (R_, X, Y)
        g = I.at(R_, X, Y, 'crt').bounds
        print(f'{n:6s} R {R_:3d} at ({X:6.2f},{Y:6.2f}) courtyards x {g[0]:5.2f}-{g[2]:5.2f} y {g[1] - B.TOP:5.2f}-{g[3] - B.TOP:5.2f} off {c:.2f}')
        if n in ('radio', 'gnss'): b.rf += B.rf_segments(I, R_, X, Y)
        b.sens += [(m, pt) for m, pt in I.pads_at(R_, X, Y) if m in B.USBN or m in B.XTAL]
    bot = max(isl[n].at(*plc[n], 'crt').bounds[3] for n in plc)
    print(f'depth {bot - B.TOP:.2f}')
    json.dump([dict(D=plan['D'], radio=plan['radio'], gnss=plan['gnss'], depth=bot - B.TOP, mean=0.0, port=0.0,
                    place={k: list(v) for k, v in plc.items()})], open(sys.argv[2], 'w'))
