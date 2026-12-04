"""Draw a flight band result.  python3 b2prev.py RESULTS.json INDEX OUT.png"""
import sys, json
R = json.load(open(sys.argv[1]))[int(sys.argv[2])]
sys.argv = [sys.argv[0], 'plan_all.json', sys.argv[3]]
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
import band2g as G
from isl import crt_at
fig, ax = plt.subplots(figsize=(10, 6))
for r, p in G.P.items():
    if r in G.inband: continue
    g = crt_at(p, p.x, p.y, p.rot)
    if g.bounds[3] < 8 or g.bounds[1] > 50: continue
    for gg in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(gg.exterior.coords), closed=True, fill=False, ec='#bbb', lw=0.4))
for hx, hy in G.HOLES: ax.add_patch(Circle((hx, hy), 4.0, fill=False, ec='r', lw=0.6))
import matplotlib.cm as cm
for i, (n, (rr, X, Y)) in enumerate(R['place'].items()):
    I = G.mk(n); col = cm.tab20(i % 20)
    for which, a in (('crt', 0.45), ('alw', 0.12)):
        g = I.at(rr, X, Y, which)
        if g is None: continue
        for gg in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(gg.exterior.coords), closed=True, fc=col, alpha=a, ec=col, lw=0.5))
    b = I.at(rr, X, Y, 'crt').bounds; ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, n, ha='center', fontsize=7)
ax.axvline(10, ls=':', c='g', lw=0.6); ax.axvline(50, ls=':', c='g', lw=0.6)
ax.set_xlim(-1, 61); ax.set_ylim(50, 8); ax.set_aspect('equal'); ax.grid(lw=0.2)
ax.set_title(f"aft line {R.get('yb', R.get('bot'))}", fontsize=9)
fig.savefig(sys.argv[2], dpi=130, bbox_inches='tight')
