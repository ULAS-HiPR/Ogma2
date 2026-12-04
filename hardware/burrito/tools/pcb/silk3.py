"""Burrito front silk, 3 Dec late (Seán's list): one label per LED in the board's own words, every test point's number
clear of its neighbours, a visible name on every edge connector (CAN 2 above J502), the pyro legend clear of the
parts under it, BURRITO R1.0 with its ID box by H5, the ULAS HiPR logo by H6.  python3 silk3.py IN OUT"""
import sys, re, uuid, math, json
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import box, Point, Polygon, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity
from isl import load, pads_at, crt_at, place_geom, OX, OY
from writer import fmt
import silkaudit
from silkplace import Board, text_wh, RES
IN, OUT = sys.argv[1], sys.argv[2]
LOG = []
PLACED = []                     # (key, bounds, cost) of everything put on the silk, for tpmove.py
s0 = open(IN).read()
# ---- 1. drop the four LED labels added on 3 Dec (the LEDs carry their own, in the board's words) -------------------
for led, txt in (('D9001', 'READY'), ('D9101', 'NOT RDY'), ('D9201', 'COMMS'), ('D9301', 'PWR')):
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-silk/' + led))
    m = re.search(r'\n\t\(gr_text "' + re.escape(txt) + r'"\n(?:(?!\n\t\)).)*?' + u + r'.*?\n\t\)', s0, re.S)
    assert m, led; s0 = s0[:m.start()] + s0[m.end():]
# the pyro legend: one line under the connector, the polarity beside it (the 2 Dec text has no room left)
s0 = s0.replace('(gr_text "PYRO 1 2 3\\n"', '(gr_text "PYRO 1 2 3"')
open('_s3.kicad_pcb', 'w').write(s0)
B = Board('_s3.kicad_pcb'); s, P = B.s, B.P
T = silkaudit.items(s, P)
def item(owner=None, text=None, kind=None):
    c = [t for t in T if (owner is None or t['owner'] == owner) and (text is None or t['text'] == text) and (kind is None or t['kind'] == kind)]
    assert len(c) == 1, (owner, text, kind, len(c)); return c[0]
edits = []                      # (item, cx, cy, rot, h, th, newtext or None)
new_items = []                  # S-expressions appended to the board
# ---- 2. fixed: J102's pin names stay; block them -------------------------------------------------------------------
j = item(None, '3v3\\nSCL\\nSDA\\nGND\\nIO2\\nIO1'); B.block(affinity.translate(j['g'], -0.05, 0), 0.2); PLACED.append(('J102PINS', list(j['g'].bounds), 0))
# ---- 3. connector names ----------------------------------------------------------------------------------------------
def place(it, anchor, win, rots=(0, 90), rotpen=0.8, rivals=None, region=None, h=None, th=None, text=None, centre_w=0.05):
    h = h or it['h']; th = th or it['th']; text = text or it['text']
    w, hh = text_wh(text, h, th)
    c = B.candidates(w, hh, anchor, win, rots, rotpen, rivals, region, centre_w)
    if not c and h > 0.8:
        h2 = 0.8; w, hh = text_wh(text, h2, 0.15); c = B.candidates(w, hh, anchor, win, rots, rotpen, rivals, region, centre_w)
        if c: h, th = h2, 0.15
    if not c: LOG.append(f'NO ROOM: {text} ({it["owner"]})'); return None
    cost, cx, cy, rot = c[0]
    g = box(cx - w / 2, cy - hh / 2, cx + w / 2, cy + hh / 2) if rot == 0 else box(cx - hh / 2, cy - w / 2, cx + hh / 2, cy + w / 2)
    B.block(g, 0.2); edits.append((it, cx, cy, rot, h, th, text if text != it['text'] else None)); PLACED.append((it['owner'] or text, list(g.bounds), cost))
    LOG.append(f'{text:24s} {str(it["owner"]):7s} at ({cx:6.2f},{cy:6.2f}) {"vertical" if rot else "        "} h{h} gap {cost:4.2f}')
    return g
