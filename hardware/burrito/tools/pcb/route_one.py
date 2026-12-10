"""route_one.py: find via sites and a single-layer path for one new net through Burrito's existing copper (D-10Dec.1).

Reads a pad/track/via dump of a KiCad 9 copy of the board (dump2.py in the KiCad 9 chroot), treats every other net's
copper as an obstacle grown by its clearance plus half the new track's width, and runs A* on a 0.05 mm grid with 45°
moves. Zones are left out: they are refilled round the new copper. Used for WATCHDOG_SET0; the result is checked by
KiCad 9's DRC, not trusted on its own.
"""
import heapq
import json
import math

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep

CU = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
FIRE = ('OUTPUT', 'PYRO', 'RECOVERY_ARM')


def clearance(net):
    return 0.52 if net.startswith(FIRE) and 'MID' not in net else 0.22


class Space:
    def __init__(self, dump, net, extra=(), window=None):
        D = json.load(open(dump))
        W = box(*window) if window else None
        self.net = net
        self.obs = {l: [] for l in CU}          # (geometry, clearance)
        for ref, num, pnet, bb, lays, kind in D['pads']:
            if pnet == net:
                continue
            g = box(*bb)
            for l in (CU if kind in ('pth', 'npth') else lays):
                self.obs[l].append((g, 0.22 if kind == 'npth' else clearance(pnet)))
        for tnet, l, xa, ya, xb, yb, w in D['tracks']:
            if tnet != net:
                self.obs[l].append((LineString([(xa, ya), (xb, yb)]).buffer(w / 2), clearance(tnet)))
        for vnet, x, y, d in D['vias']:
            if vnet != net:
                for l in CU:
                    self.obs[l].append((Point(x, y).buffer(d / 2), clearance(vnet)))
        for l, g, c in extra:
            self.obs[l].append((g, c))
        if W is not None:
            for l in CU:
                self.obs[l] = [(g, c) for g, c in self.obs[l] if g.intersects(W)]
        self._grown = {}

    def blocked(self, layer, half):
        return prep(unary_union([g.buffer(c + half) for g, c in self.obs[layer]]))

    def via_ok(self, xy, d=0.45):
        if d not in self._grown:
            self._grown[d] = {l: prep(unary_union([g.buffer(c + d / 2) for g, c in self.obs[l]])) for l in CU}
        p = Point(xy)
        return not any(self._grown[d][l].contains(p) for l in CU)


def astar(blocked, a, b, bounds, step=0.05):
    x0, y0, x1, y1 = bounds
    q = lambda p: (round((p[0] - x0) / step), round((p[1] - y0) / step))
    xy = lambda n: (x0 + n[0] * step, y0 + n[1] * step)
    s, g = q(a), q(b)
    nx, ny = int((x1 - x0) / step), int((y1 - y0) / step)
    free = {}

    def ok(n):
        if n not in free:
            free[n] = 0 <= n[0] <= nx and 0 <= n[1] <= ny and not blocked.contains(Point(xy(n)))
        return free[n]
    moves = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    h = lambda n: math.hypot(n[0] - g[0], n[1] - g[1])
    openq = [(h(s), 0, s, None, None)]
    came, cost = {}, {(s, None): 0}
    while openq:
        f, c, n, d, prev = heapq.heappop(openq)
        if (n, d) in came:
            continue
        came[(n, d)] = prev
        if n == g:
            path, k = [], (n, d)
            while k:
                path.append(xy(k[0]))
                k = came[k]
            return simplify(path[::-1])
        for m in moves:
            nn = (n[0] + m[0], n[1] + m[1])
            if not ok(nn):
                continue
            nc = c + math.hypot(*m) + (0.6 if d and d != m else 0)
            if nc < cost.get((nn, m), 1e9):
                cost[(nn, m)] = nc
                heapq.heappush(openq, (nc + h(nn), nc, nn, m, (n, d)))
    return None


def simplify(pts):
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if abs((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])) > 1e-9:
            out.append(b)
    out.append(pts[-1])
    return [(round(x, 4), round(y, 4)) for x, y in out]
