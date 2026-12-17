"""Place the whole of Churro from its floor plan, then check it (run with KiCad 9's Python, pcbnew and shapely).

    python3 place_board.py NETLIST LIBDIR OUT.kicad_pcb LENGTH [ENGINE] [J401=x] [J605=x]

The three channel strips (spec.STRIP_TEMPLATE) go along the top long edge and their charger blocks
(spec.CHARGER_TEMPLATE, turned spec.BLOCK_TURN degrees) below them, where spec.FLOOR puts them. The bottom long edge
then takes the 5 V input connector J401 and Burrito's lead J605, mating faces on the edge, the three LEDs in a row
beside J605, and the rest (the input parts by J401, the TCA9535 and its pull-ups by J605, the ADS1115 and the LED
drivers) is placed greedily in the free board: each part at
every 90 degree rotation on a 0.25 mm grid near the pads it connects to, no courtyard overlap, inside the rail bands;
the spot that best meets its rows wins, then the shortest connections. LENGTH is the board's length in mm. Reference
text is hidden (D-14Dec.16). Every row of spec.NEAR is then measured by tools/layout's own check, with one planted
miss.
"""
import importlib.util
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew as K
from shapely.affinity import translate as _tr
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
NET, LIBS, OUT, LENGTH = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
ENGINE = Path(sys.argv[5]) if len(sys.argv) > 5 else HERE.parents[2] / 'tools' / 'layout'
EDGE_X = {k: float(v) for k, v in (a.split('=') for a in sys.argv[6:])}   # e.g. J401=48: an edge connector's x
sys.path.insert(0, str(ENGINE))
from engine import metrics as M          # noqa: E402

s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(s)
s.loader.exec_module(spec)
MM = K.FromMM
OX, OY = spec.ORIGIN
W, BAND = spec.W, spec.RAIL_BAND

board = K.BOARD()
board.SetCopperLayerCount(spec.COPPER_LAYERS)
t = ET.parse(NET)
pad_net = {}
for n in t.iter('net'):
    name = n.get('name')
    if name.startswith('unconnected-('):       # the netlist writes a pin name's '/' bare; the schematic, as {slash}
        name = 'unconnected-(' + name[len('unconnected-('):].replace('/', '{slash}')
    ni = K.NETINFO_ITEM(board, name)
    board.Add(ni)
    for node in n.iter('node'):
        pad_net[(node.get('ref'), node.get('pin'))] = ni
fps = {}
for c in t.iter('comp'):
    ref = c.get('ref')
    lib, name = c.find('footprint').text.split(':')
    fp = K.FootprintLoad(f'{LIBS}/{lib}.pretty', name)
    fp.SetFPID(K.LIB_ID(lib, name))               # keep the library link, so KiCad can update from the library
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)            # D-14Dec.16
    fp.SetValue(c.find('value').text)
    fp.SetPath(K.KIID_PATH(c.find('sheetpath').get('tstamps') + c.find('tstamps').text.strip()))
    fp.SetDNP(any(q.get('name') == 'dnp' for q in c.iter('property')))   # the attribute follows the symbol (C602)
    for q in c.iter('property'):                # JLC's part, for the BOM and CPL files (D-17Dec.1), hidden
        if q.get('name') in ('LCSC', 'MPN', 'Manufacturer'):
            fp.SetField(q.get('name'), q.get('value'))
            fp.GetFieldByName(q.get('name')).SetVisible(False)
            fp.GetFieldByName(q.get('name')).SetLayer(K.F_Fab)
    for p in fp.Pads():
        if (ref, p.GetNumber()) in pad_net:
            p.SetNet(pad_net[(ref, p.GetNumber())])
    board.Add(fp)
    fps[ref] = fp

# the outline
for (a, b) in [((0, 0), (W, 0)), ((W, 0), (W, LENGTH)), ((W, LENGTH), (0, LENGTH)), ((0, LENGTH), (0, 0))]:
    sh = K.PCB_SHAPE(board)
    sh.SetShape(K.SHAPE_T_SEGMENT)
    sh.SetStart(K.VECTOR2I(MM(OX + a[0]), MM(OY + a[1])))
    sh.SetEnd(K.VECTOR2I(MM(OX + b[0]), MM(OY + b[1])))
    sh.SetLayer(K.Edge_Cuts)
    sh.SetWidth(MM(0.05))
    board.Add(sh)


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


