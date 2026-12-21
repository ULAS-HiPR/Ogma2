"""Churro's back silkscreen (15 Dec 2026), in Burrito's form (spec.BACK_ART).

Seán, 15 Dec: "remplisse la sérigraphie comme sur Burrito ... et ajoutes un « legend » et texte graphique comme CHURRO
et au « back »", and "Oui exactement !" to the list: CHURRO in TeX Gyre Heros Bold over its subtitle, IF FOUND,
HOUSTON, the ULAS HiPR logo, the test point legend, the parts list, a churro drawn here, and waves over the rest.

The blocks are tools/layout/engine/art.py's (unchanged). On this 60 x 48 mm back there is no room for Burrito's
top-to-bottom scan, so each block goes to the spot nearest its anchor where it clears, on a 0.1 mm raster
(art.fit_shape), trying its largest form first:
  - the rail bands, 4 mm of bare board along both short edges (D-14Dec.1), and 0.3 mm of the board edge;
  - the 4 mm washer circle round each mounting hole's centre (D-4Dec.13, 3);
  - pads on the back: exposed ones (the connectors' and holes' rings) by art.GROW, as on Burrito, and the chargers'
    thermal pads, under solder mask, by the silk-to-pad 0.15 mm (D-4Dec.13, 10);
  - every via by 0.1 mm (D-4Dec.13, 10), unless spec.BACK_ART['over_vias'] or --over-vias: the back's art crosses
    the filled, capped and tented vias, as Burrito's does (D-16Dec.1, Seán: "1: oui"). Under the via rule the name,
    legend, parts list and churro find no room;
  - the blocks already placed, by GAP.
The churro and the waves are drawn through a pen that keeps them in the same room (and off the vias, without
--over-vias), so they need no free spot of their own.

Bottom-view coordinates, as in art.py: u across from the left as seen from below (u = W - x), v down from the top edge.

Inside KiCad's Python (numpy, shapely, fontTools and OpenCV on PYTHONPATH):
    python3 art_back.py IN.kicad_pcb OUT.kicad_pcb REPORT.json ENGINE_DIR ART_DIR [--over-vias] [--no-waves]
ENGINE_DIR holds engine/art.py (tools/layout); ART_DIR holds the font and logo (hardware/burrito/layout/art)."""
import importlib.util
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
import pcbnew as K
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep

IN, OUT, REP, ENGINE, ARTDIR = sys.argv[1:6]
sys.path.insert(0, ENGINE)
from engine import art as A  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from churro_art import churro  # noqa: E402
_s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(_s)
_s.loader.exec_module(spec)

W, H = spec.W, spec.H
OX, OY = spec.ORIGIN
RB = spec.RAIL_BAND
ART = spec.BACK_ART
OVER_VIAS = ART.get('over_vias', False) or '--over-vias' in sys.argv
MM = K.FromMM
EDGE, VIA_GAP, PAD_GAP, WASHER = 0.3, 0.1, 0.15, 4.0   # D-4Dec.13 (3, 10) and the standing rules' 1 Dec list, 3
RES = 0.1                                   # placement raster, mm per cell
SLACK = 0.1                                 # obstacles grow one cell more, for the raster's rounding
GAP = 0.8                                   # ink of one block to the next
SILK, SEP = 0.15, 0.17                      # silk to silk (min_silk_clearance), and between text rows with a margin

b = K.LoadBoard(IN)
where, misses = {'over_vias': OVER_VIAS}, []
font = str(Path(ARTDIR) / ART['title_font'])
logo_png = str(Path(ARTDIR) / ART['logo'])

holes = [(W - x, y) for x, y in spec.MOUNTING_HOLES.values()]
washers = unary_union([Point(h).buffer(WASHER, resolution=32) for h in holes])
ROOM = sbox(RB + EDGE, EDGE, W - RB - EDGE, H - EDGE).difference(washers)   # where silk may go


