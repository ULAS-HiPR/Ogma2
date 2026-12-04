"""Odd joins in the trial copper, per net: a track end landing mid-way along another track of the net (a T off the
middle), a branch point off any pad or via, and a width change off any pad.  python3 junctions.py BOARD [N]"""
import sys, re, collections
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
B = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 60
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
s, P = load(B)
pads = collections.defaultdict(list)
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net']: pads[pd['net']].append(pd['g'])
segs = collections.defaultdict(list); vias = collections.defaultdict(list)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via': vias[n].append(Point(pts[0]).buffer(0.3))
    else: segs[n].append((tuple(round(v, 3) for v in pts[0]), tuple(round(v, 3) for v in pts[1]), float(re.search(r'\(width ([\d.]+)', b).group(1)), re.search(r'\(layer "([^"]+)"\)', b).group(1), m.group(0) not in base))
rows = []
for n, ss in segs.items():
    if n in ('GND',): continue
    if not any(x[4] for x in ss): continue
    anchors = pads[n] + vias[n]
    def at_anchor(q): return any(a.distance(Point(q)) < 0.05 for a in anchors)
    deg = collections.Counter(); wid = collections.defaultdict(set)
    for a, b, w, l, new in ss:
        deg[(l, a)] += 1; deg[(l, b)] += 1; wid[(l, a)].add(w); wid[(l, b)].add(w)
    tee = 0; br = 0; step = 0
    for (l, q), d in deg.items():
        if at_anchor(q): continue
        if d >= 3: br += 1
        if len(wid[(l, q)]) > 1: step += 1
        if d == 1:   # a free end: does it land mid-way along another segment of the net on this layer?
            for a, b, w, l2, new in ss:
                if l2 != l or q in (a, b): continue
                if LineString([a, b]).distance(Point(q)) < w / 2: tee += 1; break
    if tee or br or step: rows.append((tee + br + step, n, tee, br, step))
rows.sort(reverse=True)
print(f'{len(rows)} nets with odd joins; total {sum(r[0] for r in rows)}')
for t, n, tee, br, step in rows[:N]: print(f'  {n:24s} T-off-middle {tee}  branch-off-pad {br}  width-step-off-pad {step}')
print('NETS', ','.join(r[1] for r in rows))
