"""F.Cu copper under the six LGA sensors' bodies, outside their pads (layout brief: no track or via on L1 under the package).
python3 lgacheck.py BOARD"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import LineString, Point, MultiPoint
from shapely.ops import unary_union
from isl import load, pads_at, OX, OY
s, P = load(sys.argv[1])
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
for r in ('U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701'):
    p = P[r]; pads = [d['g'] for d in pads_at(p, p.x, p.y, p.rot)]
    body = MultiPoint([c for g in pads for c in g.exterior.coords]).convex_hull
    free = body.difference(unary_union(pads).buffer(0.01))
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2)
        if m.group(1) == 'segment' and '(layer "F.Cu")' not in b: continue
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
        g = (Point(pts[0]) if m.group(1) == 'via' else LineString(pts)).buffer(w / 2)
        a = g.intersection(free).area
        if a > 0.002: print(r, m.group(1), re.search(r'\(net "([^"]*)"\)', b).group(1), [tuple(round(v, 2) for v in q) for q in pts], f'{a:.3f} mm2 under the body', 'BASE' if m.group(0) in base else 'trial')
