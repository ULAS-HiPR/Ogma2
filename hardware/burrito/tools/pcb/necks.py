"""Neck wide tracks down where they meet a smaller SMD pad: the last stretch into the pad takes the pad's width (at least
0.15 mm), so the step happens at the pad and not as a blob over it. Only trial copper (not in BASE) changes.
python3 necks.py IN OUT"""
import sys, re, math, uuid
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
from writer import fmt
IN, OUT = sys.argv[1], sys.argv[2]
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
s, P = load(IN)
pads = {}
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['net'] and pd['typ'] == 'smd':
            rr = pd['g'].minimum_rotated_rectangle; xs = list(rr.exterior.coords)
            pads.setdefault(pd['net'], []).append((pd['g'], min(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2])), max(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2]))))
n_done = 0; out = s
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S):
    if m.group(0) in base: continue
    b = m.group(1); n = re.search(r'\(net "([^"]*)"\)', b).group(1); w = float(re.search(r'\(width ([\d.]+)', b).group(1))
    l = re.search(r'\(layer "([^"]+)"\)', b).group(1)
    if l != 'F.Cu' or w <= 0.3: continue
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end) ([\d.\-]+) ([\d.\-]+)\)', b)]
    L = math.dist(*pts)
    if L < 0.2: continue
    for k in (0, 1):
        p = pts[k]; o = pts[1 - k]
        hit = [(g, mn, mx) for g, mn, mx in pads.get(n, []) if g.contains(Point(p))]
        if not hit: continue
        g, mn, mx = hit[0]
        if w <= mn * 1.2: continue
        w2 = max(0.15, math.floor(mn / 0.05) * 0.05)
        # neck: from the pad edge outward 0.4 mm, plus the part inside the pad
        inside = LineString([p, o]).intersection(g).length
        nl = min(L * 0.7, inside + 0.4)
        q = (p[0] + (o[0] - p[0]) * nl / L, p[1] + (o[1] - p[1]) * nl / L)
        u = lambda tag: uuid.uuid5(uuid.NAMESPACE_URL, f'neck/{tag}/{n}/{p}/{o}')
        seg = lambda a, c, ww, tag: f'\n\t(segment\n\t\t(start {fmt(a[0] + OX)} {fmt(a[1] + OY)})\n\t\t(end {fmt(c[0] + OX)} {fmt(c[1] + OY)})\n\t\t(width {fmt(ww)})\n\t\t(layer "{l}")\n\t\t(net "{n}")\n\t\t(uuid "{u(tag)}")\n\t)'
        out = out.replace(m.group(0), seg(o, q, w, 'wide') + seg(q, p, w2, 'neck'), 1)
        n_done += 1
        break
open(OUT, 'w').write(out)
print('necked', n_done)
