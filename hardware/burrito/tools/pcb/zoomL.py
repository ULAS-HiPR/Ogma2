"""Zoomed F.Cu view with pad and track labels.  python3 zoom.py BOARD OUT.png x0 y0 x1 y1 [title]"""
import sys, re; sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point, box
from isl import load, pads_at, OX, OY
B, O = sys.argv[1], sys.argv[2]; x0, y0, x1, y1 = map(float, sys.argv[3:7]); T = sys.argv[7] if len(sys.argv) > 7 else ''
import os; FOC = os.environ.get('FOC', 'F.Cu')
s, P = load(B); W = box(x0, y0, x1, y1)
fig, ax = plt.subplots(figsize=(12, 12 * (y1 - y0) / (x1 - x0)))
col = {'F.Cu': '#d33', 'In2.Cu': '#36c', 'In3.Cu': '#a3c', 'B.Cu': '#2a2'}
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    if m.group(1) == 'via':
        if not W.contains(Point(pts[0])): continue
        ax.add_patch(plt.Circle(pts[0], w / 2, color='#888', alpha=0.7)); ax.text(*pts[0], n[:10], fontsize=5, ha='center', va='center')
    else:
        l = re.search(r'\(layer "([^"]+)"\)', b).group(1); g = LineString(pts)
        if not g.intersects(W): continue
        poly = g.buffer(w / 2)
        ax.fill(*poly.exterior.xy, color=col.get(l, 'k'), alpha=0.75 if l == FOC else 0.08, lw=0)
        if l == FOC and g.length > 0.3: c = g.interpolate(0.5, normalized=True); ax.text(c.x, c.y, n[:12], fontsize=5, color='k')
for r, p in P.items():
    for d in pads_at(p, p.x, p.y, p.rot):
        g = d['g']
        if not g.intersects(W): continue
        ax.fill(*g.exterior.xy, color='#e8b84a' if d['net'] != 'GND' else '#6c6', alpha=0.9 if FOC == 'F.Cu' else 0.15, lw=0.3, ec='k')
        c = g.centroid; ax.text(c.x, c.y, f"{r}.{d['name']}\n{(d['net'] or 'nc')[:10]}", fontsize=4.5, ha='center', va='center')
ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.grid(alpha=0.3); ax.set_title(T)
ax.set_xticks([round(x0 + 0.5 * i, 1) for i in range(int((x1 - x0) / 0.5) + 1)]); ax.tick_params(labelsize=5)
ax.set_yticks([round(y0 + 0.5 * i, 1) for i in range(int((y1 - y0) / 0.5) + 1)])
fig.tight_layout(); fig.savefig(O, dpi=110)
