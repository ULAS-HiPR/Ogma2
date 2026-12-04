"""Take out what the routing passes left behind, net by net, keeping every net's pads joined exactly as before by KiCad's
rule (two items join when an anchor of one, a track end, via centre or pad centre, lies inside the other's copper on a
shared layer): islands with no pad, dead-end stubs, duplicate copies of a route, duplicate vias. Only trial copper (not
in BASE) goes. Fire-class nets lose only islands and copper that other copper of the net fully covers. Nets with zones
and the plane nets are left alone. Then a via joined on one layer only is swapped for a track between the ends it joined.
python3 cleanup2.py IN OUT BASE ADJ.json [NET,NET]   (ADJ from kadj.py on a KiCad 9 copy of IN: KiCad's own direct connections)"""
import sys, re, math, collections, uuid
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from isl import load, pads_at, netclass, OX, OY
import json
IN, OUT, BASE, ADJ = sys.argv[1:5]; ONLY = set(sys.argv[5].split(',')) if len(sys.argv) > 5 else None
KA = json.load(open(ADJ))
s, P = load(IN)
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open(BASE).read(), re.S)}
ZN = set(re.findall(r'\n\t\(zone\n\t\t\(net "([^"]*)"\)', s)) | {'GND', 'FLIGHT_3V3'}
FIRE = ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL', 'SRC_6A', 'LOGIC_FEED')
RX = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)
CU = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
items = collections.defaultdict(list)          # net -> dicts
for m in RX.finditer(s):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    if m.group(1) == 'via':
        items[n].append(dict(id=re.search(r'\(uuid "([^"]+)"\)', b).group(1), k='via', t=m.group(0), anc=[pts[0]], g=Point(pts[0]).buffer(w / 2, 24), lay=set(CU), w=w, base=m.group(0) in base))
    else:
        l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
        g = LineString(pts).buffer(w / 2, 12) if math.dist(*pts) > 1e-6 else Point(pts[0]).buffer(w / 2, 12)
        items[n].append(dict(id=re.search(r'\(uuid "([^"]+)"\)', b).group(1), k='seg', t=m.group(0), anc=pts, g=g, lay={l}, w=w, base=m.group(0) in base, ln=math.dist(*pts)))
pads = collections.defaultdict(list)
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net']:
            pads[pd['net']].append(dict(id=f'{r}.{pd["name"]}', k='pad', t=f'{r}.{pd["name"]}', anc=[pd['g'].centroid.coords[0]], g=pd['g'],
                                        lay=set(CU) if pd['typ'] == 'thru_hole' else {'F.Cu'}, base=True))
def inside(q, it, r=0.0): return it['g'].buffer(1e-4).contains(Point(q)) if r <= 0 else it['g'].intersects(Point(q).buffer(max(r - 0.002, 0.0), 12))
def adj_of(nodes):
    ix = {nd['id']: i for i, nd in enumerate(nodes)}; A = collections.defaultdict(set)
    for i, nd in enumerate(nodes):
        for x in KA.get(nd['id'], {}).get('nb', []):
            j = ix.get(x)
            if j is not None and j != i: A[i].add(j); A[j].add(i)
    return A
def adj_geo(nodes):
    A = collections.defaultdict(set)
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[i]['lay'] & nodes[j]['lay'] and nodes[i]['g'].distance(nodes[j]['g']) < 1e-3: A[i].add(j); A[j].add(i)
    return A
def partition(nodes, A, gone):
    seen = {}; comps = []
    for i in range(len(nodes)):
        if i in gone or i in seen: continue
        st = [i]; seen[i] = len(comps); c = [i]
        while st:
            u = st.pop()
            for v in A[u]:
                if v not in gone and v not in seen: seen[v] = len(comps); st.append(v); c.append(v)
        comps.append(c)
    return frozenset(frozenset(nodes[i]['t'] for i in c if nodes[i]['k'] == 'pad') for c in comps if any(nodes[i]['k'] == 'pad' for i in c)), comps
