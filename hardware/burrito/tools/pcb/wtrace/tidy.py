"""Automatic pass for W13/W15/W16: chamfer 90° corners and V dips, fold short jogs into one corner, split off-angle
segments into an octilinear pair. Every change is checked against other nets (wf.check) and kept only if clean."""
import sys, json, math, re
from wf import Bd, K
from shapely.geometry import Point
sys.path.insert(0, '.')
from isl import load, pads_at
IN, OUT, HITS, SKIP = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4].split(',')) if len(sys.argv) > 4 else set()
B = Bd(IN); s0, P = load(IN)
pads = {}
for r, p in P.items():
    for d in pads_at(p, p.x, p.y, p.rot):
        if d['net']: pads.setdefault(d['net'], []).append((d['g'], d['typ']))
def anchored(net, layer, q):
    pt = Point(q)
    if any((typ != 'smd' or layer == 'F.Cu') and g.buffer(0.001).contains(pt) for g, typ in pads.get(net, [])): return True
    return any(math.dist(v[1], q) < v[2] / 2 for v in B.vias(net))
def legs(net, layer, q, segs):
    return [(a if K(b) == K(q) else b, w, (a, b)) for n, l, a, b, w, blk in segs if (K(a) == K(q) or K(b) == K(q))]
def ang(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
def between(p, a, b):
    d = abs((ang(p, a) - ang(p, b) + 180) % 360 - 180); return d
def octo(a, b): t = ang(a, b) % 45; return min(t, 45 - t) < 0.5
def unit(p, q): L = math.dist(p, q); return ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
LAST = {}
def try_apply(net, layer, drops, adds, w):
    for pts in adds:
        bad = B.check(net, layer, w, pts)
        if bad: LAST['bad'] = sorted({b[0] for b in bad}); return False
    for a, b in drops: B.drop(net, layer, a, b)
    for pts in adds: B.add(net, layer, w, pts)
    return True
def chamfer_at(net, layer, q, segs, cs=(0.5, 0.4, 0.3, 0.25)):
    L = legs(net, layer, q, segs)
    if len(L) != 2 or anchored(net, layer, q): return 'not a 2-leg bend'
    (o1, w1, s1), (o2, w2, s2) = L
    if w1 != w2: return 'widths differ'
    d = between(q, o1, o2)
    if not (85 <= d <= 95): return f'angle {d:.0f}'
    l1, l2 = math.dist(q, o1), math.dist(q, o2)
    ext = [l for l, o in ((l1, o1), (l2, o2)) if anchored(net, layer, o) and l >= 0.2]
    for c in list(cs) + sorted(ext, reverse=True):
        ok = True
        for l, o in ((l1, o1), (l2, o2)):
            r = l - c
            if r < -1e-6 or (1e-6 < r < 0.25 and not (anchored(net, layer, o) and r < 0.25)): ok = False
        if not ok: continue
        p1, p2 = K((q[0] + unit(q, o1)[0] * c, q[1] + unit(q, o1)[1] * c)), K((q[0] + unit(q, o2)[0] * c, q[1] + unit(q, o2)[1] * c))
        if try_apply(net, layer, [s1, s2], [[o1, p1, p2, o2]], w1): return f'chamfer {c}'
    return 'no clean chamfer'
def jog_at(net, layer, a, b, segs):
    """short segment a-b between two bends: replace with the corner where the outer legs' lines meet, then chamfer"""
    La = [x for x in legs(net, layer, a, segs) if K(x[0]) != K(b)]; Lb = [x for x in legs(net, layer, b, segs) if K(x[0]) != K(a)]
    if len(La) != 1 or len(Lb) != 1: return 'not a simple jog'
    (oa, wa, sa), (ob, wb, sb) = La[0], Lb[0]
    jw = [w for n, l, p, q, w, blk in segs if {K(p), K(q)} == {K(a), K(b)}][0]
    if not (wa == wb == jw): return 'widths differ'
    ua, ub = unit(oa, a), unit(ob, b)
    den = ua[0] * ub[1] - ua[1] * ub[0]
    if abs(den) < 1e-6:          # parallel legs: lateral offset. Shift the shorter leg onto the longer one's line if its far end is anchored
        off = ((b[0] - a[0]) * -ua[1] + (b[1] - a[1]) * ua[0])
        for (o, s_, p, sgn) in ((oa, sa, a, 1), (ob, sb, b, -1)):
            if not anchored(net, layer, o): continue
            n_ = (-ua[1] * off * sgn, ua[0] * off * sgn)
            o2 = K((o[0] + n_[0], o[1] + n_[1])); far = b if p is a else a; ofar = ob if p is a else oa; sfar = sb if p is a else sa
            # new straight line: from o2 through to the other far end ofar
            if not octo(o2, ofar) and math.dist(o2, ofar) > 0.01: continue
            pt = Point(o2)
            if not any(g.contains(pt) for g, typ in pads.get(net, [])): continue
            if try_apply(net, layer, [s_, sfar, (a, b)], [[o2, ofar]], wa): return f'straightened by {abs(off):.2f}'
        # slide a whole straight leg sideways: its far bend moves along the next segment's own line
        for (o, s_, p, oth, sfar) in ((oa, sa, a, ob, sb), (ob, sb, b, oa, sa)):
            if anchored(net, layer, o): continue
            Ln = [x for x in legs(net, layer, o, segs) if {K(x[2][0]), K(x[2][1])} != {K(s_[0]), K(s_[1])}]
            if len(Ln) != 1 or Ln[0][1] != wa: continue
            onext, _, sn = Ln[0]
            un = unit(o, onext); uo = unit(oth, b if p is a else a)   # line of the other leg: through oth, direction uo
            den2 = un[0] * uo[1] - un[1] * uo[0]
            if abs(den2) < 1e-6: continue
            t2 = ((oth[0] - o[0]) * uo[1] - (oth[1] - o[1]) * uo[0]) / den2
            o2 = K((o[0] + un[0] * t2, o[1] + un[1] * t2))
            if math.dist(o2, onext) < 0.25 or abs(t2) > 0.6: continue
            if (onext[0] - o2[0]) * un[0] + (onext[1] - o2[1]) * un[1] <= 0: continue
            if try_apply(net, layer, [s_, sfar, (a, b), sn], [[onext, o2, oth]], wa): return f'straightened by {abs(off):.2f} (leg slid)'
        return 'parallel, no leg to slide'
    t = ((ob[0] - oa[0]) * ub[1] - (ob[1] - oa[1]) * ub[0]) / den
    X = K((oa[0] + ua[0] * t, oa[1] + ua[1] * t))
    if math.dist(X, a) > 1.0 or math.dist(oa, X) < 0.05 or math.dist(ob, X) < 0.05: return 'corner too far'
    # direction check: X must lie beyond oa along ua and beyond ob along ub
    if (X[0] - oa[0]) * ua[0] + (X[1] - oa[1]) * ua[1] <= 0 or (X[0] - ob[0]) * ub[0] + (X[1] - ob[1]) * ub[1] <= 0: return 'corner behind'
    d = between(X, oa, ob)
    if d < 89: return f'would be acute {d:.0f}'
    if 95 < d:            # 135° corner: one corner, done
        if try_apply(net, layer, [sa, sb, (a, b)], [[oa, X, ob]], wa): return 'jog folded into a 135° corner'
        return 'fold not clean'
    # 90°: chamfer at X with c >= 0.25
    for c in (0.5, 0.4, 0.3, 0.25):
        l1, l2 = math.dist(X, oa), math.dist(X, ob)
        if any(1e-6 < l - c < 0.25 or l - c < -1e-6 for l in (l1, l2)): continue
        p1 = K((X[0] + unit(X, oa)[0] * c, X[1] + unit(X, oa)[1] * c)); p2 = K((X[0] + unit(X, ob)[0] * c, X[1] + unit(X, ob)[1] * c))
        if try_apply(net, layer, [sa, sb, (a, b)], [[oa, p1, p2, ob]], wa): return f'jog re-chamfered at {c}'
    return 'no clean chamfer'
def off45(net, layer, a, b, segs):
    w = [w_ for n, l, p, q, w_, blk in segs if {K(p), K(q)} == {K(a), K(b)}][0]
    dx, dy = b[0] - a[0], b[1] - a[1]; m = min(abs(dx), abs(dy))
    Ms = [K((a[0] + math.copysign(m, dx), a[1] + math.copysign(m, dy))), K((b[0] - math.copysign(m, dx), b[1] - math.copysign(m, dy)))]
    for M in Ms:
        if (math.dist(M, a) < (0.1 if anchored(net, layer, a) else 0.25)) or (math.dist(M, b) < (0.1 if anchored(net, layer, b) else 0.25)): continue
        okA = anchored(net, layer, a) or all(between(a, M, x[0]) >= 134 for x in legs(net, layer, a, segs) if K(x[0]) != K(b))
        okB = anchored(net, layer, b) or all(between(b, M, x[0]) >= 134 for x in legs(net, layer, b, segs) if K(x[0]) != K(a))
        if not (okA and okB): continue
        if try_apply(net, layer, [(a, b)], [[a, M, b]], w): return 'split into 45° + straight'
    return 'no clean split'
hits = json.load(open(HITS)); log = []
for h in hits:
    net, layer, at = h['net'], h['layer'], tuple(h['at'])
    if net in SKIP or f"{net}@{at[0]},{at[1]}" in SKIP: log.append((h['kind'], net, layer, at, 'skipped')); continue
    segs = B.segs(net, layer)
    if h['kind'] == '90° bend':
        q = min({K(p) for n, l, a, b, w, blk in segs for p in (a, b)}, key=lambda p: math.dist(p, at))
        r = chamfer_at(net, layer, q, segs)
    elif h['kind'] == 'short jog':
        c = [(a, b) for n, l, a, b, w, blk in segs if math.dist(a, b) < 0.25 and math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), at) < 0.02]
        r = jog_at(net, layer, c[0][0], c[0][1], segs) if c else 'not found'
    elif h['kind'] == 'off-45° segment':
        c = [(a, b) for n, l, a, b, w, blk in segs if math.dist(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), at) < 0.02]
        r = off45(net, layer, c[0][0], c[0][1], segs) if c else 'not found'
    else: continue
    if any(x in r for x in ('no clean', 'no leg', 'not clean')) and LAST.get('bad'): r += ' (blocked by ' + ','.join(LAST['bad']) + ')'
    LAST.clear(); log.append((h['kind'], net, layer, at, r))
B.save(OUT); json.dump(log, open(OUT + '.log.json', 'w'), indent=0)
import collections
print(collections.Counter(r.split(' by ')[0] if r.startswith('straightened') else r for k, n, l, a, r in log))
