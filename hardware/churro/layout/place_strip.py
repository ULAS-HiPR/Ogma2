"""Place one Churro channel strip, then check it (run with KiCad 9's Python, pcbnew and shapely).

    python3 place_strip.py NETLIST LIBDIR OUT.kicad_pcb N [ENGINE]

A strip is a pack connector at the board edge, its shunt and its INA237 with the INA's bypass capacitor
(docs/briefs/churro-layout-plan.md section 4). The board edge is y = 0 here, the connector's mating face on it and
the strip running inward (+y). The connector and the shunt go where the floor plan puts them:

- channel 1 (AV): J601 and J604 side by side, courtyards touching, R501 across under them from J601's pin 1 side to
  J604's (D-14Dec.14);
- channels 2 and 3: R50n upright under the connector's right-hand column, pad 1 (the pack side) towards it.

The INA237 and its capacitor are then searched like a block's passives (place_block.py): every 90 degree rotation on
a 0.1 mm grid, kept inside the connectors' width, no courtyard overlap. Of the spots that pass their rows, the one
that keeps the strip shallowest wins, then the shortest gaps (D-4Dec.6: no free board); if none passes, the smallest
miss. Reference text is hidden (D-14Dec.16). The strip's rows are measured by tools/layout's own check, and one
planted miss proves it (D-24Nov.4 rule 2).
"""
import importlib.util
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew as K
from shapely.affinity import translate as _tr
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
NET, LIBS, OUT, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4])
ENGINE = Path(sys.argv[5]) if len(sys.argv) > 5 else HERE.parents[2] / 'tools' / 'layout'
sys.path.insert(0, str(ENGINE))
from engine import metrics as M          # noqa: E402

s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(s)
s.loader.exec_module(spec)
MM = K.FromMM
OX, OY = spec.ORIGIN
J, R, U, C = f'J60{N}', f'R50{N}', f'U50{N}', f'C50{N}'
PARTS = [J, R, U, C] + (['J604'] if N == 1 else [])
ROWS = [r for r in spec.NEAR if r.get('part') in PARTS]

board = K.BOARD()
board.SetCopperLayerCount(spec.COPPER_LAYERS)
t = ET.parse(NET)
pad_net = {}
for n in t.iter('net'):
    ni = K.NETINFO_ITEM(board, n.get('name'))
    board.Add(ni)
    for node in n.iter('node'):
        pad_net[(node.get('ref'), node.get('pin'))] = ni
fps = {}
for c in t.iter('comp'):
    ref = c.get('ref')
    if ref not in PARTS:
        continue
    lib, name = c.find('footprint').text.split(':')
    fp = K.FootprintLoad(f'{LIBS}/{lib}.pretty', name)
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)            # D-14Dec.16
    fp.SetValue(c.find('value').text)
    fp.SetPath(K.KIID_PATH(c.find('sheetpath').get('tstamps') + c.find('tstamps').text.strip()))
    for p in fp.Pads():
        if (ref, p.GetNumber()) in pad_net:
            p.SetNet(pad_net[(ref, p.GetNumber())])
    board.Add(fp)
    fps[ref] = fp


def polyset(ps):
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [(K.ToMM(o.CPoint(j).x) - OX, K.ToMM(o.CPoint(j).y) - OY) for j in range(o.PointCount())]
        if len(pts) >= 3:
            out.append(Polygon(pts).buffer(0))
    return unary_union(out)


def put(ref, x, y, rot):
    fps[ref].SetPosition(K.VECTOR2I(MM(OX + x), MM(OY + y)))
    fps[ref].SetOrientationDegrees(rot)
    fps[ref].BuildCourtyardCaches()


def crt(ref):
    return polyset(fps[ref].GetCourtyard(K.F_CrtYd))


def pads(ref):
    out = {}
    for p in fps[ref].Pads():
        ps = K.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, K.F_Cu, 0, MM(0.01), K.ERROR_INSIDE)
        if p.GetNumber():
            out[p.GetNumber()] = polyset(ps)
    return out


def fab_top(ref):
    """y of the footprint's fab outline top at the origin: its mating face, for a horizontal connector."""
    put(ref, 0.0, 0.0, 0.0)
    ys = [K.ToMM(g.GetBoundingBox().GetTop()) - OY for g in fps[ref].GraphicalItems() if g.GetLayer() == K.F_Fab]
    return min(ys)


def pad_at(ref, num):
    p = next(q for q in fps[ref].Pads() if q.GetNumber() == num)
    return K.ToMM(p.GetPosition().x) - OX, K.ToMM(p.GetPosition().y) - OY


# the connectors: mating face on the edge (y = 0)
put(J, 0.0, -fab_top(J), 0.0)
left, top, right, bottom = crt(J).bounds
if N == 1:
    put('J604', 0.0, 0.0, 0.0)
    l4, _, r4, _ = crt('J604').bounds
    put('J604', right - l4, -fab_top('J604'), 0.0)     # courtyards touching, J604 to the right
    right = crt('J604').bounds[2]
    bottom = max(bottom, crt('J604').bounds[3])

