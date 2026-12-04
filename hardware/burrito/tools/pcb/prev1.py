import sys, json, re
sys.path.insert(0, '.')
import numpy as np
from isl import load, pads_at, crt_at, netclass, OX, OY
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP, Circle
COL = {'FIRE': '#c8102e', 'FIRE_LOGIC': '#e07000', 'PYRO_RAIL': '#8b0000', 'GND': '#777', 'RAIL_3V3': '#1a55c4'}
def poly(ax, g, **kw):
    for gg in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(gg.exterior.coords), closed=True, **kw))
def profile_mean(P, refs, W=60.0, res=0.1):
    d = np.zeros(int(W / res))
    for r in refs:
        b = crt_at(P[r], P[r].x, P[r].y, P[r].rot).bounds
        i0, i1 = max(int(b[0] / res), 0), min(int(b[2] / res), len(d))
        d[i0:i1] = np.maximum(d[i0:i1], b[3])
    return d.mean(), d.max()
Z1 = ('06b-output-harness', '06pyro1', '06pyro2', '06pyro3', '06e-continuity', '06f-continuity-isolation', '06c-output-diagnostics')
for f, tag in (('base.kicad_pcb', 'before'), (sys.argv[1], 'after')):
    s, P = load(f)
    refs = [r for r, p in P.items() if p.sheet in Z1 or r in ('TP1', 'TP2', 'TP3', 'TP4')]
    on = [r for r in refs if P[r].y < 60]
    m, mx = profile_mean(P, on)
    area = sum(crt_at(P[r], P[r].x, P[r].y, P[r].rot).area for r in refs)
    print(f'{tag}: {len(on)}/{len(refs)} on the board, profile mean {m:.2f} mm, max {mx:.2f} mm, courtyards {area:.0f} mm2')
s, P = load(sys.argv[1]); t = open(sys.argv[1]).read()
fig, ax = plt.subplots(figsize=(12, 4.6))
for r, p in P.items():
    if p.y > 40 or p.y < -5: continue
    g = crt_at(p, p.x, p.y, p.rot); poly(ax, g, fill=False, ec='#999', lw=0.4)
    for pd in pads_at(p, p.x, p.y, p.rot):
        poly(ax, pd['g'], fc=COL.get(netclass(pd['net']), '#333') if pd['net'] else '#ccc', ec='none')
    if re.match(r'(U6|J66|Q6|TP|U69)', r):
        b = g.bounds; ax.text((b[0] + b[2]) / 2, b[1] - 0.3, r, fontsize=5, ha='center')
for m in re.finditer(r'\(segment\s*\(start ([\d.\-]+) ([\d.\-]+)\)\s*\(end ([\d.\-]+) ([\d.\-]+)\)\s*\(width ([\d.]+)\)\s*\(layer "F.Cu"\)\s*\(net "([^"]*)"\)', t):
    x0, y0, x1, y1, w = [float(v) for v in m.groups()[:5]]
    ax.plot([x0 - OX, x1 - OX], [y0 - OY, y1 - OY], color=COL.get(netclass(m.group(6)), '#2a8'), lw=w * 72 / 25.4 * 12 / 64 * 4.6, solid_capstyle='round', alpha=0.9)
for m in re.finditer(r'\(via\s*\(at ([\d.\-]+) ([\d.\-]+)\)\s*\(size ([\d.]+)\)', t):
    ax.add_patch(Circle((float(m.group(1)) - OX, float(m.group(2)) - OY), float(m.group(3)) / 2, fc='#2a8', ec='k', lw=0.2))
ax.add_patch(MP([(0, 0), (60, 0), (60, 40), (0, 40)], closed=True, fill=False, ec='k', lw=1))
ax.axhline(18.2, color='#c8102e', lw=0.6, ls='--'); ax.text(60.3, 18.2, 'old band edge 18.2', fontsize=6, va='center', color='#c8102e')
ax.set_xlim(-1, 66); ax.set_ylim(34, -1); ax.set_aspect('equal'); ax.grid(lw=0.2)
fig.savefig(sys.argv[2], dpi=220, bbox_inches='tight'); print(sys.argv[2])
