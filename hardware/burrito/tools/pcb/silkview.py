"""A top view as the fab will print it: green mask, gold pads, white silk (footprint art, texts, filled shapes).
Texts are drawn in a sans face sized to their cap height, so their extent is close to KiCad's stroke font.
python3 silkview.py BOARD OUT.png [Y0 Y1 X0 X1] [--crt]"""
import sys, re, math
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle, PathPatch
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from matplotlib.transforms import Affine2D
from isl import load, pads_at, crt_at, OX, OY
import silkaudit
FP = FontProperties(family='DejaVu Sans', weight='normal')
def poly(ax, g, **kw):
    for gg in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])):
        if gg.geom_type != 'Polygon': continue
        ax.add_patch(MP(list(gg.exterior.coords), closed=True, **kw))
        for h in gg.interiors: ax.add_patch(MP(list(h.coords), closed=True, fc=kw.get('hole', '#1f5a34'), ec='none'))
def text(ax, t, cx, cy, ang, h, just='', col='white'):
    lines = t.replace('\\n', '\n').split('\n'); lh = h * 1.6
    for k, ln in enumerate(lines):
        tp = TextPath((0, 0), ln, size=h / 0.73, prop=FP); bb = tp.get_extents()
        x0 = -bb.width / 2 - bb.x0 if 'left' not in just and 'right' not in just else (-bb.x0 if 'left' in just else -bb.x1)
        dy = (k - (len(lines) - 1) / 2) * lh
        tr = Affine2D().translate(x0, -h / 2).scale(1, -1).translate(0, dy).rotate_deg(-ang).translate(cx, cy)
        ax.add_patch(PathPatch(tr.transform_path(tp), fc=col, ec='none'))
def draw(path, out, y0=-1, y1=128, x0=-1, x1=61, crt=False, dpi=200):
    s, P = load(path); aft = 126.95
    w = 10 if (y1 - y0) < 60 else 7
    fig, ax = plt.subplots(figsize=(w, w * (y1 - y0) / (x1 - x0)))
    fig.patch.set_facecolor('#2b2b2b'); ax.set_facecolor('#2b2b2b')
    ax.add_patch(MP([(0, 0), (60, 0), (60, aft), (0, aft)], closed=True, fc='#1f5a34', ec='#c8c8c8', lw=0.8))
    for r, p in P.items():
        if p.span is None or not (-3 <= p.x <= 63 and -3 <= p.y <= 130): continue
        if crt: poly(ax, crt_at(p, p.x, p.y, p.rot), fill=False, ec='#6fa37f', lw=0.3)
        for pd in pads_at(p, p.x, p.y, p.rot):
            poly(ax, pd['g'], fc='#d4af37', ec='none')
            if pd['drill']: ax.add_patch(Circle(pd['g'].centroid.coords[0], pd['drill'] / 2, fc='#111', ec='none'))
    for r, g in silkaudit.gfx(s, P).items(): poly(ax, g, fc='white', ec='none')
    for m in re.finditer(r'\n\t\(gr_poly\n(.*?)\n\t\)', s, re.S):
        b = m.group(1)
        if '(layer "F.SilkS")' not in b: continue
        pts = [(float(a) - OX, float(c) - OY) for a, c in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', b)]
        ax.add_patch(MP(pts, closed=True, fc='white', ec='none'))
    for t in silkaudit.items(s, P):
        text(ax, t['text'], t['x'], t['y'], t['ang'], t['h'], t['just'])
    ax.set_xlim(x0, x1); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.axis('off')
    fig.savefig(out, dpi=dpi, bbox_inches='tight', facecolor=fig.get_facecolor()); plt.close(fig)
if __name__ == '__main__':
    a = [v for v in sys.argv[1:] if not v.startswith('--')]
    lim = [float(v) for v in a[2:6]] if len(a) >= 6 else []
    draw(a[0], a[1], *(lim[:2] + lim[2:4]) if lim else (), crt='--crt' in sys.argv) if lim else draw(a[0], a[1], crt='--crt' in sys.argv)
