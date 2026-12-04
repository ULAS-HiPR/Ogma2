"""Put back an older routing of some nets where it still fits: for each net, drop its trial copper in IN, add its
copper from OLD, check every added item against all other copper and pads by the DRU (fine rule, NPTH, washers, edge);
keep it if clean.  python3 restore.py IN OLD OUT NET,NET"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from groute import GR, clr, LAYERS
from isl import netclass, OX, OY
IN, OLD, OUT, NETS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
s = open(IN).read(); so = open(OLD).read()
def blocks(t, n): return [m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', t, re.S) if f'(net "{n}")' in m.group(0)]
def geom(b):
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if '(via' in b[:8]: return None, Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2, 16)
    l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
    return (LAYERS.index(l) if l in LAYERS else -1), LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)', b).group(1)) / 2, 8)
for n in NETS:
    cur = [b for b in blocks(s, n) if b not in base]; old = [b for b in blocks(so, n) if b not in base]
    t = s
    for b in cur: t = t.replace(b, '', 1)
    tmp = OUT + '.chk.kicad_pcb'; open(tmp, 'w').write(t)
    gr = GR(tmp); bad = []
    fire = netclass(n) in ('FIRE', 'FIRE_LOGIC')
    for b in old:
        if b in t: continue
        lay, g = geom(b)
        for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
            if n2 == n or not (lay is None or l2 is None or l2 == lay): continue
            c = clr(n, n2)
            if c == 0.5:
                f2 = netclass(n2) in ('FIRE', 'FIRE_LOGIC')
                if (fire and g.intersects(gr.fine)) or (f2 and g2.intersects(gr.fine)): c = 0.2
            if g.distance(g2) < c - 0.003: bad.append((n2, round(g.distance(g2), 3))); break
        if lay in (0, 2) and n != 'GND' and any(g.intersects(h) for h in gr.washers): bad.append(('washer',))
        if not box(0, 0, 60, 126.95).buffer(-0.4).contains(g): bad.append(('edge',))
    if bad: print(f'{n:22s} kept as is: old route clashes with {bad[:3]}')
    else:
        k = t.rstrip().rfind(')'); s = t[:k] + ''.join(b for b in old if b not in t) + '\n' + t[k:]
        print(f'{n:22s} old route put back ({len(old)} items)')
open(OUT, 'w').write(s)
