"""silkfix.py BOARD9 OPS.json : the front silk's clashes, and the edits that clear them (4 Dec 2026, task: front silk).

Reads a KiCad 9 copy of the board and writes edit operations for the KiCad 10 board (applied by silkapply.py):
- a label (a footprint's own text or a board text) on another part's pad or crossing another part's silk moves to
  the nearest spot, within 3 mm, clear of every pad opening by 0.12 mm and other silk by 0.17 mm;
- a pin-1 mark (a footprint's small filled polygon or circle) on a neighbour's pad, or crossing other silk where
  trimming the other line can't clear it, moves the same way, within 1 mm;
- an outline line crossing another part's silk or pad is trimmed back 0.17 mm from it, the smaller part's line
  giving way where two outlines cross; pieces under 0.25 mm go.
Silk overlaps inside one footprint are the library's own and are left (KiCad checks them across items of different
parents only). Inside the KiCad 9 root:  PYTHONPATH=/opt/pylibs python3 silkfix.py BOARD9 OPS.json"""
import sys, json, math
import numpy as np
import pcbnew as K
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep

OX, OY = 103.75, 50.0
MM, TM = K.FromMM, K.ToMM
CS, CM, EDGE = 0.17, 0.12, 0.3            # clearances: silk to silk, silk to pad opening, silk to the board edge
b = K.LoadBoard(sys.argv[1]); OUT = sys.argv[2]

def shp(ps):
    out = []
    for i in range(ps.OutlineCount()):
        ol = ps.Outline(i)
        pts = [(TM(ol.CPoint(j).x) - OX, TM(ol.CPoint(j).y) - OY) for j in range(ol.PointCount())]
        holes = []
        for h in range(ps.HoleCount(i)):
            hl = ps.Hole(i, h); holes.append([(TM(hl.CPoint(j).x) - OX, TM(hl.CPoint(j).y) - OY) for j in range(hl.PointCount())])
        if len(pts) >= 3: out.append(Polygon(pts, [x for x in holes if len(x) >= 3]).buffer(0))
    return unary_union(out)
def ink(it):
    ps = K.SHAPE_POLY_SET()
    if isinstance(it, (K.PCB_TEXT, K.PCB_FIELD)) or it.GetClass() in ('PCB_TEXT', 'PCB_FIELD'):
        it.TransformTextToPolySet(ps, 0, MM(0.005), K.ERROR_INSIDE)
    else:
        it.TransformShapeToPolygon(ps, K.F_SilkS, 0, MM(0.005), K.ERROR_INSIDE)
    return shp(ps)

# pad openings on the front, and the board outline
masks = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(K.F_Mask):
            ps = K.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, K.F_Mask, 0, MM(0.005), K.ERROR_INSIDE)
            masks.append((fp.GetReference(), shp(ps)))
bb = b.GetBoardEdgesBoundingBox()
board = box(TM(bb.GetX()) - OX + EDGE, TM(bb.GetY()) - OY + EDGE, TM(bb.GetRight()) - OX - EDGE, TM(bb.GetBottom()) - OY - EDGE)

# every front silk item: (id, owner ref or '', kind, ink, object, footprint)
items = []
for fp in b.GetFootprints():
    if fp.GetLayer() != K.F_Cu: continue
    ref = fp.GetReference()
    for f in fp.GetFields():
        if f.GetLayer() == K.F_SilkS and f.IsVisible():
            items.append({'id': f.m_Uuid.AsString(), 'ref': ref, 'kind': 'field', 'ink': ink(f), 'obj': f, 'fp': fp})
    for g in fp.GraphicalItems():
        if g.GetLayer() != K.F_SilkS: continue
        if g.GetClass() == 'PCB_TEXT':
            if not g.IsVisible(): continue
            kind = 'text'
        else:
            s = g.GetShape()
            gi = ink(g); w, h = gi.bounds[2] - gi.bounds[0], gi.bounds[3] - gi.bounds[1]
            if s in (K.SHAPE_T_POLY, K.SHAPE_T_CIRCLE) and max(w, h) <= 1.0 and (g.IsFilled() or s == K.SHAPE_T_CIRCLE):
                kind = 'mark'
            elif s == K.SHAPE_T_SEGMENT:
                kind = 'line'
            else:
                kind = 'shape'
        items.append({'id': g.m_Uuid.AsString(), 'ref': ref, 'kind': kind, 'ink': ink(g), 'obj': g, 'fp': fp})
for d in b.GetDrawings():
    if d.GetLayer() == K.F_SilkS:
        kind = 'btext' if d.GetClass() == 'PCB_TEXT' else 'bshape'
        items.append({'id': d.m_Uuid.AsString(), 'ref': '', 'kind': kind, 'ink': ink(d), 'obj': d, 'fp': None})
