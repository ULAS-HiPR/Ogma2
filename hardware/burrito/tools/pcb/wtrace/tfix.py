"""Move thin T joins (within 1 mm of a same-net pad) onto that pad, D-7Dec.3 (e) as scoped 7 Dec (c)."""
import sys, json, math
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wf import Bd, K
from shapely.geometry import Point
sys.path.insert(0, '.')
from isl import load, pads_at
IN, OUT, TEES = sys.argv[1:4]
B = Bd(IN); s, P = load(IN)
padg = {}
for r, p in P.items():
    for d in pads_at(p, p.x, p.y, p.rot): padg[f'{r}.{d["name"]}'] = (d['g'], d['net'], d['typ'])
def ang(p, q): return math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
def octo(a, b): t = ang(a, b) % 45; return min(t, 45 - t) < 0.5
def between(p, a, b): return abs((ang(p, a) - ang(p, b) + 180) % 360 - 180)
log = []
for t in json.load(open(TEES)):
    if t['wide'] or t['near'][0] > 1.0: continue
    net, l, q = t['net'], t['layer'], tuple(t['q']); a, b, w = t['main']; sa, sb, sw = t['stub']
    far = tuple(sa) if tuple(sb) == q else tuple(sb)
    g = padg[t['near'][1]][0]
    tg = [tuple(e) for e in (a, b) if g.buffer(0.001).contains(Point(e))] + [K(g.centroid.coords[0])]
    # other legs at far
    segs = B.segs(net, l)
    others = [(x[2] if K(x[3]) == K(far) else x[3]) for x in segs if K(far) in (K(x[2]), K(x[3])) and {K(x[2]), K(x[3])} != {K(far), K(q)}]
    def ok_far(nxt): return all(between(far, nxt, o) >= 134 for o in others)
    done = None
    for e in tg:
        cands = []
        if octo(far, e) and ok_far(e): cands.append([far, e])
        dx, dy = e[0] - far[0], e[1] - far[1]; m = min(abs(dx), abs(dy))
        for M in (K((far[0] + math.copysign(m, dx), far[1] + math.copysign(m, dy))), K((e[0] - math.copysign(m, dx), e[1] - math.copysign(m, dy)))):
            if math.dist(M, far) < 0.05 or math.dist(M, e) < 0.05: continue
            if ok_far(M) and between(M, far, e) >= 134 and min(math.dist(M, far), math.dist(M, e)) >= 0.1: cands.append([far, M, e])
        for c in cands:
            if not B.check(net, l, sw, c):
                B.drop(net, l, tuple(sa), tuple(sb)); B.add(net, l, sw, c); done = (t['near'][1], c); break
        if done: break
    log.append((net, l, q, t['near'][1], 'moved onto pad' if done else 'no clean path', done[1] if done else None))
    print(log[-1])
B.save(OUT); json.dump(log, open(OUT + '.log.json', 'w'), indent=0)
