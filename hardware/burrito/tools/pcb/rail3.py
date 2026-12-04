"""Armed rail on r3 (two plane vias already moved): RECOVERY_ARM_FEED 2 mm on L1; trunk 2 mm from J6101.2 up the right
side on L6 to the pyro band (50, 19); 1 mm feeds to the 0R energy links R6510/R6310/R6410 (necked into their pads);
0.3 mm taps to the dividers R8007 and R6101; 1 mm GND strip 0.55 mm inboard of the trunk's long runs, stitched.
python3 rail3.py IN OUT"""
import sys, re, math, json; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from srouter import Board, clr
from isl import pads_at
IN, OUT = sys.argv[1], sys.argv[2]
B = Board(IN); NET = 'RECOVERY_ARMED_VBAT'
def pad(r, nm):
    p = B.P[r]; q = [pd for pd in pads_at(p, p.x, p.y, p.rot) if pd['name'] == nm][0]
    return (q['g'], [0] if q['typ'] != 'thru_hole' else [0, 1, 2])
kw = dict(via_cost=40, layer_cost={0: 1.8, 1: 1.3, 2: 1.0}, vias_per=2, max_exp=8_000_000)
res = {}
ok, _ = B.route('RECOVERY_ARM_FEED', 2.0, [0], [pad('F6101', '2'), pad('J6101', '1')], **kw); res['ARM_FEED'] = ok
n0 = len(B.new_tracks)
ok, _ = B.route(NET, 2.0, [0, 2], [pad('J6101', '2'), (Point(50, 19).buffer(0.15), [2])], **kw); res['trunk'] = ok
trunk = [t for t in B.new_tracks[n0:] if t[0] == NET]
def tree():
    out = []
    for k, L in ((2, 'B.Cu'), (0, 'F.Cu')):
        gs = [LineString([a, b]).buffer(max(w / 2 - 0.05, 0.1)) for n_, l, a, b, w in B.new_tracks if n_ == NET and l == L]
        if gs: out.append((unary_union(gs), [k]))
    return out[:1]
for r, w, lay in (('R6510', 0.8, [0, 1, 2]), ('R6310', 0.8, [0, 2]), ('R6410', 0.8, [0, 2]), ('R8007', 0.3, [0, 2]), ('R6101', 0.3, [0, 2])):
    nk = ()
    ok, _ = B.route(NET, w, lay, tree() + [pad(r, '1')], necks=nk, **kw); res[r] = ok
print(res)
# GND strip beside the trunk's long L6 runs (either side, whichever clears), stitched every ~5 mm
strip = 0; stitch = 0
for n_, l, a, b, w in trunk:
    if l != 'B.Cu' or math.dist(a, b) < 3: continue
    dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    for side in (1, -1):
        off = side * (1.0 + 0.55 + 0.5)
        p0 = (a[0] + nx * off + dx / L * 0.6, a[1] + ny * off + dy / L * 0.6); p1 = (b[0] + nx * off - dx / L * 0.6, b[1] + ny * off - dy / L * 0.6)
        g = LineString([p0, p1]).buffer(0.5)
        if g.length < 1 or any(g.distance(it[2]) < clr('GND', it[0]) + 0.02 for it in B.items if it[0] != 'GND' and it[1] in (None, 2) and it[2].distance(g) < 1.0): continue
        if any(not h.buffer(4.0).disjoint(g) for h in B.holes): continue
        B.add_track('GND', 'B.Cu', p0, p1, 1.0); strip += 1
        k = 0.0
        while k <= math.dist(p0, p1):
            q = (p0[0] + (p1[0] - p0[0]) * k / max(math.dist(p0, p1), 1e-6), p0[1] + (p1[1] - p0[1]) * k / max(math.dist(p0, p1), 1e-6))
            vg = Point(q).buffer(0.3)
            if all(vg.distance(it[2]) >= clr('GND', it[0]) + 0.02 for it in B.items if it[0] != 'GND' and it[2].distance(vg) < 1.0):
                B.add_via('GND', q); stitch += 1; k += 5.0
            else: k += 0.5
        break
print('GND strip segments', strip, 'stitch vias', stitch, 'single vias', getattr(B, 'single_vias', []))
B.write(OUT, 'burrito-rail3')
json.dump(res, open(OUT + '.json', 'w'))
