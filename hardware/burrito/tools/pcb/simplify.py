"""Take redundant copper off a net: build the net's copper graph (track ends, T-joins, vias, pads), keep only the
shortest-path tree that joins its pads (grown pad by pad, nearest first), drop every track and via not on it.
Only trial copper (not in BASE) is dropped; nets with zones and plane nets are left alone.
python3 simplify.py IN OUT NET,NET|ALL"""
import sys, re, math, heapq, collections
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
IN, OUT, ARG = sys.argv[1], sys.argv[2], sys.argv[3]
s, P = load(IN)
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
ZN = set(re.findall(r'\n\t\(zone\n\t\t\(net "([^"]*)"\)', s)) | {'GND', 'FLIGHT_3V3'}
RX = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)
segs = collections.defaultdict(list); vias = collections.defaultdict(list)
for m in RX.finditer(s):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    if m.group(1) == 'via': vias[n].append((m.group(0), pts[0], w))
    else: segs[n].append((m.group(0), pts[0], pts[1], w, re.search(r'\(layer "([^"]+)"\)', b).group(1)))
pads = collections.defaultdict(list)
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net']: pads[pd['net']].append((pd['g'], pd['typ'] == 'thru_hole'))
nets = [n for n in (segs if ARG == 'ALL' else ARG.split(',')) if n not in ZN]
drop = []; changed = []; trims = []
for n in nets:
    S = segs[n]; V = vias[n]; PD = pads[n]
    if len(PD) < 2 or not S: continue
    # graph nodes: ('p', i) pads, ('v', j) vias, ('x', layer, rounded point) track points
    adj = collections.defaultdict(list)          # node -> [(node, cost, item)]
    def key(l, q): return ('x', l, round(q[0], 3), round(q[1], 3))
    # split each segment at points where other segments' ends land on it (T-joins)
    ends = collections.defaultdict(list); nodew = collections.defaultdict(float)
    for t, a, b, w, l in S:
        ends[l] += [a, b]
        for q in (a, b): nodew[key(l, q)] = max(nodew[key(l, q)], w)
    for t, a, b, w, l in S:
        ls = LineString([a, b]); cuts = [a, b]
        for q in ends[l]:
            if q in (a, b): continue
            if ls.distance(Point(q)) < w / 2 and min(math.dist(q, a), math.dist(q, b)) > 1e-3:
                cuts.append(q if ls.distance(Point(q)) < 2e-3 else ls.interpolate(ls.project(Point(q))).coords[0])
        cuts.sort(key=lambda q: math.dist(a, q))
        for u, v in zip(cuts, cuts[1:]):
            c = math.dist(u, v); nu, nv = key(l, u), key(l, v)
            adj[nu].append((nv, c, (t, u, v))); adj[nv].append((nu, c, (t, u, v)))
        # T-join points snap to the true end key too
        for q in ends[l]:
            pq = ls.interpolate(ls.project(Point(q))).coords[0]
            if ls.distance(Point(q)) < w / 2 and math.dist(pq, q) > 1e-6:
                adj[key(l, pq)].append((key(l, q), 0.0, None)); adj[key(l, q)].append((key(l, pq), 0.0, None))
    xnodes = [k for k in list(adj) if k[0] == 'x']
    for j, (t, q, d) in enumerate(V):
        for k in xnodes:
            if math.dist((k[2], k[3]), q) <= d / 2 + nodew[k] / 2 - 0.005: adj[('v', j)].append((k, 0.0, t)); adj[k].append((('v', j), 0.0, t))
    for i, (g, th) in enumerate(PD):
        for k in xnodes:
            if (th or k[1] == 'F.Cu') and g.distance(Point(k[2], k[3])) <= max(0.0, nodew[k] / 2 - 0.005): adj[('p', i)].append((k, 0.0, None)); adj[k].append((('p', i), 0.0, None))
        if th:
            for j, (t, q, d) in enumerate(V):
                if g.buffer(d / 2).contains(Point(q)): adj[('p', i)].append((('v', j), 0.0, t)); adj[('v', j)].append((('p', i), 0.0, t))
    pn = [('p', i) for i in range(len(PD)) if adj[('p', i)]]
    if len(pn) < 2: continue
    # grow a tree from the first pad: repeatedly add the cheapest path to a pad not yet in it
    tree = {pn[0]}; used = set(); left = set(pn[1:]); pieces = collections.defaultdict(list)
    while left:
        dist = {u: 0.0 for u in tree}; prev = {}; h = [(0.0, i, u) for i, u in enumerate(tree)]; heapq.heapify(h); cnt = len(h); hit = None
        while h:
            d0, _, u = heapq.heappop(h)
            if d0 > dist.get(u, 1e18): continue
            if u in left: hit = u; break
            for v, c, t in adj[u]:
                nd = d0 + c
                if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = (u, t); cnt += 1; heapq.heappush(h, (nd, cnt, v))
        if hit is None: break                      # rest not reachable through copper: keep everything
        u = hit
        while u not in tree:
            pu, t = prev[u]
            if t:
                if isinstance(t, tuple): used.add(t[0]); pieces[t[0]].append((t[1], t[2]))
                else: used.add(t)
            tree.add(u); u = pu
        left.discard(hit)
    if left: continue
    items = [t for t, *_ in S] + [t for t, *_ in V]
    gone = [t for t in items if t not in used and t not in base]
    if gone: drop += gone; changed.append((n, len(gone)))
    for t, a, b, w, l in S:
        if t in base or t not in pieces: continue
        ps = [q for pc in pieces[t] for q in pc]; L = math.dist(a, b)
        if L < 1e-6: continue
        par = sorted(((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / L / L for q in ps)
        t0, t1 = max(0.0, par[0]), min(1.0, par[-1])
        if t0 > 1e-4 or t1 < 1 - 1e-4:
            na = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); nb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            if math.dist(na, nb) < 1e-4: drop.append(t); continue
            t2 = re.sub(r'\(start [\d.\-]+ [\d.\-]+\)', f'(start {na[0] + OX:.4f} {na[1] + OY:.4f})', t, count=1)
            t2 = re.sub(r'\(end [\d.\-]+ [\d.\-]+\)', f'(end {nb[0] + OX:.4f} {nb[1] + OY:.4f})', t2, count=1)
            trims.append((t, t2))
for t in drop: s = s.replace(t, '', 1)
for t, t2 in trims: s = s.replace(t, t2, 1)
print('trimmed', len(trims))
open(OUT, 'w').write(s)
print(f'dropped {len(drop)} items on {len(changed)} nets:', ', '.join(f'{n} {k}' for n, k in changed[:40]))
