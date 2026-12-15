"""Place one Churro block by its distance rows, then check it (run with KiCad 9's Python, pcbnew and shapely).

    python3 place_block.py NETLIST LIBDIR OUT.kicad_pcb charger 1 [ENGINE] [FIRST]

FIRST is an optional comma list of parts to place before the rest (e.g. L101,C104), to try another order.

The block's chip sits at the origin. Its passives go in spec.NEAR's order (scarce room by consequence), each
tried at every rotation on a 0.1 mm grid round the chip: 45 degree steps for a part whose rows name both its pads
(D-14Dec.15, D-14Dec.17), 90 degree steps for the rest. A spot whose courtyard overlaps a placed one is refused, and
of the rest the one whose worst gap is furthest inside its row's distance wins, then the one covering least of the
pins later parts still need, then the smallest sum (D-4Dec.13 rule 9: passives pack by cost). A part with several rows is placed once, against all of them. Reference text is
hidden on the silkscreen (D-14Dec.16). The block's rows are then measured by tools/layout's own check, and one
planted miss proves the check (D-24Nov.4 rule 2).
"""
import importlib.util
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew as K
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
NET, LIBS, OUT, KIND, N = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
ENGINE = Path(sys.argv[6]) if len(sys.argv) > 6 else HERE.parents[2] / 'tools' / 'layout'
sys.path.insert(0, str(ENGINE))
from engine import metrics as M          # noqa: E402

s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(s)
s.loader.exec_module(spec)
MM = K.FromMM
OX, OY = spec.ORIGIN
CHIP = f'U{N}01'
ROWS = [r for r in spec.NEAR if r.get('ic') == CHIP]
while True:                                       # add parts chained to a block part, then theirs
    _mine = {CHIP} | {r['part'] for r in ROWS}
    _more = [r for r in spec.NEAR if r.get('ic') in _mine - {CHIP} and r not in ROWS]
    if not _more:
        break
    ROWS += _more
PARTS = [CHIP] + list(dict.fromkeys(r['part'] for r in ROWS))
FIRST = [f.strip() for f in sys.argv[7].split(',')] if len(sys.argv) > 7 else []    # an order to try, e.g. L101,C104
PARTS = [CHIP] + [p for p in FIRST if p in PARTS] + [p for p in PARTS[1:] if p not in FIRST]
SQUARE = (0, 90, 180, 270)
DIAGONAL = (0, 45, 90, 135, 180, 225, 270, 315)    # D-14Dec.17: 45 degrees where it closes a power loop shortest


def loop_part(ref):
    """A part whose rows name both its pads closes a loop (D-14Dec.15); only it may sit at 45 degrees."""
    return len({p for r in ROWS if r['part'] == ref and r['rule'] == 'pads_to_pins' for p in r['pads']}) > 1

board = K.BOARD()
board.SetCopperLayerCount(spec.COPPER_LAYERS)
t = ET.parse(NET)
nets, pad_net = {}, {}
for n in t.iter('net'):
    ni = K.NETINFO_ITEM(board, n.get('name'))
    board.Add(ni)
    nets[n.get('name')] = ni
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
    fp.Reference().SetVisible(False)            # D-14Dec.16: no part names on the silkscreen by default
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
        pts = [(K.ToMM(o.CPoint(j).x), K.ToMM(o.CPoint(j).y)) for j in range(o.PointCount())]
        if len(pts) >= 3:
            out.append(Polygon(pts).buffer(0))
    return unary_union(out)


def shapes(ref):
    f = fps[ref]
    crt = polyset(f.GetCourtyard(K.F_Crtyd if hasattr(K, 'F_Crtyd') else K.F_CrtYd))
    pads = {}
    for p in f.Pads():
        ps = K.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, K.F_Cu, 0, MM(0.01), K.ERROR_INSIDE)
        pads[p.GetNumber()] = polyset(ps)
    return crt, pads


def put(ref, x, y, rot):
    fps[ref].SetPosition(K.VECTOR2I(MM(OX + x), MM(OY + y)))
    fps[ref].SetOrientationDegrees(rot)


put(CHIP, 0.0, 0.0, 0.0)
placed = {CHIP: shapes(CHIP)}
chip_pads = placed[CHIP][1]


