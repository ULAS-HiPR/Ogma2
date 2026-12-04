"""Check the copper a trial added (segments and vias not in BASE) against everything else on its layers, by the
Burrito DRU: fire class 0.5 mm to other nets (0.2 mm where fire copper touches a fine-pitch courtyard), RF 1 mm,
0.15 mm otherwise; NPTH holes 0.5 mm (conservative; JLC's hole rule is 0.2); 0.4 mm from the edge; L6 copper 4 mm
from mount-hole centres. Then connectivity of each fire net.  python3 fcheck.py BASE TRIAL"""
import sys, re, math; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from isl import load, pads_at, crt_at, netclass, OX, OY
BASE, TRIAL = sys.argv[1], sys.argv[2]
FIRE = {'FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'}
FINE = ['U201', 'U6304', 'U6404', 'U6504', 'Q6301', 'Q6401', 'Q6501']
LAYS = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']
def blocks(s): return {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', s, re.S)}
sb, (st, P) = open(BASE).read(), load(TRIAL)
new = blocks(st) - blocks(sb)
fine = unary_union([crt_at(P[r], P[r].x, P[r].y, P[r].rot) for r in FINE])
items = []   # (net, set(layers), geom, kind, label, is_new)
for r, p in P.items():
    if not (-2 <= p.x <= 62 and -2 <= p.y <= 130): continue
    for pd in pads_at(p, p.x, p.y, p.rot):
        L = set(LAYS) if pd['typ'] in ('thru_hole', 'np_thru_hole') else {'F.Cu'}
        items.append((pd['net'] or '', L, pd['g'], 'npth' if pd['typ'] == 'np_thru_hole' else 'pad', f'{r}.{pd["name"]}', False))
for b in blocks(st):
    n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if '(via' in b[:8]:
        d = float(re.search(r'\(size ([\d.]+)\)', b).group(1)); items.append((n, set(LAYS), Point(pts[0]).buffer(d / 2, 24), 'via', f'via {n} ({pts[0][0]:.2f},{pts[0][1]:.2f})', b in new))
    else:
        w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
        items.append((n, {l}, LineString(pts).buffer(w / 2, 24), 'trk', f'trk {n} {l} ({pts[0][0]:.2f},{pts[0][1]:.2f})-({pts[1][0]:.2f},{pts[1][1]:.2f}) w{w}', b in new))
def req(a, b):
    ca, cb = netclass(a[0] or 'NC'), netclass(b[0] or 'NC')
    if a[3] == 'npth' or b[3] == 'npth':
        return 0.5 if (ca in FIRE or cb in FIRE) else 0.2
    if ca in FIRE or cb in FIRE:
        if (ca in ('FIRE', 'FIRE_LOGIC') and a[2].intersects(fine)) or (cb in ('FIRE', 'FIRE_LOGIC') and b[2].intersects(fine)): return 0.2
        return 0.5
    if (ca == 'RF50' and cb != 'GND') or (cb == 'RF50' and ca != 'GND'): return 1.0
    from groute import clr as gclr
    return gclr(a[0] or 'NC', b[0] or 'NC')
tree = STRtree([it[2] for it in items])
bad = []; seen = set()
holes = [Point(p.x, p.y) for r, p in P.items() if re.fullmatch(r'H\d+', r)]
edge = box(0, 0, 60, 126.95).exterior
for ia, a in enumerate(items):
    if not a[5]: continue
    for ib in tree.query(a[2].buffer(1.0)):
        b = items[ib]
        if ib == ia or b[0] == a[0] and a[0] != '' or not (a[1] & b[1]): continue
        key = tuple(sorted((ia, ib)))
        if key in seen: continue
        seen.add(key); d = a[2].distance(b[2]); c = req(a, b)
        if d < c - 0.005: bad.append((round(d, 3), c, a[4], b[4]))
    if a[2].distance(edge) < 0.4 - 0.005: bad.append((round(a[2].distance(edge), 3), 0.4, a[4], 'board edge'))
    if 'B.Cu' in a[1]:
        for h in holes:
            if a[2].distance(h) < 4.0 - 0.005: bad.append((round(a[2].distance(h), 3), 4.0, a[4], f'mount hole washer ({h.x:.1f},{h.y:.1f})'))
print('new items', sum(1 for it in items if it[5]), ' clearance problems', len(bad))
for x in sorted(bad): print('  ', x)
# connectivity: fire nets in the band
nets = sorted({it[0] for it in items if it[0] and netclass(it[0]) == 'FIRE'})
for n in nets:
    its = [it for it in items if it[0] == n]
    par = list(range(len(its)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(its)):
        for j in range(i + 1, len(its)):
            if its[i][1] & its[j][1] and its[i][2].distance(its[j][2]) < 1e-3: par[f(i)] = f(j)
    comps = {}
    for i, it in enumerate(its): comps.setdefault(f(i), []).append(it[4])
    pads = [c for c in comps.values() if any(not x.startswith(('trk', 'via')) for x in c)]
    loose = [c for c in comps.values() if all(x.startswith(('trk', 'via')) for x in c)]
    print(f'{n:14s} {"joined" if len(pads) == 1 else "SPLIT into " + str(len(pads))}' + (f'  loose copper {len(loose)}' if loose else ''))
    if len(pads) > 1:
        for c in pads: print('     ', [x for x in c if not x.startswith(('trk', 'via'))])
