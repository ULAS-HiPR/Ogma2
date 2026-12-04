"""Find routes that look wrong: per net, trial copper length against the MST of its pad clusters, the number of bends
per 10 mm, and vias per connection. Lists the worst first.  python3 funky.py BOARD BASE [N]"""
import sys, re, math, collections
sys.path.insert(0, '.')
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from isl import load, pads_at, netclass, OX, OY
B, BASE = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
old = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open(BASE).read(), re.S)}
s, P = load(B)
segs = collections.defaultdict(list); vias = collections.Counter()
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    if m.group(0) in old: continue
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via': vias[n] += 1
    else: segs[n].append((pts[0], pts[1], re.search(r'\(layer "([^"]+)"\)', b).group(1)))
pads = collections.defaultdict(list)
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net']: pads[pd['net']].append(pd['g'].centroid.coords[0])
def mst(pts):
    pts = list(dict.fromkeys((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 2: return 0.0
    tree = [pts[0]]; rest = pts[1:]; tot = 0.0
    while rest:
        d, k = min((min(math.dist(p, q) for q in tree), k) for k, p in enumerate(rest)); tot += d; tree.append(rest.pop(k))
    return tot
rows = []
for n, ss in segs.items():
    if n in ('GND', 'FLIGHT_3V3') or netclass(n) in ('FIRE', 'PYRO_RAIL'): continue
    L = sum(math.dist(a, b) for a, b, l in ss); M = mst(pads[n])
    # bends: count direction changes at shared endpoints on one layer
    ends = collections.defaultdict(list)
    for a, b, l in ss:
        d = (b[0] - a[0], b[1] - a[1]); h = math.hypot(*d) or 1
        ends[(l, a)].append((d[0] / h, d[1] / h)); ends[(l, b)].append((-d[0] / h, -d[1] / h))
    bends = sum(1 for k, v in ends.items() if len(v) == 2 and abs(v[0][0] * v[1][0] + v[0][1] * v[1][1] + 1) > 1e-3)
    sharp = sum(1 for k, v in ends.items() if len(v) == 2 and (v[0][0] * v[1][0] + v[0][1] * v[1][1]) > 0.05)   # turns tighter than 90 deg
    rows.append((L - M, L / max(M, 0.5), n, round(L, 1), round(M, 1), bends, sharp, vias[n]))
rows.sort(reverse=True)
print(f'{"net":24s} {"len":>6s} {"mst":>6s} {"excess":>7s} {"ratio":>5s} bends sharp vias')
for ex, ra, n, L, M, b, sh, v in rows[:N]:
    print(f'{n:24s} {L:6.1f} {M:6.1f} {ex:7.1f} {ra:5.2f} {b:5d} {sh:5d} {v:4d}')
print('nets with a turn tighter than 90 deg:', [r[2] for r in rows if r[6] > 0])