# the shunt
if N == 1:
    put(R, 0.0, 0.0, 0.0)
    rh = crt(R).bounds[3]
    x1, x4 = pad_at(J, '1')[0], pad_at('J604', '1')[0]
    put(R, (x1 + x4) / 2, bottom + rh, 0.0)
    if pad_at(R, '1')[0] > pad_at(R, '2')[0]:
        put(R, (x1 + x4) / 2, bottom + rh, 180.0)
else:
    for rot in (90.0, 270.0):
        put(R, 0.0, 0.0, rot)
        if pad_at(R, '1')[1] < pad_at(R, '2')[1]:
            break
    _, ry0, rx1, _ = crt(R).bounds
    put(R, right - rx1, bottom - ry0, rot)

placed = {r: crt(r) for r in fps if r in (J, R, 'J604')}


def targets(row):
    pins = M.rule_pins(row)
    out = []
    for p in fps[row['part']].Pads():
        if not p.GetNetname() or p.GetNetname().endswith('GND'):
            continue
        mine = {q.GetNumber() for q in fps[row['ic']].Pads() if q.GetNetname() == p.GetNetname()
                and (pins is None or q.GetNumber() in pins)}
        if mine:
            out.append((row['part'], p.GetNumber(), row['ic'], mine, row['mm']))
    return out


report = []
cx, cy = (crt(R).bounds[0] + crt(R).bounds[2]) / 2, (crt(R).bounds[1] + crt(R).bounds[3]) / 2
padcache = {r: pads(r) for r in placed}
for ref in (U, C):
    taken = unary_union(list(placed.values()))
    # (my pad or None, other part's pad or None, pins, mm, label): what this part's rows measure against placed parts
    want = []
    for row in ROWS:
        if ref not in (row['part'], row['ic']):
            continue
        other = row['ic'] if row['part'] == ref else row['part']
        if other not in placed:
            continue
        for part, pad, ic, pins, mm in targets(row):
            want.append((part == ref, pad, ic if part == ref else part, pins, mm, f'{part}.{pad}'))
    best = None
    for rot in (0, 90, 180, 270):
        put(ref, 0.0, 0.0, rot)
        c0 = crt(ref)
        p0 = pads(ref)
        for ix in range(-100, 101):
            for iy in range(-100, 101):
                x, y = cx + ix * 0.1, cy + iy * 0.1
                cc = _tr(c0, x, y)
                b = cc.bounds
                if b[0] < left - 1e-6 or b[2] > right + 1e-6 or b[1] < bottom - 1e-6:
                    continue                            # inside the connectors' width, inward of them
                if cc.intersects(taken) and cc.intersection(taken).area > 1e-4:
                    continue
                trip = []
                for mine, pad, other, pins, mm, label in want:
                    if mine:                            # my pad to the other part's pins
                        g = min(_tr(p0[pad], x, y).distance(padcache[other][q]) for q in pins)
                    else:                               # the other part's pad to my pins
                        g = min(padcache[other][pad].distance(_tr(p0[q], x, y)) for q in pins)
                    trip.append((g, mm, label))
                if not trip:
                    continue
                over = max(g - mm for g, mm, _ in trip)
                # a miss ranks by its size; among passing spots the shallowest strip wins (no free board, D-4Dec.6),
                # then the shortest gaps
                key = (over > 0, round(max(over, 0.0), 2), round(b[3], 1), round(sum(g for g, _, _ in trip), 2))
                if best is None or key < best[0]:
                    best = (key, x, y, rot, trip)
    _, x, y, rot, trip = best
    put(ref, x, y, rot)
    placed[ref] = crt(ref)
    padcache[ref] = pads(ref)
    report.append(f'{ref} at ({x:.1f}, {y:.1f}) {rot} deg: ' + ', '.join(f'{w} {g:.2f}/{mm} mm' for g, mm, w in trip))

for ref in fps:
    p = fps[ref].GetPosition()
    if ref in (J, R, 'J604'):
        report.insert(0, f'{ref} at ({K.ToMM(p.x) - OX:.1f}, {K.ToMM(p.y) - OY:.1f}) '
                         f'{fps[ref].GetOrientationDegrees():.0f} deg (floor plan)')
allc = unary_union(list(placed.values())).bounds
report.append(f'strip: {allc[2] - allc[0]:.1f} x {allc[3] - max(allc[1], 0):.1f} mm inward of the edge')
K.SaveBoard(OUT, board)
print('\n'.join(report))

bd = M.BoardData(K.LoadBoard(OUT), spec.ORIGIN, (spec.W, spec.H))
sub = type('S', (), {'NEAR': ROWS})
res = M.near_rules(bd, sub)
measured = sum(r['measured'] for r in res)
misses = [m for r in res for m in r['misses']]
print(f'check: {measured} distances in {len(res)} rows, {len(misses)} misses')
for m in misses:
    print('  miss:', m)
import copy                                       # noqa: E402
victim = C
b2 = copy.copy(bd)
b2.pads = [dict(d, x=d['x'] + 30, poly={l: _tr(g, 30, 0) for l, g in d['poly'].items()}) if d['ref'] == victim else d
           for d in bd.pads]
b2.by_net = {}
for d in b2.pads:
    b2.by_net.setdefault(d['net'], []).append(d)
planted = [m for r in M.near_rules(b2, sub) if r['what'] == victim for m in r['misses']]
print(f'planted miss ({victim} moved 30 mm):', 'caught' if planted else 'NOT CAUGHT', planted[:2])
