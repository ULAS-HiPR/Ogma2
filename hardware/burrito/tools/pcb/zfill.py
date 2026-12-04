"""Approximate KiCad's fill of the power pours (zones with priority >= 10) and report, per net and layer: fill area,
and the narrowest copper path joining the net's pads on that layer (tracks + fill), found by eroding the copper until
the pads it joins split. Fill = outline - other nets' copper (clearance by groute.clr, 0.5 mm near fire), opened by
min thickness, islands that touch none of the net's copper dropped.  python3 zfill.py BOARD [PNG]"""
import sys, re
sys.path.insert(0, '.')
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from isl import load, pads_at, OX, OY
from groute import clr, LAYERS
B = sys.argv[1]; PNG = sys.argv[2] if len(sys.argv) > 2 else None
s, P = load(B)
zones = []
for m in re.finditer(r'\n\t\(zone\n(.*?)\n\t\)', s, re.S):
    z = m.group(1); pr = re.search(r'\(priority (\d+)\)', z)
    if not pr or int(pr.group(1)) < 10: continue
    n = re.search(r'\(net "([^"]*)"\)', z).group(1); l = re.search(r'\(layer "([^"]+)"\)', z).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', z)]
    zones.append((int(pr.group(1)), n, l, Polygon(pts)))
items = []
for r, p in P.items():
    if not (-2 <= p.x <= 62 and -2 <= p.y <= 130): continue
    for pd in pads_at(p, p.x, p.y, p.rot):
        L = set(LAYERS) | {'In1.Cu', 'In3.Cu', 'In4.Cu'} if pd['typ'] in ('thru_hole', 'np_thru_hole') else {'F.Cu'}
        items.append((pd['net'] or f'NC:{r}', L, pd['g'], 'pad', f'{r}.{pd["name"]}'))
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via':
        items.append((n, set(LAYERS) | {'In1.Cu', 'In3.Cu', 'In4.Cu'}, Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2, 12), 'via', ''))
    else:
        items.append((n, {re.search(r'\(layer "([^"]+)"\)', b).group(1)}, LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)', b).group(1)) / 2, 8), 'trk', ''))
zones.sort(key=lambda z: -z[0])
filled = {}                                                  # (layer) -> list of (net, fill) of higher priority
out = []
for pr, n, l, poly in zones:
    poly = poly.buffer(0)
    obst = [g.buffer(max(0.2, clr(n, n2)), 8) for n2, L, g, k, lab in items if n2 != n and l in L and g.intersects(poly.buffer(1))]
    obst += [f.buffer(0.2) for n2, f in filled.get(l, []) if n2 != n]
    f = poly.difference(unary_union(obst)) if obst else poly
    f = f.buffer(-0.125).buffer(0.125)
    own = unary_union([g for n2, L, g, k, lab in items if n2 == n and l in L])
    parts = [f] if f.geom_type == 'Polygon' else list(getattr(f, 'geoms', []))
    f = unary_union([q for q in parts if q.intersects(own)])
    filled.setdefault(l, []).append((n, f))
    cu = unary_union([f, own]); padl = [(lab, g) for n2, L, g, k, lab in items if n2 == n and k == 'pad' and l in L]
    def joined(c):
        comps = [c] if c.geom_type == 'Polygon' else list(c.geoms)
        return len({next((i for i, q in enumerate(comps) if q.intersects(g)), -1) for lab, g in padl})
    # narrowest path: largest erosion radius that keeps the same pad grouping as r = 0
    base = joined(cu.buffer(0)); lo, hi = 0.0, 1.5
    for _ in range(10):
        mid = (lo + hi) / 2; e = cu.buffer(-mid)
        # pads shrink too: count a pad joined if the eroded copper still touches it
        if joined(e) <= base: lo = mid
        else: hi = mid
    out.append((n, l, round(f.area, 1), len(padl), base, round(2 * lo, 2)))
    print(f'{n:20s} {l:5s} fill {f.area:6.1f} mm2  pads {len(padl):3d} groups {base}  narrowest {2 * lo:.2f} mm')
if PNG:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig, axs = plt.subplots(1, 2, figsize=(16, 8))
    for ax, l in zip(axs, ('F.Cu', 'B.Cu')):
        ax.add_patch(MP([(0, 0), (60, 0), (60, 126.95), (0, 126.95)], closed=True, fill=False, ec='k'))
        for n2, L, g, k, lab in items:
            if l in L and k != 'via':
                for q in ([g] if g.geom_type == 'Polygon' else g.geoms): ax.add_patch(MP(list(q.exterior.coords), closed=True, fc='#ddd', ec='none'))
        cols = ['#d62728', '#1f77b4', '#2ca02c', '#ff7f0e', '#9467bd', '#8c564b', '#e377c2', '#17becf']
        for i, (n, f) in enumerate(filled.get(l, [])):
            for q in ([f] if f.geom_type == 'Polygon' else getattr(f, 'geoms', [])):
                ax.add_patch(MP(list(q.exterior.coords), closed=True, fc=cols[i % len(cols)], alpha=0.5, ec='none'))
            if not f.is_empty: ax.text(*f.representative_point().coords[0], n, fontsize=6)
        ax.set_xlim(0, 60); ax.set_ylim(126.95, 88); ax.set_aspect('equal'); ax.set_title(l)
    fig.tight_layout(); fig.savefig(PNG, dpi=110)