def padpolys(ref):
    out = {}
    for p in fps[ref].Pads():
        if not p.GetNumber():
            continue
        ps = K.SHAPE_POLY_SET()
        p.TransformShapeToPolygon(ps, K.F_Cu, 0, MM(0.01), K.ERROR_INSIDE)
        out.setdefault(p.GetNumber(), []).append(polyset(ps))
    return {k: unary_union(v) for k, v in out.items()}


def fab_extent(ref):
    put(ref, 0.0, 0.0, 0.0)
    bbs = [g.GetBoundingBox() for g in fps[ref].GraphicalItems() if g.GetLayer() == K.F_Fab]
    return min(K.ToMM(b.GetTop()) for b in bbs) - OY, max(K.ToMM(b.GetBottom()) for b in bbs) - OY


placed = {}
report = []

# 1. the strips along the top edge
for n, parts in spec.STRIP_TEMPLATE.items():
    sx = spec.FLOOR[n]['strip_x']
    for ref, (x, y, rot) in parts.items():
        put(ref, sx + x, y, rot)
        placed[ref] = crt(ref)

# 2. the charger blocks, turned, below their strips
th = math.radians(spec.BLOCK_TURN)
for n in (1, 2, 3):
    chip = f'U{n}01'
    refs = {chip: (0.0, 0.0, 0.0), **{f'{k[0]}{n}{k[1:]}': v for k, v in spec.CHARGER_TEMPLATE.items()}}
    turned = {}
    for ref, (x, y, rot) in refs.items():
        # KiCad turns counter-clockwise on screen with y down: (x, y) -> (x cos + y sin, -x sin + y cos)
        turned[ref] = (x * math.cos(th) + y * math.sin(th), -x * math.sin(th) + y * math.cos(th),
                       (rot + spec.BLOCK_TURN) % 360)
    for ref, (x, y, rot) in turned.items():
        put(ref, x, y, rot)
    bx0 = min(crt(r).bounds[0] for r in turned)
    by0 = min(crt(r).bounds[1] for r in turned)
    dx, dy = spec.FLOOR[n]['block_left'] - bx0, spec.FLOOR[n]['block_top'] - by0
    for ref, (x, y, rot) in turned.items():
        put(ref, x + dx, y + dy, rot)
        placed[ref] = crt(ref)

# 3. the bottom edge and the band
inside = box(BAND, 0.0, W - BAND, LENGTH)
EDGE_CU = 0.4                                     # copper to board edge, Churro.kicad_pro (JLC, as Burrito)
pads_of = {}


def centres(ref):
    out = []
    for p in fps[ref].Pads():
        if p.GetNetname() and not p.GetNetname().endswith('GND'):
            out.append((p.GetNetname(), K.ToMM(p.GetPosition().x) - OX, K.ToMM(p.GetPosition().y) - OY))
    return out


net_pts = {}
for ref in placed:
    for net, x, y in centres(ref):
        net_pts.setdefault(net, []).append((x, y))
ROWS = spec.NEAR
pp = {r: padpolys(r) for r in placed}


def row_pairs(ref):
    out = []
    for row in ROWS:
        if row.get('part') != ref and row.get('ic') != ref:
            continue
        other = row['ic'] if row['part'] == ref else row['part']
        if other not in placed or other == ref:
            continue
        if row['rule'] == 'pads_to_pins':
            for pad, pins in row['pads'].items():
                out.append((row['part'] == ref, str(pad), other, {str(q) for q in pins}, row['mm']))
            continue
        pins = M.rule_pins(row)
        part, ic = row['part'], row['ic']
        for p in fps[part].Pads():
            if not p.GetNetname() or p.GetNetname().endswith('GND'):
                continue
            mine = {q.GetNumber() for q in fps[ic].Pads() if q.GetNetname() == p.GetNetname()
                    and (pins is None or q.GetNumber() in pins)}
            if not mine:
                continue
            if part == ref:
                out.append((True, p.GetNumber(), ic, mine, row['mm']))
            else:
                for q in mine:
                    out.append((False, q, part, {p.GetNumber()}, row['mm']))
    return out


