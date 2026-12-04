"""Fire copper by layer: one panel per routed layer (L1, L3, L6), tracks coloured by channel (HIGH dark, LOW light,
ENERGY grey), pads outlined, vias as dots.  python3 fireview.py BOARD OUT.png [Y1] [X0 X1]"""
import sys, re; sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from isl import load, pads_at, crt_at, OX, OY
B, OUT = sys.argv[1], sys.argv[2]
Y1 = float(sys.argv[3]) if len(sys.argv) > 3 else 19; X0, X1 = (float(sys.argv[4]), float(sys.argv[5])) if len(sys.argv) > 5 else (0, 60)
s, P = load(B)
COL = {'OUTPUT1_HIGH': '#1b7f3a', 'OUTPUT1_LOW': '#7fd18f', 'OUTPUT2_HIGH': '#1f4fd1', 'OUTPUT2_LOW': '#8fb2ff',
       'OUTPUT3_HIGH': '#c0262d', 'OUTPUT3_LOW': '#f29a9e', 'GND': '#444'}
def col(n): return COL.get(n, '#999' if 'ENERGY' in n else '#d9b26b')
LAY = [('F.Cu', 'L1 (top)'), ('In2.Cu', 'L3 (inner, between GND planes)'), ('B.Cu', 'L6 (bottom)')]
fig, axs = plt.subplots(3, 1, figsize=(16, 3 * 16 * Y1 / (X1 - X0) + 1.2))
segs = []
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S):
    b = m.group(1); a = [float(v) for v in re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b).groups()]; e = [float(v) for v in re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b).groups()]
    segs.append((a[0] - OX, a[1] - OY, e[0] - OX, e[1] - OY, float(re.search(r'\(width ([\d.]+)\)', b).group(1)), re.search(r'\(layer "([^"]+)"\)', b).group(1), re.search(r'\(net "([^"]*)"\)', b).group(1)))
vias = []
for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S):
    b = m.group(1); a = [float(v) for v in re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b).groups()]
    vias.append((a[0] - OX, a[1] - OY, float(re.search(r'\(size ([\d.]+)\)', b).group(1)), re.search(r'\(net "([^"]*)"\)', b).group(1)))
sc = 16 / (X1 - X0)
for ax, (ln, title) in zip(axs, LAY):
    ax.add_patch(MP([(0, 0), (60, 0), (60, 126.95), (0, 126.95)], closed=True, fc='#f6f6f2', ec='k', lw=1))
    for r, p in P.items():
        if p.span is None or not (-3 <= p.x <= 63 and -3 <= p.y <= Y1 + 4): continue
        g = crt_at(p, p.x, p.y, p.rot)
        ax.add_patch(MP(list(g.exterior.coords), closed=True, fill=False, ec='#ccc', lw=0.4))
        if ln == 'F.Cu': ax.text(*g.centroid.coords[0], r, fontsize=4.5, ha='center', va='center', color='#888')
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['typ'] != 'thru_hole' and ln != 'F.Cu' and pd['typ'] != 'np_thru_hole': continue
            gg = pd['g']; c = col(pd['net'] or '')
            for q in ([gg] if gg.geom_type == 'Polygon' else gg.geoms):
                ax.add_patch(MP(list(q.exterior.coords), closed=True, fc=c if pd['net'] and (pd['net'].startswith('OUTPUT') or 'ENERGY' in pd['net']) else '#e3d3a8', ec='#8a7a50', lw=0.3, alpha=0.9))
    for x0, y0, x1, y1, w, l, n in segs:
        if l != ln: continue
        ax.plot([x0, x1], [y0, y1], color=col(n), lw=w * sc * 72 * 0.98, solid_capstyle='round', alpha=0.85)
    for x, y, d, n in vias:
        ax.add_patch(Circle((x, y), d / 2, fc=col(n) if n != 'GND' else '#2a2', ec='k', lw=0.3))
    ax.set_xlim(X0, X1); ax.set_ylim(Y1, 0); ax.set_aspect('equal'); ax.set_title(title, fontsize=9, loc='left')
    ax.tick_params(labelsize=6)
from matplotlib.lines import Line2D
axs[0].legend(handles=[Line2D([], [], color=c, lw=4, label=k) for k, c in COL.items() if k != 'GND'] + [Line2D([], [], color='#999', lw=4, label='PYROx_ENERGY')], fontsize=6, ncol=7, loc='lower left', bbox_to_anchor=(0, 1.08))
fig.tight_layout(); fig.savefig(OUT, dpi=130); plt.close(fig)