crt = B.crt
J502, J501 = crt['J502'].bounds, crt['J501'].bounds
place(item('J502', 'CAN 2'), crt['J502'], 6, rots=(0,), region=lambda x, y, w, h: y + h / 2 <= J502[1] and J502[0] <= x <= J502[2])
place(item('J501', 'CAN 1'), crt['J501'], 6, rots=(0,), region=lambda x, y, w, h: y - h / 2 >= J501[3] and J501[0] <= x <= J501[2])
# the name and ID box, by H5, after CAN 1: ID and its box above BURRITO R1.0 (their 2 Dec arrangement)
ID = item(None, 'ID'); NM = item(None, 'BURRITO R1.0')
bw, bh = 9.5, 3.0
wid, hid = text_wh('ID', 1.2, 0.204); wnm, hnm = text_wh('BURRITO R1.0', 1.2, 0.204)
rowW = wid + 0.5 + bw; W = max(rowW, wnm); H = bh + 0.7 + hnm
blk = B.candidates(W, H, box(14.9, 87.4, 15.1, 87.6), 7, rots=(0,), centre_w=0.0)
assert blk, 'no room for the name block'
_, bx, by, _ = blk[0]; x0, y0 = bx - W / 2, by - H / 2
idbox = box(x0 + (W - rowW) / 2 + wid + 0.5, y0, x0 + (W - rowW) / 2 + rowW, y0 + bh)
B.block(box(x0, y0, x0 + W, y0 + H), 0.2); PLACED.append(('NAME', [x0, y0, x0 + W, y0 + H], 0))
edits.append((ID, x0 + (W - rowW) / 2 + wid / 2, y0 + bh / 2, 0, 1.2, 0.204, None))
edits.append((NM, bx, y0 + bh + 0.7 + hnm / 2, 0, 1.2, 0.204, None))
LOG.append(f'name block at ({bx:.2f},{by:.2f}), {W:.1f} x {H:.1f} mm; ID box {bw} x {bh}')
for g in (B.crt['J4501'], B.crt['J4601']): pass
place(item('J4501', 'GNSS'), crt['J4501'], 8)
place(item('J4601', 'LORA'), crt['J4601'], 8)
place(item('J6101', 'RECOVERY ARM'), crt['J6101'], 4, rotpen=0.3, text='ARM')
place(item('J101', '2S PACK'), crt['J101'], 8)
place(item('J103', 'ENABLE'), crt['J103'], 8)
place(item('J4401', 'USB'), crt['J4401'], 8)
place(item('J4201', 'SWD COMMS'), crt['J4201'], 8, rotpen=0.3)
place(item('J2301', 'SWD FLIGHT'), crt['J2301'], 8, rotpen=0.3)
# pyro: the channels under the connector, the polarity beside it
JP = P['J6601']; jp = {pd['name']: pd['g'] for pd in pads_at(JP, JP.x, JP.y, JP.rot)}
place(item(None, 'PYRO 1 2 3'), unary_union([jp['4'], jp['5'], jp['6']]), 6, rots=(0,))
place(item('J6601', '+ PINS 1-3, - PINS 4-6'), crt['J6601'], 8, text='+1-3 -4-6', rotpen=0.0)
# ---- 4. the LEDs -----------------------------------------------------------------------------------------------------
LEDS = {'D9301': 'POWER', 'D9001': 'CHECKS OK', 'D9101': 'NOT READY', 'D9201': 'COMMS', 'D503': 'CAN1', 'D504': 'CAN2'}
ledpads = {r: B.pads[r] for r in LEDS}
def led_item(r):
    return item(r, LEDS[r], 'user') if r.startswith('D9') else item(None, LEDS[r], 'board')
order = sorted(LEDS, key=lambda r: B.nfree(*text_wh(LEDS[r], 1.0, 0.15), ledpads[r], 5))
for r in order:
    place(led_item(r), ledpads[r], 6, rivals=unary_union([g for q, g in ledpads.items() if q != r]))
# ---- 5. test points: greedy, then groups of neighbours re-placed together while it helps --------------------------
import itertools
TPS = sorted([r for r in P if r.startswith('TP') and 0 <= P[r].x <= 60 and 0 <= P[r].y <= B.aft], key=lambda r: int(r[2:]))
tppads = {r: B.crt[r] for r in TPS}               # a number belongs to the body it sits beside
rivals = {r: unary_union([g for q, g in tppads.items() if q != r]) for r in TPS}
base = B.occ.copy(); lab = {}                       # r -> (cost, cx, cy, rot, w, h)
def stamp(occ, L, grow=0.2):
    cost, cx, cy, rot, w, h = L; ww, hh = (w, h) if rot == 0 else (h, w)
    i0, i1 = int((cy - hh / 2 - grow) / RES), int(math.ceil((cy + hh / 2 + grow) / RES))
    j0, j1 = int((cx - ww / 2 - grow) / RES), int(math.ceil((cx + ww / 2 + grow) / RES))
    occ[max(i0, 0):i1, max(j0, 0):j1] = True
def occ_without(ex):
    o = base.copy()
    for q, L in lab.items():
        if q not in ex: stamp(o, L)
    return o
def best_for(r, occ):
    w, h = text_wh(r, 1.0, 0.15); B.occ = occ
    c = B.candidates(w, h, tppads[r], 5, rots=(0, 90), rotpen=0.8, rivals=rivals[r])
    return (c[0][0], c[0][1], c[0][2], c[0][3], w, h) if c else None
