"""Raster placer for front-silk labels: obstacles are pads (+0.15 mm), vias, every courtyard (touching allowed),
the washer circles round the holes, footprint silk (+0.1), placed labels (+0.2) and a 0.4 mm edge band.
A label goes where it clears all of them and sits closest to its anchor (its own pads or courtyard)."""
import re, math
import numpy as np
from scipy.signal import fftconvolve
from scipy.ndimage import distance_transform_edt, minimum_filter
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely import affinity
from isl import load, pads_at, crt_at, place_geom, OX, OY, Canvas
import silkaudit

RES = 0.05
def text_wh(text, h, th):
    w, hh = silkaudit.tsize(text, h)                   # one width model for placing and auditing
    return w + th, hh + th

SMALL = re.compile(r'^(Resistor_SMD|Capacitor_SMD|LED_SMD|Diode_SMD|Package_TO_SOT_SMD|Inductor_SMD):')
def fab_hull(s, p):
    """The part's body: the convex hull of its F.Fab drawing, board frame."""
    from shapely.geometry import MultiPoint
    t = s[p.span[0]:p.span[1]]; pts = []
    for m in re.finditer(r'\n\t\t\(fp_(line|rect|poly|circle|arc)\b(.*?)\n\t\t\)', t, re.S):
        if '(layer "F.Fab")' not in m.group(2): continue
        xy = [(float(a), float(b)) for a, b in re.findall(r'\((?:start|end|mid|center|xy) ([\d.\-]+) ([\d.\-]+)\)', m.group(2))]
        if m.group(1) == 'circle' and len(xy) == 2:
            r = math.hypot(xy[1][0] - xy[0][0], xy[1][1] - xy[0][1]); pts += list(Point(xy[0]).buffer(r, 8).exterior.coords)
        else: pts += xy
    if len(pts) < 3: return None
    return place_geom(MultiPoint(pts).convex_hull, p.x, p.y, p.rot)

