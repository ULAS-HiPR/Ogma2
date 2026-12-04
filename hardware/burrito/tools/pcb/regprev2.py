"""Region preview: courtyards coloured by island, pads, holes, tracks, vias, silk texts.  python3 regprev.py BOARD OUT Y0 Y1 [X0 X1]"""
import sys, re
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
from isl import load, pads_at, crt_at, OX, OY
from islmap import islands
import silkaudit
def poly(ax, g, **kw):
    for gg in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])):
        if gg.geom_type == 'Polygon': ax.add_patch(MP(list(gg.exterior.coords), closed=True, **kw))
def draw(path, out, y0, y1, x0=-1, x1=61, aft=126.95, texts=True):
    s, P = load(path); t = open(path).read()
    I = islands(); own = {r: n for n, rs in I.items() for r in rs}
    cols = plt.cm.tab20.colors; names = sorted(I); ci = {n: cols[i % 20] for i, n in enumerate(names)}
    sc = 16 / (x1 - x0)
    fig, ax = plt.subplots(figsize=(16, (y1 - y0) * sc))
    ax.add_patch(MP([(0, 0), (60, 0), (60, aft), (0, aft)], closed=True, fc='#f4f4f0', ec='k', lw=1))
    LC = {'F.Cu': '#d09030', 'In2.Cu': '#2a7fff', 'B.Cu': '#c0306a'}
    for m in re.finditer(r'\(segment\s*\(start ([\d.\-]+) ([\d.\-]+)\)\s*\(end ([\d.\-]+) ([\d.\-]+)\)\s*\(width ([\d.]+)\)\s*\(layer "([^"]+)"\)', t):
        a, b, c, d, w = [float(v) for v in m.groups()[:5]]
        if m.group(6) not in LC: continue
        ax.plot([a - OX, c - OX], [b - OY, d - OY], color=LC[m.group(6)], lw=w * sc * 72, solid_capstyle='round', alpha=0.6)
    for m in re.finditer(r'\(via\s*\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', t):
        ax.add_patch(Circle((float(m.group(1)) - OX, float(m.group(2)) - OY), float(m.group(3)) / 2, fc='#3a6', ec='none'))
    for r, p in P.items():
        if p.span is None: continue
        g = crt_at(p, p.x, p.y, p.rot)
        if g.bounds[3] < y0 - 2 or g.bounds[1] > y1 + 2: continue
        c = ci.get(own.get(r), (0.6, 0.6, 0.6))
        poly(ax, g, fc=(*c[:3], 0.25), ec=c, lw=0.6)
        for pd in pads_at(p, p.x, p.y, p.rot): poly(ax, pd['g'], fc='#b8860b', ec='none')
        b = g.bounds
        ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, r, fontsize=max(3, 4.5 * sc), ha='center', va='center', color='#222', clip_on=True)
    if texts:
        T, G, bad = silkaudit.audit(s, P, aft, quiet=True)
        for r, g in G.items(): poly(ax, g, fc='#555', ec='none')
        for it in T:
            col = '#d00' if it['probs'] else '#0a0'
            poly(ax, it['g'], fill=False, ec=col, lw=0.8)
            ax.text(it['x'], it['y'], it['text'].replace('\\n', '|'), rotation=it['ang'], ha='center', va='center', color=col, fontsize=it['h'] * sc * 72 * 0.9 / 2.54 / 1.4, clip_on=True)
    for n in names:
        rs = [r for r in I[n] if r in P]
        if not rs: continue
        b = [crt_at(P[r], P[r].x, P[r].y, P[r].rot).bounds for r in rs]
        cy = min(v[1] for v in b)
        if y0 <= cy <= y1: ax.text(min(v[0] for v in b), cy - 0.2, n, fontsize=max(4, 6 * sc), color=ci[n], weight='bold', clip_on=True)
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.grid(lw=0.2, alpha=0.5)
    ax.set_xticks(range(int(x0), int(x1) + 1, 5)); ax.set_yticks(range(int(y0), int(y1) + 1, 5))
    fig.savefig(out, dpi=160, bbox_inches='tight'); plt.close(fig)
if __name__ == '__main__':
    a = sys.argv; draw(a[1], a[2], float(a[3]), float(a[4]), *(float(v) for v in a[5:7]))
