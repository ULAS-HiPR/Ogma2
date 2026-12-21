"""add_back_line.py: "In Claude we trust" on Burrito's back silk (D-21Dec.4), as text edits to the KiCad 10 board.

Two lines, 2.0 mm letters, right of the parts list under the logo, where only waves were. Every other mark on the
back stays as it is: the waves within ZONE of the new text are taken out and drawn again by tools/layout/engine/art.py's
own rule (a wave breaks into dashes, then dots, then nothing as it nears ink), so the text sits in them as the rest does.

    python3 add_back_line.py plan BOARD9 PLAN.json [--no-text]   (in KiCad 9's root; BOARD9 from kicad/conv9.py)
    python3 add_back_line.py apply BOARD10 PLAN.json             (any Python 3; edits the KiCad 10 board as text)

`plan --no-text` redraws the zone with no text, to compare with the board as it stands. ENGINE (default ../../../../tools/layout)
is the folder that holds engine/art.py.
"""
import json
import math
import os
import re
import sys
import uuid

LINES = ('In Claude', 'we trust')
HEIGHT, STROKE, PITCH = 2.0, 0.3, 3.2          # mm
CENTRE = (50.76, 64.85)                        # of the ink, bottom view: u from the left as seen from below, v down
ZONE = 2.3                                     # waves this near the text's box are redrawn (they start to break at 2.1)
W, H, OX, OY = 60.0, 126.95, 103.75, 50.0
NS = uuid.UUID('9f0c7f2e-1c52-4f7b-8d3a-21dec2026a01')


def plan(board9, out, with_text):
    import numpy as np
    import pcbnew as K
    from shapely import affinity
    from shapely.geometry import LineString, Point, box
    from shapely.ops import unary_union
    sys.path.insert(0, os.environ.get('ENGINE', os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 4, 'tools', 'layout')))
    from engine import art as A

    b = K.LoadBoard(board9)

    class Rec(A.Pen):                          # records instead of drawing
        def _add(self, s, fill=False, width=None):
            self.n += 1
            return s

    P = Rec(b, (OX, OY), (W, H), K.B_SilkS)
    # the back's ink as it stands, less the waves (0.2 mm lines, and the dots on their grid)
    waves, others = [], []
    for d in b.GetDrawings():
        if d.GetLayer() != K.B_SilkS:
            continue
        if d.GetClass() == 'PCB_SHAPE' and d.GetShape() == K.SHAPE_T_SEGMENT and abs(K.ToMM(d.GetWidth()) - A.WAVE) < 1e-6:
            waves.append((d, LineString([P.UV(d.GetStart()), P.UV(d.GetEnd())])))
        elif d.GetClass() == 'PCB_SHAPE' and d.GetShape() == K.SHAPE_T_CIRCLE:
            waves.append((d, Point(P.UV(d.GetCenter()))))
        else:
            others.append(d)
    rows = {}
    for d in others:
        ps = K.SHAPE_POLY_SET()
        if d.GetClass() == 'PCB_TEXT':
            d.TransformTextToPolySet(ps, 0, K.FromMM(0.01), K.ERROR_INSIDE)
            g = A.uv_geom(ps, P.UV)
            P.texts.append(g)
            rows.setdefault(round(K.ToMM(d.GetPosition().y), 2), []).append(g)
        else:
            d.TransformShapeToPolygon(ps, K.B_SilkS, 0, K.FromMM(0.01), K.ERROR_INSIDE)
            P.polys.append(A.uv_geom(ps, P.UV))
    # the text: ink measured, then placed so the ink's centre is CENTRE
    items, ink = [], []
    for i, t in enumerate(LINES):
        x = K.PCB_TEXT(b)
        x.SetText(t); x.SetLayer(K.B_SilkS); x.SetMirrored(True)
        x.SetTextSize(K.VECTOR2I(K.FromMM(HEIGHT), K.FromMM(HEIGHT))); x.SetTextThickness(K.FromMM(STROKE))
        x.SetHorizJustify(K.GR_TEXT_H_ALIGN_CENTER); x.SetVertJustify(K.GR_TEXT_V_ALIGN_CENTER)
        x.SetPosition(P.V(0, i * PITCH))
        ps = K.SHAPE_POLY_SET(); x.TransformTextToPolySet(ps, 0, K.FromMM(0.004), K.ERROR_INSIDE)
        g = A.uv_geom(ps, P.UV); du = -(g.bounds[0] + g.bounds[2]) / 2
        items.append([t, du, i * PITCH]); ink.append(affinity.translate(g, du, 0))
    x0, y0, x1, y1 = unary_union(ink).bounds
    du, dv = CENTRE[0] - (x0 + x1) / 2, CENTRE[1] - (y0 + y1) / 2
    ink = [affinity.translate(g, du, dv) for g in ink]
    items = [dict(text=t, x=round(OX + W - (u + du), 6), y=round(OY + v + dv, 6)) for t, u, v in items]
    area = unary_union(ink)
    zone = box(*area.bounds).buffer(ZONE, join_style=2)
    hard = unary_union([g for _, g in A.back_copper(b, P)]).buffer(A.GROW)
    # the new ink against everything that stays
    rest = unary_union(P.polys + P.texts)
    copper = unary_union([g for _, g in A.back_copper(b, P)])
    vias = [Point(P.UV(t.GetPosition())).buffer(K.ToMM(t.GetWidth(K.B_Cu)) / 2) for t in b.GetTracks() if t.Type() == K.PCB_VIA_T]
    print('text box u %.2f-%.2f v %.2f-%.2f; to other ink %.2f mm, to open copper %.2f mm, to the edge %.2f mm; vias under ink %d'
          % (area.bounds[0], area.bounds[2], area.bounds[1], area.bounds[3], area.distance(rest), area.distance(copper),
             min(area.bounds[0], W - area.bounds[2]), sum(area.intersects(v) for v in vias)))
    assert area.distance(rest) > 0.8 and area.distance(copper) > 0.8 or not with_text
    for gs in rows.values():                    # a label and its value read as one row
        if len(gs) > 1:
            e = unary_union(gs).bounds
            P.bridges.append(box(*e))
    if with_text:
        P.texts += ink
    P.segs, P.dots = [], []
    n = len(P.segs)
    A.waves(P, hard, (W, H))
    new = []
    for a, c, d, e, w in P.segs[n:]:
        g = LineString([(a, c), (d, e)]).intersection(zone)
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'LineString' and q.length >= 0.02:
                (u1, v1), (u2, v2) = q.coords[0], q.coords[-1]
                new.append(['line', OX + W - u1, OY + v1, OX + W - u2, OY + v2])
    for u, v, d in P.dots:
        if zone.contains(Point(u, v)):
            new.append(['dot', OX + W - u, OY + v, d])
    gone, trimmed = [], []
    for d, g in waves:
        if g.geom_type == 'Point':
            if zone.contains(g):
                gone.append(d.m_Uuid.AsString())
        elif g.length == 0 or g.within(zone):
            if g.intersects(zone):
                gone.append(d.m_Uuid.AsString())
        elif g.intersects(zone):
            r = g.difference(zone)
            r = max(getattr(r, 'geoms', [r]), key=lambda q: q.length)
            (u1, v1), (u2, v2) = r.coords[0], r.coords[-1]
            trimmed.append([d.m_Uuid.AsString(), OX + W - u1, OY + v1, OX + W - u2, OY + v2])
    json.dump(dict(text=items if with_text else [], gone=gone, trimmed=trimmed, new=new, zone=list(zone.bounds)), open(out, 'w'))
    old = sum(g.intersection(zone).length for _, g in waves if g.geom_type != 'Point')
    neu = sum(math.hypot(q[3] - q[1], q[4] - q[2]) for q in new if q[0] == 'line')
    print('waves in the zone: %d taken out, %d trimmed at its edge, %d drawn; line length %.1f mm before, %.1f after'
          % (len(gone), len(trimmed), len(new), old, neu))


