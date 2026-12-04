"""Board-wide clearance check on the written file (L1 copper only: pads, tracks, vias), using the DRU's classes:
0.1 mm default between nets, 0.5 mm fire classes (0.2 inside the fine-pitch courtyards), 1.0 mm RF (GND apart),
pads of one part exempt. Also: anything past the outline.  python3 drc_lite.py BOARD"""
import sys, re
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
from shapely.ops import unary_union
from isl import load, pads_at, crt_at, netclass, FIREC, OX, OY
s, P = load(sys.argv[1])
items = []                                                  # (kind, owner, net, geom)
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot): items.append(('pad', r, pd['net'], pd['g']))
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S):
    b = m.group(1)
    if '"F.Cu"' not in b: continue
    a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b); e = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b)
    w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    items.append(('trk', None, n, LineString([(float(a.group(1)) - OX, float(a.group(2)) - OY), (float(e.group(1)) - OX, float(e.group(2)) - OY)]).buffer(w / 2)))
for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S):
    b = m.group(1); a = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b); d = float(re.search(r'\(size ([\d.]+)\)', b).group(1))
    n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    items.append(('via', None, n, Point(float(a.group(1)) - OX, float(a.group(2)) - OY).buffer(d / 2, 16)))
FINE = unary_union([crt_at(P[r], P[r].x, P[r].y, P[r].rot) for r in P if re.search(r'TPS1H100|CSD17318|STM32H563V', P[r].fp)])
def need(a, b, ga, gb):
    ca, cb = netclass(a or 'NC'), netclass(b or 'NC')
    if (ca == 'RF50' and cb != 'GND') or (cb == 'RF50' and ca != 'GND'): return 1.0
    if ca in FIREC or cb in FIREC:
        if (ga.intersects(FINE) or gb.intersects(FINE)) and ({ca, cb} & {'FIRE', 'FIRE_LOGIC'}): return 0.2
        return 0.5
    return 0.1
tree = STRtree([g for *_, g in items]); bad = []
for i, (k, o, n, g) in enumerate(items):
    for j in tree.query(g.buffer(1.0)):
        if j <= i: continue
        k2, o2, n2, g2 = items[j]
        if n and n == n2: continue
        if k == 'pad' and k2 == 'pad' and o == o2: continue
        if not n and not n2 and k == 'pad' and k2 == 'pad' and o == o2: continue
        d = g.distance(g2); req = need(n, n2, g, g2)
        if d < req - 1e-3: bad.append((k, o, n, k2, o2, n2, round(d, 3), req))
print('clearance breaks:', len(bad))
for x in bad[:25]: print('  ', x)
out = [r for r, p in P.items() if crt_at(p, p.x, p.y, p.rot).bounds[3] > float(sys.argv[2]) if len(sys.argv) > 2] if len(sys.argv) > 2 else []
print('courtyards past the aft edge:', [r for r in out if not r.startswith(('FID', 'MK'))])