def targets(row):
    """(my pad, the part it is measured to, that part's pins, mm) a row measures."""
    mm, ic = row['mm'], row['ic']
    if row['rule'] == 'pads_to_pins':
        return [(str(p), ic, {str(q) for q in pins}, mm) for p, pins in row['pads'].items()]
    pins = M.rule_pins(row)
    out = []
    for p in fps[row['part']].Pads():
        if not p.GetNetname() or p.GetNetname().endswith('GND'):
            continue
        mine = {q.GetNumber() for q in fps[ic].Pads() if q.GetNetname() == p.GetNetname()
                and (pins is None or q.GetNumber() in pins)}
        if mine:
            out.append((p.GetNumber(), ic, mine, mm))
    return out


report = []
from shapely.affinity import translate as _tr
from shapely.prepared import prep
for k, ref in enumerate(PARTS[1:], 1):
    pairs = [t for row in ROWS if row['part'] == ref for t in targets(row)]
    taken = unary_union([c for c, _ in placed.values()])
    # the chip pins later parts still need, 1 mm out from their pads: a spot covering them scores worse, so an early
    # part doesn't park on a pin a later part must reach (D-24Nov.4 rule 3: the tool before the rule)
    mine = {q for _, ic, pins, _ in pairs if ic == CHIP for q in pins}
    later = {q for r2 in PARTS[k + 1:] for row in ROWS if row['part'] == r2 and row['ic'] == CHIP
             for _, _, pins, _ in targets(row) for q in pins} - mine
    zone = _tr(unary_union([chip_pads[q].buffer(1.0) for q in later if q in chip_pads]), -OX, -OY) if later else None
    ptaken = prep(taken)
    best = None
    for rot in (DIAGONAL if loop_part(ref) else SQUARE):
        put(ref, 0.0, 0.0, rot)                       # shapes once per rotation, then moved in shapely
        crt0, pads0 = shapes(ref)
        crt0 = _tr(crt0, -OX, -OY)
        pads0 = {k: _tr(v, -OX, -OY) for k, v in pads0.items()}
        other = {ic: {k: _tr(v, -OX, -OY) for k, v in placed[ic][1].items()} for _, ic, _, _ in pairs}
        tk = _tr(taken, -OX, -OY)
        for ix in range(-100, 101):
            for iy in range(-100, 101):
                x, y = ix * 0.1, iy * 0.1
                if math.hypot(x, y) > 10.0:
                    continue
                crt = _tr(crt0, x, y)
                if crt.intersects(tk) and crt.intersection(tk).area > 1e-4:
                    continue
                gaps = [min(_tr(pads0[p], x, y).distance(other[ic][q]) for q in pins) for p, ic, pins, _ in pairs]
                over = max(g - mm for g, (_, _, _, mm) in zip(gaps, pairs))
                block = round(crt.intersection(zone).area, 2) if zone is not None and crt.intersects(zone) else 0.0
                key = (over > 0, round(over, 2), block, round(sum(gaps), 2), round(math.hypot(x, y), 2))
                if best is None or key < best[0]:
                    best = (key, x, y, rot, gaps)
    _, x, y, rot, gaps = best
    put(ref, x, y, rot)
    placed[ref] = shapes(ref)
    report.append(f'{ref} at ({x:.1f}, {y:.1f}) {rot} deg: ' + ', '.join(
        f'pad {p} {g:.2f}/{mm} mm' for g, (p, _, _, mm) in zip(gaps, pairs)))

K.SaveBoard(OUT, board)
print('\n'.join(report))

# the check: tools/layout's own near_rules on this block's rows, then one planted miss (D-24Nov.4 rule 2)
bd = M.BoardData(K.LoadBoard(OUT), spec.ORIGIN, (spec.W, spec.H))
sub = type('S', (), {'NEAR': ROWS})
res = M.near_rules(bd, sub)
measured = sum(r['measured'] for r in res)
misses = [m for r in res for m in r['misses']]
print(f'check: {measured} distances in {len(res)} rows, {len(misses)} misses')
for m in misses:
    print('  miss:', m)
import copy
victim = ROWS[0]['part']
b2 = copy.copy(bd)
from shapely.affinity import translate
b2.pads = [dict(d, x=d['x'] + 30, poly={l: translate(g, 30, 0) for l, g in d['poly'].items()}) if d['ref'] == victim else d
           for d in bd.pads]
b2.by_net = {}
for d in b2.pads:
    b2.by_net.setdefault(d['net'], []).append(d)
planted = [m for r in M.near_rules(b2, sub) if r['what'] == victim for m in r['misses']]
print(f'planted miss ({victim} moved 30 mm):', 'caught' if planted else 'NOT CAUGHT', planted[:2])
