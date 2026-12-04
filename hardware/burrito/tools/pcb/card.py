"""Draw an island card: courtyards, pads by net class, local ratsnest, ports."""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
from isl import netclass, PLANE, FIREC
COL = {'FIRE': '#c8102e', 'FIRE_LOGIC': '#e07000', 'PYRO_RAIL': '#8b0000', 'GND': '#888', 'RAIL_3V3': '#1a55c4'}
def _poly(ax, g, **kw):
    for gg in ([g] if g.geom_type == 'Polygon' else g.geoms):
        ax.add_patch(MP(list(gg.exterior.coords), closed=True, **kw))
def card(isl, path, title='', ports=None, extra=None):
    sh = isl.shapes(); fig, ax = plt.subplots(figsize=(7, 7))
    netpads = {}
    from isl import place_geom
    for r, (g, pads) in sh.items():
        _poly(ax, g, fill=False, ec='k', lw=0.6)
        al = getattr(isl, 'allow', {}).get(r)
        if al is not None: _poly(ax, place_geom(al, *isl.pose[r]), fill=False, ec='#2a8', lw=0.4, ls='--')
        for pd in pads:
            c = COL.get(netclass(pd['net']), '#333') if pd['net'] else '#ccc'
            _poly(ax, pd['g'], fc=c, ec='none', alpha=0.85)
            if pd['net']: netpads.setdefault(pd['net'], []).append(pd['g'].centroid.coords[0])
        x0, y0, x1, y1 = g.bounds
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, r, ha='center', va='center', fontsize=6, color='#004', zorder=5)
    for n, pts in netpads.items():
        if n in PLANE or len(pts) < 2: continue
        rest = pts[:]; done = [rest.pop(0)]
        while rest:
            a, b = min(((a, b) for a in done for b in rest), key=lambda ab: (ab[0][0] - ab[1][0]) ** 2 + (ab[0][1] - ab[1][1]) ** 2)
            ax.plot([a[0], b[0]], [a[1], b[1]], lw=0.5, color=COL.get(netclass(n), '#2a8'), alpha=0.7)
            done.append(b); rest.remove(b)
    for n, pts in (ports or {}).items():
        for x, y in pts: ax.annotate(n, xy=(x, y), fontsize=5, color='#666')
    if extra: extra(ax)
    ax.set_aspect('equal'); ax.invert_yaxis(); ax.grid(lw=0.2); ax.set_title(title, fontsize=8, loc='left')
    fig.savefig(path, dpi=160, bbox_inches='tight'); plt.close(fig)
