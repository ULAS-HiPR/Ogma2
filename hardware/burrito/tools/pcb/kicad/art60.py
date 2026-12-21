"""Burrito's back art on the 60 x 126.95 mm board (4 Dec 2026), and MK1 on the back.

Seán, 4 Dec: "Put the board axes mark on the back and flip it appropriately", and of the back art drawn for the
80 x 160 mm board, "fix it", agreeing the facts: 2026-12, 6 layers, 1.54 mm, 60 x 126.95 mm, TP1-TP33, the power
chain TPS26630 > TPSM63603 4 V > LM73100 > 2x TPS7A91 3.3 V, WATCH TPS3430 and 2x TPS3808, no TPS2121 or TPS70933.

The blocks of tools/layout/engine/art.py (BURRITO, its subtitle, IF FOUND, HOUSTON, the logo, the parts list, the test
point legend, the burrito rocket, the Ogham line, the waves), laid out again for this board: each block scans for the
first place, top to bottom, where it clears the exposed copper on the back (pads, rings and holes grown by
art.GROW) and every block placed before it. engine/art.py itself is unchanged.

MK1 goes to the back so it reads from below: X to the nose and Y to the board's left as on the top (from below Y
points right), and Z, out of the top, drawn as a cross in a circle (into the board as seen from below).

Inside the KiCad 9 root, two passes:  PYTHONPATH=/opt/pylibs python3 art60.py IN9 MID9 x --mk1
                                      PYTHONPATH=/opt/pylibs python3 art60.py MID9 OUT9 REPORT.json
"""
import sys, json, math, re
sys.path.insert(0, '/work/tools/layout'); sys.path.insert(0, '/work/hardware/burrito/layout')
import numpy as np
import pcbnew as K
from shapely import affinity
from shapely.geometry import LineString, Point, box as sbox
from shapely.ops import unary_union
from shapely.prepared import prep
from engine import art as A
import spec

W, H = 60.0, 126.95
OX, OY = 103.75, 50.0
MM = K.FromMM
IN, OUT, REP = sys.argv[1:4]
b = K.LoadBoard(IN)
where, misses = {}, []

LINES = ['OGMA 2 FLIGHT COMPUTER   R1.0   2026-12', 'ULAS HiPR']
FOUND = ['IF FOUND IN A FIELD, IT IS OURS:', 'ULAS HiPR, UNIVERSITY OF LIMERICK']
SPECS = [                                  # the Rev A parts (D-9Dec.2 to D-9Dec.5, D-21Dec.1)
         'FLIGHT  STM32H563VGT6', 'COMMS  STM32H562RGT6', 'IMU  LSM6DSV32X, ICM-42688-P', 'HIGH G  ADXL375',
         'BARO  BMP580, MS5607', 'MAG  MMC5983MA', 'GNSS  u-blox MAX-M10S', 'RADIO  Wio-LR2021 LoRa',
         'LOG  W25Q01JV 1 Gbit NOR', 'CAN  2x TCAN3413', 'PYRO  3x TPS1H100 + CSD17318', 'MONITOR  INA237',
         'POWER  TPS26630 eFuse', '  > TPSM63603 buck, 4 V', '  > LM73100 hold', '  > 2x TPS7A91, 3.3 V',
         'WATCH  TPS3430, 2x TPS3808', 'PCB  6 LAYERS, 1.54 mm, 60 x 126.95 mm']