class ClipPen(A.Pen):
    """art.Pen, but every line, dot and fill stays inside ROOM and 0.1 mm clear of every via in self.vias."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.vias, self._keep, self.cuts = [], {}, 0
        self.items, self.protect = [], False        # every shape drawn, its ink (KiCad's own outline) and whether it may go

    def _add(self, s, fill=False, width=None):
        s = super()._add(s, fill, width)
        ps = K.SHAPE_POLY_SET()
        s.TransformShapeToPolygon(ps, self.layer, 0, MM(0.002), K.ERROR_INSIDE)
        self.items.append((s, A.uv_geom(ps, self.UV), self.protect))
        return s

    def keep(self, w):
        """For ink w mm wide: where its centre line may run (ROOM shrunk by w/2) and its via keep-out (grown by w/2)."""
        w = round(float(w), 3)
        if w not in self._keep:
            out = unary_union([Point(u, v).buffer(r + VIA_GAP + w / 2 + 0.005, resolution=12) for u, v, r in self.vias])
            room = ROOM.buffer(-w / 2)
            self._keep[w] = (room, out, prep(room), prep(out))
        return self._keep[w]

    def line(self, pts, width=None):
        w = self.w if width is None else width
        room, out, proom, pout = self.keep(w)
        ls = LineString(pts)
        if proom.contains(ls) and not pout.intersects(ls):
            return super().line(pts, width)
        self.cuts += 1
        g = ls.intersection(room).difference(out)
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type == 'LineString' and part.length >= 0.12:
                super().line(list(part.coords), width)

    def dot(self, u, v, d):
        room, out, proom, pout = self.keep(d)
        p = Point(float(u), float(v))
        if proom.contains(p) and not pout.contains(p):
            return super().dot(u, v, d)
        self.cuts += 1

    def polygon(self, poly):
        room, out, proom, pout = self.keep(0.0)
        if not (proom.contains(poly) and not pout.intersects(poly)):
            self.cuts += 1
            poly = poly.intersection(room).difference(out)
        return super().polygon(poly)


B = ClipPen(b, (OX, OY), (W, H), K.B_SilkS)
all_vias = []
for t in b.GetTracks():
    if t.Type() == K.PCB_VIA_T:
        u, v = B.UV(t.GetPosition())
        all_vias.append((u, v, K.ToMM(t.GetWidth(K.F_Cu)) / 2))
if not OVER_VIAS:
    B.vias = all_vias
exposed, masked = [], []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.IsOnLayer(K.B_Cu) or p.GetAttribute() == K.PAD_ATTRIB_NPTH:
            g = [A.uv_geom(p.GetEffectivePolygon(K.B_Cu, K.ERROR_INSIDE), B.UV)]
            dr = p.GetDrillSize()
            if max(dr.x, dr.y) > 0:
                g.append(Point(B.UV(p.GetPosition())).buffer(K.ToMM(max(dr.x, dr.y)) / 2))
            (exposed if p.IsOnLayer(K.B_Mask) or p.GetAttribute() == K.PAD_ATTRIB_NPTH else masked).append(unary_union(g))
copper = unary_union([unary_union(exposed).buffer(A.GROW), unary_union(masked).buffer(PAD_GAP + 0.05)])
viaz = unary_union([Point(u, v).buffer(r + VIA_GAP, resolution=12) for u, v, r in B.vias])
hard = unary_union([copper, washers])                      # what the waves dissolve around (with the ink)
where['back_pads'] = {'exposed': len(exposed), 'under_mask': len(masked), 'vias': len(all_vias)}

# --- the placement raster: 1 where ink may not go
NR, NC = int(round(H / RES)) + 1, int(round(W / RES)) + 1


def burn(m, g):
    """Set every cell that `g` touches (polygons; holes ignored, which only makes it stricter)."""
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon':
            continue
        cv2.fillPoly(m, [np.round(np.asarray(p.exterior.coords) / RES).astype(np.int32)], 1)


def base_mask():
    m = np.ones((NR, NC), np.uint8)
    room = ROOM.buffer(-SLACK)
    for p in getattr(room, 'geoms', [room]):
        cv2.fillPoly(m, [np.round(np.asarray(p.exterior.coords) / RES).astype(np.int32)], 0)
        for ring in p.interiors:
            cv2.fillPoly(m, [np.round(np.asarray(ring.coords) / RES).astype(np.int32)], 1)
    burn(m, copper.buffer(SLACK))
    burn(m, viaz.buffer(SLACK))
    return m


BASE = base_mask()
placed = []                                  # ink of placed blocks


def fit(shape, anchor, window=(0, 0, W, H), gap=GAP):
    """The (u, v) nearest `anchor` where `shape` (drawn about 0, 0) clears the board and every placed block."""
    m = BASE.copy()
    for g in placed:
        burn(m, g.buffer(gap + SLACK))
    return A.fit_shape(m, RES, shape, window, anchor)


# --- blocks: filled polygons and text rows, centred on (0, 0) ------------------------------------------------------
def texts_at(rows, du, dv):
    """rows: (u, v, text, h, bold, justify, wfac) -> text items (not yet on the board) and their ink, at (du, dv)."""
    return [B.text_shape(u + du, v + dv, t, h, bold=bo, justify=j, wfac=wf) for u, v, t, h, bo, j, wf in rows]


def block(polys, rows):
    """A block centred on (0, 0): (polys, rows, ink)."""
    ink = unary_union(list(polys) + [g for _, g in texts_at(rows, 0.0, 0.0)])
    x0, y0, x1, y1 = ink.bounds
    cu, cv = (x0 + x1) / 2, (y0 + y1) / 2
    polys = [affinity.translate(p, -cu, -cv) for p in polys]
    rows = [(u - cu, v - cv) + r[2:] for r in rows for u, v in [r[:2]]]
    return polys, rows, affinity.translate(ink, -cu, -cv)


def title_block(cap, nlines):
    word = A.word_polys(font, ART['name'], cap)
    sub = [(0.0, word.bounds[3] + 1.6 + 1.7 * i, ln, 1.15, False, 'center', 1.0)
           for i, ln in enumerate(ART['lines'][:nlines])]
    return block([word], sub)


def rows_gap(rows):
    """The smallest gap between the ink of neighbouring text rows (rows grouped by v)."""
    by = {}
    for r in rows:
        by.setdefault(round(r[1], 3), []).append(r)
    inks = [unary_union([drc_ink(t) for t, _ in texts_at(by[v], 0.0, 0.0)]) for v in sorted(by)]
    return min(a.distance(c) for a, c in zip(inks, inks[1:]))


def drc_ink(t):
    """A text's ink as KiCad's DRC and the silk check see it (TransformShapeToPolygon)."""
    ps = K.SHAPE_POLY_SET()
    t.TransformShapeToPolygon(ps, K.B_SilkS, 0, MM(0.002), K.ERROR_INSIDE)
    return A.uv_geom(ps, B.UV)


def spaced(make, p0):
    """make(pitch) -> rows, at the smallest pitch from p0 up whose rows stay SEP apart (commas and descenders)."""
    for p in np.arange(p0, p0 + 0.4, 0.01):
        rows = make(float(p))
        if rows_gap(rows) >= SEP:
            return rows
    raise RuntimeError('no pitch keeps the rows apart')


def legend_block(ncol, pitch, wfac=0.95):
    n1 = (len(legend) + ncol - 1) // ncol
    cols = [legend[i * n1:(i + 1) * n1] for i in range(ncol)]
    lab = lambda t: B.text_shape(0, 0, t, 1.0, wfac=wfac)[1].bounds[2]
    tab = max(lab(r) for r, _ in legend) + 0.8          # every net starts in one column
    cw = max(tab + lab(n) for _, n in legend) + 1.8
    def make(p):
        rows = [(0.0, 0.0, 'TEST POINTS', 1.15, True, 'left', 1.0)]
        for c, col in enumerate(cols):
            for k, (rf, n) in enumerate(col):
                rows += [(c * cw, 1.85 + k * p, rf, 1.0, False, 'left', wfac),
                         (c * cw + tab, 1.85 + k * p, n, 1.0, False, 'left', wfac)]
        return rows
    return block([], spaced(make, pitch))


def specs_block(pitch, wfac=0.95):
    lab = lambda t: B.text_shape(0, 0, t, 1.0, wfac=wfac)[1].bounds[2]
    heads = [s.partition('  ')[0] for s in ART['specs']]
    tab = max(lab(h) for h in heads) + 0.8
    def make(p):
        rows = [(0.0, 0.0, 'THIS BOARD', 1.15, True, 'left', 1.0)]
        for k, line in enumerate(ART['specs']):
            head, _, rest = line.partition('  ')
            rows += [(0.0, 1.85 + k * p, head, 1.0, False, 'left', wfac),
                     (tab, 1.85 + k * p, rest.strip(), 1.0, False, 'left', wfac)]
        return rows
    return block([], spaced(make, pitch))


def found_block(nlines, wfac=0.95, pitch=1.55):
    """IF FOUND: one line (the strip along the top edge, above the connectors' pins) or two."""
    lines = [' '.join(ART['found'])] if nlines == 1 else ART['found']
    return block([], spaced(lambda p: [(0.0, p * i, ln, 1.0, False, 'center', wfac) for i, ln in enumerate(lines)], pitch)
                 if nlines > 1 else [(0.0, 0.0, lines[0], 1.0, False, 'center', wfac)])


def houston_block(wfac=0.95):
    return block([], [(0.0, 0.0, ART['houston'], 1.0, True, 'center', wfac)])


def logo_block(width):
    """The logo, made printable at this size. The trace keeps the PNG's proportions, so on a 26 mm logo the rocket
    between ULAS and HiPR is drawn in 0.05 to 0.1 mm strokes and three cuts (U from L, and two in the H) are 0.10 to
    0.12 mm. A piece drawn mostly in strokes under 0.15 mm (JLC's least silk line) is filled solid, the rocket's
    silhouette; where two pieces come closer than SEP the smaller is cut back from the larger to SEP."""
    lp, _ = A.logo_polys(logo_png, width)
    ps = list(getattr(lp, 'geoms', [lp]))
    filled = 0
    for i, p in enumerate(ps):
        if p.interiors and p.buffer(-0.075).area < 0.5 * p.area:
            ps[i] = Polygon(p.exterior)
            filled += 1
    cut = 0
    for i in range(len(ps)):
        for j in range(len(ps)):
            if i != j and 0 < ps[i].distance(ps[j]) < SEP and ps[i].area <= ps[j].area:
                ps[i] = ps[i].difference(ps[j].buffer(SEP + 0.005, 32))
                cut += 1
    g = unary_union(ps)
    gap = min(a.distance(c) for i, a in enumerate(ps) for c in ps[i + 1:])
    where['logo_cleanup'] = {'filled': filled, 'cut_back': cut, 'least_gap_mm': round(gap, 3),
                             'area_change_mm2': round(g.area - lp.area, 3)}
    return block([g], [])


def put(name, label, blk, at):
    polys, rows, ink = blk
    du, dv = at
    for p in polys:
        g = affinity.translate(p, du, dv)
        B.protect = True
        B.polygon(g)
        B.protect = False
        B.bridges.append(g.buffer(1.5).buffer(-1.5))       # hold the letters together against the waves
    for t, g in texts_at(rows, du, dv):
        B.put(t, g)
        if not polys:
            B.bridges.append(g.envelope.buffer(0.15))        # a text row stays whole, as on Burrito
    placed.append(affinity.translate(ink, du, dv))
    x0, y0, x1, y1 = placed[-1].bounds
    where[name] = {'form': label, 'centre': [round(du, 2), round(dv, 2)],
                   'box': [round(x0, 2), round(y0, 2), round(x1, 2), round(y1, 2)]}


def place(name, forms, anchor, window=(0, 0, W, H)):
    """The first form (largest first) that fits, nearest its anchor."""
    for label, make in forms:
        blk = make()
        at = fit(blk[2], anchor, window)
        if at:
            put(name, label, blk, at)
            return True
    misses.append(name)
    return False


legend = []
for fp in b.GetFootprints():
    rf = fp.GetReference()
    if rf.startswith('TP') and rf[2:].isdigit():
        net = next(iter(p.GetNetname() for p in fp.Pads())).strip('/')
        parts = net.split('/')
        name = parts[0][len('Charger '):] + ' ' + parts[-1] if parts[0].startswith('Charger ') else parts[-1]
        legend.append((rf, name))
legend.sort(key=lambda rn: int(rn[0][2:]))
where['legend_rows'] = legend

def place_churro(anchor, tilts=(0, -5, 5, -10, 10), after=(), window=(0, 0, W, H)):
    """The churro, as large as fits (scale, then tilt) nearest `anchor`, leaving room for the blocks in `after`
    (each a smallest form and its anchor)."""
    for s in np.arange(0.8, 0.35, -0.025):
        for tilt in tilts:
            at = fit(churro(None, 0.0, 0.0, float(s), tilt), anchor, window, gap=0.0)
            if not at:
                continue
            placed.append(churro(None, at[0], at[1], float(s), tilt))
            room = all(fit(make()[2], anc) for make, anc in after)
            placed.pop()
            if not room:
                continue
            cu, cv = at
            n0 = B.cuts
            B.protect = True
            churro(B, cu, cv, float(s), tilt)
            B.protect = False
            placed.append(churro(None, cu, cv, float(s), tilt))
            where['churro'] = {'scale': round(float(s), 3), 'tilt': tilt, 'centre': [cu, cv],
                               'length_mm': round(49.0 * s, 1), 'box': [round(q, 2) for q in placed[-1].bounds],
                               'clipped_items': B.cuts - n0}
            return True
    misses.append('churro')
    return False


# --- the layout, as seen from below: IF FOUND along the top edge, above the connectors' pins; the name and its
# subtitle under the connectors, right of centre; the churro climbing up the left beside it; the test points across the
# bottom in three columns (chargers, rails, bus); the parts list over them; the logo under the name, and HOUSTON
# where it fits. Anchors are block centres (bottom view, mm); each block tries its largest form first, and the churro
# leaves room for the blocks after it.
SPECS_AT, LOGO_AT, HOU_AT = (W * 0.55, 35.0), (W * 0.6, 26.0), (W * 0.6, 29.5)
place('found', [((1, wf), (lambda wf=wf: found_block(1, wf))) for wf in (0.95, 0.9, 0.85)], (W / 2, 1.5), (0, 0, W, 3.0))
place('title', [((cap, n), (lambda cap=cap, n=n: title_block(cap, n))) for n in (1, 2)
                for cap in (5.5, 5.25, 5.0, 4.75, 4.5)], (W * 0.6, 18.5), (0, 15.0, W, 24.0))
place('legend', [((nc, p, wf), (lambda nc=nc, p=p, wf=wf: legend_block(nc, p, wf)))
                 for nc in (3, 2) for wf in (0.95, 0.9) for p in (1.42, 1.38)], (W / 2, 44.0))
place_churro((9.0, 22.0), tilts=(-90, -85, -95, -80, -100),
             after=[(lambda: specs_block(1.38, 0.85), SPECS_AT), (lambda: logo_block(16.0), LOGO_AT),
                    (lambda: houston_block(0.9), HOU_AT)])
place('specs', [((p, wf), (lambda p=p, wf=wf: specs_block(p, wf))) for wf in (0.95, 0.9, 0.85) for p in (1.42, 1.38)],
      SPECS_AT)
place('logo', [((lw,), (lambda lw=lw: logo_block(lw))) for lw in (26.0, 24.0, 22.0, 20.0, 18.0, 16.0)], LOGO_AT)
place('houston', [((wf,), (lambda wf=wf: houston_block(wf))) for wf in (0.95, 0.9)], HOU_AT)
if 'found' not in where:                     # no room along the edge: two lines, wherever they fit
    misses.remove('found')
    place('found', [((2, wf), (lambda wf=wf: found_block(2, wf))) for wf in (0.95, 0.9)], (W / 2, 30.0))

# --- the line Seán put on both boards (D-21Dec.4), at a fixed place, so the blocks above don't move
def line_texts(t, du=0.0, dv=0.0):
    """Its rows as text items and their ink, each row centred on its ink, moved by (du, dv)."""
    out = []
    for i, ln in enumerate(t['text']):
        for u in (0.0, None):                                # first where KiCad puts it, then centred on the ink
            it, g = B.text_shape(du + (shift if u is None else 0.0), dv + t['pitch'] * i, ln, t['h'], justify='center')
            it.SetTextThickness(MM(t['stroke']))
            ps = K.SHAPE_POLY_SET()
            it.TransformTextToPolySet(ps, 0, MM(0.004), K.ERROR_INSIDE)
            g = A.uv_geom(ps, B.UV)
            shift = du - (g.bounds[0] + g.bounds[2]) / 2
        out.append((it, g))
    return out


if ART.get('line'):
    t = ART['line']
    x0, y0, x1, y1 = unary_union([g for _, g in line_texts(t)]).bounds
    rows = line_texts(t, t['at'][0] - (x0 + x1) / 2, t['at'][1] - (y0 + y1) / 2)
    ink = unary_union([g for _, g in rows])
    near = ink.distance(unary_union(placed))             # copper is already grown by its own gaps
    assert near >= 2 * SILK and not ink.intersects(copper) and ROOM.contains(ink), f'the line: {near:.2f} mm to ink'
    for it, g in rows:
        B.put(it, g)
        B.bridges.append(g.envelope.buffer(0.15))
    placed.append(ink)
    where['line'] = {'centre': list(t['at']), 'box': [round(q, 2) for q in ink.bounds], 'to_ink_mm': round(near, 2),
                     'to_pads_mm': round(ink.distance(unary_union(exposed + masked)), 2)}

# --- the waves over the rest
if '--no-waves' not in sys.argv:
    n0 = B.cuts
    where['wave_items'] = A.waves(B, hard, (W, H))
    where['wave_clipped_items'] = B.cuts - n0


# --- silk to silk: the waves' dashes and dots, and the churro's, either touch (one mark) or keep 0.15 mm apart
# (min_silk_clearance, the silk check). Of two marks closer than that, the smaller goes; the name and the logo stay.
def tidy_marks():
    from shapely.strtree import STRtree
    texts = [g for g in B.texts]
    gone = 0
    while True:
        live = [(it, g, pr) for it, g, pr in B.items if not g.is_empty]
        marks = list(getattr(unary_union([g for _, g, _ in live]), 'geoms', []))
        if not marks:
            return gone
        tree = STRtree(marks)
        owner = {}
        for k, (it, g, pr) in enumerate(live):
            for m in tree.query(g):
                if marks[m].intersects(g):
                    owner.setdefault(int(m), []).append(k)
                    break
        bad = set()
        for i, m in enumerate(marks):
            near = [j for j in tree.query(m.buffer(SILK)) if j != i and m.distance(marks[j]) < SILK - 1e-6]
            near_text = any(m.distance(t) < SILK - 1e-6 for t in texts if t.envelope.buffer(SILK).intersects(m))
            for j in near + ([i] if near_text else []):
                a, c = (i, j) if marks[i].area <= marks[j].area else (j, i)
                if near_text:
                    a = i
                if any(live[k][2] for k in owner.get(a, [])):
                    a = c
                if not any(live[k][2] for k in owner.get(a, [])):
                    bad.add(a)
        if not bad:
            return gone
        drop = {k for m in bad for k in owner.get(m, [])}
        keep = []
        for k, (it, g, pr) in enumerate(live):
            if k in drop:
                b.Remove(it)
                gone += 1
            else:
                keep.append((it, g, pr))
        B.items = keep


where['tidied_items'] = tidy_marks()
where['misses'] = misses
where['items'] = len(B.items) + len(B.texts)
b.Save(OUT)
json.dump(where, open(REP, 'w'), indent=1, default=str)
print(json.dumps(where, default=str))
