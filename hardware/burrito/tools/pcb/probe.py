"""Where can a pad's escape via go, and what blocks it?  For via points on a grid round the pad, an F.Cu stub from the pad
centre (straight out along the pad axis to the via's offset, then 45° to it), list the other nets (layer) that sit too close
to stub or via; fire classes marked *.  Prints the candidates with the fewest blockers.
python3 probe.py BOARD NET REF.PAD x0 y0 x1 y1 [step]"""
import sys, math, itertools; sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString
from groute import GR, clr, cls, LAYERS
from isl import pads_at, netclass
B, net, rp = sys.argv[1:4]; x0, y0, x1, y1 = map(float, sys.argv[4:8]); st = float(sys.argv[8]) if len(sys.argv) > 8 else 0.05
ref, pad = rp.split('.'); gr = GR(B)
pg = [d['g'] for d in pads_at(gr.P[ref], gr.P[ref].x, gr.P[ref].y, gr.P[ref].rot) if d['name'] == pad][0]; c0 = pg.centroid.coords[0]
w = min(cls(net)[0], 0.2); d = cls(net)[2]
def blockers(net, layer, g):
    out = set()
    if any(g.intersects(h) for h in gr.novia) and layer is None: out.add(('NOVIA', '-'))
    for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
        if n2 == net or not (layer is None or l2 is None or l2 == layer): continue
        c = clr(net, n2)
        if c == 0.5 and netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(gr.fine): c = 0.2
        if g.distance(g2) < c + 0.02: out.add((n2 + ('*' if netclass(n2) in ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL', 'RF50') else ''), 'pad' if k2 == 'pad' else ('via' if l2 is None else LAYERS[l2][:3])))
    return out
res = []
for x in np.arange(x0, x1 + 1e-9, st):
    for y in np.arange(y0, y1 + 1e-9, st):
        q = (round(x, 3), round(y, 3))
        if pg.buffer(-0.01).contains(Point(q)): continue
        # stub: from pad centre along the axis to the point level with q's offset, then 45 degrees
        bx, by = pg.bounds[2] - pg.bounds[0], pg.bounds[3] - pg.bounds[1]
        if bx >= by: dx = q[0] - c0[0]; dy = q[1] - c0[1]; e = (q[0] - math.copysign(min(abs(dy), abs(dx)), dx), c0[1])
        else: dx = q[0] - c0[0]; dy = q[1] - c0[1]; e = (c0[0], q[1] - math.copysign(min(abs(dx), abs(dy)), dy))
        pts = [c0, e, q] if math.dist(e, q) > 1e-3 else [c0, q]
        sg = LineString(pts).buffer(w / 2, 8); vg = Point(q).buffer(d / 2, 16)
        bl = blockers(net, 0, sg) | blockers(net, None, vg)
        fire = any(n.endswith('*') or n == 'NOVIA' or k == 'pad' for n, k in bl)
        res.append((fire, len({n for n, k in bl}), LineString(pts).length, q, sorted(bl)))
res.sort(key=lambda r: (r[0], r[1], r[2]))
for r in res[:25]: print(('FIRE/PAD ' if r[0] else '') + f'{r[3]} len {r[2]:.2f} blockers {r[1]}: ' + ', '.join(f'{n}({k})' for n, k in r[4]))