def place_free(ref, rots=(0, 90, 180, 270), edge=None, wide=False):
    """Greedy spot for one part; edge=('bottom', face) pins its mating face to the bottom edge."""
    taken = unary_union(list(placed.values()))
    pairs = row_pairs(ref)
    # search round the parts its rows name, else round the pads it connects to
    anchors = [pp[o][q].centroid for _, _, o, qs, _ in pairs for q in qs if q in pp[o]]
    targets = [(a.x, a.y) for a in anchors] or [pt for net, _, _ in centres(ref) for pt in net_pts.get(net, [])]
    cx = sum(p[0] for p in targets) / len(targets) if targets else W / 2
    cy = sum(p[1] for p in targets) / len(targets) if targets else LENGTH - 8
    best = None
    for rot in rots:
        put(ref, 0.0, 0.0, rot)
        c0 = crt(ref)
        p0 = padpolys(ref)
        cen0 = centres(ref)
        if edge:
            ys = [LENGTH - edge]
            xs = [EDGE_X[ref]] if ref in EDGE_X else [BAND + 0.25 * i for i in range(int((W - 2 * BAND) / 0.25) + 1)]
        elif wide:                                  # the whole board, coarser, when nothing near was free
            xs = [BAND + 0.5 * i for i in range(int((W - 2 * BAND) / 0.5) + 1)]
            ys = [0.5 * i for i in range(int(LENGTH / 0.5) + 1)]
        else:
            xs = [cx + 0.25 * i for i in range(-60, 61)]
            ys = [cy + 0.25 * i for i in range(-60, 61)]
        for x in xs:
            for y in ys:
                cc = _tr(c0, x, y)
                if not inside.contains(cc) and not edge:
                    continue
                if edge and (cc.bounds[0] < BAND - 1e-6 or cc.bounds[2] > W - BAND + 1e-6):
                    continue
                if not edge and any(_tr(g, x, y).bounds[3] > LENGTH - EDGE_CU for g in p0.values()):
                    continue                            # copper keeps clear of the bottom edge
                if cc.distance(taken) < 0.02:          # KiCad's DRC counts touching courtyards as overlapping
                    continue
                over = 0.0
                for mine, pad, other, pins, mm in pairs:
                    if mine:
                        g = min(_tr(p0[pad], x, y).distance(pp[other][q]) for q in pins if q in pp[other])
                    else:
                        g = min(pp[other][pad].distance(_tr(p0[q], x, y)) for q in pins if q in p0)
                    over = max(over, g - mm)
                wire = 0.0
                for net, px, py in cen0:
                    pts = net_pts.get(net)
                    if pts:
                        wire += min(math.hypot(px + x - a, py + y - b) for a, b in pts)
                key = (over > 0.02, round(max(over, 0), 2), round(wire, 1))
                if best is None or key < best[0]:
                    best = (key, x, y, rot)
    if best is None:
        return None
    _, x, y, rot = best
    put(ref, x, y, rot)
    placed[ref] = crt(ref)
    pp[ref] = padpolys(ref)
    for net, px, py in centres(ref):
        net_pts.setdefault(net, []).append((px, py))
    return best


# the connectors on the bottom edge, mating face on it
j401_top, j401_bot = fab_extent('J401')           # Micro-Fit: the face is the fab outline's top at 0 degrees
j605_top, j605_bot = fab_extent('J605')           # JST GH: the face is the fab outline's bottom at 0 degrees
order = [(r, 'BAND') for r in spec.BAND_TEMPLATE]
LEDS = ('D501', 'D502', 'D503')                   # green, white, amber (D-14Dec.12)
order += [('LEDS', {})]
# the input parts by J401, then the TCA9535 block next to J605, where the I2C arrives (Seán, 15 Dec "2. Oui"),
# then the rest
order += [(r, {}) for r in ('F401', 'D401', 'C401', 'R515', 'R516', 'R517',
                            'C601', 'C505', 'R506', 'R507', 'R508', 'R509', 'R510', 'R511',
                            'U504', 'C504', 'R505', 'R504',
                            'R512', 'R513', 'R514')]


