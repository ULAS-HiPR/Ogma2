"""Armed rail: R6101 moved beside J6101 (approved 3 Dec), RECOVERY_ARM_FEED on L1, RECOVERY_ARMED_VBAT up the
right side on L6 (2 mm, 0.5 mm clear, two vias per drop) to R8007 and R6510, then across to R6310 and R6410;
a 1 mm GND strip 0.55 mm inboard of the long run, stitched to the planes.  python3 rail.py IN OUT"""
import sys, re, math; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import load, pads_at, OX, OY
import writer
IN, OUT = sys.argv[1], sys.argv[2]
s, P = load(IN)
# R6101 beside J6101; drop copper that touched its old pads
old = [pd['g'] for pd in pads_at(P['R6101'], P['R6101'].x, P['R6101'].y, P['R6101'].rot)]
def touches(b):
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    g = LineString(pts) if len(pts) > 1 else Point(pts[0])
    return any(g.distance(o) < 0.05 for o in old) and ('REC_ARM_DIV' in b or 'RECOVERY_ARMED_VBAT' in b)
dropped = 0
for m in list(re.finditer(r'\n\t\((segment|via)\n.*?\n\t\)', s, re.S)):
    if touches(m.group(0)): s = s.replace(m.group(0), '', 1); dropped += 1
s, n = writer.apply(s, {'R6101': (52.33, 116.98, 270)})
open(OUT + '.in.kicad_pcb', 'w').write(s); print('R6101 moved; dropped', dropped, 'old items')
from srouter import Board
B = Board(OUT + '.in.kicad_pcb')
def pad(r, nm):
    p = B.P[r]; q = [pd for pd in pads_at(p, p.x, p.y, p.rot) if pd['name'] == nm][0]
    return (q['g'], [0] if q['typ'] != 'thru_hole' else [0, 1, 2])
kw = dict(via_cost=40, layer_cost={0: 1.8, 2: 1.0}, vias_per=2, max_exp=6_000_000)
ok, _ = B.route('RECOVERY_ARM_FEED', 2.0, [0], [pad('F6101', '2'), pad('J6101', '1')], **kw); print('ARM_FEED', ok)
n0 = len(B.new_tracks)
ok, _ = B.route('RECOVERY_ARMED_VBAT', 2.0, [0, 2], [pad('J6101', '2'), pad('R8007', '1')], **kw); print('J6101 -> R8007', ok)
run = [t for t in B.new_tracks[n0:] if t[1] == 'B.Cu']
for r in ['R6101', 'R6510', 'R6310', 'R6410']:
    tree = unary_union([LineString([a, b]).buffer(1.0) for n_, l, a, b, w in B.new_tracks if n_ == 'RECOVERY_ARMED_VBAT' and l == 'F.Cu'] +
                       [pad('J6101', '2')[0], pad('R8007', '1')[0]])
    lay = [g for n_, l, a, b, w in B.new_tracks if n_ == 'RECOVERY_ARMED_VBAT' for g in [LineString([a, b]).buffer(1.0)] if l == 'B.Cu']
    terms = [(tree, [0])] + ([(unary_union(lay), [2])] if lay else []) + [pad(r, '1')]
    ok, _ = B.route('RECOVERY_ARMED_VBAT', 2.0, [0, 2], terms, **kw); print('->', r, ok)
# GND strip along the long L6 run: 2.05 mm centre to centre, on the inboard side, where it clears
strip = 0
for n_, l, a, b, w in run:
    L = math.dist(a, b)
    if L < 4 or abs(a[0] - b[0]) > 0.5: continue                  # the vertical run only
    off = -2.05                                                    # inboard = towards smaller x
    p0, p1 = (a[0] + off, a[1]), (b[0] + off, b[1])
    g = LineString([p0, p1]).buffer(0.5)
    from srouter import clr
    if all(g.distance(it[2]) >= clr('GND', it[0]) + 0.02 for it in B.items if it[0] != 'GND' and (it[1] in (None, 2)) and it[2].distance(g) < 1.2):
        B.add_track('GND', 'B.Cu', p0, p1, 1.0); strip += 1
        y0, y1 = sorted((p0[1], p1[1])); k = 0
        yy = y0 + 1.0
        while yy < y1 - 0.5:
            q = (p0[0], yy); vg = Point(q).buffer(0.3)
            if all(vg.distance(it[2]) >= clr('GND', it[0]) + 0.02 for it in B.items if it[0] != 'GND' and it[2].distance(vg) < 1.2): B.add_via('GND', q); k += 1
            yy += 5.0
        print('GND strip', p0, p1, 'stitch vias', k)
print('strip segments', strip, 'single vias', getattr(B, 'single_vias', []))
B.write(OUT, 'burrito-rail')