FIXED = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else {}
for r, (bb, c) in FIXED.items():
    if r not in TPS: continue
    w, h = text_wh(r, 1.0, 0.15); rot = 0 if (bb[2] - bb[0]) > (bb[3] - bb[1]) else 90
    L = (c, (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2, rot, w, h)
    o = occ_without(()); i0, i1, j0, j1 = int(bb[1] / RES) + 1, int(bb[3] / RES) - 1, int(bb[0] / RES) + 1, int(bb[2] / RES) - 1
    if not o[i0:i1, j0:j1].any(): lab[r] = L
    else: LOG.append(f'fixed label for {r} no longer fits')
left = [r for r in TPS if r not in lab]
while left:
    B.occ = occ_without(())
    r = min(left, key=lambda q: B.nfree(*text_wh(q, 1.0, 0.15), tppads[q], 4)); left.remove(r)
    L = best_for(r, occ_without(()))
    if L: lab[r] = L
    else: LOG.append(f'NO ROOM (greedy): {r}')
for it_ in range(4):
    better = 0
    for r in sorted(TPS, key=lambda q: -(lab[q][0] if q in lab else 99)):
        if r in lab and lab[r][0] <= 0.9: continue
        near = sorted((q for q in lab if q != r), key=lambda q: P[q].distance if False else math.hypot(P[q].x - P[r].x, P[q].y - P[r].y))[:3]
        group = [r] + [q for q in near if math.hypot(P[q].x - P[r].x, P[q].y - P[r].y) < 7]
        cur = sum(lab[q][0] if q in lab else 20.0 for q in group); best = None
        for order in itertools.permutations(group):
            o = occ_without(set(group)); res = {}; tot = 0
            for q in order:
                L = best_for(q, o)
                if L is None: res = None; break
                res[q] = L; tot += L[0]; stamp(o, L)
            if res and tot < cur - 0.05 and (best is None or tot < best[0]): best = (tot, res)
        if best: lab.update(best[1]); better += 1
    if not better: break
B.occ = occ_without(())
for r in TPS:
    if r not in lab: LOG.append(f'NO ROOM: {r}'); continue
    cost, cx, cy, rot, w, h = lab[r]; it = item(r, r, 'reference')
    g = box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2) if rot == 0 else box(cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2)
    edits.append((it, cx, cy, rot, 1.0, 0.15, None)); PLACED.append((r, list(g.bounds), cost))
    LOG.append(f'{r:24s} {r:7s} at ({cx:6.2f},{cy:6.2f}) {"vertical" if rot else "        "} h1.0 gap {cost:4.2f}')
# ---- 6. the logo, upright in the strip by H6 -------------------------------------------------------------------------
def logo_polys(png, width):
    import cv2
    im = cv2.imread(png, cv2.IMREAD_UNCHANGED)
    rgb, a = im[:, :, :3].astype(float), im[:, :, 3]
    lum = 0.299 * rgb[:, :, 2] + 0.587 * rgb[:, :, 1] + 0.114 * rgb[:, :, 0]
    ink = ((a > 127) & (lum > 60)).astype(np.uint8) * 255
    cs, hier = cv2.findContours(ink, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    k = width / im.shape[1]; h0, w0 = im.shape[0] / 2, im.shape[1] / 2
    pts = lambda c: [((p[0][0] - w0) * k, (p[0][1] - h0) * k) for p in cv2.approxPolyDP(c, 0.8, True)]
    polys = []
    for i, c in enumerate(cs):
        if hier[0][i][3] >= 0 or len(c) < 3: continue
        holes = [pts(cs[j]) for j in range(len(cs)) if hier[0][j][3] == i and len(cs[j]) >= 3]
        p = Polygon(pts(c), [h for h in holes if len(h) >= 3]).buffer(0)
        if not p.is_empty: polys.append(p)
    return unary_union(polys), im.shape[0] * k
LOGO_PNG = str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'layout/art/ulas-hipr-logo.png')
best = None
for L in np.arange(19.0, 10.0, -0.5):
    lg, lh = logo_polys(LOGO_PNG, L)
    lg = lg.buffer(-0.075).buffer(0.075)                     # nothing thinner than 0.15 mm survives
    up = affinity.rotate(lg, -90, origin=(0, 0))              # reads bottom to top, as KiCad's upright text
    bb = up.bounds; w, h = bb[2] - bb[0], bb[3] - bb[1]
    c = B.candidates(w + 0.1, h + 0.1, box(49.6, 91.9, 49.7, 92.0), 10, rots=(0,), centre_w=0.0)
    if c and c[0][0] < 3.0:
        _, cx, cy, _ = c[0]; best = (L, affinity.translate(up, cx - (bb[0] + bb[2]) / 2, cy - (bb[1] + bb[3]) / 2)); break
