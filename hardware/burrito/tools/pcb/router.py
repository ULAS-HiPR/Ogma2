"""Island-local copper on L1: tracks for nets whose pads all sit in the island, vias at plane pads, thermal vias.
Grid A* at 0.05 mm with 8 directions; obstacles are other nets' copper grown by clearance + half the width."""
import math, heapq, numpy as np
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import Canvas, netclass, FIREC, PLANE, clr as padclr

WIDTH = {'RF50': 0.151, 'Default': 0.15, 'FIRE': 1.0, 'FIRE_LOGIC': 0.15, 'PYRO_RAIL': 2.0, 'GND': 0.3, 'RAIL_3V3': 0.4, 'LOGIC_FEED': 1.0}
VIA = {'Default': (0.45, 0.2), 'RAIL_3V3': (0.45, 0.2)}
def width(n): return WIDTH.get(netclass(n), 0.15)
def via_of(n): return VIA.get(netclass(n), (0.6, 0.3))
def tclr(a, b):
    """Track (net a) to other copper (net b)."""
    ca, cb = netclass(a), netclass(b)
    if ca in FIREC or cb in FIREC: return 0.5
    if (ca == 'RF50' and cb != 'GND') or (cb == 'RF50' and ca != 'GND'): return 1.0
    return 0.1 if ca in ('Default', 'RAIL_3V3') and cb in ('Default', 'RAIL_3V3') else 0.2

class Router:
    def __init__(s, pads, bounds, fine=None):
        """pads: [(net, shapely geom)] of every pad in and around the island (board frame); fine: geometry of the
        fine-pitch courtyards (TPS1H100, CSD17318, U201) where fire copper may keep 0.2 mm (Croi2.kicad_dru)."""
        x0, y0, x1, y1 = bounds
        s.c = Canvas(x0 - 2, y0 - 2, x1 + 2, y1 + 2, 0.05)
        s.items = [(n or f'NC{i}', g) for i, (n, g) in enumerate(pads)]   # copper so far
        s.fine = fine
        s.tracks, s.vias = [], []          # (net, (x0,y0), (x1,y1), w) ; (net, (x,y), dia, drill)
        s.fine = fine                      # courtyards where fire logic may keep 0.2 mm
    def _blocked(s, net):
        w = width(net); m = np.zeros((s.c.ny, s.c.nx), bool)
        geo = [g.buffer(tclr(net, n) + w / 2 + 0.03) for n, g in s.items if n != net]
        if geo: m |= s.c.raster(unary_union(geo)) > 0.5
        if s.fine is not None and netclass(net) in ('FIRE_LOGIC', 'FIRE'):
            # inside the fine-pitch courtyards the rule is 0.2 mm: there, block only to 0.2
            near = [g.buffer(0.2 + w / 2 + 0.03) for n, g in s.items if n != net]
            inner = s.c.raster(s.fine) > 0.5
            m2 = s.c.raster(unary_union(near)) > 0.5 if near else np.zeros_like(m)
            m = np.where(inner, m2, m)
        return m
    def route(s, net, pts):
        """Connect pad centres pts (list of (x, y)) as a tree. Returns True if every pin joined."""
        blk = s._blocked(net); c = s.c
        def cell(p): return (int(round((p[1] - c.y0) / c.res)), int(round((p[0] - c.x0) / c.res)))
        tree = {cell(pts[0])}; ok = True
        for p in pts[1:]:
            path = s._astar(blk, cell(p), tree)
            if path is None: ok = False; continue
            tree |= set(path)
            for a, b in s._segments(path):
                A = (c.x0 + a[1] * c.res, c.y0 + a[0] * c.res); Bp = (c.x0 + b[1] * c.res, c.y0 + b[0] * c.res)
                s.tracks.append((net, A, Bp, width(net)))
                s.items.append((net, LineString([A, Bp]).buffer(width(net) / 2)))
        return ok
    def _astar(s, blk, start, goals):
        ny, nx = blk.shape
        if not goals: return None
        gl = list(goals); gy = np.array([g[0] for g in gl]); gx = np.array([g[1] for g in gl])
        def h(n):
            d = np.minimum(np.abs(gy - n[0]), np.abs(gx - n[1])); D = np.maximum(np.abs(gy - n[0]), np.abs(gx - n[1]))
            return float(np.min(D + 0.414 * d))
        openq = [(h(start), 0.0, start, None)]; came = {}; gs = {start: 0.0}
        steps = [(1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        n_exp = 0
        while openq:
            f, g, cur, par = heapq.heappop(openq)
            if cur in came: continue
            came[cur] = par; n_exp += 1
            if cur in goals:
                path = [cur]
                while came[path[-1]] is not None: path.append(came[path[-1]])
                return path[::-1]
            if n_exp > 400000: return None
            for dy, dx, w in steps:
                nb = (cur[0] + dy, cur[1] + dx)
                if not (0 <= nb[0] < ny and 0 <= nb[1] < nx): continue
                if blk[nb] and nb not in goals: continue
                turn = 0.3 if par and (cur[0] - par[0], cur[1] - par[1]) != (dy, dx) else 0
                ng = g + w + turn
                if ng < gs.get(nb, 1e18):
                    gs[nb] = ng; heapq.heappush(openq, (ng + h(nb), ng, nb, cur))
        return None
    @staticmethod
    def _segments(path):
        segs = []; a = path[0]; d0 = None
        for i in range(1, len(path)):
            d = (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1])
            if d0 is not None and d != d0: segs.append((a, path[i - 1])); a = path[i - 1]
            d0 = d
        segs.append((a, path[-1])); return segs
    def via_near(s, net, pad, prefer=None, maxd=1.6, avoid=None, reach=0.6):
        """A via for a plane pad: nearest free spot to the pad's edge, joined to the pad by a short track."""
        dia, drill = via_of(net); w = width(net)
        cx, cy = pad.centroid.coords[0]
        cand = []
        for r in np.arange(0.0, maxd + 1e-6, 0.05):
            for k in range(0, 360, 15):
                x = cx + (pad.bounds[2] - pad.bounds[0]) / 2 * 0 + r * math.cos(math.radians(k)) if False else cx + r * math.cos(math.radians(k))
                y = cy + r * math.sin(math.radians(k))
                cand.append((r, x, y))
        geo_other = [(n, g) for n, g in s.items if n != net]
        mrr = pad.minimum_rotated_rectangle.exterior.coords
        short = min(math.dist(mrr[0], mrr[1]), math.dist(mrr[1], mrr[2]))
        w = min(w, short)                              # a stub no wider than the pad it leaves (fine-pitch pins)
        for r, x, y in cand:
            v = Point(x, y).buffer(dia / 2, 16)
            if avoid is not None and v.intersects(avoid): continue
            if any(v.distance(g) < tclr(net, n) for n, g in geo_other): continue
            if v.distance(pad) > reach: continue
            st = None
            if not v.intersects(pad):
                st = LineString([(cx, cy), (x, y)]).buffer(w / 2)
                if any(st.distance(g) < tclr(net, n) for n, g in geo_other): continue
            s.vias.append((net, (x, y), dia, drill)); s.items.append((net, v))
            if st is not None:
                s.tracks.append((net, (cx, cy), (x, y), w)); s.items.append((net, st))
            return True
        return False
