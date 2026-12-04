"""One panel, all signal layers overlaid: every track pale, the named nets strong (L1 red, L3 blue, L6 green, vias black),
pads and part outlines with refs.  python3 hl.py BOARD OUT.png X0 Y0 X1 Y1 NET,NET [TITLE]"""
import sys, re; sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from shapely.geometry import box
from isl import load, pads_at, crt_at, OX, OY
B, OUT = sys.argv[1:3]; X0, Y0, X1, Y1 = map(float, sys.argv[3:7]); NETS = set(sys.argv[7].split(',')); TITLE = sys.argv[8] if len(sys.argv) > 8 else ''
s, P = load(B)
COL = {'F.Cu': '#d62728', 'In2.Cu': '#1f5fd6', 'In3.Cu': '#9c27b0', 'B.Cu': '#1a9e3a'}
W = box(X0, Y0, X1, Y1); asp = (Y1 - Y0) / (X1 - X0)
fig, ax = plt.subplots(figsize=(14, 14 * asp + 0.6)); sc = 14 / (X1 - X0) * 72
for r, p in P.items():
    if p.span is None: continue
    g = crt_at(p, p.x, p.y, p.rot)
    if not g.intersects(W): continue
    ax.add_patch(MP(list(g.exterior.coords), closed=True, fill=False, ec='#ccc', lw=0.4))
    ax.text(*g.centroid.coords[0], r, fontsize=5, ha='center', va='center', color='#999')
    for pd in pads_at(p, p.x, p.y, p.rot):
        gg = pd['g']; hot = pd['net'] in NETS
        for q in ([gg] if gg.geom_type == 'Polygon' else gg.geoms):
            ax.add_patch(MP(list(q.exterior.coords), closed=True, fc='#f2c14e' if hot else '#eee3c0', ec='#a08a50', lw=0.3))
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1); hot = n in NETS
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via':
        d = float(re.search(r'\(size ([\d.]+)', b).group(1))
        ax.add_patch(Circle(pts[0], d / 2, fc='white', ec='k' if hot else '#bbb', lw=0.8 if hot else 0.3, zorder=5 if hot else 2))
    else:
        l = re.search(r'\(layer "([^"]+)"\)', b).group(1); w = float(re.search(r'\(width ([\d.]+)', b).group(1))
        if l not in COL: continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=COL[l], alpha=(0.95 if hot else (0.55 if l=='F.Cu' else 0.08)), lw=max(0.5, w * sc), solid_capstyle='round', zorder=4 if hot else 1)
ax.set_xlim(X0, X1); ax.set_ylim(Y1, Y0); ax.set_aspect('equal'); ax.set_title(TITLE, fontsize=10, loc='left'); ax.tick_params(labelsize=7)
fig.tight_layout(); fig.savefig(OUT, dpi=110); plt.close(fig)
