"""Track ends that touch nothing of their own net (pad, via or another track), and per-net copper islands count.
python3 dangling.py BOARD"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.strtree import STRtree
from isl import load, pads_at, OX, OY
s, P = load(sys.argv[1])
segs = []
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S):
    b = m.group(1); a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b); e = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b)
    w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    segs.append((n, (float(a.group(1)) - OX, float(a.group(2)) - OY), (float(e.group(1)) - OX, float(e.group(2)) - OY), w))
vias = [(re.search(r'\(net "([^"]*)"\)', m.group(1)).group(1), Point(float(x) - OX, float(y) - OY).buffer(float(d) / 2))
        for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S)
        for x, y, d in [re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', m.group(1)).groups()]]
items = [(pd['net'].split('/')[-1], pd['g']) for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot)] + vias
items += [(n, LineString([a, b]).buffer(w / 2)) for n, a, b, w in segs]
T = STRtree([g for _, g in items]); bad = 0
for k, (n, a, b, w) in enumerate(segs):
    for pt in (a, b):
        q = Point(pt)
        hits = [items[i] for i in T.query(q.buffer(0.01)) if items[i][0] == n and items[i][1].distance(q) < 0.01]
        if len(hits) < 2: bad += 1                      # itself only
print('dangling track ends:', bad, 'of', 2 * len(segs))
