"""Comms band, second pass: for a target depth D, every island must fit inside TOP..TOP+D; each one hugs the band's
forward or aft line (whichever is nearer), ports pull. The smallest D that fits wins.
python3 band3b.py D0 D1 STEP SEED TAG"""
import sys, json, math, random
sys.path.insert(0, '.')
import numpy as np
import band3 as B
from tess import compose
from isl import crt_at

def rf_ok(n, poses):
    """Reject variants whose RF pin sits far from its SMA's centre pin (the RF line would run under the module)."""
    from isl import pads_at
    sma, mod = {'radio': ('J4601', 'U4606'), 'gnss': ('J4501', 'U4504')}[n]
    p1 = [pd['g'].centroid.coords[0] for pd in pads_at(B.P[sma], *poses[sma]) if pd['net'] in B.RFN][0]
    p2 = [pd['g'].centroid.coords[0] for pd in pads_at(B.P[mod], *poses[mod]) if pd['net'] in B.RFN][0]
    return math.dist(p1, p2) <= 7.5

def drop(b, I, R, D):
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
        lim = 10.0 if n in B.USBN else 15.0 if n in B.XTAL else None
        if lim is None: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        for sg in b.rf: ok &= B.segdist(px, py, sg) >= lim
    if I.name in ('radio', 'gnss'):
        for (n, (tx, ty)) in b.sens:
            lim = 10.0 if n in B.USBN else 15.0
            for sg in B.rf_segments(I, R, 0, 0): ok &= B.segdist(tx - X, ty - Y, sg) >= lim
    X, Y = X[ok], Y[ok]
    if len(X) == 0: return None
    # hug the nearer band line, then sideways toward the nearer board edge; ports pull
    cost = 1.0 * np.minimum(Y + bb[1] - B.TOP, B.TOP + D - (Y + bb[3]))
    cost = cost + 0.05 * np.minimum(X + bb[0], 60 - (X + bb[2]))
    for n, (x, y) in I.pads:
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        tg = b.portpts.get(n, [])
        if n in B.W and tg:
            cost = cost + 0.04 * B.W[n] * np.min([np.abs(px - tx) + np.abs(py - ty) for tx, ty in tg], axis=0)
        if n in B.pull:
            side, w = B.pull[n]
            cost = cost + 0.03 * w * (np.abs(py - B.TOP) if side == 'top' else np.abs(B.TOP + D - py))
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])

def run(isl, order, D):
    b = B.fresh(); b.sens = []; plc = {}
    for n in order:
        I = isl[n]
        cands = [c for c in (drop(b, I, R, D) for R in I.rots) if c]
        if not cands: return None
        c, R, X, Y = min(cands); b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
        if n in ('radio', 'gnss'): b.rf += B.rf_segments(I, R, X, Y)
        b.sens += [(m, pt) for m, pt in I.pads_at(R, X, Y) if m in B.USBN or m in B.XTAL]
    bot = max(isl[n].at(*plc[n], 'crt').bounds[3] for n in plc)
    port = 0.0
    for n, pts in b.portpts.items():
        if n in B.W and len(pts) > 1: port += B.W[n] * np.mean([abs(a[0] - c[0]) + abs(a[1] - c[1]) for a in pts for c in pts])
    return dict(bot=bot, port=port, plc=plc)

if __name__ == '__main__':
    D0, D1, ST, seed, tag = float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    random.seed(seed)
    vr = [k for k, v in B.D['radio']['variants'].items() if rf_ok('radio', v[1])]
    vg = [k for k, v in B.D['gnss']['variants'].items() if rf_ok('gnss', v[1])]
    print('radio variants', vr, 'gnss variants', vg, flush=True)
    fixed = {n: B.mk(n, B.D[n]['best'][1]) for n in ('usb', 'mcu', 'reset', 'uart', 'rreq')}
    small = ['reset', 'uart', 'rreq']
    firsts = [['radio', 'gnss', 'usb', 'mcu'], ['radio', 'usb', 'gnss', 'mcu'], ['mcu', 'radio', 'gnss', 'usb'], ['radio', 'mcu', 'gnss', 'usb']]
    out = []
    D = D0
    while D <= D1 + 1e-6:
        found = []
        for a in vr:
            for g in vg:
                isl = dict(fixed); isl['radio'] = B.mk('radio', B.D['radio']['variants'][a][1]); isl['gnss'] = B.mk('gnss', B.D['gnss']['variants'][g][1])
                for f in firsts:
                    for s_ in [small, ['uart', 'rreq', 'reset']] + [random.sample(small, 3) for _ in range(2)]:
                        r = run(isl, f + s_, D)
                        if r: found.append((r['bot'], r['port'], a, g, r))
        print(f'D {D:.1f}: {len(found)} layouts fit', flush=True)
        if found:
            found.sort(key=lambda x: (round(x[0], 1), x[1]))
            for bot, port, a, g, r in found[:8]:
                out.append(dict(D=D, radio=a, gnss=g, depth=bot - B.TOP, mean=0.0, port=port, place={k: list(v) for k, v in r['plc'].items()}))
            break
        D += ST
    json.dump(out, open(f'band3b_{tag}.json', 'w'))
    for o in out[:5]: print(o['radio'], o['gnss'], round(o['depth'], 2), round(o['port']), o['place'])
