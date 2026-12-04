"""Re-place the numbers of the given test points on a board, everything else kept.  python3 relabel.py BOARD REF..."""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely import affinity
from silkplace import Board, text_wh
from writer import fmt
import silkaudit
path = sys.argv[1]; refs = sys.argv[2:]
B = Board(path); s, P = B.s, B.P
T = silkaudit.items(s, P)
for t in T:
    if t['owner'] not in refs and 0 <= t['x'] <= 60 and 0 <= t['y'] <= 127: B.block(t['g'], 0.2)
tps = [r for r in P if r.startswith('TP')]
for r in refs:
    w, h = text_wh(r, 1.0, 0.15)
    riv = unary_union([B.crt[q] for q in tps if q != r])
    c = B.candidates(w, h, B.crt[r], 5, rots=(0, 90), rotpen=0.8, rivals=riv)
    cost, cx, cy, rot = c[0]; print(r, round(cx, 2), round(cy, 2), rot, 'gap', round(cost, 2))
    ww, hh = (w, h) if rot == 0 else (h, w); B.block(Point(cx, cy).buffer(0.01).envelope.buffer(max(ww, hh)), 0.0) if False else None
    from shapely.geometry import box; B.block(box(cx - ww / 2, cy - hh / 2, cx + ww / 2, cy + hh / 2), 0.2)
    it = [t for t in T if t['owner'] == r and t['kind'] == 'reference'][0]
    p = P[r]; q = affinity.rotate(Point(cx - p.x, cy - p.y), p.rot, origin=(0, 0))
    body = s[it['span'][0]:it['span'][1]]
    nb = re.sub(r'(\(property "Reference" "[^"]*"\s*)\(at [^)]*\)', lambda m: m.group(1) + f'(at {fmt(q.x)} {fmt(q.y)} {rot})', body, count=1)
    s = s[:it['span'][0]] + nb + s[it['span'][1]:]
    T = silkaudit.items(s, P) if False else T
open(path, 'w').write(s)
