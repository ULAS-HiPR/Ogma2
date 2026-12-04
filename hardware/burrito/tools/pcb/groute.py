"""General router for Burrito's tentative routing: grid A* over L1 (F.Cu), L3 (In2.Cu) and L6 (B.Cu) with through
vias, in a window round each net. Widths, vias and clearances come from the netclasses and the DRU: fire/arm/fire-logic
copper 0.5 mm from other nets (0.2 mm where it touches the fine-pitch courtyards), RF 1 mm from non-GND, otherwise the
larger of the two classes' clearances. Outer-layer signal copper stays 4 mm from mount-hole centres (washers), all
copper 0.3 mm from the edge, no vias under LGA parts. Keep-outs: (layer, geom, nets allowed)."""
import re, math, heapq, uuid
import numpy as np
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from isl import load, pads_at, crt_at, netclass, OX, OY, Canvas
from writer import fmt
LAYERS = ['F.Cu', 'In2.Cu', 'B.Cu', 'In3.Cu']        # In3.Cu (L4) a routing layer since 3 Dec late (Seán: "Plus 1")
ALL = (0, 1, 2, 3)
FIREC = {'FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'}
CLS = {'Default': (0.15, 0.1, 0.45, 0.2), 'CAN_DIFF': (0.2, 0.2, 0.6, 0.3), 'FIRE': (1.0, 0.2, 0.6, 0.3),
       'FIRE_LOGIC': (0.15, 0.2, 0.6, 0.3), 'GND': (0.3, 0.2, 0.6, 0.3), 'LOGIC_FEED': (1.0, 0.2, 0.6, 0.3),
       'PYRO_RAIL': (2.0, 0.2, 0.6, 0.3), 'RAIL_3V3': (0.4, 0.1, 0.45, 0.2), 'RF50': (0.142, 0.203, 0.6, 0.3),
       'SRC_6A': (4.0, 0.2, 0.6, 0.3), 'USB_DIFF': (0.154, 0.2, 0.6, 0.3)}
FINE_RE = r'TPS1H100|CSD17318|STM32H563'
EDGE = (0, 0, 60, 126.95)
def cls(n): return CLS.get(netclass(n or 'NC'), CLS['Default'])
def clr(a, b, fine=False):
    if a == b: return 0.0
    ca, cb = netclass(a or 'NC'), netclass(b or 'NC')
    if ca in FIREC or cb in FIREC: return 0.2 if (fine and ({ca, cb} & {'FIRE', 'FIRE_LOGIC'})) else 0.5
    if (ca == 'RF50' and cb != 'GND') or (cb == 'RF50' and ca != 'GND'): return 1.0
    if str(a).startswith('NC:') or str(b).startswith('NC:'): return 0.2        # unplated holes and no-net pads: hole clearance
    return max(cls(a)[1], cls(b)[1])