drop = []; adds = []; report = collections.Counter(); vfix = 0
nets = [n for n in items if n not in ZN and (ONLY is None or n in ONLY)]
for n in nets:
    nodes = items[n] + pads[n]
    if not pads[n]: continue
    A = adj_of(nodes); P0, comps = partition(nodes, A, set()); AG = adj_geo(nodes); G0 = partition(nodes, AG, set())[0]
    gone = set()
    # islands: components with no pad
    gcomps = partition(nodes, AG, set())[1]
    for c in gcomps:
        if not any(nodes[i]['k'] == 'pad' for i in c):
            for i in c:
                if not nodes[i]['base']: gone.add(i); report['island'] += 1
    fire = netclass(n) in FIRE
    # coverage of each trial item by the rest of the net's copper on its layers
    def cover(i):
        it = nodes[i]
        oth = [nodes[j]['g'] for j in range(len(nodes)) if j != i and j not in gone and nodes[j]['lay'] & it['lay'] and nodes[j]['g'].distance(it['g']) < 0.01]
        if not oth: return 0.0
        return it['g'].intersection(unary_union(oth)).area / max(it['g'].area, 1e-9)
    cand = [i for i in range(len(nodes)) if i not in gone and not nodes[i]['base'] and nodes[i]['k'] != 'pad']
    # duplicate vias first, then by coverage, then short pieces first
    dupv = set()
    vs = [i for i in cand if nodes[i]['k'] == 'via']
    for a in vs:
        for b in vs:
            if a < b and math.dist(nodes[a]['anc'][0], nodes[b]['anc'][0]) < 0.6: dupv |= {a, b}
    cov = {i: cover(i) for i in cand}
    order = sorted(cand, key=lambda i: (i not in dupv, -round(cov[i], 2), nodes[i].get('ln', 0)))
    for i in order:
        if fire and cov[i] < 0.98: continue
        if cover(i) < 0.98 and fire: continue
        g2 = gone | {i}
        if partition(nodes, A, g2)[0] == P0 and partition(nodes, AG, g2)[0] == G0:
            gone = g2; report['dup via' if i in dupv and nodes[i]['k'] == 'via' else ('covered' if cov[i] >= 0.98 else 'spare')] += 1
    # vias joined on one layer only: swap for tracks between the ends they joined, if the pads stay joined the same way
    for i in range(len(nodes)):
        it = nodes[i]
        if i in gone or it['k'] != 'via' or it['base']: continue
        nb = [j for j in A[i] if j not in gone]
        lays = set().union(*[nodes[j]['lay'] for j in nb]) if nb else set()
        if len(lays) >= 2 or any(nodes[j]['k'] == 'pad' and len(nodes[j]['lay']) > 1 for j in nb): continue
        segs = [j for j in nb if nodes[j]['k'] == 'seg']
        if not segs: continue
        c0 = it['anc'][0]; ends = [(min(nodes[j]['anc'], key=lambda q: math.dist(q, c0)), nodes[j]['w'], j) for j in segs]
        tmpl = nodes[segs[0]]['t']; new = []
        for (e, w, j) in ends[1:]:
            if math.dist(e, ends[0][0]) > 1e-4 and j not in A[ends[0][2]]:
                t = re.sub(r'\(start [\d.\-]+ [\d.\-]+\)', f'(start {ends[0][0][0] + OX:.4f} {ends[0][0][1] + OY:.4f})', tmpl, count=1)
                t = re.sub(r'\(end [\d.\-]+ [\d.\-]+\)', f'(end {e[0] + OX:.4f} {e[1] + OY:.4f})', t, count=1)
                t = re.sub(r'\(width [\d.]+\)', f'(width {min(w, ends[0][1])})', t)
                t = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{uuid.uuid4()}")', t)
                g = LineString([ends[0][0], e]).buffer(min(w, ends[0][1]) / 2, 12)
                new.append(dict(id=str(uuid.uuid4()), k='seg', t=t, anc=[ends[0][0], e], g=g, lay=set(nodes[segs[0]]['lay']), w=min(w, ends[0][1]), base=False, ln=math.dist(ends[0][0], e)))
        nodes2 = [nodes[j] for j in range(len(nodes)) if j not in gone and j != i] + new
        if partition(nodes2, adj_of(nodes2), set())[0] == P0:
            gone.add(i); vfix += 1; adds += [x['t'] for x in new]
            nodes += new; A = adj_of(nodes)
        else: report['one-layer via kept'] += 1
    drop += [nodes[i]['t'] for i in gone if nodes[i]['k'] != 'pad' and nodes[i]['t'] not in adds]
for t in drop: s = s.replace(t, '', 1)
k = s.rstrip().rfind(')'); s = s[:k] + ''.join(adds) + '\n' + s[k:]
open(OUT, 'w').write(s)
print(f'nets {len(nets)}: removed {len(drop)} items ({dict(report)}), one-layer vias swapped {vfix}, tracks added {len(adds)}')