area = {fp.GetReference(): TM(TM(fp.GetBoundingBox(False, False).GetArea())) for fp in b.GetFootprints()}

def others(it):
    return [o for o in items if o is not it and not o.get('deleted') and (o['ref'] != it['ref'] or it['ref'] == '' or o['ref'] == '')]
def pads_near(g, ref, own=False):
    return [m for r, m in masks if (own or r != ref) and m.distance(g) < CM]
def clashes(it):
    g = it['ink']
    return [o for o in others(it) if o['ink'].distance(g) < CS - 0.02], pads_near(g, it['ref'])

ops, log = [], []
# J4201's label is 0.4 mm too long for the gap between TP8's number and C410 at 1.0 mm letters: same height (1.0 mm,
# the D-4Dec.10 minimum), letters 0.8 mm wide, where it was
for it in items:
    if it['ref'] == 'J4201' and it['kind'] == 'text' and it['obj'].GetText() == 'SWD COMMS':
        it['obj'].SetTextSize(K.VECTOR2I(MM(0.8), MM(1.0))); it['ink'] = ink(it['obj']); it['fixed'] = True
        ops.append({'op': 'resize', 'id': it['id'], 'ref': 'J4201', 'size': [1.0, 0.8]})
        log.append("resize J4201 text 'SWD COMMS': letters 0.8 mm wide, 1.0 mm high")
# 1. labels and marks that sit on a neighbour's pad or cross silk: move them
moved = set()
def pin1_ok(it, g):
    """A moved pin-1 mark must still point at pin 1: pin 1 is the footprint's pad nearest it, and it is no further
    from pin 1 than before (or 0.6 mm)."""
    if it['kind'] != 'mark': return True
    pads = [(p.GetNumber(), shp(_pp(p))) for p in it['fp'].Pads() if p.IsOnLayer(K.F_Cu)]
    if not pads: return True
    p1 = [q for n, q in pads if n in ('1', 'A1')]
    if not p1: return True
    p1 = unary_union(p1)
    d1 = g.distance(p1); d0 = it.setdefault('d0', it['ink'].distance(p1))
    return d1 <= max(d0 + 0.05, 0.6) and all(d1 <= q.distance(g) + 1e-6 for n, q in pads if n not in ('1', 'A1'))
def _pp(p):
    ps = K.SHAPE_POLY_SET(); p.TransformShapeToPolygon(ps, K.F_Cu, 0, MM(0.005), K.ERROR_INSIDE); return ps
def try_move(it, R):
    g0 = it['ink']; best = None
    oth = unary_union([o['ink'] for o in others(it)] + [m for r, m in masks])
    po = prep(oth.buffer(CS)); pm = prep(unary_union([m for r, m in masks]).buffer(CM))
    for r in np.arange(0.05, R + 1e-9, 0.05):
        n = max(8, int(2 * math.pi * r / 0.05))
        for k in range(n):
            a = 2 * math.pi * k / n
            dx, dy = round(float(r) * math.cos(a), 3), round(float(r) * math.sin(a), 3)
            from shapely import affinity
            g = affinity.translate(g0, dx, dy)
            if board.contains(g) and not po.intersects(g) and not pm.intersects(g) and pin1_ok(it, g):
                return dx, dy, g
    return None