# --- MK1 on the back (board coords relative to its origin; the same as on the top, text mirrored to read from below)
MK1_AT = (19.0, 12.0)                     # board x, y: bottom view u 41, v 12, beside the sensor band
def mk1_back():
    fp = b.FindFootprintByReference('MK1')
    pos = K.VECTOR2I(MM(OX + MK1_AT[0]), MM(OY + MK1_AT[1]))
    fp.SetPosition(pos)
    if not fp.IsFlipped():
        fp.Flip(pos, K.FLIP_DIRECTION_LEFT_RIGHT)
    for it in list(fp.GraphicalItems()):
        fp.Remove(it)
    P = lambda d: K.VECTOR2I(MM(OX + MK1_AT[0] + d[0]), MM(OY + MK1_AT[1] + d[1]))
    def seg(a, c, layer=K.B_SilkS, w=0.15):
        s = K.PCB_SHAPE(fp); s.SetShape(K.SHAPE_T_SEGMENT); s.SetStart(P(a)); s.SetEnd(P(c))
        s.SetLayer(layer); s.SetWidth(MM(w)); fp.Add(s)
    def circ(r):
        s = K.PCB_SHAPE(fp); s.SetShape(K.SHAPE_T_CIRCLE); s.SetCenter(P((0, 0))); s.SetEnd(P((r, 0)))
        s.SetLayer(K.B_SilkS); s.SetWidth(MM(0.15)); s.SetFilled(False); fp.Add(s)
    def txt(t, at):
        x = K.PCB_TEXT(fp); x.SetText(t); x.SetLayer(K.B_SilkS); x.SetTextSize(K.VECTOR2I(MM(1.0), MM(1.0)))
        x.SetTextThickness(MM(0.15)); x.SetPosition(P(at)); x.SetMirrored(True)
        x.SetHorizJustify(K.GR_TEXT_H_ALIGN_CENTER); x.SetVertJustify(K.GR_TEXT_V_ALIGN_CENTER); fp.Add(x)
    seg((0, -1.1), (0, -6)); seg((0, -6), (0.6, -4.8)); seg((0, -6), (-0.6, -4.8))          # X, to the nose
    seg((-1.1, 0), (-6, 0)); seg((-6, 0), (-4.8, -0.6)); seg((-6, 0), (-4.8, 0.6))          # Y, the board's left
    circ(0.9); seg((-0.5, -0.5), (0.5, 0.5)); seg((-0.5, 0.5), (0.5, -0.5))                 # Z: into the board from below
    txt('X', (2.25, -5.0)); txt('Y', (-5.0, 1.9)); txt('Z', (2.25, 1.6)); txt('NOSE', (0, -7.7))
    cy = K.PCB_SHAPE(fp); cy.SetShape(K.SHAPE_T_RECT); cy.SetStart(P((-6.9, -8.7))); cy.SetEnd(P((3.1, 2.8)))
    cy.SetLayer(K.B_CrtYd); cy.SetWidth(MM(0.05)); fp.Add(cy)
    fp.SetLibDescription('Board axes: X to the nose, Y left, Z out of the top (D-22Nov.19); on the back, read from below')
    # its ink in bottom view (u = W - x), grown a little, for the blocks and the waves to keep off
    x0, y0, x1, y1 = MK1_AT[0] - 6.9, MK1_AT[1] - 8.7, MK1_AT[0] + 3.1, MK1_AT[1] + 2.8
    where['MK1'] = {'board_xy': list(MK1_AT), 'bottom_uv': [W - MK1_AT[0], MK1_AT[1]], 'side': 'back'}
    return sbox(W - x1, y0, W - x0, y1)

if '--mk1' in sys.argv:          # pass 1: MK1 only (editing a footprint's items and then walking the board crashes pcbnew 9)
    mk1_back(); b.Save(OUT); print('MK1 on the back at', MK1_AT); sys.exit(0)
x0, y0, x1, y1 = MK1_AT[0] - 6.9, MK1_AT[1] - 8.7, MK1_AT[0] + 3.1, MK1_AT[1] + 2.8
mk1 = sbox(W - x1, y0, W - x0, y1)
where['MK1'] = {'board_xy': list(MK1_AT), 'bottom_uv': [W - MK1_AT[0], MK1_AT[1]], 'side': 'back'}
B = A.Pen(b, (OX, OY), (W, H), K.B_SilkS)
copper = unary_union([g for _, g in A.back_copper(b, B)]).buffer(A.GROW)
hard = unary_union([copper, mk1])
hp = prep(hard)
placed = []                                # ink of placed blocks, grown by the gap to keep
def clear(g, gap=0.8):
    if hp.intersects(g):
        return False
    gg = g.buffer(gap)
    return not any(gg.intersects(p) for p in placed)
def inside(g, m=1.2):
    x0, y0, x1, y1 = g.bounds
    return x0 >= m and y0 >= m and x1 <= W - m and y1 <= H - m

