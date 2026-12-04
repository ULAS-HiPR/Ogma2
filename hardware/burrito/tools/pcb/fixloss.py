"""Keep the net-gain invariant after a trial pass: every net joined in IN but open in TRIAL is put back to its IN copper.
Any net whose TRIAL copper clashes with that is put back to its IN state too (cascading); plane-net (GND, FLIGHT_3V3)
items that clash are dropped one by one.  Parts must sit where they sat in IN.
python3 fixloss.py IN TRIAL OUT"""
import sys, re, collections
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
import rats
from groute import GR, clr, LAYERS
from isl import netclass, OX, OY
IN, TR, OUT = sys.argv[1:4]
PL = {'GND', 'FLIGHT_3V3'}
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
RX = re.compile(r'\n\t\((segment|via)\n(.*?)\n\t\)', re.S)
def items(t):
    out = []
    for m in RX.finditer(t):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        if m.group(1) == 'via':
            g = Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2, 16); l = None
        else:
            ln = re.search(r'\(layer "([^"]+)"\)', b).group(1)
            if ln not in LAYERS: continue
            l = LAYERS.index(ln); g = LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)', b).group(1)) / 2, 8)
        out.append((m.group(0), n, l, g))
    return out
def ncl(path):
    return {n: len(cl) for n, cl in rats.clusters(path)[4].items() if n not in PL}
cin, ctr = ncl(IN), ncl(TR)
oin = {n for n, k in cin.items() if k > 1}; otr = {n for n, k in ctr.items() if k > 1}
lost = sorted(n for n in ctr if ctr[n] > cin.get(n, 1))
print('lost in trial:', ','.join(lost) or '-', '| newly joined:', ','.join(sorted(oin - otr)) or '-')
sin, st = open(IN).read(), open(TR).read()
inb = collections.defaultdict(list)
for t, n, l, g in items(sin): inb[n].append(t)
S = set(lost); dropped = []
gr0 = GR(TR); fine = gr0.fine
for it in range(40):
    t = st
    for t_, n, l, g in items(st):
        if n in S: t = t.replace(t_, '', 1)
    for t_ in dropped: t = t.replace(t_, '', 1)
    k = t.rstrip().rfind(')'); add = [b for n in S for b in inb[n]]
    t = t[:k] + ''.join(add) + '\n' + t[k:]
    its = items(t); T = STRtree([g for _, _, _, g in its])
    addset = set(add); grow = set(); drops = set()
    for i, (t_, n, l, g) in enumerate(its):
        if t_ not in addset: continue
        fire = netclass(n) in ('FIRE', 'FIRE_LOGIC')
        for j in T.query(g.buffer(0.6)):
            t2, n2, l2, g2 = its[j]
            if n2 == n or n2 in S or not (l is None or l2 is None or l == l2): continue
            c = clr(n, n2)
            if c == 0.5:
                f2 = netclass(n2) in ('FIRE', 'FIRE_LOGIC')
                if (fire and g.intersects(fine)) or (f2 and g2.intersects(fine)): c = 0.2
            if g.distance(g2) < c - 0.003:
                if n2 in PL: drops.add(t2)
                else: grow.add(n2)
    if not grow and not drops: break
    print(f'  round {it}: put back {sorted(grow)}; drop {len(drops)} plane items')
    S |= grow; dropped += list(drops)
open(OUT, 'w').write(t)
print('nets put back to IN state:', ','.join(sorted(S)) or '-')
cout = ncl(OUT); oo = {n for n, k in cout.items() if k > 1}
gap = lambda c: sum(k - 1 for k in c.values())
print(f'open nets: IN {len(oin)}  TRIAL {len(otr)}  OUT {len(oo)};  gaps IN {gap(cin)} TRIAL {gap(ctr)} OUT {gap(cout)}')
print(f'worse than IN: {sorted(n for n in cout if cout[n] > cin.get(n, 1)) or "-"};  joined since IN: {sorted(oin - oo)}')