class GR:
    def __init__(s, path):
        s.path = path; s.s, s.P = load(path)
        s.items = []                                     # (net, layer idx or None, geom, kind)
        for r, p in s.P.items():
            if not (-2 <= p.x <= 62 and -2 <= p.y <= 130): continue
            for pd in pads_at(p, p.x, p.y, p.rot):
                lay = None if pd['typ'] in ('thru_hole', 'np_thru_hole') else 0
                s.items.append((pd['net'] or f'NC:{r}.{pd["name"]}', lay, pd['g'], 'pad'))
        for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s.s, re.S):
            b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
            pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
            if m.group(1) == 'via':
                d = float(re.search(r'\(size ([\d.]+)\)', b).group(1)); s.items.append((n, None, Point(pts[0]).buffer(d / 2, 12), 'via'))
            else:
                w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); ln = re.search(r'\(layer "([^"]+)"\)', b).group(1)
                if ln in LAYERS: s.items.append((n, LAYERS.index(ln), LineString(pts).buffer(w / 2, 8), 'trk'))
        s.T = STRtree([it[2] for it in s.items]); s.nT = len(s.items)
        s.fine = unary_union([crt_at(p, p.x, p.y, p.rot) for r, p in s.P.items() if re.search(FINE_RE, p.fp)])
        s.washers = [Point(p.x, p.y).buffer(4.0, 32) for r, p in s.P.items() if re.fullmatch(r'H\d+', r)]
        s.novia = [crt_at(p, p.x, p.y, p.rot).buffer(0.2) for r, p in s.P.items() if re.search(r'LGA|BGA', p.fp) or r in ('U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701')]
        for zm in re.finditer(r'\(zone\n(.*?)\n\t\t\)', s.s, re.S):       # footprint rule areas that forbid vias (the TC2030 Tag-Connects)
            if '(vias not_allowed)' in zm.group(1):
                s.novia.append(Polygon([(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', zm.group(1))]).buffer(0.32, join_style=2))
        s.keepouts = []                                  # (layer idx or None, geom, allowed nets)
        for zm in re.finditer(r'\n\t\(zone\n(.*?)\n\t\)', s.s, re.S):   # board rule areas (the LGA keep-outs)
            z = zm.group(1)
            if '(keepout' not in z: continue
            pg = Polygon([(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', z)])
            lay = re.search(r'\(layers? "([^"]+)"', z).group(1)
            if '(tracks not_allowed)' in z: s.keepouts.append((LAYERS.index(lay) if lay in LAYERS else None, pg, set()))
            if '(vias not_allowed)' in z: s.novia.append(pg.buffer(0.32, join_style=2))
        s.new_tracks, s.new_vias = [], []
    def necks(s, net, w, W, length=1.0):
        """Escape lanes for `net`'s pads on fine-pitch parts: from the pad centre straight out past its tip by `length`,
        as wide as the track. A straight segment there touches the courtyard, so the DRU's 0.2 mm holds along it."""
        out = []
        for r, p in s.P.items():
            if not re.search(FINE_RE, p.fp): continue
            cg = crt_at(p, p.x, p.y, p.rot)
            if not cg.intersects(W): continue
            cx, cy = cg.centroid.coords[0]
            for pd in pads_at(p, p.x, p.y, p.rot):
                if pd['net'] != net: continue
                g = pd['g']; xs = list(g.minimum_rotated_rectangle.exterior.coords)[:4]
                e = [(xs[k + 1][0] - xs[k][0], xs[k + 1][1] - xs[k][1]) for k in range(2)]
                L = [math.hypot(*v) for v in e]; li = 0 if L[0] >= L[1] else 1
                if L[li] < 1e-6 or max(L) > 2.0: continue
                ux, uy = e[li][0] / L[li], e[li][1] / L[li]; px, py = g.centroid.coords[0]
                if (px - cx) * ux + (py - cy) * uy < 0: ux, uy = -ux, -uy
                out.append(LineString([(px, py), (px + ux * (L[li] / 2 + length), py + uy * (L[li] / 2 + length))]).buffer(w / 2 + 0.02, cap_style=2))
        return unary_union(out) if out else None
    def near(s, g):
        out = [s.items[i] for i in s.T.query(g)]
        return out + [it for it in s.items[s.nT:] if it[2].intersects(g)]
    def _blocked(s, C, W, net, w, layer, M):
        fire = netclass(net) in ('FIRE', 'FIRE_LOGIC')
        gs, gf = [], []
        for n, lay, g, k in s.near(W):
            if n == net or (lay is not None and lay != layer): continue
            c = clr(net, n)
            if not fire and c == 0.5 and netclass(n) in ('FIRE', 'FIRE_LOGIC') and g.intersects(s.fine): c = 0.2   # item-level fine rule
            gs.append(g.buffer(w / 2 + c + M, 6))
            if fire and c == 0.5: gf.append(g.buffer(w / 2 + 0.2 + 0.04, 6))
            elif fire: gf.append(gs[-1])
        extra = []
        if layer in (0, 2) and net != 'GND': extra += [h.buffer(w / 2) for h in s.washers if h.intersects(W)]
        extra += [g.buffer(w / 2) for l, g, ok in s.keepouts if (l is None or l == layer) and net not in ok and g.intersects(W)]
        R = lambda L: (C.raster(unary_union(L)) > 0.5) if L else np.zeros((C.ny, C.nx), bool)
        m = R(gs + extra)
        if fire and not s.fine.is_empty and s.fine.intersects(W):
            fz = R([s.fine.buffer(w / 2)])                 # copper that touches a fine courtyard keeps 0.2 mm there
            m = (m & ~fz) | (R(gf + extra) & fz)
        m |= C.raster(W.difference(box(*EDGE).buffer(-(0.4 + w / 2)))) > 0.5
        return m
    def _via_blocked(s, C, W, net, d, M):
        fire = netclass(net) in ('FIRE', 'FIRE_LOGIC')
        gs, gf = [], []
        for n, lay, g, k in s.near(W):
            if n == net: continue
            c = clr(net, n)
            if not fire and c == 0.5 and netclass(n) in ('FIRE', 'FIRE_LOGIC') and g.intersects(s.fine): c = 0.2
            gs.append(g.buffer(d / 2 + c + M, 6))
            if fire: gf.append(g.buffer(d / 2 + (0.2 + 0.03 if c == 0.5 else c + M), 6))
        extra = [h.buffer(d / 2) for h in s.washers if h.intersects(W) and net != 'GND'] + [g for g in s.novia if g.intersects(W)]
        extra += [g.buffer(d / 2) for l, g, ok in s.keepouts if net not in ok and g.intersects(W)]
        R = lambda L: (C.raster(unary_union(L)) > 0.5) if L else np.zeros((C.ny, C.nx), bool)
        m = R(gs + extra)
        if fire and not s.fine.is_empty and s.fine.intersects(W):
            fz = R([s.fine.buffer(d / 2 - 0.02)])          # a via that touches a fine courtyard keeps 0.2 mm
            m = (m & ~fz) | (R(gf + extra) & fz)
        m |= C.raster(W.difference(box(*EDGE).buffer(-(0.4 + d / 2)))) > 0.5
        return m
    def route(s, net, terms, layers=ALL, margin=4.0, res=0.05, via_mm=2.0, lcost=None, max_exp=1_500_000,
              w=None, vias_per=1, window=None):
        """terms: list of (geom, [layer idx]) clusters to join, the first is the start. True if all joined."""
        w = w or cls(net)[0]; vd, vdr = cls(net)[2], cls(net)[3]
        lcost = lcost or {0: 1.2, 1: 1.0, 2: 1.05, 3: 2.5}
        lcost = {**{3: 2.5}, **lcost}
        W = (window or box(*unary_union([g for g, _ in terms]).bounds).buffer(margin, join_style=2)).intersection(box(*EDGE))
        x0, y0, x1, y1 = W.bounds
        C = Canvas(x0, y0, x1, y1, res); M = getattr(s, 'Mdef', 0.05) if netclass(net) not in FIREC else getattr(s, 'Mfire', 0.1)
        blk = {l: s._blocked(C, W, net, w, l, M) for l in layers}
        vb = s._via_blocked(C, W, net, vd, M) if len(layers) > 1 else None
        if netclass(net) in ('FIRE', 'FIRE_LOGIC') and 0 in layers:
            nk = s.necks(net, w, W)
            if nk is not None and not nk.is_empty: blk[0] = blk[0] & ~(C.raster(nk) > 0.5)
        cells = []
        for g, ls in terms:
            gg = g.buffer(-0.03) if g.area > 0.02 else g.buffer(0.03)
            mk = C.raster(gg) > 0.5
            if not mk.any(): mk = C.raster(g.centroid.buffer(0.06)) > 0.5
            ii, jj = np.nonzero(mk)
            cs = {(l, i, j) for l in ls if l in layers for i, j in zip(ii, jj)}
            free = {c for c in cs if not blk[c[0]][c[1], c[2]]}
            if not free and cs:
                ci, cj = min(((i, j) for _, i, j in cs), key=lambda q: (q[0] - ii.mean()) ** 2 + (q[1] - jj.mean()) ** 2)
                free = {(l, ci, cj) for l in ls if l in layers}
            cells.append(free)
        if any(not c for c in cells): return False
        vcost = via_mm / res; paths = []
        if getattr(s, 'chain', False) and len(cells) > 2:
            # daisy chain: start at the terminal farthest from the rest, then pad to pad, nearest next
            cen = [np.mean([(i, j) for _, i, j in c], axis=0) for c in cells]
            mid = np.mean(cen, axis=0); order = [int(np.argmax([np.hypot(*(c - mid)) for c in cen]))]
            rest = [k for k in range(len(cells)) if k != order[0]]
            while rest:
                k = min(rest, key=lambda q: np.hypot(*(cen[q] - cen[order[-1]]))); order.append(k); rest.remove(k)
            tree = set(cells[order[0]]); prev = order[0]
            for k in order[1:]:
                if cells[k] & tree: prev = k; continue
                path = s._astar(C, set(cells[prev]), cells[k], blk, vb, layers, vcost, lcost, max_exp)
                if path is None: path = s._astar(C, tree, cells[k], blk, vb, layers, vcost, lcost, max_exp)
                if path is None: return False
                paths.append(path); tree |= set(path); prev = k
        else:
            tree = set(cells[0]); left = list(range(1, len(cells)))
            while left:
                tgt = set().union(*[cells[k] for k in left])
                path = s._astar(C, tree, tgt, blk, vb, layers, vcost, lcost, max_exp)
                if path is None: return False
                paths.append(path); tree |= set(path)
                ps = set(path); left = [k for k in left if not (cells[k] & ps)]
        nt, nv = len(s.new_tracks), len(s.new_vias)
        for path in paths: s._commit(C, net, w, path, vd, vdr, blk)
        bad = s.verify(net, nt, nv)
        if bad:
            s.undo_to(nt, nv); s.last_bad = bad
            return False
        return True
    def verify(s, net, nt, nv):
        """Exact clearance of the copper just added for `net` against other nets (DRU, item-level fine rule)."""
        out = []
        fire = netclass(net) in ('FIRE', 'FIRE_LOGIC')
        items = [(LAYERS.index(l), LineString([a, b]).buffer(w / 2, 8)) for n, l, a, b, w in s.new_tracks[nt:]] + \
                [(None, Point(p).buffer(d / 2, 12)) for n, p, d, dr in s.new_vias[nv:]]
        for lay, g in items:
            touch = fire and g.intersects(s.fine)
            for n2, l2, g2, k2 in s.near(g.buffer(1.1)):
                if n2 == net or not (lay is None or l2 is None or l2 == lay): continue
                c = clr(net, n2)
                if c == 0.5 and (touch or (netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(s.fine))): c = 0.2
                d = g.distance(g2)
                if d < c - 0.003: out.append((round(d, 3), c, n2, k2, tuple(round(v, 2) for v in g2.centroid.coords[0]), lay, tuple(round(v, 2) for v in g.bounds)))
            if lay in (0, 2) and net != 'GND' and any(g.intersects(h) for h in s.washers): out.append(('washer',))
        return out
    def _astar(s, C, src, tgt, blk, vb, layers, vcost, lcost, max_exp):
        tg = np.array([(i, j) for _, i, j in tgt])
        if len(tg) > 300: tg = tg[np.random.default_rng(0).choice(len(tg), 300, replace=False)]
        hc = {}
        def H(i, j):
            k = (i >> 3, j >> 3)
            if k not in hc: hc[k] = float(np.min(np.hypot(tg[:, 0] - i, tg[:, 1] - j))) * 0.98
            return hc[k]
        openh = []; g = {}; par = {}
        for n in src: g[n] = 0.0; heapq.heappush(openh, (H(n[1], n[2]), n))
        D8 = [(-1, 0, 1.0), (1, 0, 1.0), (0, -1, 1.0), (0, 1, 1.0), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
        ny, nx = C.ny, C.nx; exp = 0; closed = set()
        while openh:
            f, n = heapq.heappop(openh)
            if n in closed: continue
            closed.add(n); exp += 1
            if exp > max_exp: return None
            if n in tgt:
                path = [n]
                while path[-1] in par: path.append(par[path[-1]])
                return path[::-1]
            l, i, j = n; gn = g[n]; pn = par.get(n)
            for di, dj, c in D8:
                a, b = i + di, j + dj
                if not (0 <= a < ny and 0 <= b < nx): continue
                m = (l, a, b)
                if m in closed or (blk[l][a, b] and m not in tgt): continue
                if di and dj and (blk[l][i, b] or blk[l][a, j]) and m not in tgt: continue
                turn = 4.0 if (pn is not None and pn[0] == l and (i - pn[1], j - pn[2]) != (di, dj)) else 0.0
                ng = gn + c * lcost[l] + turn
                if ng < g.get(m, 1e18): g[m] = ng; par[m] = n; heapq.heappush(openh, (ng + H(a, b), m))
            if vb is not None and not vb[i, j]:
                for l2 in layers:
                    if l2 == l: continue
                    m = (l2, i, j)
                    if m in closed or (blk[l2][i, j] and m not in tgt): continue
                    ng = gn + vcost
                    if ng < g.get(m, 1e18): g[m] = ng; par[m] = n; heapq.heappush(openh, (ng + H(i, j), m))
        return None
    @staticmethod
    def _smooth(run, blkl):
        """Pull a cell path taut with octilinear hops: from each kept point, the farthest later point reachable by one
        straight-or-45 segment, or by a 45 and a straight, through free cells (no corner cutting). Few bends, no jogs."""
        pts = [(int(i), int(j)) for _, i, j in run]; ok = set(pts); ny, nx = blkl.shape
        def free(i, j): return (i, j) in ok or (0 <= i < ny and 0 <= j < nx and not blkl[i, j])
        def seg(a, b):
            di, dj = b[0] - a[0], b[1] - a[1]; n = max(abs(di), abs(dj))
            if n == 0: return True
            si, sj = (di > 0) - (di < 0), (dj > 0) - (dj < 0)
            if di and dj and abs(di) != abs(dj): return False
            i, j = a
            for _ in range(n):
                if si and sj and not (free(i + si, j) and free(i, j + sj)): return False
                i += si; j += sj
                if not free(i, j): return False
            return True
        def hop(a, b):
            di, dj = b[0] - a[0], b[1] - a[1]
            if di == 0 or dj == 0 or abs(di) == abs(dj): return [b] if seg(a, b) else None
            d = min(abs(di), abs(dj)); si, sj = (di > 0) - (di < 0), (dj > 0) - (dj < 0)
            for m in ((a[0] + si * d, a[1] + sj * d), (b[0] - si * d, b[1] - sj * d)):
                if seg(a, m) and seg(m, b): return [m, b]
            return None
        out = [pts[0]]; k = 0; n = len(pts)
        while k < n - 1:
            best = None; step = max(1, (n - 1 - k) // 48); m = n - 1
            while m > k:
                h = hop(pts[k], pts[m])
                if h: best = (m, h); break
                m -= step
            if best is None: best = (k + 1, [pts[k + 1]])
            m, h = best
            if step > 1:                                    # refine forward one stride
                for m2 in range(min(n - 1, m + step - 1), m, -1):
                    h2 = hop(pts[k], pts[m2])
                    if h2: m, h = m2, h2; break
            out += h; k = m
        # drop points that sit on a straight line
        res = [out[0]]
        for q in out[1:]:
            if q == res[-1]: continue
            if len(res) >= 2:
                a, b = res[-2], res[-1]
                d0 = (b[0] - a[0], b[1] - a[1]); d1 = (q[0] - b[0], q[1] - b[1])
                g0 = math.gcd(abs(d0[0]), abs(d0[1])) or 1; g1 = math.gcd(abs(d1[0]), abs(d1[1])) or 1
                if (d0[0] // g0, d0[1] // g0) == (d1[0] // g1, d1[1] // g1): res[-1] = q; continue
            res.append(q)
        return res
    def _commit(s, C, net, w, path, vd, vdr, blk=None):
        xy = lambda q: (round(C.x0 + q[1] * C.res, 4), round(C.y0 + q[0] * C.res, 4))
        runs = []; cur = [path[0]]
        for a in path[1:]:
            if a[0] != cur[-1][0]:
                runs.append(cur); s.add_via(net, xy((a[1], a[2])), vd, vdr); cur = [a]
            else: cur.append(a)
        runs.append(cur)
        for run in runs:
            if len(run) < 2: continue
            pts = s._smooth(run, blk[run[0][0]]) if blk is not None else [(i, j) for _, i, j in run]
            for a, b in zip(pts, pts[1:]):
                p0, p1 = xy(a), xy(b)
                if p0 != p1: s.add_track(net, LAYERS[run[0][0]], p0, p1, w)
    def add_track(s, net, layer, p0, p1, w):
        s.new_tracks.append((net, layer, p0, p1, w)); s.items.append((net, LAYERS.index(layer), LineString([p0, p1]).buffer(w / 2, 8), 'trk'))
    def add_via(s, net, p, d, dr):
        s.new_vias.append((net, p, d, dr)); s.items.append((net, None, Point(p).buffer(d / 2, 12), 'via'))
    def undo_to(s, nt, nv):
        """Drop tracks/vias added after counts (nt, nv)."""
        drop = len(s.new_tracks) - nt + len(s.new_vias) - nv
        s.new_tracks = s.new_tracks[:nt]; s.new_vias = s.new_vias[:nv]
        # rebuild the appended items list from the kept new copper
        s.items = s.items[:s.nT]
        for n, l, p0, p1, w in s.new_tracks: s.items.append((n, LAYERS.index(l), LineString([p0, p1]).buffer(w / 2, 8), 'trk'))
        for n, p, d, dr in s.new_vias: s.items.append((n, None, Point(p).buffer(d / 2, 12), 'via'))
        return drop
    def write(s, out, tag):
        t = s.s; k = t.rstrip().rfind(')'); items = []
        for i, (n, lay, p0, p1, w) in enumerate(s.new_tracks):
            u = uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}/t/{i}/{n}/{p0}/{p1}')
            items.append(f'\t(segment\n\t\t(start {fmt(p0[0] + OX)} {fmt(p0[1] + OY)})\n\t\t(end {fmt(p1[0] + OX)} {fmt(p1[1] + OY)})\n\t\t(width {fmt(w)})\n\t\t(layer "{lay}")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
        for i, (n, p, d, dr) in enumerate(s.new_vias):
            u = uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}/v/{i}/{n}/{p}')
            items.append(f'\t(via\n\t\t(at {fmt(p[0] + OX)} {fmt(p[1] + OY)})\n\t\t(size {fmt(d)})\n\t\t(drill {fmt(dr)})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
        open(out, 'w').write(t[:k] + ('\n'.join(items) + '\n' if items else '') + t[k:])