def place_leds():
    """The LED block on the bottom edge, just right of J605 (Seán, 15 Dec: "1. Défaut", in a row at the bottom edge
    beside J605, labels beside them; "2. Oui", each driver beside its LED): one column per LED, the LED at the edge
    with its cathode up, its N-MOSFET right above it with the drain down, the LED's colour on the silkscreen beside it
    (D-4Dec.11, 1 mm text, D-4Dec.10). Columns 0.02 mm apart; copper 0.4 mm from the edge."""
    def rot_where(ref, test):
        for r in (0, 90, 180, 270):
            put(ref, 0.0, 0.0, r)
            pads = {p.GetNumber(): (K.ToMM(p.GetPosition().x), K.ToMM(p.GetPosition().y)) for p in fps[ref].Pads()}
            if test(pads):
                return r
        return 0
    x = placed['J605'].bounds[2] + 0.02
    for k, ref in enumerate(LEDS, 1):
        q = f'Q50{k}'
        lr = rot_where(ref, lambda p: p['1'][1] < p['2'][1] - 0.5)          # cathode up
        qr = rot_where(q, lambda p: p['3'][1] > max(p['1'][1], p['2'][1]))  # drain down
        put(ref, 0.0, 0.0, lr)
        lc = crt(ref)
        put(q, 0.0, 0.0, qr)
        qc = crt(q)
        width = max(lc.bounds[2] - lc.bounds[0], qc.bounds[2] - qc.bounds[0])
        cx = x + width / 2
        ly = LENGTH - 1.65
        put(ref, cx - (lc.bounds[0] + lc.bounds[2]) / 2, ly, lr)
        ltop = crt(ref).bounds[1]
        put(q, cx - (qc.bounds[0] + qc.bounds[2]) / 2, ltop - 0.02 - qc.bounds[3], qr)
        for r in (ref, q):
            placed[r] = crt(r)
            pp[r] = padpolys(r)
            for net, px, py in centres(r):
                net_pts.setdefault(net, []).append((px, py))
        report.append(f'{ref} and {q}: LED column at x {cx:.2f}')
        label = spec.LED_LABELS.get(ref)
        if label:
            tx = K.PCB_TEXT(board)
            tx.SetText(label)
            tx.SetLayer(K.F_SilkS)
            tx.SetTextSize(K.VECTOR2I(MM(1.0), MM(1.0)))
            tx.SetTextThickness(MM(0.15))
            lb = placed[ref].bounds
            top = min((q.GetPosition() for q in fps[ref].Pads()), key=lambda v: v.y)     # level with the upper pad
            tx.SetPosition(K.VECTOR2I(MM(OX + lb[0] - 0.8), top.y))
            board.Add(tx)
        x += width + 0.02
    return True


failed = []
for ref, kw in order:
    if ref == 'LEDS':
        place_leds()
        continue
    if kw == 'BAND':
        x, up, rot = spec.BAND_TEMPLATE[ref]
        put(ref, x, LENGTH - up, rot)
        placed[ref] = crt(ref)
        pp[ref] = padpolys(ref)
        for net, px, py in centres(ref):
            net_pts.setdefault(net, []).append((px, py))
        report.append(f'{ref} at ({x:.2f}, {LENGTH - up:.2f}) {rot} deg (band template)')
        continue
    if ref in spec.PINNED:
        x, y, rot = spec.PINNED[ref]
        put(ref, x, y, rot)
        placed[ref] = crt(ref)
        pp[ref] = padpolys(ref)
        for net, px, py in centres(ref):
            net_pts.setdefault(net, []).append((px, py))
        report.append(f'{ref} at ({x:.2f}, {y:.2f}) {rot} deg (pinned)')
        continue
    b = place_free(ref, **kw)
    if b is None and not kw:
        b = place_free(ref, wide=True)
    if b is None:
        failed.append(ref)
    else:
        report.append(f'{ref} at ({b[1]:.2f}, {b[2]:.2f}) {b[3]} deg: worst over {b[0][1]} mm, wire {b[0][2]} mm')
