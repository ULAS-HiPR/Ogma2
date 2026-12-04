"""chk.py BOARD SPEC.json : clearance of a hand spec's new copper against everything else (groute's rules, fire 0.2 mm
at the fine-pitch courtyards as rr.ok_item)."""
import sys, json; sys.path.insert(0, '.')
from groute import GR, clr
from shapely.geometry import Point, LineString
B, SP = sys.argv[1:3]; gr = GR(B); sp = json.load(open(SP))
from groute import LAYERS; L = {n: i for i, n in enumerate(LAYERS)}
its = [(n, L[l], LineString(p).buffer(w / 2)) for n, l, w, p in sp.get('add', [])] + [(n, None, Point(q).buffer(d / 2)) for n, q, d, dr in sp.get('vias', [])]
for net, l, g in its:
    from isl import netclass
    def c_(n2, g2):
        c = clr(net, n2)
        if c == 0.5 and ((netclass(net) in ('FIRE', 'FIRE_LOGIC') and g.intersects(gr.fine)) or (netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(gr.fine))): c = 0.2
        return c
    bad = sorted({(n2, str(l2), k2, round(g.distance(g2), 3), c_(n2, g2)) for n2, l2, g2, k2 in gr.near(g.buffer(1.0)) if n2 != net and (l is None or l2 is None or l2 == l) and g.distance(g2) < c_(n2, g2) + 0.005})
    print(net, l, [round(v, 2) for v in g.centroid.coords[0]], bad or 'ok')
