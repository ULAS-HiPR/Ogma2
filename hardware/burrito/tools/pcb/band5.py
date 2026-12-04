"""Power band: tessellate the solved power islands against the aft edge. Connector islands slide along their edge;
the rest drop aft (toward y = 138.4) into the space left; ports that share a net pull together."""
import sys, json, itertools, copy, math, random
sys.path.insert(0, '.')
import numpy as np
from isl import load, netrefs, crt_at, PLANE
from tess import Isl, Band
s, P = load('base2.kicad_pcb'); NR = netrefs(P)
names = ['entry', 'shunt', 'buck', 'held', 'ldo_f', 'ldo_c', 'limit', 'arm', 'armsense', 'enable', 'hold']
poses = {n: {r: tuple(v) for r, v in json.load(open(f'pw_{n}.json'))['best'][1].items()} for n in names}
inband = set().union(*[set(p) for p in poses.values()]) | {'H7', 'H8'}
def glob_of(refs):
    rs = set(refs); tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
isl = {n: Isl(n, P, poses[n], glob_of(poses[n]), fixed_rot=(0 if n in ('entry', 'enable', 'arm') else None)) for n in names}
AFT = 138.4; TOP = 60.0; SHIFT = 11.6 if P['H7'].y > 140 else 0.0
def fresh():
    b = Band(TOP, AFT)
    # everything not in this band stays where it is and blocks; the holes too
    for r, p in P.items():
        if r in inband: continue
        g = crt_at(p, p.x, p.y, p.rot)
        if g.bounds[3] < TOP or g.bounds[1] > AFT: continue
        b.occ = np.maximum(b.occ, b.c.raster(g))
    for h in ('H7', 'H8'):                       # the aft holes, where D-2Dec.3 puts them (11.6 mm forward of today)
        p = P[h]; g = crt_at(p, p.x, p.y - SHIFT, p.rot); b.occ = np.maximum(b.occ, b.c.raster(g))
    b.border[-int(0.4 / b.c.res):, :] = 1
    return b
pull = {'ENERGY_TAP': {'w': 2.0}, 'VBAT_SHUNT_IN': {'w': 2.0}, 'VBAT_PROTECTED': {'w': 2.0}, '4V_PRE': {'w': 1.5},
        'CORE_HELD_4V': {'w': 1.5}, 'COMMS_LDO_IN': {'w': 1.5}, 'BAT_SHDN_N': {'w': 1.0}, 'RECOVERY_ARMED_VBAT': {'w': 1.0},
        'RECOVERY_ARM_FEED': {'w': 1.0}}
def drop_aft(b, I, R, xr=None, edge=None):
    X, Y, bb = b.candidates(I, R, True, xr)
    if edge == 'bottom' and len(Y):
        e = Y + bb[3]; k = (e >= e.max() - 0.05) & (e >= AFT - 0.8); X, Y = X[k], Y[k]
    if edge == 'right' and len(X):
        e = X + bb[2]; k = (e >= e.max() - 0.05) & (e >= 59.0); X, Y = X[k], Y[k]
    if len(X) == 0: return None
    cost = -(Y + bb[1]) * 1.0                       # top edge as far aft as it goes
    th = math.radians(R); c, sn = math.cos(th), math.sin(th)
    for n, (x, y) in I.pads:
        tg = b.portpts.get(n, []); w = pull.get(n, {}).get('w', 0.3)
        if not tg: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        cost = cost + w * np.min([np.abs(px - tx) + np.abs(py - ty) for tx, ty in tg], axis=0) * 0.15
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
rest = ['shunt', 'buck', 'held', 'ldo_f', 'ldo_c', 'limit', 'armsense', 'hold']
orders = [rest, ['buck', 'held', 'shunt', 'ldo_f', 'ldo_c', 'limit', 'hold', 'armsense']]
for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 10):
    o = rest[:]; random.shuffle(o); orders.append(o)
best = None
for first in (['entry', 'enable', 'arm'], ['enable', 'entry', 'arm']):
    for order in orders:
        b = fresh(); plc = {}; ok = True
        for n in first + order:
            I = isl[n]; edge = {'entry': 'bottom', 'enable': 'bottom', 'arm': 'right'}.get(n)
            cands = [drop_aft(b, I, R, edge=edge) for R in I.rots]
            cands = [c for c in cands if c]
            if not cands: ok = False; break
            c, R, X, Y = min(cands); b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
        if not ok: continue
        top = min(isl[n].at(*plc[n], 'crt').bounds[1] for n in plc)
        # area-weighted top profile: mean of the band's forward edge over the width
        occ = np.zeros(600)
        for n in plc:
            g = isl[n].at(*plc[n], 'crt'); x0, y0, x1, y1 = g.bounds
            i0, i1 = max(int(x0 / 0.1), 0), min(int(x1 / 0.1), 600); occ[i0:i1] = np.minimum(np.where(occ[i0:i1] == 0, 999, occ[i0:i1]), y0)
        occ[occ == 0] = AFT; mtop = float(np.mean(np.minimum(occ, AFT)))
        port = sum(np.mean([abs(a[0] - c[0]) + abs(a[1] - c[1]) for a in pts for c in pts]) for n, pts in b.portpts.items() if n in pull and len(pts) > 1)
        sc = -top + 0.3 * (AFT - mtop) + 0.02 * port
        if best is None or sc < best[0]: best = (sc, top, mtop, port, plc)
print(f'band top {best[1]:.2f} (depth {AFT - best[1]:.1f} mm), mean top {best[2]:.2f} (mean depth {AFT - best[2]:.1f}), port {best[3]:.0f}')
print(best[4])
json.dump(dict(poses={k: {r: list(v) for r, v in d.items()} for k, d in poses.items()}, place={k: list(v) for k, v in best[4].items()}),
          open(f'band5_s{sys.argv[2] if len(sys.argv) > 2 else 1}.json', 'w'))
