"""Exact front-silk checks: each text's clearance to pads (>= 0.15), vias (>= 0.1), other texts (>= 0.15), footprint
silk of other parts, other parts' courtyards (small parts: their bodies), the edge (>= 0.3), hole washers (r 4).
python3 silkcheck.py BOARD"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, box
from shapely.strtree import STRtree
from isl import load, pads_at, crt_at, OX, OY
import silkaudit
from silkplace import SMALL, fab_hull
s, P = load(sys.argv[1]); aft = 126.95
T = silkaudit.items(s, P); G = silkaudit.gfx(s, P)
pads = [(r, pd['g']) for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot)]
vias = [Point(float(a) - OX, float(b) - OY).buffer(float(d) / 2) for a, b, d in re.findall(r'\(via\s*\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', s)]
bodies = {}
for r, p in P.items():
    if p.span is None or r.startswith(('FID', 'MK')) or re.fullmatch(r'H\d+', r): continue
    bodies[r] = (fab_hull(s, p) if SMALL.search(p.fp) and 'CP_Elec' not in p.fp else None) or crt_at(p, p.x, p.y, p.rot)
holes = [Point(P[h].x, P[h].y).buffer(4.0) for h in P if re.fullmatch(r'H\d+', h)]
inside = box(0.3, 0.3, 59.7, aft - 0.3); n = 0
for i, t in enumerate(T):
    g = t['g']
    if not (0 <= t['x'] <= 60 and 0 <= t['y'] <= aft): continue
    out = []
    if not g.within(inside): out.append('edge')
    d = min((g.distance(pg), r) for r, pg in pads); 
    if d[0] < 0.15: out.append(f'pad {d[1]} {d[0]:.3f}')
    dv = min(g.distance(v) for v in vias)
    if dv < 0.1: out.append(f'via {dv:.3f}')
    for j, u in enumerate(T):
        if j != i and 0 <= u['x'] <= 60 and g.distance(u['g']) < 0.15: out.append(f'text "{u["text"]}" {g.distance(u["g"]):.3f}')
    for r, b in bodies.items():
        if r != t['owner'] and g.intersection(b).area > 1e-4: out.append(f'over {r}')
    for r, gg in G.items():
        if r != t['owner'] and g.intersects(gg): out.append(f'silk of {r}')
    if any(g.intersects(h) for h in holes): out.append('washer')
    if out: n += 1; print(f'{t["text"][:20]!r:24s} {str(t["owner"]):7s}', '; '.join(out))
print(n, 'texts with problems of', sum(1 for t in T if 0 <= t['x'] <= 60 and 0 <= t['y'] <= aft))
