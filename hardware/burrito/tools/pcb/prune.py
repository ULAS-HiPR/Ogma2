"""Drop copper islands that reach no pad (left by a local cut), for the named nets, then dangling stubs: a track end
touching nothing of its net (no pad, via or other track), repeated until none.  python3 prune.py IN OUT NET,NET"""
import sys, re, collections
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
IN, OUT, NETS = sys.argv[1], sys.argv[2], set(sys.argv[3].split(','))
RX = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)
def run(s, P):
    pads = collections.defaultdict(list)
    for r, p in P.items():
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net'] in NETS: pads[pd['net']].append((pd['g'], 'ALL' if pd['typ'] == 'thru_hole' else 'F.Cu'))
    items = collections.defaultdict(list)
    for m in RX.finditer(s):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if n not in NETS: continue
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
        if m.group(1) == 'via': items[n].append((m.group(0), 'ALL', Point(pts[0]).buffer(w / 2), pts, w))
        else: items[n].append((m.group(0), re.search(r'\(layer "([^"]+)"\)', b).group(1), LineString(pts).buffer(w / 2), pts, w))
    drop = []
    for n in NETS:
        its = items[n]; nodes = [(t, l, g) for t, l, g, _, _ in its] + [(None, l, g) for g, l in pads[n]]
        par = list(range(len(nodes)))
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for i in range(len(nodes)):
            for j in range(i + 1, len(nodes)):
                li, lj = nodes[i][1], nodes[j][1]
                if (li == 'ALL' or lj == 'ALL' or li == lj) and nodes[i][2].distance(nodes[j][2]) < 1e-3: par[f(i)] = f(j)
        haspad = {f(i) for i in range(len(its), len(nodes))}
        drop += [nodes[i][0] for i in range(len(its)) if f(i) not in haspad]
        # dangling track ends: an end point covered by nothing else of the net
        for k, (t, l, g, pts, w) in enumerate(its):
            if t in drop or t.lstrip().startswith('(via'): continue
            for q in (pts[0], pts[-1]):
                qp = Point(q).buffer(max(0.01, w / 2 - 0.005))
                if not any(m != k and its[m][0] not in drop and (its[m][1] in ('ALL', l)) and its[m][2].intersects(qp) for m in range(len(its))) \
                   and not any((pl in ('ALL', l)) and pg.intersects(qp) for pg, pl in pads[n]):
                    drop.append(t); break
    return drop
s, P = load(IN); total = 0
ZN = set(re.findall(r'\n\t\(zone\n\t\t\(net "([^"]*)"\)', s)) | set(re.findall(r'\(zone\s*\(net "([^"]*)"\)', s))
NETS -= ZN | {'GND', 'FLIGHT_3V3'}
while True:
    d = run(s, P)
    if not d: break
    for t in d: s = s.replace(t, '', 1)
    total += len(d)
open(OUT, 'w').write(s); print('pruned', total)