print('\n'.join(report))
if failed:
    print('NO ROOM:', failed)
left = [r for r in fps if r not in placed and r not in spec.TP_TEMPLATE      # test points go on below
        and r not in spec.TS_SERIES_TEMPLATE]                               # and the TS resistors after the pull-ups
if left:
    print('not placed:', left)



def silk(text, x, y, layer, size=1.0, side='centre', spacing=1.0):
    """Silkscreen text whose edge (side 'left': its right end; 'right': its left end) or centre sits at x."""
    tx = K.PCB_TEXT(board)
    tx.SetText(text)
    tx.SetLineSpacing(spacing)
    tx.SetLayer(layer)
    tx.SetTextSize(K.VECTOR2I(MM(size), MM(size)))
    tx.SetTextThickness(MM(0.15 if size <= 1.0 else 0.18))
    tx.SetMirrored(layer == K.B_SilkS)
    tx.SetPosition(K.VECTOR2I(MM(OX + x), MM(OY + y)))
    board.Add(tx)
    w = K.ToMM(tx.GetBoundingBox().GetWidth())
    dx = {'left': -w / 2, 'right': w / 2, 'centre': 0.0}[side]
    tx.SetPosition(K.VECTOR2I(MM(OX + x + dx), MM(OY + y)))
    return tx


def triangle(x, y, point, layer=K.F_SilkS, s=0.3):
    """A filled silkscreen triangle, centred at (x, y), its tip pointing 'left', 'right', 'up' or 'down' at pin 1."""
    ux, uy = {'right': (1, 0), 'left': (-1, 0), 'down': (0, 1), 'up': (0, -1)}[point]
    pts = [(x + ux * s, y + uy * s), (x - ux * s + uy * s, y - uy * s + ux * s),
           (x - ux * s - uy * s, y - uy * s - ux * s)]
    sh = K.PCB_SHAPE(board)
    sh.SetShape(K.SHAPE_T_POLY)
    sh.SetPolyPoints([K.VECTOR2I(MM(OX + px), MM(OY + py)) for px, py in pts])
    sh.SetFilled(True)
    sh.SetWidth(MM(0.1))
    sh.SetLayer(layer)
    board.Add(sh)


# The test points on the top, each numbered beside it (spec.TP_TEMPLATE)
tps = {}
for ref, (x, y, name, side, *gap) in spec.TP_TEMPLATE.items():
    gap = gap[0] if gap else 0.95
    put(ref, x, y, 0)
    tps[ref] = polyset(fps[ref].GetCourtyard(K.F_CrtYd))
    lx, ly = {'left': (x - 0.95, y), 'right': (x + 0.95, y)}.get(side, (x, y))     # past the 0.76 mm ring
    tx = silk(name, lx, ly, K.F_SilkS, side=side if side in ('left', 'right') else 'centre')
    if side == 'up':
        tx.SetTextAngleDegrees(90)
    ps = K.SHAPE_POLY_SET()                     # the box silkcheck.py measures
    tx.TransformShapeToPolygon(ps, K.F_SilkS, 0, MM(0.002), K.ERROR_INSIDE)
    bb = ps.BBox()
    l, t, r, btm = (K.ToMM(bb.GetLeft()) - OX, K.ToMM(bb.GetTop()) - OY, K.ToMM(bb.GetRight()) - OX,
                    K.ToMM(bb.GetBottom()) - OY)
    dx, dy = {'below': (0, y + gap - t), 'above': (0, y - gap - btm), 'up': (x + gap - l, y - (t + btm) / 2),
              'left': (x - gap - r, 0), 'right': (x + gap - l, 0)}.get(side, (0, 0))
    # the box starts 0.95 mm (or gap) from the pad's centre, past the 0.76 mm ring
    tx.SetPosition(K.VECTOR2I(tx.GetPosition().x + MM(dx), tx.GetPosition().y + MM(dy)))
