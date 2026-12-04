"""fvia.py BOARD NET x0 y0 x1 y1 [d] : via spots in a box for NET by rr.ok_item's rules (fire 0.2 at fine courtyards),
each with what blocks it.  Lists the free ones first, nearest the box centre."""
import sys; sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, box
from groute import GR, clr, cls
from isl import netclass
B, net = sys.argv[1:3]; x0, y0, x1, y1 = map(float, sys.argv[3:7]); d = float(sys.argv[7]) if len(sys.argv) > 7 else cls(net)[2]
gr = GR(B); fire = netclass(net) in ('FIRE', 'FIRE_LOGIC'); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; out = []
for x in np.arange(x0, x1 + 1e-9, 0.05):
    for y in np.arange(y0, y1 + 1e-9, 0.05):
        g = Point(x, y).buffer(d / 2, 16); bl = set()
        if net != 'GND' and any(g.intersects(h) for h in gr.washers): bl.add('washer')
        for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
            if n2 == net: continue
            c = clr(net, n2)
            if c == 0.5 and ((fire and g.intersects(gr.fine)) or (netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(gr.fine))): c = 0.2
            if g.distance(g2) < c + 0.02: bl.add(f'{n2}({k2},{l2})')
        out.append((len(bl), (x - cx) ** 2 + (y - cy) ** 2, round(x, 2), round(y, 2), sorted(bl)))
out.sort()
for o in [o for o in out if not o[4]][:40] or out[:5]: print(o[2], o[3], o[4] or 'FREE')
