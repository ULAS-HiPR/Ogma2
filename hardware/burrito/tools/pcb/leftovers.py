"""Place test points left without an island: nearest free spot to their net's pads (GND loops: an edge)."""
import sys, json
sys.path.insert(0, '.')
import numpy as np
from shapely.ops import unary_union
from isl import load, crt_at, pads_at, Canvas
import writer
IN, OUT = sys.argv[1], sys.argv[2]; refs = sys.argv[3].split(','); y0, y1 = float(sys.argv[4]), float(sys.argv[5])
s, P = load(IN)
c = Canvas(0, y0, 60, y1, 0.05)
occ = np.zeros((c.ny, c.nx), bool)
for r, p in P.items():
    if r in refs: continue
    g = crt_at(p, p.x, p.y, p.rot)
    if g.bounds[3] < y0 or g.bounds[1] > y1: continue
    occ |= c.raster(g) > 0.5
b = int(0.4 / c.res); occ[:, :b] = True; occ[:, -b:] = True; occ[-b:, :] = True
from scipy.signal import fftconvolve
pose = {}
for r in refs:
    p = P[r]; g = crt_at(p, 0, 0, 0); bb = g.bounds
    loc = Canvas(bb[0] - 0.05, bb[1] - 0.05, bb[2] + 0.05, bb[3] + 0.05, 0.05); k = loc.raster(g)
    hit = fftconvolve(occ.astype(np.float32), k[::-1, ::-1], mode='valid') > 0.5
    A, Bc = np.nonzero(~hit); X = c.x0 + (Bc - loc.x0 / c.res) * c.res; Y = c.y0 + (A - loc.y0 / c.res) * c.res
    net = p.pads[0]['net']
    if net == 'GND':
        cost = np.minimum(X + bb[0], 60 - (X + bb[2])) * 3 - Y * 0.2         # an edge, as far aft as it goes
    else:
        pts = [pd['g'].centroid.coords[0] for q, pq in P.items() if q != r for pd in pads_at(pq, pq.x, pq.y, pq.rot) if pd['net'] == net]
        cost = np.min([np.hypot(X - x, Y - y) for x, y in pts], axis=0)
    i = int(np.argmin(cost)); pose[r] = (float(X[i]), float(Y[i]), 0.0)
    occ |= c.raster(crt_at(p, *pose[r])) > 0.5
    print(r, net, 'at', round(pose[r][0], 2), round(pose[r][1], 2))
t, n = writer.apply(open(IN).read(), pose); open(OUT, 'w').write(t)
