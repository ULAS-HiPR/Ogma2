"""Armed-rail trunk on L6 up the right side, letting the router pass through island plane vias (GND/FLIGHT_3V3) at a
price; the vias it passes through are then moved beside their pads with a short L1 stub. python3 trunk.py IN OUT"""
import sys, re, math, heapq; sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from srouter import Board, RES, MARGIN, clr
from isl import pads_at
IN, OUT = sys.argv[1], sys.argv[2]
B = Board(IN); NET = 'RECOVERY_ARMED_VBAT'; w = 2.0
PL = {'GND', 'FLIGHT_3V3'}
soft = [k for k, it in enumerate(B.items) if it[3] == 'via' and it[0] in PL and it[2].centroid.x > 36]
hard_items = [it for k, it in enumerate(B.items) if k not in set(soft)]
def grown(items, layer):
    gs = [g.buffer(w / 2 + clr(NET, n) + MARGIN, 8) for n, l, g, o in items if n != NET and (l is None or l == layer)]
    return gs
hard = B.c.raster(unary_union(grown(hard_items, 2) + [h.buffer(4.0 + w / 2) for h in B.holes])) > 0.5
e = int(math.ceil((0.4 + w / 2) / RES)); hard[:, :e] = hard[:, -e:] = True; hard[:e, :] = hard[-e:, :] = True
pen = np.zeros(hard.shape, np.float32)
for k in soft: pen += (B.c.raster(B.items[k][2].buffer(w / 2 + 0.5 + MARGIN, 8)) > 0.5) * 60.0     # ~6 mm per via moved
hard[:, :int(36 / RES)] = True                                                                     # right side only
src = (int(round(106.0 / RES)), int(round(50.0 / RES))); dst_y = int(round(18.5 / RES))
def astar():
    openh = [(0.0, src)]; g = {src: 0.0}; par = {}; closed = set()
    D8 = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
    while openh:
        f, n = heapq.heappop(openh)
        if n in closed: continue
        closed.add(n)
        if n[0] <= dst_y:
            p = [n]
            while p[-1] in par: p.append(par[p[-1]])
            return p[::-1]
        i, j = n
        for di, dj, c in D8:
            a, b = i + di, j + dj
            if hard[a, b] or (di and dj and (hard[i, b] or hard[a, j])): continue
            turn = 0.5 if n in par and (i - par[n][0], j - par[n][1]) != (di, dj) else 0
            ng = g[n] + c + pen[a, b] * (1 if pen[a, b] > pen[i, j] else 0) + turn
            if ng < g.get((a, b), 1e18): g[(a, b)] = ng; par[(a, b)] = n; heapq.heappush(openh, (ng + abs(a - dst_y), (a, b)))
    return None
path = astar()
print('trunk', 'found' if path else 'NONE', len(path) if path else 0)
pts = [(j * RES, i * RES) for i, j in path]
line = LineString(pts).simplify(0.05)
keep = line.buffer(w / 2 + 0.5 + 0.3 + 0.02)                      # a via must sit outside this
hit = [k for k in soft if B.items[k][2].intersects(line.buffer(w / 2 + 0.5 + 0.01))]
print('vias in the way', len(hit), [(B.items[k][0], tuple(round(v, 2) for v in B.items[k][2].centroid.coords[0])) for k in hit])
# move each: nearest spot outside the corridor, clear of other nets, with an L1 stub from its pad
moved = []
pads = [(r, pd) for r, p in B.P.items() for pd in pads_at(p, p.x, p.y, p.rot)]
for k in hit:
    n, l, g, o = B.items[k]; c = g.centroid.coords[0]
    owner = [pd for r, pd in pads if pd['net'] == n and pd['g'].distance(g) < 0.05]
    base = owner[0]['g'].centroid.coords[0] if owner else c
    B.items[k] = (n, l, Point(-99, -99).buffer(0.01), 'gone')
    best = None
    for rr in np.arange(0.4, 3.51, 0.05):
        for th in np.linspace(0, 2 * math.pi, int(2 * math.pi * rr / 0.1), endpoint=False):
            q = (base[0] + rr * math.cos(th), base[1] + rr * math.sin(th))
            vg = Point(q).buffer(0.3)
            if keep.intersects(vg) or q[0] > 59.4: continue
            st = LineString([base, q]).buffer(0.2)
            bad = False
            for n2, l2, g2, o2 in B.items:
                if n2 == n or g2.distance(vg) > 1.2: continue
                if vg.distance(g2) < clr(n, n2) + 0.02: bad = True; break
                if (l2 is None or l2 == 0) and st.distance(g2) < clr(n, n2) + 0.02: bad = True; break
            if not bad: best = q; break
        if best: break
    if best is None: print('  could not move', n, c); B.items[k] = (n, l, g, o); continue
    B.add_via(n, best, 0.6 if g.area > 0.2 else 0.45, 0.3 if g.area > 0.2 else 0.2); B.add_track(n, 'F.Cu', base, best, 0.4 if n == 'FLIGHT_3V3' else 0.3)
    moved.append((n, c, best))
print('moved', len(moved))
for m in moved: print('  ', m[0], tuple(round(v, 2) for v in m[1]), '->', tuple(round(v, 2) for v in m[2]))
import json; json.dump(dict(trunk=list(line.coords), moved=[(m[0], list(m[1]), list(m[2])) for m in moved]), open(OUT + '.json', 'w'))
# write: drop the moved vias from the text, add new copper
s = B.s
for n, c, q in moved:
    from isl import OX, OY
    pat = re.compile(r'\n\t\(via\n\t\t\(at ' + re.escape(f'{c[0] + OX:.4f}'.rstrip('0').rstrip('.')) )
    hits = [m for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S) if abs(float(re.search(r'\(at ([\d.\-]+) ([\d.\-]+)', m.group(1)).group(1)) - OX - c[0]) < 0.01 and abs(float(re.search(r'\(at ([\d.\-]+) ([\d.\-]+)', m.group(1)).group(2)) - OY - c[1]) < 0.01]
    if hits: s = s.replace(hits[0].group(0), '', 1)
B.s = s
B.write(OUT, 'burrito-trunk-vias')
