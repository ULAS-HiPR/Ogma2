"""Churro's silkscreen checks, Burrito's rules (standing rules, 1 Dec list, 3 and 9): every silk item on either side,
the board's own texts and marks and each footprint's lines and visible texts, against
  - the board edge: 0.3 mm inside it (all silk);
  - other parts' silk, and the board's other silk: 0.15 mm (all silk);
  - pads on its side: 0.15 mm, and vias: 0.1 mm (the board's texts and marks; a footprint's own lines are the
    library's, as on Burrito, and KiCad's DRC keeps them off exposed copper).
Prints each miss and how many items it measured. Run in KiCad's Python: python3 silkcheck.py BOARD [--plant]
--plant adds a 1 mm silk line 0.1 mm from the top edge and one over a pad first, to prove the checks catch them."""
import sys
import pcbnew as K
from shapely.geometry import Polygon, Point, box
from shapely.ops import unary_union

EDGE, PAD, VIA, SILK = 0.3, 0.15, 0.1, 0.15
W, H = 60.0, 48.0
b = K.LoadBoard(sys.argv[1])
O = 100.0                        # spec.ORIGIN
mm = K.ToMM


def poly(item, layer):
    """The item's exact outline on a layer as a shapely geometry, board mm (KiCad's own polygonisation)."""
    ps = K.SHAPE_POLY_SET()
    item.TransformShapeToPolygon(ps, layer, 0, K.FromMM(0.002), K.ERROR_INSIDE)
    out = []
    for i in range(ps.OutlineCount()):
        o = ps.Outline(i)
        pts = [(mm(o.CPoint(j).x) - O, mm(o.CPoint(j).y) - O) for j in range(o.PointCount())]
        if len(pts) >= 3:
            out.append(Polygon(pts).buffer(0))
    return unary_union(out) if out else None


if '--plant' in sys.argv:
    for a, c in (((10.0, 0.1), (11.0, 0.1)),):
        s = K.PCB_SHAPE(b)
        s.SetShape(K.SHAPE_T_SEGMENT)
        s.SetStart(K.VECTOR2I(K.FromMM(O + a[0]), K.FromMM(O + a[1])))
        s.SetEnd(K.VECTOR2I(K.FromMM(O + c[0]), K.FromMM(O + c[1])))
        s.SetWidth(K.FromMM(0.12))
        s.SetLayer(K.F_SilkS)
        b.Add(s)
    p1 = next(p for f in b.GetFootprints() if f.GetReference() == 'C504' for p in f.Pads())
    s = K.PCB_SHAPE(b)
    s.SetShape(K.SHAPE_T_SEGMENT)
    s.SetStart(p1.GetPosition())
    s.SetEnd(p1.GetPosition() + K.VECTOR2I(K.FromMM(0.3), 0))
    s.SetWidth(K.FromMM(0.12))
    s.SetLayer(K.F_SilkS)
    b.Add(s)

items = []                       # (owner, label, side, geometry)
for d in b.GetDrawings():
    for lay, side in ((K.F_SilkS, 'F'), (K.B_SilkS, 'B')):
        if d.GetLayer() == lay:
            g = poly(d, lay)
            if g is not None:
                items.append(('board', d.GetText() if d.Type() == K.PCB_TEXT_T else 'shape', side, g))
for f in b.GetFootprints():
    ref = f.GetReference()
    for d in list(f.GraphicalItems()) + [f.Reference(), f.Value()]:
        if d.Type() == K.PCB_FIELD_T and not d.IsVisible():
            continue
        for lay, side in ((K.F_SilkS, 'F'), (K.B_SilkS, 'B')):
            if d.GetLayer() == lay:
                g = poly(d, lay)
                if g is not None:
                    items.append((ref, 'text' if d.Type() in (K.PCB_TEXT_T, K.PCB_FIELD_T) else 'line', side, g))
pads = {'F': [], 'B': []}
for f in b.GetFootprints():
    for p in f.Pads():
        for lay, side in ((K.F_Cu, 'F'), (K.B_Cu, 'B')):
            if p.IsOnLayer(lay):
                g = poly(p, lay)
                if g is not None:
                    pads[side].append((f'{f.GetReference()}.{p.GetNumber()}', g))
vias = [Point(mm(v.GetPosition().x) - O, mm(v.GetPosition().y) - O).buffer(mm(v.GetWidth(K.F_Cu)) / 2)
        for v in b.GetTracks() if v.Type() == K.PCB_VIA_T]
inside = box(EDGE, EDGE, W - EDGE, H - EDGE)
misses = []
for i, (own, lab, side, g) in enumerate(items):
    if not g.within(inside):
        misses.append(f'{own} {lab} {side}: within {EDGE} mm of the edge')
    if own == 'board':
        for name, pg in pads[side]:
            d = g.distance(pg)
            if d < PAD - 1e-6:
                misses.append(f'{own} {lab} {side}: {d:.3f} mm from pad {name}')
        for v in vias:
            d = g.distance(v)
            if d < VIA - 1e-6:
                misses.append(f'{own} {lab} {side}: {d:.3f} mm from a via at ({v.centroid.x:.2f}, {v.centroid.y:.2f})')
    for j in range(i + 1, len(items)):
        own2, lab2, side2, g2 = items[j]
        if side2 == side and own2 != own or (own == own2 == 'board' and side2 == side):
            d = g.distance(g2)
            if d < SILK - 1e-6:
                misses.append(f'{own} {lab} {side} and {own2} {lab2}: {d:.3f} mm')
for m in misses:
    print('  miss:', m)
print(f'silkscreen: {len(items)} items ({sum(o == "board" for o, *_ in items)} of the board\'s own) against '
      f'{sum(len(v) for v in pads.values())} pads and {len(vias)} vias, {len(misses)} misses')