# 1. BURRITO, centred, first clear place under the two forward mount holes
word = A.word_polys('/work/hardware/burrito/' + spec.ART['title_font'], 'BURRITO', 7.0)
for tv in np.arange(29.0, 40.0, 0.25):
    wd = affinity.translate(word, W / 2, tv)
    if clear(wd, 0):
        break
B.polygon(wd); B.bridges.append(wd.buffer(2.0).buffer(-2.0)); placed.append(wd)
where['title'] = {'v': round(float(tv), 2), 'cap': 7.0}

# 2. the subtitle
sub = []
for i, l in enumerate(LINES):
    t, g = B.text_shape(W / 2, wd.bounds[3] + 2.6 + 2.1 * i, l, 1.3, justify='center')
    if not clear(g, 0): misses.append('subtitle')
    sub.append(B.put(t, g))
placed += sub
sub_bottom = max(g.bounds[3] for g in sub)

# 3. the Ogham line over the name: "BURRITO MAQI OGMA", sized to the strip between the forward mount holes
segs, length = A.ogham(spec.ART['ogham_text'], pitch=0.62, reach=1.8, notch=0.75, slant=0.8, gap=1.05, space=2.3, tail=1.4)
reach = max(abs(a[0]) for a, _ in segs)
spot = None
for sv in np.arange(wd.bounds[1] - 2.0 - reach, 12.0, -0.2):
    for du in (0.0, -1.0, 1.0, -2.0, 2.0):
        us = W / 2 - length / 2 + du
        strokes = [LineString([(us + a[1], sv + a[0]), (us + c[1], sv + c[0])]) for a, c in segs]
        stem = LineString([(us + 0.7, sv), (us + length - 0.7, sv)])
        marks = [LineString([(us, sv - 1.0), (us + 0.7, sv), (us, sv + 1.0)]),
                 LineString([(us + length, sv - 1.0), (us + length - 0.7, sv), (us + length, sv + 1.0)])]
        g = unary_union(strokes + marks + [stem]).buffer(0.3)
        if clear(g, 0.3) and inside(g):
            spot = (us, sv, strokes, stem, marks, g); break
    if spot: break
if spot:
    us, sv, strokes, stem, marks, g = spot
    for s in [stem] + marks + strokes: B.geom_lines(s, 0.26)
    B.bridges.append(sbox(us - 0.3, sv - reach, us + length + 0.3, sv + reach)); placed.append(g)
    where['ogham'] = {'stem_v': round(float(sv), 2), 'from_u': round(us, 2), 'length': round(length, 2)}
else:
    misses.append('ogham')

# 4. IF FOUND (two lines) and HOUSTON under the subtitle
def place_lines(lines, v0, h=1.0, bold=False, pitch=1.6, shifts=(0, -2, 2, -4, 4, -6, 6), vmax=None):
    for v in np.arange(v0, vmax or v0 + 12, 0.25):
        for du in shifts:
            sh = [B.text_shape(W / 2 + du, v + pitch * i, l, h, bold=bold, justify='center') for i, l in enumerate(lines)]
            if all(clear(g) and inside(g) for _, g in sh):
                gs = [B.put(t, g) for t, g in sh]
                placed.extend(gs)
                return float(v), du, gs
    return None
r = place_lines(FOUND, sub_bottom + 1.8)
if r:
    where['found'] = {'v': round(r[0], 2), 'du': r[1]}; found_bottom = max(g.bounds[3] for g in r[2])
else:
    misses.append('found'); found_bottom = sub_bottom
r = place_lines(['HOUSTON, WE HAVE A BURRITO'], found_bottom + 1.3, bold=True)
if r:
    where['houston'] = {'v': round(r[0], 2), 'du': r[1]}; hou_bottom = r[2][0].bounds[3]
else:
    misses.append('houston'); hou_bottom = found_bottom