class Board:
    def __init__(s, path, aft=126.95, skip_silk_of=(), relaxed=True):
        s.s, s.P = load(path); s.aft = aft
        s.c = Canvas(0, 0, 60, aft, RES)
        P = s.P; g_hard = []
        s.pads = {}
        for r, p in P.items():
            if not (-2 <= p.x <= 62 and -2 <= p.y <= aft + 2): continue
            pg = [pd['g'] for pd in pads_at(p, p.x, p.y, p.rot)]; s.pads[r] = unary_union(pg) if pg else None
            g_hard += [g.buffer(0.2) for g in pg]          # 0.15 mm, and a raster cell to spare
            if re.fullmatch(r"H\d+", r): g_hard.append(Point(p.x, p.y).buffer(4.1, 32)); continue
            if r.startswith(('FID', 'MK')): continue
            if relaxed and SMALL.search(p.fp) and not re.search(r'CP_Elec', p.fp):
                body = fab_hull(s.s, p)
                g_hard.append(body.buffer(0.05) if body is not None else crt_at(p, p.x, p.y, p.rot))
            else: g_hard.append(crt_at(p, p.x, p.y, p.rot))
        for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s.s, re.S):
            b = m.group(1); a = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b); d = float(re.search(r'\(size ([\d.]+)\)', b).group(1))
            g_hard.append(Point(float(a.group(1)) - OX, float(a.group(2)) - OY).buffer(d / 2 + 0.05, 12))
        G = silkaudit.gfx(s.s, P)
        for r, g in G.items():
            if r in skip_silk_of: continue
            g_hard.append(g.buffer(0.1))
        s.occ = s.c.raster(unary_union(g_hard)) > 0.5
        e = int(0.4 / RES); s.occ[:, :e] = True; s.occ[:, -e:] = True; s.occ[:e, :] = True; s.occ[-e:, :] = True
        s.crt = {r: crt_at(p, p.x, p.y, p.rot) for r, p in P.items()}
    def block(s, g, grow=0.2):
        s.occ |= s.c.raster(g.buffer(grow)) > 0.5
    def candidates(s, w, h, anchor, win, rots=(0, 90), rotpen=0.8, rivals=None, region=None, centre_w=0.05, margin=0.8):
        """Best spots for a w x h box near `anchor` (shapely, board frame): [(cost, cx, cy, rot)], cheapest first."""
        c = s.c; ax0, ay0, ax1, ay1 = anchor.bounds
        x0, y0 = max(0, ax0 - win), max(0, ay0 - win); x1, y1 = min(60, ax1 + win), min(s.aft, ay1 + win)
        i0, i1 = int(y0 / RES), int(math.ceil(y1 / RES)); j0, j1 = int(x0 / RES), int(math.ceil(x1 / RES))
        occ = s.occ[i0:i1, j0:j1]
        loc = Canvas(j0 * RES, i0 * RES, j1 * RES, i1 * RES, RES)
        A = loc.raster(anchor) > 0.5
        D = distance_transform_edt(~A) * RES
        if rivals is not None and not rivals.is_empty:
            Rv = loc.raster(rivals) > 0.5; D2 = distance_transform_edt(~Rv) * RES if Rv.any() else None
        else: D2 = None
        acx, acy = anchor.centroid.x, anchor.centroid.y
        out = []
        for rot in rots:
            ww, hh = (w, h) if rot == 0 else (h, w)
            kw, kh = int(math.ceil(ww / RES)), int(math.ceil(hh / RES))
            if kh >= occ.shape[0] or kw >= occ.shape[1]: continue
            hit = fftconvolve(occ.astype(np.float32), np.ones((kh, kw), np.float32), mode='valid') > 0.5
            mD = minimum_filter(D, size=(kh, kw), mode='constant', cval=1e9)[kh // 2:kh // 2 + hit.shape[0], kw // 2:kw // 2 + hit.shape[1]]
            cost = mD + (rotpen if rot else 0.0)
            if D2 is not None:
                mD2 = minimum_filter(D2, size=(kh, kw), mode='constant', cval=1e9)[kh // 2:kh // 2 + hit.shape[0], kw // 2:kw // 2 + hit.shape[1]]
                cost = cost + 3.0 * np.maximum(0, mD - mD2 + margin)
            I, J = np.nonzero(~hit)
            if not len(I): continue
            cx = loc.x0 + (J + kw / 2) * RES; cy = loc.y0 + (I + kh / 2) * RES
            cc = cost[I, J] + centre_w * np.hypot(cx - acx, cy - acy)
            if region is not None:
                k = np.array([region(x, y, ww, hh) for x, y in zip(cx, cy)]) if len(cx) < 200000 else None
                cc = np.where(k, cc, np.inf)
            for q in np.argsort(cc)[:1]:
                if np.isfinite(cc[q]): out.append((float(cc[q]), float(cx[q]), float(cy[q]), rot))
        return sorted(out)
    def nfree(s, w, h, anchor, win, rots=(0, 90), within=1.5):
        c = s.c; ax0, ay0, ax1, ay1 = anchor.bounds
        x0, y0 = max(0, ax0 - win), max(0, ay0 - win); x1, y1 = min(60, ax1 + win), min(s.aft, ay1 + win)
        i0, i1 = int(y0 / RES), int(math.ceil(y1 / RES)); j0, j1 = int(x0 / RES), int(math.ceil(x1 / RES))
        occ = s.occ[i0:i1, j0:j1]; loc = Canvas(j0 * RES, i0 * RES, j1 * RES, i1 * RES, RES)
        D = distance_transform_edt(~(loc.raster(anchor) > 0.5)) * RES; n = 0
        for rot in rots:
            ww, hh = (w, h) if rot == 0 else (h, w); kw, kh = int(math.ceil(ww / RES)), int(math.ceil(hh / RES))
            if kh >= occ.shape[0] or kw >= occ.shape[1]: continue
            hit = fftconvolve(occ.astype(np.float32), np.ones((kh, kw), np.float32), mode='valid') > 0.5
            mD = minimum_filter(D, size=(kh, kw), mode='constant', cval=1e9)[kh // 2:kh // 2 + hit.shape[0], kw // 2:kw // 2 + hit.shape[1]]
            n += int(((~hit) & (mD <= within)).sum())
        return n
