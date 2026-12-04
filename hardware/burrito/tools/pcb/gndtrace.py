"""GND to LGA pads by trace (layout brief 3a): for each REF.PAD, an F.Cu track from the pad, either to GND copper that
already reaches the plane (a via, a passive's GND pad with a via, a GND track) or to a new GND via outside the package.
Nets named in CUT lose their copper in the given boxes first (rr reroutes them after).
python3 gndtrace.py IN OUT "REF.PAD,..." ["NET,NET@x0,y0,x1,y1;..."] [w]"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from groute import GR
from isl import pads_at, OX, OY
IN, OUT, PADS = sys.argv[1:4]; CUT = sys.argv[4] if len(sys.argv) > 4 else ''; W = float(sys.argv[5]) if len(sys.argv) > 5 else 0.2
s = open(IN).read(); n = 0
for part in [c for c in CUT.split(';') if c]:
    nets, bx = part.split('@'); B = box(*map(float, bx.split(','))); nets = set(nets.split(','))
    for m in list(re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S)):
        b = m.group(2); nn = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if nn not in nets: continue
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        g = Point(pts[0]) if m.group(1) == 'via' else LineString(pts)
        if g.intersects(B): s = s.replace(m.group(0), '', 1); n += 1
tmp = OUT + '.cut.kicad_pcb'; open(tmp, 'w').write(s); print('cut', n, 'items')
gr = GR(tmp); gr.Mdef = 0.005; nopour = []
for zm in re.finditer(r'\n\t\(zone\n(.*?)\n\t\)', s, re.S):
    if 'no pour: GND by trace' in zm.group(1):
        from shapely.geometry import Polygon
        nopour.append(Polygon([(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', zm.group(1))]))
NP = unary_union(nopour)
for rp in PADS.split(','):
    ref, pad = rp.split('.'); p = gr.P[ref]
    pg = [d['g'] for d in pads_at(p, p.x, p.y, p.rot) if d['name'] == pad][0]
    # GND copper that reaches the plane: vias, and F.Cu tracks/pads touching a via (outside the LGA no-pour areas)
    vias = [g for nn, l, g, k in gr.items if nn == 'GND' and l is None and k == 'via' and g.distance(pg) < 4]
    cu = [g for nn, l, g, k in gr.items if nn == 'GND' and l == 0 and g.distance(pg) < 4 and not g.within(NP) and any(g.intersects(v) for v in vias)]
    best = None
    for tgt in ([(unary_union(vias + cu), [0])] if vias else []) + [(box(*pg.buffer(4).bounds), [1])]:
        nt, nv = len(gr.new_tracks), len(gr.new_vias)
        ok = gr.route('GND', [(pg, [0]), tgt], layers=(0, 1), margin=2.5, res=0.025, w=W, max_exp=3000000)
        if ok:
            L = sum(LineString([a, b]).length for _, _, a, b, _ in gr.new_tracks[nt:])
            if best is None or L < best[0] - 0.3: 
                if best: gr.undo_to(*best[1]); nt, nv = best[1]
                best = (L, (nt, nv), 'new via' if tgt[1] == [1] else 'existing GND')
            else: gr.undo_to(nt, nv)
    if best: print(f'{rp}: {best[2]}, {best[0]:.2f} mm of track')
    else: print(f'{rp}: NO ROUTE')
gr.write(OUT, 'gt')