# 5. the logo: as wide as fits, first clear place under HOUSTON
logo = None
for lw in (48.0, 46.0, 44.0, 42.0, 40.0, 38.0):
    lp, lh = A.logo_polys('/work/hardware/burrito/' + spec.ART['logo'], lw)
    for lv in np.arange(hou_bottom + 1.5 - lp.bounds[1], hou_bottom + 9.0 - lp.bounds[1], 0.25):
        for du in (0.0, 1.0, -1.0, 2.0, -2.0, 3.0, -3.0):
            g = affinity.translate(lp, W / 2 + du, lv)
            if clear(g.buffer(0.3)) and inside(g):
                logo = (lw, du, float(lv), g); break
        if logo: break
    if logo: break
if logo:
    lw, du, lv, g = logo
    B.polygon(g); B.bridges.append(g.buffer(3.0).buffer(-3.0)); placed.append(g)
    where['logo'] = {'width': lw, 'u': round(W / 2 + du, 2), 'v': round(lv, 2)}; logo_bottom = g.bounds[3]
else:
    misses.append('logo'); logo_bottom = hou_bottom

# 6. the parts list, left, under the logo
def rows_of(items, u0, tab):
    out = []
    for s in items:
        s = s.rstrip()
        parts = re.split(r'\s{2,}', s.strip(), maxsplit=1)
        if s.startswith('  '):                      # a continuation: value column only
            out.append([(u0 + tab, s.strip())])
        else:
            out.append([(u0, parts[0])] + ([(u0 + tab, parts[1])] if len(parts) > 1 else []))
    return out
spec_rows = rows_of(SPECS, 0.0, 8.6)
SEP = 0.17                                    # ink between rows: the board's 0.15 mm silk clearance and a little
def rows_apart(rows):
    """Smallest gap between the ink of neighbouring rows (each row a list of inks)."""
    us = [unary_union(r) for r in rows]
    return min(a.distance(c) for a, c in zip(us, us[1:]))
legend = []
for fp in b.GetFootprints():
    rf = fp.GetReference()
    if rf.startswith('TP') and rf[2:].isdigit():
        legend.append((rf, next(iter(p.GetNetname() for p in fp.Pads())).split('/')[-1]))
legend.sort(key=lambda rn: int(rn[0][2:]))
n1 = (len(legend) + 1) // 2
cols = [legend[:n1], legend[n1:]]
lab = lambda u, v, t: B.text_shape(u, v, t, 1.0, wfac=0.95)
tw = max(lab(0, 0, r)[1].bounds[2] for r, _ in legend) + 0.8          # every net starts in one column
cw = max(lab(0, 0, r)[1].bounds[2] + tw + lab(0, 0, n)[1].bounds[2] for r, n in cols[0])

def specs_at(sp, vmin):
    for v0 in np.arange(vmin, 100.0, 0.25):
        for u0 in (9.6, 10.6, 11.6, 12.6):
            gs = [B.text_shape(u0, v0, 'THIS BOARD', 1.3, bold=True)]
            for k, row in enumerate(spec_rows):
                for du, s in row:
                    gs.append(B.text_shape(u0 + du, v0 + 1.9 + k * sp, s, 1.0, wfac=0.95))
            if all(clear(g, 0.6) and inside(g) for _, g in gs):
                return (sp, float(v0), u0, gs)
    return None

def legend_at(p, vmin, extra):
    xp = prep(unary_union([g.buffer(0.5) for g in extra])) if extra else None
    for v0 in np.arange(vmin, 100.0, 0.25):
        for u0 in (8.8, 9.3, 9.8):
            u1 = u0 + cw + 2.2
            gs = [B.text_shape(u0, v0, 'TEST POINTS', 1.3, bold=True)]
            for c, uc in ((0, u0), (1, u1)):
                for k, (rf, n) in enumerate(cols[c]):
                    gs.append(lab(uc, v0 + 2.0 + k * p, rf)); gs.append(lab(uc + tw, v0 + 2.0 + k * p, n))
            if all(clear(g, 0.5) and inside(g) and not (xp and xp.intersects(g)) for _, g in gs):
                return (p, float(v0), u0, u1, gs)
    return None

# 6-7. the parts list, then the test point legend (TP1-TP33, two columns), each at the largest row pitch whose rows
# keep the silk clearance, the parts list giving way first so both fit
sps = [sp for sp in (1.5, 1.48, 1.46, 1.44, 1.42, 1.4)
       if rows_apart([[B.text_shape(du, k * sp, s, 1.0, wfac=0.95)[1] for du, s in row] for k, row in enumerate(spec_rows)]) >= SEP]
