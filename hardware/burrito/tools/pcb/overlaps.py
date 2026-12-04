"""Courtyard overlaps (area > 0.01 mm2) between any two on-board parts, and pad nets compared with a reference board.
python3 overlaps.py BOARD [REF]"""
import sys, re; sys.path.insert(0, '.')
from shapely.strtree import STRtree
from shapely.geometry import Point
from isl import load, crt_at
s, P = load(sys.argv[1])
refs = [r for r, p in P.items() if -1 <= p.x <= 61 and -1 <= p.y <= 128]
G = [Point(P[r].x, P[r].y).buffer(4.0, 32) if re.fullmatch(r'H\d+', r) else crt_at(P[r], P[r].x, P[r].y, P[r].rot) for r in refs]
t = STRtree(G); bad = []
for i, g in enumerate(G):
    for j in t.query(g):
        if j <= i: continue
        a = g.intersection(G[j]).area
        if a > 0.01 and not (re.fullmatch(r'H\d+', refs[i]) and re.fullmatch(r'H\d+', refs[j])): bad.append((refs[i], refs[j], round(a, 3)))
print('courtyard overlaps:', bad)
if len(sys.argv) > 2:
    s2, Q = load(sys.argv[2])
    diff = [r for r in P if r in Q and sorted((pd['name'], pd['net']) for pd in P[r].pads) != sorted((pd['name'], pd['net']) for pd in Q[r].pads)]
    print('parts', len(P), 'vs', len(Q), '; missing', sorted(set(Q) - set(P)), '; new', sorted(set(P) - set(Q)), '; pad nets changed', diff)
