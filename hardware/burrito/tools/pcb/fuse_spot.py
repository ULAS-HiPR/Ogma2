"""Find a spot for one part near target pads: courtyards may touch, copper (+0.2), hole washers (r 4) and the edge
band (left 2.5 mm in the power band) are out.  python3 fuse_spot.py BOARD REF NET-PAD-TARGETS(x,y;...) [WIN]"""
import sys, re, math; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import fftconvolve
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity
from isl import load, pads_at, crt_at, is_son, OX, OY, Canvas
def spot(path, ref, targets, padname, win=14.0, rots=(0, 90, 180, 270), extra_block=()):
    s, P = load(path); p = P[ref]
    g = []
    for r, q in P.items():
        if r == ref or not (-2 <= q.x <= 62 and -2 <= q.y <= 130): continue
        if re.fullmatch(r'H\d+', r): g.append(Point(q.x, q.y).buffer(4.0, 32)); continue
        c = crt_at(q, q.x, q.y, q.rot); g.append(c.buffer(0.5, join_style=2) if is_son(q.fp) else c)
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2); pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        if '"F.Cu"' not in b and m.group(1) == 'segment': continue
        w = float(re.search(r'\((?:width|size) ([\d.]+)\)', b).group(1))
        g.append((LineString(pts) if len(pts) > 1 else Point(pts[0])).buffer(w / 2 + 0.2))
    g += list(extra_block)
    c = Canvas(0, 0, 60, 126.95, 0.1); occ = c.raster(unary_union(g)) > 0.5
    occ[:, :25] = True; occ[:, -4:] = True; occ[:4, :] = True; occ[-4:, :] = True
    tx, ty = targets[0]; best = None
    for R in rots:
        cg = crt_at(p, 0, 0, R); bb = cg.bounds
        loc = Canvas(bb[0] - 0.1, bb[1] - 0.1, bb[2] + 0.1, bb[3] + 0.1, 0.1); k = (loc.raster(cg) > 0.5).astype(np.float32)
        hit = fftconvolve(occ.astype(np.float32), k[::-1, ::-1], mode='valid') > 0.5
        A, B = np.nonzero(~hit); X = c.x0 + B * 0.1 - loc.x0; Y = c.y0 + A * 0.1 - loc.y0
        pd = [q for q in pads_at(p, 0, 0, R) if q['name'] == padname][0]['g'].centroid
        px, py = X + pd.x, Y + pd.y
        d = np.min([np.hypot(px - a, py - b) for a, b in targets], axis=0)
        k2 = d < win
        if not k2.any(): continue
        i = np.argmin(np.where(k2, d, 1e9))
        if best is None or d[i] < best[0]: best = (float(d[i]), R, float(X[i]), float(Y[i]))
    return best
if __name__ == '__main__':
    tg = [tuple(float(v) for v in t.split(',')) for t in sys.argv[3].split(';')]
    print(spot(sys.argv[1], sys.argv[2], tg, sys.argv[4] if len(sys.argv) > 4 else '1'))