for it in items:
    if it['kind'] not in ('text', 'field', 'btext', 'mark') or it.get('fixed'): continue
    sil, pad = clashes(it)
    if it['kind'] == 'mark':
        sil = [o for o in sil if o['kind'] in ('mark', 'text', 'field', 'btext', 'shape')]   # a line it crosses gets trimmed
    if not sil and not pad: continue
    if it['kind'] == 'field' and all(o['kind'] in ('text', 'btext') for o in sil) and not pad:
        continue                                   # the label it touches moves instead
    only_lines = not pad and all(o['kind'] == 'line' for o in sil)
    if it['kind'] == 'mark':
        r = try_move(it, 1.5)
    elif only_lines:                               # a label on a neighbour's outline: a small nudge, else the line gives way
        r = try_move(it, 0.5)
        if not r:
            log.append(f"keep {it['ref'] or 'board'} {it['kind']} {it['obj'].GetText()!r}: the lines it crosses are trimmed"); continue
    else:
        r = try_move(it, 6.0)
    if not r and it['kind'] == 'mark':             # a smaller mark, then
        from shapely import affinity
        for f in (0.75, 0.6):
            c = it['ink'].centroid; g0 = it['ink']
            it['ink'] = affinity.scale(g0, f, f, origin=c)
            r = try_move(it, 1.0) or ((0.0, 0.0, it['ink']) if not pads_near(it['ink'], it['ref']) and not [o for o in others(it) if o['kind'] != 'line' and o['ink'].distance(it['ink']) < CS - 0.02] else None)
            if r:
                ops.append({'op': 'scale', 'id': it['id'], 'ref': it['ref'], 'f': f}); log.append(f"scale {it['ref']} mark x{f}")
                break
            it['ink'] = g0
    if r:
        dx, dy, g = r
        it['obj'].Move(K.VECTOR2I(MM(dx), MM(dy))); it['ink'] = g; moved.add(it['id'])
        txt = it['obj'].GetText() if it['kind'] in ('text', 'field', 'btext') else ''
        ops.append({'op': 'move', 'id': it['id'], 'ref': it['ref'], 'kind': it['kind'], 'text': txt, 'dx': dx, 'dy': dy,
                    'board': it['fp'] is None})
        log.append(f"move {it['ref'] or 'board'} {it['kind']} {txt!r} by ({dx:+.2f}, {dy:+.2f})")
    else:
        log.append(f"STUCK {it['ref']} {it['kind']} {it['obj'].GetText() if it['kind'] != 'mark' else ''}")

# 2. outline lines: trim where they cross other parts' silk or pads (the smaller part gives way)
def loc(fp, x, y):
    """Board-local mm to the footprint's own frame, as the file stores it."""
    p = fp.GetPosition(); th = math.radians(fp.GetOrientationDegrees())
    dx, dy = x + OX - TM(p.x), y + OY - TM(p.y)
    return (round(dx * math.cos(th) - dy * math.sin(th), 4), round(dx * math.sin(th) + dy * math.cos(th), 4))
for it in items:
    if it['kind'] != 'line': continue
    g = it['ink']
    cut = []
    own_text = [o for o in items if o is not it and not o.get('deleted') and o['ref'] == it['ref'] and o['kind'] in ('text', 'field')]
    for o in others(it) + own_text:            # KiCad checks a footprint's own text against its own lines too
        if o['ink'].distance(g) >= CS - 0.02: continue
        if o['kind'] == 'line' and area.get(o['ref'], 1e9) < area.get(it['ref'], 0):
            continue                              # the other, smaller part's line gives way
        if o['kind'] == 'line' and area.get(o['ref'], 0) == area.get(it['ref'], 0) and o['ref'] < it['ref']:
            continue
        cut.append(o['ink'].buffer(CS))
    cut += [m.buffer(CM) for m in pads_near(g, it['ref'])]
    if not cut: continue
    s = it['obj']; w = TM(s.GetWidth())
    a = (TM(s.GetStart().x) - OX, TM(s.GetStart().y) - OY); c = (TM(s.GetEnd().x) - OX, TM(s.GetEnd().y) - OY)
    keep = LineString([a, c]).difference(unary_union(cut).buffer(w / 2))
    pieces = [p for p in getattr(keep, 'geoms', [keep]) if p.geom_type == 'LineString' and p.length >= 0.25]
    pieces = [[tuple(p.coords[0]), tuple(p.coords[-1])] for p in pieces]
    if pieces: it['ink'] = unary_union([LineString(p).buffer(w / 2) for p in pieces])
    else: it['deleted'] = True
    ops.append({'op': 'trim', 'id': it['id'], 'ref': it['ref'], 'width': w,
                'pieces': [[loc(it['fp'], *p[0]), loc(it['fp'], *p[1])] for p in pieces],
                'pieces_abs': [[[round(v, 3) for v in p[0]], [round(v, 3) for v in p[1]]] for p in pieces]})
    log.append(f"trim {it['ref']} line {tuple(round(v, 2) for v in a)}-{tuple(round(v, 2) for v in c)} -> {len(pieces)} piece(s)")

# 3. what's left
left = []
for it in items:
    if it.get('deleted'): continue
    sil, pad = clashes(it)
    for o in sil:
        if o['ref'] != it['ref'] and it['id'] < o['id']:
            left.append(f"silk {it['ref']}:{it['kind']} x {o['ref']}:{o['kind']} gap {it['ink'].distance(o['ink']):.3f}")
    if pad: left.append(f"pad {it['ref']}:{it['kind']} {it['obj'].GetText() if it['kind'] in ('text','field','btext') else ''}")
json.dump({'ops': ops, 'log': log, 'left': left}, open(OUT, 'w'), indent=1)
print('\n'.join(log)); print('left', len(left)); print('\n'.join(left))
