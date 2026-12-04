"""Tessellate solved islands in a band: each island turns 0/90/180/270 and drops toward the forward edge on a
0.1 mm raster; ports that share a net pull together. Greedy over island orders; best total kept."""
import math, itertools, numpy as np
from scipy.signal import fftconvolve
from shapely.ops import unary_union
from shapely import affinity
from isl import Canvas, crt_at, pads_at, place_geom, is_son, PLANE
from solve import allowances

def compose(pose, R, X, Y):
    """Island-frame pose (x, y, rot) turned by R (KiCad sense) about the island origin, then moved to (X, Y)."""
    x, y, rot = pose; th = math.radians(R); c, s = math.cos(th), math.sin(th)
    return (X + x * c + y * s, Y - x * s + y * c, (rot + R) % 360)

class Isl:
    def __init__(s, name, P, poses, glob, fixed_rot=None):
        s.name, s.P, s.poses = name, P, poses
        s.rots = (fixed_rot,) if fixed_rot is not None else (0, 90, 180, 270)
        geo, pads, alw = [], [], []
        others = {}
        for r in poses:
            for n in {pd['net'] for pd in P[r].pads if pd['net']}: others.setdefault(n, set()).add(r)
        for r, pz in poses.items():
            p = P[r]; g = crt_at(p, *pz)
            if is_son(p.fp): g = g.buffer(0.5, join_style=2)
            al = allowances(p, glob, {n: len(rr - {r}) for n, rr in others.items()})
            if al is not None: alw.append(place_geom(al, *pz))
            geo.append(g)
            for pd in pads_at(p, *pz):
                if pd['net'] and pd['net'] not in PLANE: pads.append((pd['net'], pd['g'].centroid.coords[0]))
        s.crt = unary_union(geo); s.alw = unary_union(alw).difference(s.crt) if alw else None
        s.shape = s.crt.union(s.alw) if s.alw is not None else s.crt; s.pads = pads
    def at(s, R, X, Y, which='shape'):
        g = getattr(s, which)
        if g is None: return None
        return affinity.translate(affinity.rotate(g, -R, origin=(0, 0)), X, Y)
    def pads_at(s, R, X, Y):
        th = math.radians(R); c, sn = math.cos(th), math.sin(th)
        return [(n, (X + x * c + y * sn, Y - x * sn + y * c)) for n, (x, y) in s.pads]

class Band:
    def __init__(s, y0, y1, res=0.1, W=60.0, edge=0.4):
        s.c = Canvas(0, y0, W, y1, res); s.W = W; s.edge = edge
        s.occ = np.zeros((s.c.ny, s.c.nx), np.float32); s.occa = np.zeros_like(s.occ)   # courtyards; via sites
        b = int(edge / res); s.border = np.zeros_like(s.occ); s.border[:, :b] = 1; s.border[:, -b:] = 1
        if y0 <= 0: s.border[:int((0 - y0 + edge) / res), :] = 1
        s.placed = {}                       # name -> (R, X, Y)
        s.portpts = {}                      # net -> [(x, y)] of placed islands' pads
    def add_fixed(s, isl, R, X, Y):
        s.occ = np.maximum(s.occ, s.c.raster(isl.at(R, X, Y, 'crt')))
        ga = isl.at(R, X, Y, 'alw')
        if ga is not None: s.occa = np.maximum(s.occa, s.c.raster(ga))
        s.placed[isl.name] = (R, X, Y)
        for n, pt in isl.pads_at(R, X, Y): s.portpts.setdefault(n, []).append(pt)
    def candidates(s, isl, R, use_border=True, xrange=None, yrange=None):
        c = s.c; g = isl.at(R, 0, 0); b = g.bounds
        loc = Canvas(b[0] - c.res, b[1] - c.res, b[2] + c.res, b[3] + c.res, c.res)
        k = loc.raster(g); kc = loc.raster(isl.at(R, 0, 0, 'crt')); oy, ox = -loc.y0 / c.res, -loc.x0 / c.res
        grid = s.occ + (s.border if use_border else 0)
        # courtyards may not touch anything; via sites may share space with other via sites
        hit = (fftconvolve(grid, k[::-1, ::-1], mode='valid') > 0.5) | (fftconvolve(s.occa, kc[::-1, ::-1], mode='valid') > 0.5)
        b = isl.at(R, 0, 0, 'crt').bounds
        A, Bc = np.nonzero(~hit)
        X = c.x0 + (Bc + ox) * c.res; Y = c.y0 + (A + oy) * c.res
        ok = (X + b[0] >= -1e-6) & (X + b[2] <= s.W + 1e-6) & (Y + b[1] >= c.y0 - 1e-6) & (Y + b[3] <= c.y0 + c.ny * c.res)
        if xrange: ok &= (X >= xrange[0]) & (X <= xrange[1])
        if yrange: ok &= (Y >= yrange[0]) & (Y <= yrange[1])
        return X[ok], Y[ok], b
    def cost(s, isl, R, X, Y, b, pull, wdepth=1.0):
        """Depth of the island's aft edge and centroid (gravity forward) + port distances to placed islands or pulls."""
        cost = wdepth * (Y + b[3]) + 0.5 * wdepth * (Y + (b[1] + b[3]) / 2)
        th = math.radians(R); c, sn = math.cos(th), math.sin(th)
        for n, (x, y) in isl.pads:
            px, py = X + x * c + y * sn, Y - x * sn + y * c
            tg = s.portpts.get(n, []) + pull.get(n, {}).get('pts', [])
            w = pull.get(n, {}).get('w', 0.5)
            if not tg or w == 0: continue
            d = np.min([np.abs(px - tx) + np.abs(py - ty) for tx, ty in tg], axis=0)
            cost = cost + w * d
        return cost
    def drop(s, isl, pull, rots=None, wdepth=1.0, xrange=None, yrange=None, use_border=True, maxdepth=None):
        best = None
        for R in (rots or isl.rots):
            X, Y, b = s.candidates(isl, R, use_border, xrange, yrange)
            if maxdepth is not None:
                k = Y + b[3] <= maxdepth; X, Y = X[k], Y[k]
            if len(X) == 0: continue
            cst = s.cost(isl, R, X, Y, b, pull, wdepth)
            k = int(np.argmin(cst))
            if best is None or cst[k] < best[0]: best = (cst[k], R, float(X[k]), float(Y[k]))
        if best is None: return None
        s.add_fixed(isl, best[1], best[2], best[3]); return best
    def profile(s):
        occ = (s.occ > 0.5); c = s.c
        rows = np.where(occ.any(axis=0), c.ny - 1 - np.argmax(occ[::-1], axis=0), -1)
        depth = np.where(rows >= 0, c.y0 + (rows + 1) * c.res, c.y0)
        return depth            # aft edge of the band at each 0.1 mm column
