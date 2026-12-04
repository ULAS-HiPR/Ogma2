"""Join plane-net pads (GND, FLIGHT_3V3) that reach no plane: for each REF.PAD, the shortest F.Cu stub (along the pad's long
axis, then 45 degrees) to a plane via that clears everything by the DRU (plus 0.02 mm), or a via in the pad itself where it
fits.  python3 planefix.py IN OUT TAG "REF.PAD,..." [reach_mm]"""
import sys, math
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString, box
from groute import GR, clr, cls
from isl import pads_at, netclass
IN, OUT, TAG, PADS = sys.argv[1:5]; R = float(sys.argv[5]) if len(sys.argv) > 5 else 2.5
gr = GR(IN)
def ok(net, layer, g):
    if not box(0, 0, 60, 126.95).buffer(-0.4).contains(g): return False
    if layer is None and any(g.intersects(h) for h in gr.novia): return False
    for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
        if n2 == net or not (layer is None or l2 is None or l2 == layer): continue
        c = clr(net, n2)
        if c == 0.5 and netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(gr.fine): c = 0.2
        if g.distance(g2) < c + 0.02: return False
    return True
for rp in PADS.split(','):
    ref, pad = rp.split('.'); p = gr.P[ref]
    pd = [d for d in pads_at(p, p.x, p.y, p.rot) if d['name'] == pad][0]; net = pd['net']; pg = pd['g']
    c0 = pg.centroid.coords[0]; bx, by = pg.bounds[2] - pg.bounds[0], pg.bounds[3] - pg.bounds[1]
    d, dr = cls(net)[2], cls(net)[3]; w = min(float(__import__('os').environ.get('PW', '0.25')), min(bx, by))
    cands = []
    def paths(q):
        dx, dy = q[0] - c0[0], q[1] - c0[1]; m = min(abs(dx), abs(dy)); out = []
        for first_axis in (True, False):
            if bx >= by:
                e = (q[0] - math.copysign(m, dx), c0[1]) if first_axis else (c0[0] + math.copysign(m, dx), q[1])
            else:
                e = (c0[0], q[1] - math.copysign(m, dy)) if first_axis else (q[0], c0[1] + math.copysign(m, dy))
            out.append([c0, e, q] if math.dist(e, q) > 1e-3 and math.dist(c0, e) > 1e-3 else [c0, q])
        return out
    for x in np.arange(c0[0] - R, c0[0] + R + 1e-9, 0.05):
        for y in np.arange(c0[1] - R, c0[1] + R + 1e-9, 0.05):
            q = (round(float(x), 3), round(float(y), 3))
            for pts in paths(q): cands.append((LineString(pts).length if math.dist(c0, q) > 1e-6 else 0.0, pts, q, True))
    # existing copper of the net: end the stub on a via (no new via) or on an F.Cu track
    for r2, p2 in (gr.P.items() if not __import__('os').environ.get('NOPADS') else []):   # same-net pads close by (a neighbouring GND pin of the part)
        for d2 in pads_at(p2, p2.x, p2.y, p2.rot):
            if d2['net'] == net and d2['g'].distance(pg) < 1.0 and not (r2 == ref and d2['name'] == pad):
                q = d2['g'].centroid.coords[0]
                cands.append((math.dist(c0, q), [c0, q], q, False))
    for n2, l2, g2, k2 in gr.near(pg.buffer(R)):
        if n2 != net or k2 == 'pad': continue
        if l2 is None:
            q = g2.centroid.coords[0]
            for pts in paths(q): cands.append((LineString(pts).length, pts, q, False))
        elif l2 == 0:
            from shapely.ops import nearest_points
            q = nearest_points(Point(c0), g2)[1].coords[0]
            for pts in paths(q): cands.append((LineString(pts).length, pts, q, False))
    cands.sort(key=lambda c: c[0]); best = None
    for L, pts, q, nv in cands:
        vg = Point(q).buffer(d / 2, 16)
        if nv and pg.contains(Point(q)) and not pg.buffer(0.02).contains(vg): continue   # a via in the pad must sit wholly in it
        sg = LineString(pts).buffer(w / 2, 8) if L > 1e-3 else None
        if (not nv or ok(net, None, vg)) and (sg is None or ok(net, 0, sg)): best = (L, pts, q, nv); break
    if not best: print(f'{rp} {net}: no room within {R} mm'); continue
    L, pts, q, nv = best
    for a, b in zip(pts, pts[1:]):
        if math.dist(a, b) > 1e-4: gr.add_track(net, 'F.Cu', a, b, w)
    if nv: gr.add_via(net, q, d, dr)
    print(f'{rp} {net}: ' + ('via at' if nv else 'to existing copper at') + f' ({q[0]:.2f},{q[1]:.2f}), stub {L:.2f} mm')
gr.write(OUT, TAG)
