"""F.Cu tracks and vias inside the board's track/via keep-out rule areas.  python3 kochk2.py BOARD"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import LineString, Point
from groute import GR
from isl import OX, OY
gr = GR(sys.argv[1]); s = gr.s; n = 0
names = re.findall(r'\n\t\(zone\n.*?\(name "([^"]+)"\).*?\(tracks not_allowed\)', s, re.S)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    if m.group(1) == 'segment' and '(layer "F.Cu")' not in b: continue
    g = (Point(pts[0]) if m.group(1) == 'via' else LineString(pts)).buffer(w / 2)
    for k, (l, pg, ok) in enumerate(gr.keepouts):
        if g.intersects(pg) and g.intersection(pg).area > 1e-4:
            n += 1; print(names[k][:5] if k < len(names) else k, m.group(1), re.search(r'\(net "([^"]*)"\)', b).group(1), [tuple(round(v, 2) for v in q) for q in pts], round(g.intersection(pg).area, 3))
print('in keep-outs:', n)
