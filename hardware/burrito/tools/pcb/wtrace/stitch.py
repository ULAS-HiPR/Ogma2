"""GND stitching vias for L4 (In3.Cu): a 4.5 mm grid over L4's GND fill, plus one via in each L4 GND island a via fits.
Each via: 0.6/0.3 through, clean against every other net on every layer (wf.check), outside connector, crystal, buzzer
and hole courtyards, LGA and
Tag-Connect via keep-outs, mount-hole washers and other nets' outer pours, 1 mm from the edge, >= 1 mm from any via."""
import sys, json, math
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from wf import Bd, K
from zfills import fills
from shapely.geometry import Point
from shapely.ops import unary_union
sys.path.insert(0, '.')
from isl import load, crt_at
IN, OUT, BASE = sys.argv[1:4]; PITCH = float(sys.argv[4]) if len(sys.argv) > 4 else 4.5
B = Bd(IN); s, P = load(IN); F = fills(BASE)
L4 = F[('GND', 'In3.Cu')]
import re as _re
# vias may sit under passives, transistors and ICs (filled and capped, D-22Nov.29); not under connectors, crystals,
# the buzzer or the mounting holes, whose bodies or shells sit on the board
crt = unary_union([crt_at(p, p.x, p.y, p.rot) for r, p in P.items() if -1 < p.x < 61 and -1 < p.y < 128 and _re.match(r'(J|Y|H|BZ|LS|SW|BT)\d', r)])
other = unary_union([g for (n, l), g in F.items() if l in ('F.Cu', 'B.Cu') and n != 'GND'])
vias = [v[1] for v in B.vias()]
from shapely.prepared import prep
L4in, CRT, OTH = prep(L4.buffer(-0.5)), prep(crt.buffer(0.1)), prep(other.buffer(0.35))
WASH = prep(unary_union(B.gr.washers))
THT = prep(unary_union([g for n, l, g, k in B.gr.items if k == 'pad' and l is None]).buffer(0.75))   # drilled pads: hole-to-hole
def ok(q):
    pt = Point(q)
    if not (1.0 <= q[0] <= 59.0 and 1.0 <= q[1] <= 125.95): return False
    if not L4in.contains(pt): return False
    if CRT.contains(pt) or OTH.contains(pt) or WASH.contains(pt) or THT.contains(pt): return False
    if any(math.dist(q, v) < 1.0 for v in vias): return False
    return not B.check('GND', None, 0.6, [q])
placed = []
def place(q0, R=1.5, step=0.25):
    best = None
    n = int(R / step)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            q = K((round(q0[0] + i * step, 3), round(q0[1] + j * step, 3)))
            d = math.dist(q, q0)
            if d <= R and (best is None or d < best[0]) and ok(q): best = (d, q)
    if best: vias.append(best[1]); placed.append(best[1]); B.via('GND', best[1])
    return best
# islands first (each gets one if it fits), then the grid
isl = [p for p in getattr(L4, 'geoms', [L4]) if not any(p.buffer(0.01).contains(Point(v)) for v in vias)]
got = 0
for p in isl:
    c = p.representative_point().coords[0]
    q = None
    for cand in [c] + [tuple(x) for x in p.buffer(-0.31).exterior.coords] if not p.buffer(-0.31).is_empty and p.buffer(-0.31).geom_type == 'Polygon' else [c]:
        pt = Point(cand)
        if p.buffer(-0.3).contains(pt) and ok(cand): q = K(cand); break
    if q: vias.append(q); placed.append(q); B.via('GND', q); got += 1
print('islands', len(isl), 'stitched', got)
x0, y0 = PITCH / 2, PITCH / 2
grid = [(x0 + i * PITCH, y0 + j * PITCH) for i in range(int(60 / PITCH) + 1) for j in range(int(127 / PITCH) + 1)]
ng = 0
for q in grid:
    if any(math.dist(q, v) < PITCH * 0.6 for v in vias): continue      # an existing GND or new via already covers this cell
    if place(q): ng += 1
# fill-in: any L4 patch more than 0.7 x pitch from a GND via gets a via near its middle, until nothing more fits
nf = 0
for it in range(6):
    gv = [v[1] for v in B.vias('GND')] + placed
    un = L4.difference(unary_union([Point(q).buffer(PITCH * 0.71, 8) for q in gv]))
    added = 0
    for g in sorted(getattr(un, 'geoms', [un]), key=lambda g: -g.area):
        if g.area < 3.0: continue
        c = g.representative_point().coords[0]
        if place(c, R=2.5, step=0.25): added += 1; nf += 1
    if not added: break
B.save(OUT); json.dump(placed, open(OUT + '.vias.json', 'w'))
print('fill-in vias', nf)
print('grid vias', ng, 'total new', len(placed))
