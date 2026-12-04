"""A routed window, one panel per signal layer (L1, L3, L6): pads, part outlines and refs, copper on that layer.
Copper not in BASE is drawn strong (L1 red, L3 blue, L6 green), older copper pale; vias black rings (new) or grey.
python3 rview.py BOARD BASE OUT.png X0 Y0 X1 Y1 [TITLE]"""
import sys, re; sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from shapely.geometry import box
from isl import load, pads_at, crt_at, OX, OY
B, BASE, OUT = sys.argv[1:4]; X0, Y0, X1, Y1 = map(float, sys.argv[4:8]); TITLE = sys.argv[8] if len(sys.argv) > 8 else ''
def blocks(t): return {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', t, re.S)}
s, P = load(B); old = blocks(open(BASE).read())
segs, vias = [], []
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); new = m.group(0) not in old
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via': vias.append((pts[0], float(re.search(r'\(size ([\d.]+)', b).group(1)), new))
    else: segs.append((pts, float(re.search(r'\(width ([\d.]+)', b).group(1)), re.search(r'\(layer "([^"]+)"\)', b).group(1), new))
COL = {'F.Cu': '#d62728', 'In2.Cu': '#1f5fd6', 'In3.Cu': '#9c27b0', 'B.Cu': '#1a9e3a'}
W = box(X0, Y0, X1, Y1); asp = (Y1 - Y0) / (X1 - X0)
if asp < 0.55: fig, axs = plt.subplots(4, 1, figsize=(16, 4 * 16 * asp + 1.4)); pw = 16
else: fig, axs = plt.subplots(1, 4, figsize=(22, 5.5 * asp + 0.8)); pw = 5.5
sc = pw / (X1 - X0) * 72
for ax, (ln, name) in zip(axs, [('F.Cu', 'L1 top'), ('In2.Cu', 'L3 inner'), ('In3.Cu', 'L4 inner'), ('B.Cu', 'L6 bottom')]):
    ax.add_patch(MP([(0, 0), (60, 0), (60, 126.95), (0, 126.95)], closed=True, fc='#fafaf7', ec='k', lw=1))
    for r, p in P.items():
        if p.span is None: continue
        g = crt_at(p, p.x, p.y, p.rot)
        if not g.intersects(W): continue
        ax.add_patch(MP(list(g.exterior.coords), closed=True, fill=False, ec='#bbb', lw=0.4))
        if ln == 'F.Cu': ax.text(*g.centroid.coords[0], r, fontsize=4, ha='center', va='center', color='#777')
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['typ'] == 'smd' and ln != 'F.Cu': continue
            gg = pd['g']
            for q in ([gg] if gg.geom_type == 'Polygon' else gg.geoms):
                ax.add_patch(MP(list(q.exterior.coords), closed=True, fc='#e8d9a8', ec='#a08a50', lw=0.3))
    for pts, w, l, new in segs:
        if l != ln: continue
        ax.plot([p[0] for p in pts], [p[1] for p in pts], color=COL[l], alpha=0.95 if new else 0.25, lw=max(0.4, w * sc), solid_capstyle='round')
    for p, d, new in vias:
        ax.add_patch(Circle(p, d / 2, fc='white' if new else '#ddd', ec='k' if new else '#999', lw=0.6 if new else 0.3))
    ax.set_xlim(X0, X1); ax.set_ylim(Y1, Y0); ax.set_aspect('equal'); ax.set_title(f'{name}', fontsize=9, loc='left'); ax.tick_params(labelsize=6)
fig.suptitle(TITLE, fontsize=10, x=0.01, ha='left')
fig.tight_layout(); fig.savefig(OUT, dpi=110); plt.close(fig)
