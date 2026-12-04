import sys, json
R = json.load(open(sys.argv[1]))[int(sys.argv[2])]
sys.argv = [sys.argv[0], 'out2.kicad_pcb', '1', '1', 'x.json', sys.argv[3]]
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
import matplotlib.cm as cm
import band4s as B
from isl import crt_at
fig, ax = plt.subplots(figsize=(10, 7))
for r, p in B.P.items():
    if r in B.inband: continue
    g = crt_at(p, p.x, p.y, p.rot)
    if g.bounds[3] < 55 or g.bounds[1] > 110: continue
    for gg in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(gg.exterior.coords), closed=True, fill=False, ec='#bbb', lw=0.4))
for hx, hy in B.HOLES: ax.add_patch(Circle((hx, hy), 4.0, fill=False, ec='r', lw=0.6))
for i, (n, (rr, X, Y)) in enumerate(R['place'].items()):
    I = B.mk(n); col = cm.tab10(i)
    for which, a in (('crt', 0.45), ('alw', 0.12)):
        g = I.at(rr, X, Y, which)
        if g is None: continue
        for gg in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(gg.exterior.coords), closed=True, fc=col, alpha=a, ec=col, lw=0.5))
    b = I.at(rr, X, Y, 'crt').bounds; ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, n, ha='center', fontsize=8)
ax.set_xlim(-1, 61); ax.set_ylim(110, 55); ax.set_aspect('equal'); ax.grid(lw=0.2)
fig.savefig(sys.argv[5], dpi=120, bbox_inches='tight')