# The mounting holes (spec.MOUNTING_HOLES): board-only footprints, their pad on GND
gnd = board.FindNet('GND')
for ref, (x, y) in spec.MOUNTING_HOLES.items():
    h = K.FootprintLoad(f'{LIBS}/MountingHole.pretty', 'MountingHole_3.2mm_M3_ISO14580_Pad')
    h.SetReference(ref)
    h.Reference().SetVisible(False)
    board.Add(h)
    h.SetPosition(K.VECTOR2I(MM(OX + x), MM(OY + y)))
    for q in h.Pads():
        q.SetNet(gnd)
    fps[ref] = h
    placed[ref] = polyset(h.GetCourtyard(K.F_CrtYd))
report.append(f'{len(tps)} test points on the top: ' + ', '.join(tps) + '; holes ' + ', '.join(spec.MOUNTING_HOLES))
# Each connector's name and a pin-1 triangle (spec.CONNECTOR_SILK), and the board's name (spec.BOARD_TEXT)
for ref, c in spec.CONNECTOR_SILK.items():
    p1 = next(p for p in fps[ref].Pads() if p.GetNumber() == '1').GetPosition()
    px, py = K.ToMM(p1.x) - OX, K.ToMM(p1.y) - OY
    silk(c['text'], px + c['at'][0], py + c['at'][1], K.F_SilkS, side=c['side'], spacing=c.get('spacing', 1.0))
    triangle(px + c['mark'][0], py + c['mark'][1], c['point'])
bt = spec.BOARD_TEXT
silk(bt['text'], bt['left'], bt['y'], K.F_SilkS, size=bt['size'], side='right')
wv = spec.BOARD_WAVES                             # three sine waves, 120 degrees apart, as short straight lines
n = round(wv['periods'] * wv['wavelength'] / wv['step'])
for k, yc in enumerate(wv['rows']):
    pts = [(wv['left'] + i * wv['step'],
            yc - wv['amplitude'] * math.sin(2 * math.pi * (i * wv['step'] / wv['wavelength'] - k / 3)))
           for i in range(n + 1)]
    for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
        sh = K.PCB_SHAPE(board)
        sh.SetShape(K.SHAPE_T_SEGMENT)
        sh.SetStart(K.VECTOR2I(MM(OX + xa), MM(OY + ya)))
        sh.SetEnd(K.VECTOR2I(MM(OX + xb), MM(OY + yb)))
        sh.SetWidth(MM(wv['width']))
        sh.SetLayer(K.F_SilkS)
        board.Add(sh)
left = [r for r in fps if r not in placed and r not in tps and r not in spec.TS_SERIES_TEMPLATE]
print('test points and silkscreen added; still not placed:', left or 'none')
# The STAT and PG pull-ups beside the TCA9535's pins (spec.PULLUP_TEMPLATE). Moved after the greedy pass, so no
# other part's place changes; their old places are left empty.
for ref, (pin, dx) in spec.PULLUP_TEMPLATE.items():
    pp1 = next(q for q in fps['U505'].Pads() if q.GetNumber() == str(pin)).GetPosition()
    put(ref, K.ToMM(pp1.x) - OX + dx, K.ToMM(pp1.y) - OY, 0)
    placed[ref] = crt(ref)
    sig, top = (next(q for q in fps[ref].Pads() if q.GetNumber() == n).GetPosition() for n in ('2', '1'))
    assert sig.x > top.x and abs(K.ToMM(sig.y) - K.ToMM(pp1.y)) < 0.01, ref      # signal pad towards the pin
report.append('pull-ups beside the TCA9535: ' + ', '.join(spec.PULLUP_TEMPLATE))
# The TS series resistors (spec.TS_SERIES_TEMPLATE), after the greedy pass so no other part's place changes; each
# turned so its pad 1 (the TS side) faces the named side.
FACE = {'top': lambda a, b: a[1] < b[1] - 0.5, 'left': lambda a, b: a[0] < b[0] - 0.5,
        'right': lambda a, b: a[0] > b[0] + 0.5}
