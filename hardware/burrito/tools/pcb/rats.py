"""Unrouted connections: per net, the pad clusters copper already joins (planes join every cluster holding a via of
their net), and which groups each net touches.  python3 rats.py BOARD [--json OUT]"""
import sys, re, json, collections; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
from isl import load, pads_at, netclass, OX, OY
from groups import groups
PLANES = {'GND', 'FLIGHT_3V3'}
def clusters(path):
    s, P = load(path); G = groups(s); own = {r: g for g, rs in G.items() for r in rs}
    items = []
    for r, p in P.items():
        if not (-1 <= p.x <= 61 and -1 <= p.y <= 128): continue
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net']: items.append((pd['net'], pd['g'], (r, pd['name']), pd['typ'] == 'thru_hole'))
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        if m.group(1) == 'via': items.append((n, Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2), None, True))
        else:
            l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
            items.append((n, LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)', b).group(1)) / 2), ('L', l), False))
    par = list(range(len(items)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    T = STRtree([it[1] for it in items])
    for i, it in enumerate(items):
        for j in T.query(it[1]):
            if j > i and items[j][0] == it[0] and it[1].distance(items[j][1]) < 1e-3:
                a, b = it, items[j]
                # layers must meet: pads (SMD) and tracks are F.Cu unless TH/via; tracks on other layers need a via/TH
                la = 'ALL' if a[3] else (a[2][1] if a[2] and a[2][0] == 'L' else 'F.Cu')
                lb = 'ALL' if b[3] else (b[2][1] if b[2] and b[2][0] == 'L' else 'F.Cu')
                if la == 'ALL' or lb == 'ALL' or la == lb: par[f(i)] = f(j)
    byn = collections.defaultdict(lambda: collections.defaultdict(list))
    for i, it in enumerate(items): byn[it[0]][f(i)].append(i)
    out = {}
    for n, comps in byn.items():
        cl = []
        for k, idx in comps.items():
            pads = [items[i][2] for i in idx if items[i][2] and items[i][2][0] != 'L']
            hasvia = any(items[i][2] is None for i in idx)
            if pads: cl.append(dict(pads=pads, via=hasvia))
        if n in PLANES:
            joined = [c for c in cl if c['via']]; loose = [c for c in cl if not c['via']]
            cl = ([dict(pads=[p for c in joined for p in c['pads']], via=True)] if joined else []) + loose
        out[n] = cl
    return s, P, G, own, out
if __name__ == '__main__':
    s, P, G, own, out = clusters(sys.argv[1])
    todo = {n: cl for n, cl in out.items() if len(cl) > 1}
    print('nets', len(out), 'needing copper', len(todo), 'connections', sum(len(c) - 1 for c in todo.values()))
    cls = collections.Counter(netclass(n) for n in todo); print(cls)
    span = collections.Counter()
    for n, cl in todo.items():
        gs = {own.get(r, '?') for c in cl for r, _ in c['pads']}
        span[len(gs)] += 1
    print('groups touched per net', sorted(span.items()))
    if '--json' in sys.argv:
        json.dump({n: [[list(p) for p in c['pads']] for c in cl] for n, cl in todo.items()}, open(sys.argv[sys.argv.index('--json') + 1], 'w'))
