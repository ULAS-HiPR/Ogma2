"""Spots for one part: its courtyard against other courtyards (touching allowed) and the hole washers; its pads
against other copper on L1 (+0.2 mm). Returns the best few by distance from a chosen pad to the targets."""
import sys, re, math; sys.path.insert(0, '.')
import numpy as np
from scipy.signal import fftconvolve
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from isl import load, pads_at, crt_at, is_son, OX, OY, Canvas
def spots(path, ref, targets, padname, win=30.0, rots=(0, 90, 180, 270), xmin=2.5, region=None, n=5):
    s, P = load(path); p = P[ref]; crt, cu = [], []
    for r, q in P.items():
        if r == ref or not (-2 <= q.x <= 62 and -2 <= q.y <= 130): continue
        if re.fullmatch(r'H\d+', r): crt.append(Point(q.x, q.y).buffer(4.0, 32))
        else:
            c = crt_at(q, q.x, q.y, q.rot); crt.append(c.buffer(0.5, join_style=2) if is_son(q.fp) else c)
        cu += [pd['g'].buffer(0.2) for pd in pads_at(q, q.x, q.y, q.rot)]
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2)
        if m.group(1) == 'segment' and '"F.Cu"' not in b: continue
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        w = float(re.search(r'\((?:width|size) ([\d.]+)\)', b).group(1))
        cu.append((LineString(pts) if len(pts) > 1 else Point(pts[0])).buffer(w / 2 + 0.2))
    c = Canvas(0, 0, 60, 126.95, 0.1)
    oc = (c.raster(unary_union(crt)) > 0.5).astype(np.float32); ou = (c.raster(unary_union(cu)) > 0.5).astype(np.float32)
    out = []
    for R in rots:
        cg = crt_at(p, 0, 0, R); pg = unary_union([q['g'] for q in pads_at(p, 0, 0, R)]); bb = cg.bounds
        loc = Canvas(bb[0] - 0.1, bb[1] - 0.1, bb[2] + 0.1, bb[3] + 0.1, 0.1)
        k1 = loc.raster(cg)[::-1, ::-1].astype(np.float32); k2 = loc.raster(pg)[::-1, ::-1].astype(np.float32)
        hit = (fftconvolve(oc, k1, mode='valid') > 0.5) | (fftconvolve(ou, k2, mode='valid') > 0.5)
        A, B = np.nonzero(~hit); X = c.x0 + B * 0.1 - loc.x0; Y = c.y0 + A * 0.1 - loc.y0
        ok = (X + bb[0] >= xmin) & (X + bb[2] <= 59.6) & (Y + bb[1] >= 0.4) & (Y + bb[3] <= 126.55)
        if region: ok &= (X >= region[0]) & (X <= region[2]) & (Y >= region[1]) & (Y <= region[3])
        X, Y = X[ok], Y[ok]
        pd = [q for q in pads_at(p, 0, 0, R) if q['name'] == padname][0]['g'].centroid
        d = np.min([np.hypot(X + pd.x - a, Y + pd.y - b) for a, b in targets], axis=0)
        for i in np.argsort(d)[:n]:
            if d[i] < win: out.append((round(float(d[i]), 2), R, round(float(X[i]), 2), round(float(Y[i]), 2)))
    return sorted(out)[:n]
if __name__ == '__main__':
    print(spots(sys.argv[1], sys.argv[2], [tuple(float(v) for v in t.split(',')) for t in sys.argv[3].split(';')], sys.argv[4]))