assert best, 'no room for the logo'
L, logo = best; B.block(logo.envelope, 0.2); PLACED.append(('LOGO', list(logo.envelope.bounds), 0))
LOG.append(f'logo {L:.1f} mm long, upright, bounds {[round(v, 2) for v in logo.bounds]}')
def fracture(p):
    """KiCad's gr_poly has no holes: cut a polygon with holes into pieces without."""
    out, todo = [], [p]
    while todo:
        q = todo.pop()
        if q.is_empty: continue
        if q.geom_type == 'MultiPolygon': todo += list(q.geoms); continue
        if not q.interiors: out.append(q); continue
        hx = q.interiors[0].centroid.x; bb = q.bounds
        left = q.intersection(box(bb[0] - 1, bb[1] - 1, hx, bb[3] + 1)); right = q.intersection(box(hx, bb[1] - 1, bb[2] + 1, bb[3] + 1))
        for part in (left, right):
            todo += [g for g in getattr(part, 'geoms', [part]) if g.geom_type == 'Polygon']
    return out
pieces = [q for g in getattr(logo, 'geoms', [logo]) for q in fracture(g) if q.area > 0.01]
for i, q in enumerate(pieces):
    q = q.simplify(0.01)
    pts = ' '.join(f'(xy {fmt(x + OX)} {fmt(y + OY)})' for x, y in list(q.exterior.coords)[:-1])
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, f'burrito-logo-top/{i}'))
    new_items.append(f'\t(gr_poly\n\t\t(pts\n\t\t\t{pts}\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u}")\n\t)')
LOG.append(f'logo pieces: {len(pieces)}')
# ---- 7. write --------------------------------------------------------------------------------------------------------
def text_sexp(it, cx, cy, rot, h, th, newtext):
    body = s[it['span'][0]:it['span'][1]]
    if it['kind'] == 'board':
        x, y = cx + OX, cy + OY
    else:
        p = P[it['owner']]; q = affinity.rotate(Point(cx - p.x, cy - p.y), p.rot, origin=(0, 0)); x, y = q.x, q.y
    body = re.sub(r'(\((?:gr_text|property "[^"]*"|fp_text user) "(?:[^"\\]|\\.)*"\s*)\(at [^)]*\)',
                  lambda m: m.group(1) + f'(at {fmt(x)} {fmt(y)}' + (f' {rot})' if rot else ' 0)'), body, count=1)
    body = re.sub(r'\(size [\d.]+ [\d.]+\)', f'(size {fmt(h)} {fmt(h)})', body, count=1)
    if '(thickness' in body: body = re.sub(r'\(thickness [\d.]+\)', f'(thickness {fmt(th)})', body, count=1)
    else: body = body.replace(f'(size {fmt(h)} {fmt(h)})', f'(size {fmt(h)} {fmt(h)})\n\t\t\t\t(thickness {fmt(th)})', 1)
    body = re.sub(r'\n\s*\(justify[^)]*\)', '', body)
    if newtext is not None: body = body.replace(f'"{it["text"]}"', f'"{newtext}"', 1)
    return body
rep = []
for it, cx, cy, rot, h, th, nt in edits: rep.append((it['span'], text_sexp(it, cx, cy, rot, h, th, nt)))
# the ID box (a filled gr_poly) moves with the name
m = re.search(r'\n\t\(gr_poly\n\t\t\(pts\n\t\t\t\(xy 222\.806857 184\.25\).*?\n\t\)', s, re.S)
x0b, y0b, x1b, y1b = idbox.bounds
newbox = re.sub(r'\(pts\n\t\t\t.*?\n\t\t\)', f'(pts\n\t\t\t(xy {fmt(x1b + OX)} {fmt(y1b + OY)}) (xy {fmt(x0b + OX)} {fmt(y1b + OY)}) (xy {fmt(x0b + OX)} {fmt(y0b + OY)}) (xy {fmt(x1b + OX)} {fmt(y0b + OY)})\n\t\t)', m.group(0), flags=re.S)
rep.append(((m.start(), m.end()), newbox))
out = s
for (a, b), t in sorted(rep, key=lambda r: -r[0][0]): out = out[:a] + t + out[b:]
k = out.rstrip().rfind(')')
out = out[:k] + '\n'.join(new_items) + '\n' + out[k:]
jt = '(gr_text "3v3\\nSCL\\nSDA\\nGND\\nIO2\\nIO1"\n\t\t(at '
k0 = out.index(jt) + len(jt); k1 = out.index(')', k0); xx, yy, *aa = out[k0:k1].split()
out = out[:k0] + ' '.join([fmt(float(xx) - 0.05), yy] + aa) + out[k1:]          # 0.15 mm clear of J102's pads
open(OUT, 'w').write(out)
print('\n'.join(LOG))
json.dump(PLACED, open('silk3_placed.json', 'w'))
