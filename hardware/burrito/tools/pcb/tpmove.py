"""Test points without copper whose number found no good spot move a little (3 mm at most) to where the pad and its
number both fit: clear of courtyards, pads (0.15 mm), tracks and vias (0.1 mm), holes' washers and the silk already
placed.  python3 tpmove.py BOARD OUT [MAXMOVE]"""
import sys, re, json, math
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
from shapely import affinity
from isl import load, pads_at, crt_at, OX, OY
from silkplace import Board, text_wh, RES
import writer
IN, OUT = sys.argv[1], sys.argv[2]; MAXM = float(sys.argv[3]) if len(sys.argv) > 3 else 3.0
PLACED = json.load(open('silk3_placed.json'))
s, P = load(IN)
cu = []
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)\)', b).group(1))
    cu.append((LineString(pts) if len(pts) > 1 else Point(pts[0])).buffer(w / 2))
def has_cu(r):
    pg = [pd['g'] for pd in pads_at(P[r], P[r].x, P[r].y, P[r].rot)]
    return any(g.intersects(p) for g in cu for p in pg)
ONLY = sys.argv[4].split(',') if len(sys.argv) > 4 else None
bad = [k for k, b, c in PLACED if isinstance(k, str) and k.startswith('TP') and c > 1.0]
if ONLY: bad = ONLY
placed_tps = {k for k, b, c in PLACED if isinstance(k, str) and k.startswith('TP')}
bad += [r for r in P if r.startswith('TP') and 0 <= P[r].x <= 60 and 0 <= P[r].y <= 127 and r not in placed_tps]
moves = {}; newlab = {}
for r in sorted(set(bad), key=lambda q: int(q[2:])):
    if has_cu(r): print(r, 'has copper: stays'); continue
    # the board without this test point
    a, b = P[r].span; open('_tp.kicad_pcb', 'w').write(s[:a] + s[b:])
    B = Board('_tp.kicad_pcb')
    for k, bb, c in PLACED:
        if k == r: continue
        if isinstance(k, str) and k.startswith('TP') and (c > 0.9 or k in bad): continue
        B.block(box(*bb), 0.2)
    for q, (dx, dy) in moves.items():                       # test points already moved this run, and their numbers
        p = P[q]; B.block(affinity.translate(crt_at(p, p.x, p.y, p.rot), dx, dy), 0.0); B.block(box(*newlab[q]), 0.2)
    # where the pad itself may go: B's obstacles plus copper (+0.1), minus the label-only ones (placed silk)
    p = P[r]; crt0 = crt_at(p, p.x, p.y, p.rot); pad0 = unary_union([pd['g'] for pd in pads_at(p, p.x, p.y, p.rot)])
    cug = unary_union([g.buffer(0.1) for g in cu if g.distance(crt0) < 19])
    w, h = text_wh(r, 1.0, 0.15)
    best = None
    RM = {'TP35': 16.0, 'TP17': 12.0}.get(r, MAXM)
    steps = [(dx, dy) for dx in np.arange(-RM, RM + 1e-6, 0.2) for dy in np.arange(-RM, RM + 1e-6, 0.2) if math.hypot(dx, dy) <= RM]
    steps.sort(key=lambda d: math.hypot(*d))
    occ0 = B.occ.copy()
    for dx, dy in steps:
        if best and math.hypot(dx, dy) > best[0]: break
        cg = affinity.translate(crt0, dx, dy); bb = cg.bounds
        if bb[0] < (2.5 if bb[3] > 84 else 0.4) or bb[2] > 59.6 or bb[1] < 0.4 or bb[3] > B.aft - 0.4: continue   # the power band keeps 2.5 mm off the left edge
        i0, i1, j0, j1 = int(bb[1] / RES), int(math.ceil(bb[3] / RES)), int(bb[0] / RES), int(math.ceil(bb[2] / RES))
        loc = B.c.raster(cg)[i0:i1, j0:j1] > 0.5
        if (occ0[i0:i1, j0:j1] & loc).any(): continue
        if affinity.translate(pad0, dx, dy).buffer(0.1).intersects(cug): continue
        if any(cg.intersection(B.crt[q]).area > 1e-4 for q in B.crt if q != r and B.crt[q].distance(cg) < 0.01 and not q.startswith(('FID', 'MK', 'H'))): continue
        if any(cg.intersection(affinity.translate(crt_at(P[q], P[q].x, P[q].y, P[q].rot), *moves[q])).area > 1e-4 for q in moves): continue
        B.occ = occ0 | (B.c.raster(cg) > 0.5)
        riv = unary_union([B.crt[q] for q in B.crt if q.startswith('TP') and q not in moves and q != r] + [affinity.translate(crt_at(P[q], P[q].x, P[q].y, P[q].rot), *moves[q]) for q in moves])
        c = B.candidates(w, h, cg, 3, rots=(0,), rivals=riv)
        B.occ = occ0
        if not c or c[0][0] > 0.6: continue
        cost = math.hypot(dx, dy) + c[0][0]
        if best is None or cost < best[0]: best = (cost, dx, dy, c[0])
    if best is None: print(r, 'no spot within', MAXM, 'mm'); continue
    cst, lx, ly, lrot = best[3]; ww, hh = (w, h) if lrot == 0 else (h, w)
    newlab[r] = [lx - ww / 2, ly - hh / 2, lx + ww / 2, ly + hh / 2]
    moves[r] = (best[1], best[2]); print(f'{r}: move ({best[1]:+.1f}, {best[2]:+.1f}), number gap {best[3][0]:.2f}')
pose = {r: (P[r].x + dx, P[r].y + dy, P[r].rot) for r, (dx, dy) in moves.items()}
t, n = writer.apply(s, pose); open(OUT, 'w').write(t)
json.dump({r: list(v) for r, v in moves.items()}, open('tpmove_report.json', 'w'))
fixed = {k: [bb, c] for k, bb, c in PLACED if isinstance(k, str) and k.startswith('TP') and c <= 0.9 and k not in moves}
for r, bb in newlab.items(): fixed[r] = [bb, 0.6]
json.dump(fixed, open('tp_fixed.json', 'w'))
print('moved', n)