for ref, (x, y, side) in spec.TS_SERIES_TEMPLATE.items():
    for rot in (0, 90, 180, 270):
        put(ref, x, y, rot)
        p = {q.GetNumber(): (K.ToMM(q.GetPosition().x) - OX, K.ToMM(q.GetPosition().y) - OY) for q in fps[ref].Pads()}
        if FACE[side](p['1'], p['2']):
            break
    else:
        raise SystemExit(f'{ref}: no turn puts pad 1 {side}')
    placed[ref] = crt(ref)
    pp[ref] = padpolys(ref)
    print(f'{ref} at ({x:.2f}, {y:.2f}) {rot} deg, pad 1 at ({p["1"][0]:.4f}, {p["1"][1]:.4f})')

# Every part listed in spec.PINNED goes back to its pinned place, whichever pass put it down, so a schematic change
# moves no routed part; the passes above still place any part the table doesn't list.
moved = []
for ref, (x, y, rot) in spec.PINNED.items():
    if ref not in fps:                                  # a pinned part the passes left out is put down here too
        continue
    pos = fps[ref].GetPosition()
    if (abs(K.ToMM(pos.x) - OX - x) > 1e-6 or abs(K.ToMM(pos.y) - OY - y) > 1e-6
            or abs((fps[ref].GetOrientationDegrees() - rot + 180) % 360 - 180) > 1e-6):
        moved.append(ref)
    put(ref, x, y, rot)
    fps[ref].SetPosition(K.VECTOR2I(round((OX + x) * 1e6), round((OY + y) * 1e6)))     # to the nm, as read
    fps[ref].BuildCourtyardCaches()
    placed[ref] = crt(ref)
    pp[ref] = padpolys(ref)
print(f'pinned: {sum(r in placed for r in spec.PINNED)} parts; the passes had put {len(moved)} elsewhere',
      moved[:12] or '')

FIXED = {r for r in placed if r.startswith('J') or r in {f'U{n}01' for n in (1, 2, 3)}}


def separate():
    """KiCad's DRC flags courtyards that touch. Every touching pair is pulled 0.01 mm apart, moving the part that
    isn't a connector or a charger chip (the smaller, if both can move), until none touch."""
    moves = 0
    for _ in range(40):
        touching = [(a, b) for a in placed for b in placed if a < b and placed[a].distance(placed[b]) < 0.005]
        if not touching:
            return moves
        for a, b in touching:
            pa, pb = placed[a], placed[b]
            mover, other = (b, a) if (a in FIXED or (b not in FIXED and pb.area < pa.area)) else (a, b)
            if mover in FIXED:
                continue
            m, o = placed[mover].bounds, placed[other].bounds
            gaps = {(1, 0): abs(m[0] - o[2]), (-1, 0): abs(o[0] - m[2]), (0, 1): abs(m[1] - o[3]), (0, -1): abs(o[1] - m[3])}
            (ux, uy), _ = min(gaps.items(), key=lambda kv: kv[1])
            pos = fps[mover].GetPosition()
            put(mover, K.ToMM(pos.x) - OX + 0.01 * ux, K.ToMM(pos.y) - OY + 0.01 * uy,
                fps[mover].GetOrientationDegrees())
            placed[mover] = crt(mover)
            moves += 1
    return moves


print('courtyards separated:', separate(), 'moves of 0.01 mm')
for a in placed:
    for b in placed:
        if a < b and placed[a].distance(placed[b]) < 0.005:
            print(f'courtyard overlap or touch: {a} and {b}')