lps = [p for p in (1.42, 1.41, 1.4, 1.39, 1.38, 1.37, 1.36)
       if min(rows_apart([[lab(0, k * p, rf)[1], lab(tw, k * p, n)[1]] for k, (rf, n) in enumerate(c)]) for c in cols) >= SEP]
where['pitches_ok'] = {'specs': sps, 'legend': lps}
done = leg = None
for sp in sps:
    done = specs_at(sp, logo_bottom + 1.3)
    if not done: continue
    sb = max(g.bounds[3] for _, g in done[3])
    for p in lps:
        leg = legend_at(p, max(sb + 1.1, 60.0), [g for _, g in done[3]])
        if leg: break
    if leg: break
if done:
    sp, v0, u0, gs = done
    ink = [B.put(t, g) for t, g in gs]
    placed.extend(ink)
    where['specs'] = {'pitch': sp, 'head_v': round(v0, 2), 'u': u0, 'end_v': round(v0 + 1.9 + (len(spec_rows) - 1) * sp, 2)}
else:
    misses.append('specs')
if leg:
    p, v0, u0, u1, gs = leg
    ink = [B.put(t, g) for t, g in gs]
    for k in range(1, len(ink), 2):              # hold each row against the waves
        a_, c_ = ink[k].bounds, ink[k + 1].bounds
        B.bridges.append(sbox(a_[2] - 0.2, min(a_[1], c_[1]), c_[0] + 0.2, max(a_[3], c_[3])))
    placed.extend(ink)
    where['legend'] = {'pitch': p, 'head_v': round(v0, 2), 'columns_u': [u0, round(u1, 2)], 'rows': [len(cols[0]), len(cols[1])],
                       'last_v': round(v0 + 2.0 + (n1 - 1) * p, 2)}
else:
    misses.append('legend')

# 8. the burrito rocket: as big as fits clear of everything with room for waves
import cv2
rb = 0.25
blk = A.raster(B, hard, (W, H), rb, close=1.0)
k = 2 * round(0.6 / rb) + 1                    # 0.6 mm round the ink: on this board the waves get less room
blk = cv2.dilate(blk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
e = round(1.5 / rb)
blk[:e, :] = blk[-e:, :] = 1
blk[:, :e] = blk[:, -e:] = 1
options = {}
for nm, win, anc in (('over the logo', (18, 44, 52, 54), (36, 48.5)), ('top band', (1, 1, 21, 17), (11, 9)),
                     ('anywhere', (1, 1, W - 1, H - 1), (W / 2, H / 2))):
    for s in np.arange(0.8, 0.3, -0.025):
        hit = None
        for tilt in (0, -4, 4, -8, 8):
            shape = A.burrito_rocket(None, 0, 0, float(s), tilt)
            bb = shape.bounds
            a = (anc[0] - (bb[0] + bb[2]) / 2, anc[1] - (bb[1] + bb[3]) / 2)
            c = A.fit_shape(blk, rb, shape, win, a)
            if c:
                hit = (round(float(s), 3), tilt, c); break
        if hit:
            options[nm] = hit; break
    if nm in options and options[nm][0] >= 0.38: break
where['rocket_options'] = options
pick = next(iter(options.values()), None) if options else None
if options: pick = max(options.values(), key=lambda h: h[0])
if pick:
    s, tilt, (bu, bv) = pick
    out = A.burrito_rocket(None, bu, bv, s, tilt)
    if not hp.intersects(out):
        A.burrito_rocket(B, bu, bv, s, tilt)
        where['rocket'] = {'at': [bu, bv], 'scale': s, 'tilt': tilt}
    else:
        misses.append('rocket')
else:
    misses.append('rocket')

# 9. the waves
where['wave_items'] = A.waves(B, hard, (W, H))
where['misses'] = misses
where['items'] = B.n
b.Save(OUT)
json.dump(where, open(REP, 'w'), indent=1, default=str)
print(json.dumps(where, default=str))
