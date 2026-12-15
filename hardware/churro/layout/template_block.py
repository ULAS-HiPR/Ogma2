"""Place one Churro charger block from its written template, then check it (KiCad 9's Python, pcbnew and shapely).

    python3 template_block.py NETLIST LIBDIR OUT.kicad_pcb N [ENGINE] [--polish]

spec.CHARGER_TEMPLATE gives each part of a charger block a spot relative to its BQ25886 (x, y in mm, rotation in
degrees), keyed by the part's suffix (C04 for C104, C204, C304), so the three channels are laid out identically
(Seán, 3 Dec: repeated channels laid out identically). The template follows TI's layout example (SLUSD88A figure 35)
and is written by hand (Seán, 15 Dec: "3. Oui", Fable's review). This script places it, lists any courtyard overlap,
measures the block's rows with tools/layout's own check and proves the check with one planted miss
(D-24Nov.4 rule 2). Reference text is hidden (D-14Dec.16).

--polish moves one part at a time by up to 1 mm on a 0.05 mm grid, keeping its rotation, while that lowers the
block's total excess over its rows without a courtyard overlap; it prints the moved spots for the template, which
stays the source.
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
args = [a for a in sys.argv[1:] if not a.startswith('--')]
POLISH = '--polish' in sys.argv
NET, LIBS, OUT, N = args[0], args[1], args[2], int(args[3])
ENGINE = Path(args[4]) if len(args) > 4 else HERE.parents[2] / 'tools' / 'layout'
sys.path.insert(0, str(ENGINE))
from engine import metrics as M          # noqa: E402

s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(s)
s.loader.exec_module(spec)
MM = K.FromMM
OX, OY = spec.ORIGIN
CHIP = f'U{N}01'
T = {f'{k[0]}{N}{k[1:]}': v for k, v in spec.CHARGER_TEMPLATE.items()}
ROWS = [r for r in spec.NEAR if r.get('part') in T and (r.get('ic') == CHIP or r.get('ic') in T)]
PARTS = [CHIP] + list(T)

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
missing = [r for r in PARTS if r not in fps]
if missing:
    sys.exit(f'not in the netlist: {missing}')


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


def shapes(ref):
    crt = polyset(fps[ref].GetCourtyard(K.F_CrtYd))
    pads = {}
    for p in fps[ref].Pads():
        ps = K.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, K.F_Cu, 0, MM(0.01), K.ERROR_INSIDE)
        if p.GetNumber():
            pads[p.GetNumber()] = polyset(ps)
    return crt, pads


put(CHIP, 0.0, 0.0, 0.0)
spot = {CHIP: (0.0, 0.0, 0.0), **T}
for ref, (x, y, rot) in T.items():
    put(ref, x, y, rot)
geo = {r: shapes(r) for r in PARTS}


def pairs(row):
    """(part, pad, other, other pins, mm) a row measures, as the check does."""
    out = []
    if row['rule'] == 'pads_to_pins':
        for pad, pins in row['pads'].items():
            out.append((row['part'], str(pad), row['ic'], {str(q) for q in pins}, row['mm']))
        return out
    pins = M.rule_pins(row)
    for p in fps[row['part']].Pads():
        if not p.GetNetname() or p.GetNetname().endswith('GND'):
            continue
        mine = {q.GetNumber() for q in fps[row['ic']].Pads() if q.GetNetname() == p.GetNetname()
                and (pins is None or q.GetNumber() in pins)}
        if mine:
            out.append((row['part'], p.GetNumber(), row['ic'], mine, row['mm']))
    return out


PAIRS = [p for row in ROWS for p in pairs(row)]
TOL = getattr(M, 'GAP_TOL', 0.0)


def excess(g):
    """Total distance over the rows' limits (each pad's gap past its mm plus the check's polygon allowance)."""
    return sum(max(0.0, min(g[a][1][pa].distance(g[b][1][q]) for q in pins) - mm - TOL)
               for a, pa, b, pins, mm in PAIRS)


def overlaps(g, only=None):
    out = []
    refs = list(g)
    for i, a in enumerate(refs):
        for b in refs[i + 1:]:
            if only and only not in (a, b):
                continue
            if g[a][0].intersects(g[b][0]) and g[a][0].intersection(g[b][0]).area > 1e-4:
                out.append((a, b))
    return out


if POLISH:
    moved = True
    while moved:
        moved = False
        base = excess(geo)
        for ref in T:
            x0, y0, rot = spot[ref]
            c0, p0 = geo[ref]
            best = (base, 0.0, 0.0)
            for ix in range(-20, 21):
                for iy in range(-20, 21):
                    dx, dy = ix * 0.05, iy * 0.05
                    g = dict(geo)
                    g[ref] = (_tr(c0, dx, dy), {k: _tr(v, dx, dy) for k, v in p0.items()})
                    if overlaps(g, ref):
                        continue
                    e = excess(g)
                    if e < best[0] - 1e-3:
                        best = (e, dx, dy)
            if best[1] or best[2]:
                _, dx, dy = best
                spot[ref] = (round(x0 + dx, 2), round(y0 + dy, 2), rot)
                put(ref, *spot[ref])
                geo[ref] = shapes(ref)
                moved = True
                base = excess(geo)
    print('polished template:')
    for ref in T:
        print(f"    '{ref[0]}{ref[2:]}': {spot[ref]},")

for a, b in overlaps(geo):
    print(f'courtyard overlap: {a} and {b}')
allc = unary_union([g[0] for g in geo.values()]).bounds
print(f'block: {allc[2] - allc[0]:.1f} x {allc[3] - allc[1]:.1f} mm, chip at ({-allc[0]:.1f}, {-allc[1]:.1f}) from its corner')
K.SaveBoard(OUT, board)

bd = M.BoardData(K.LoadBoard(OUT), spec.ORIGIN, (spec.W, spec.H))
sub = type('S', (), {'NEAR': ROWS})
res = M.near_rules(bd, sub)
measured = sum(r['measured'] for r in res)
misses = [m for r in res for m in r['misses']]
print(f'check: {measured} distances in {len(res)} rows, {len(misses)} misses')
for m in misses:
    print('  miss:', m)
import copy                                       # noqa: E402
victim = f'C{N}04'
b2 = copy.copy(bd)
b2.pads = [dict(d, x=d['x'] + 30, poly={l: _tr(g, 30, 0) for l, g in d['poly'].items()}) if d['ref'] == victim else d
           for d in bd.pads]
b2.by_net = {}
for d in b2.pads:
    b2.by_net.setdefault(d['net'], []).append(d)
planted = [m for r in M.near_rules(b2, sub) if r['what'] == victim for m in r['misses']]
print(f'planted miss ({victim} moved 30 mm):', 'caught' if planted else 'NOT CAUGHT', planted[:2])