def tidy_silk():
    """Footprint silk lines (spec.SILK_EDGE, SILK_GAP, WASHER): each line is cut to stay SILK_EDGE inside the board
    edge and out of each mounting hole's washer circle, its round ends included, and dropped if nothing is left; then,
    of two parts' lines closer than SILK_GAP, the later reference's goes. Prints what it changed."""
    washers = unary_union([Point(c).buffer(spec.WASHER, 64) for c in spec.MOUNTING_HOLES.values()])
    inner = lambda w: box(spec.SILK_EDGE + w / 2, spec.SILK_EDGE + w / 2, W - spec.SILK_EDGE - w / 2,
                          LENGTH - spec.SILK_EDGE - w / 2).difference(washers.buffer(w / 2 + 0.001, 64))
    cut, gone = [], []
    lines = []
    for f in sorted(fps.values(), key=lambda f: f.GetReference()):
        for d in list(f.GraphicalItems()):
            if d.GetLayer() not in (K.F_SilkS, K.B_SilkS) or d.GetShape() != K.SHAPE_T_SEGMENT:
                continue
            w = K.ToMM(d.GetWidth())
            a = (K.ToMM(d.GetStart().x) - OX, K.ToMM(d.GetStart().y) - OY)
            e = (K.ToMM(d.GetEnd().x) - OX, K.ToMM(d.GetEnd().y) - OY)
            seg = LineString([a, e])
            keep = seg.intersection(inner(w))
            if keep.is_empty or keep.length < 1e-6:
                f.Remove(d)
                gone.append(f.GetReference())
                continue
            if keep.length < seg.length - 1e-6:
                parts = [p for p in getattr(keep, 'geoms', [keep]) if p.geom_type == 'LineString' and p.length > 1e-6]
                for k, p in enumerate(parts):         # a line the washer splits goes on as two
                    dd = d if k == 0 else d.Duplicate().Cast()
                    (x0, y0), (x1, y1) = p.coords[0], p.coords[-1]
                    dd.SetStart(K.VECTOR2I(round((OX + x0) * 1e6), round((OY + y0) * 1e6)))
                    dd.SetEnd(K.VECTOR2I(round((OX + x1) * 1e6), round((OY + y1) * 1e6)))
                    if k:
                        f.Add(dd)
                    lines.append((f.GetReference(), dd, dd.GetLayer(), p.buffer(w / 2)))
                cut.append(f.GetReference())
                continue
            lines.append((f.GetReference(), d, d.GetLayer(), seg.buffer(w / 2)))
    print(f'silk at the edge and the washers: {len(cut)} lines cut, {len(gone)} dropped, on', sorted(set(cut + gone)) or 'none')
    drop = {}
    for i, (ra, da, la, ga) in enumerate(lines):
        for rb, db, lb_, gb in lines[i + 1:]:
            if ra != rb and la == lb_ and ga.distance(gb) < spec.SILK_GAP - 1e-6:
                ref, d = (rb, db) if rb > ra else (ra, da)
                drop[id(d)] = (ref, d)
    for ref, d in drop.values():
        fps[ref].Remove(d)
    print(f'silk lines closer than {spec.SILK_GAP} mm: the later part\'s line dropped,', len(drop), 'on',
          sorted({r for r, _ in drop.values()}) or 'none')


tidy_silk()
K.SaveBoard(OUT, board)
bd = M.BoardData(K.LoadBoard(OUT), spec.ORIGIN, (spec.W, LENGTH))
res = M.near_rules(bd, spec)
measured = sum(r['measured'] for r in res)
misses = [m for r in res for m in r['misses']]
print(f'board {W:.0f} x {LENGTH:.1f} mm; check: {measured} distances in {len(res)} rows, {len(misses)} misses')
for m in misses:
    print('  miss:', m)
import copy                                       # noqa: E402
victim = 'C104'
b2 = copy.copy(bd)
b2.pads = [dict(d, x=d['x'] + 30, poly={l: _tr(g, 30, 0) for l, g in d['poly'].items()}) if d['ref'] == victim else d
           for d in bd.pads]
b2.by_net = {}
for d in b2.pads:
    b2.by_net.setdefault(d['net'], []).append(d)
planted = [m for r in M.near_rules(b2, spec) if r['what'] == victim for m in r['misses']]
print(f'planted miss ({victim} moved 30 mm):', 'caught' if planted else 'NOT CAUGHT', planted[:2])
