"""Per net: which pads copper joins together (L1 tracks, vias, pads), before vs after. Any difference is listed.
python3 conncmp.py BEFORE AFTER"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
from isl import load, pads_at, OX, OY
def groups_of(path):
    s, P = load(path); items = []
    for r, p in P.items():
        if not (-1 <= p.x <= 61 and -1 <= p.y <= 128): continue
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net']: items.append((pd['net'], pd['g'], f'{r}.{pd["name"]}'))
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        g = Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2) if m.group(1) == 'via' else LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)', b).group(1)) / 2)
        items.append((n, g, None))
    par = list(range(len(items)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    T = STRtree([it[1] for it in items])
    for i, it in enumerate(items):
        for j in T.query(it[1]):
            if j > i and items[j][0] == it[0] and it[1].distance(items[j][1]) < 1e-3: par[f(i)] = f(j)
    out = {}
    for i, it in enumerate(items):
        if it[2]: out.setdefault(it[0], {}).setdefault(f(i), set()).add(it[2])
    return {n: sorted(sorted(v) for v in d.values()) for n, d in out.items()}, sum(1 for it in items if it[2] is None)
a, na = groups_of(sys.argv[1]); b, nb = groups_of(sys.argv[2])
diff = [n for n in sorted(set(a) | set(b)) if a.get(n) != b.get(n)]
print('copper items', na, '->', nb, '; nets whose pad joins differ:', len(diff))
for n in diff:
    ja = [g for g in a.get(n, []) if len(g) > 1]; jb = [g for g in b.get(n, []) if len(g) > 1]
    lost = [g for g in ja if g not in jb]; gained = [g for g in jb if g not in ja]
    print(f'  {n}: before {ja}  after {jb}')