def apply(board10, planfile):
    p = json.load(open(planfile))
    s = open(board10).read()
    n = lambda v: ('%.6f' % v).rstrip('0').rstrip('.')

    def item(u):
        k = s.index('(uuid "%s")' % u)
        a = max(s.rfind('\n\t(gr_line\n', 0, k), s.rfind('\n\t(gr_circle\n', 0, k))
        e = s.index('\n\t)', k) + 3
        assert s[a:e].count('(uuid ') == 1 and '(layer "B.SilkS")' in s[a:e], u
        return a, e
    for u in p['gone']:
        a, e = item(u)
        s = s[:a] + s[e:]
    for u, x1, y1, x2, y2 in p['trimmed']:
        a, e = item(u)
        blk = re.sub(r'\(start [^)]*\)', '(start %s %s)' % (n(x1), n(y1)), s[a:e])
        blk = re.sub(r'\(end [^)]*\)', '(end %s %s)' % (n(x2), n(y2)), blk)
        s = s[:a] + blk + s[e:]
    out, k = '', 0
    stroke = lambda w: '\t\t(stroke\n\t\t\t(width %s)\n\t\t\t(type default)\n\t\t)\n' % w
    for q in p['new']:
        k += 1
        uid = uuid.uuid5(NS, 'wave%d' % k)
        if q[0] == 'line':
            out += ('\n\t(gr_line\n\t\t(start %s %s)\n\t\t(end %s %s)\n%s\t\t(layer "B.SilkS")\n\t\t(uuid "%s")\n\t)'
                    % (n(q[1]), n(q[2]), n(q[3]), n(q[4]), stroke('0.2'), uid))
        else:
            out += ('\n\t(gr_circle\n\t\t(center %s %s)\n\t\t(end %s %s)\n%s\t\t(fill yes)\n\t\t(layer "B.SilkS")\n\t\t(uuid "%s")\n\t)'
                    % (n(q[1]), n(q[2]), n(q[1] - q[3] / 2), n(q[2]), stroke('0'), uid))
    for t in p['text']:
        out += ('\n\t(gr_text "%s"\n\t\t(at %s %s 0)\n\t\t(layer "B.SilkS")\n\t\t(uuid "%s")\n\t\t(effects\n\t\t\t(font\n'
                '\t\t\t\t(size %s %s)\n\t\t\t\t(thickness %s)\n\t\t\t)\n\t\t\t(justify mirror)\n\t\t)\n\t)'
                % (t['text'], n(t['x']), n(t['y']), uuid.uuid5(NS, t['text']), n(HEIGHT), n(HEIGHT), n(STROKE)))
    i = s.rindex('\n\t(gr_text ')                # with the board's other texts, before the tracks
    i = s.index('\n\t)', i) + 3
    s = s[:i] + out + s[i:]
    open(board10, 'w').write(s)
    print('%d wave items out, %d trimmed, %d in, %d texts' % (len(p['gone']), len(p['trimmed']), len(p['new']), len(p['text'])))


if __name__ == '__main__':
    if sys.argv[1] == 'plan':
        plan(sys.argv[2], sys.argv[3], '--no-text' not in sys.argv)
    else:
        apply(sys.argv[2], sys.argv[3])
