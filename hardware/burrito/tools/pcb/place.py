"""Place parts: set each named footprint to an absolute board-local (x, y, rot); pad and text angles turn with it.
Refuses a placement whose courtyard overlaps another's or leaves the board, then cuts the copper that ran into the
old pads and prunes the dangling ends, as nudge.py.  python3 place.py IN OUT REF:x,y,rot [REF:x,y,rot ...]"""
import sys, re, math, collections
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import load, pads_at, crt_at, netclass, OX, OY
IN, OUT = sys.argv[1], sys.argv[2]
moves = {a.split(':')[0]: tuple(map(float, a.split(':')[1].split(','))) for a in sys.argv[3:]}
s, P = load(IN)
others = {r: crt_at(p, p.x, p.y, p.rot) for r, p in P.items() if p.span is not None and -2 <= p.x <= 62 and -2 <= p.y <= 130}
oldpads = []
for ref, (nx, ny, nr) in moves.items():
    p = P[ref]; g = crt_at(p, nx, ny, nr)
    clash = [r for r, g2 in others.items() if r != ref and r not in moves and g.intersection(g2).area > 0.001]
    clash += [r for r in moves if r != ref and g.intersection(crt_at(P[r], *moves[r])).area > 0.001]
    if clash or not box(0, 0, 60, 126.95).contains(g):
        print(f'{ref}: placement refused, courtyard meets {clash[:3]}'); continue
    oldpads += [(pd['net'], pd['g']) for pd in pads_at(p, p.x, p.y, p.rot) if pd['net']]
    m = re.search(r'\n\t\(footprint "[^"]*"\n(?:(?!\n\t\)).)*?\(property "Reference" "' + re.escape(ref) + r'"', s, re.S)
    st = m.start(); en = s.index('\n\t)', m.end()); blk = s[st:en]
    dr = nr - p.rot
    blk2 = re.sub(r'^(\t\t\(at )([^)]*)\)', lambda q: f'{q.group(1)}{nx + OX:.4f} {ny + OY:.4f}' + (f' {nr:g})' if nr % 360 else ')'), blk, count=1, flags=re.M)
    if abs(dr) > 1e-6:
        def turn(q):
            parts = q.group(2).split(); a = (float(parts[2]) if len(parts) > 2 else 0.0) + dr
            a = ((a + 180) % 360) - 180
            return f'{q.group(1)}{parts[0]} {parts[1]} {a:g})'
        blk2 = re.sub(r'^(\t\t\t\(at )([^)]*)\)', turn, blk2, flags=re.M)
    s = s[:st] + blk2 + s[en:]
    print(f'{ref}: placed at {nx:.3f},{ny:.3f},{nr:g}')
# report copper of other nets now too close to moved pads (F.Cu tracks, vias)
newpads = []
_, Pn = load_s = (None, None)
open(OUT, 'w').write(s); _, Pn = load(OUT)
for ref in moves:
    if ref in Pn: newpads += [(pd['net'], pd['g']) for pd in pads_at(Pn[ref], Pn[ref].x, Pn[ref].y, Pn[ref].rot)]
near = set()
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    lay = re.search(r'\(layer "([^"]+)"\)', b)
    if lay and lay.group(1) != 'F.Cu': continue
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    g = (Point(pts[0]) if m.group(1) == 'via' else LineString(pts)).buffer(w / 2)
    for pn, pg in newpads:
        if pn != n and g.distance(pg) < 0.2: near.add(n)
print('CLOSE to moved pads:', ','.join(sorted(near)) or '-')
# cut copper into the old pads
cut = 0; cutnets = set()
for m in list(re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S)):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    if netclass(n) in ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'): continue
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if any(n == pn and any(pg.buffer(0.01).contains(Point(q)) for q in pts) for pn, pg in oldpads):
        s = s.replace(m.group(0), '', 1); cut += 1; cutnets.add(n)
# prune dangling ends
open(OUT, 'w').write(s)
_, P2 = load(OUT)
padg = collections.defaultdict(list)
for r, p in P2.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net']: padg[pd['net']].append(pd['g'])
pruned = 0
while True:
    segs = []; vias = collections.defaultdict(list)
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [(round(float(x) - OX, 4), round(float(y) - OY, 4)) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        if m.group(1) == 'via': vias[n].append(pts[0])
        else: segs.append((m.group(0), n, re.search(r'\(layer "([^"]+)"\)', b).group(1), pts[0], pts[1], float(re.search(r'\(width ([\d.]+)', b).group(1))))
    deg = collections.Counter()
    for t, n, l, a, b_, w in segs: deg[(n, l, a)] += 1; deg[(n, l, b_)] += 1
    drop = []
    for t, n, l, a, b_, w in segs:
        if netclass(n) in ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL') or n not in cutnets: continue
        for q in (a, b_):
            if deg[(n, l, q)] > 1: continue
            if any(math.dist(q, v) < 0.05 for v in vias[n]): continue
            if l == 'F.Cu' and any(g.buffer(0.01).contains(Point(q)) for g in padg[n]): continue
            # touching another segment of the net mid-way counts as joined
            if any(t2 != t and n2 == n and l2 == l and LineString([a2, b2]).distance(Point(q)) < w2 / 2 for t2, n2, l2, a2, b2, w2 in segs): continue
            drop.append(t); break
    # signal-net vias left with no track on any layer
    for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S):
        b = m.group(1); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if n in ('GND', 'FLIGHT_3V3') or n not in cutnets or netclass(n) in ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'): continue
        v = tuple(round(float(x) - OX, 4) for x in re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b).groups())
        v = (v[0], round(float(re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b).group(2)) - OY, 4))
        if not any(n2 == n and (math.dist(a, v) < 0.05 or math.dist(b_, v) < 0.05) for t, n2, l, a, b_, w in segs): drop.append(m.group(0))
    if not drop: break
    for t in drop: s = s.replace(t, '', 1)
    pruned += len(drop)
open(OUT, 'w').write(s)
print(f'cut {cut} on {sorted(cutnets)}, pruned {pruned}')
