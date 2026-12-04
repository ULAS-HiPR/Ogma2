"""List copper near a box: python3 near.py BOARD x0 y0 x1 y1"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import box, Point, LineString
from isl import OX, OY, load, pads_at
B = sys.argv[1]; bx = box(*map(float, sys.argv[2:6]))
s, P = load(B)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(round(float(x) - OX, 2), round(float(y) - OY, 2)) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    g = (Point(pts[0]) if m.group(1) == 'via' else LineString(pts)).buffer(w / 2)
    if g.intersects(bx):
        l = re.search(r'\(layer "([^"]+)"\)', b)
        print(f"{m.group(1):7s} {(l.group(1) if l else 'all'):7s} {w:4.2f} {n:22s} {pts}")
for r, p in P.items():
    for pd in pads_at(p, p.x, p.y, p.rot):
        if pd['g'].intersects(bx): print('pad    ', r, pd['name'], pd['net'], [round(v, 2) for v in pd['g'].bounds])
