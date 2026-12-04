"""Each R/C's courtyard gap to the nearest courtyard in its own group, and the summed distance from each signal pad
to its net's nearest other pad.  python3 gapstat.py BOARD..."""
import sys, re, math, collections; sys.path.insert(0, '.')
import numpy as np
from isl import load, crt_at, pads_at, PLANE
from groups import groups
for b in sys.argv[1:]:
    s, P = load(b); G = groups(s); own = {r: g for g, rs in G.items() for r in rs}
    C = {r: crt_at(P[r], P[r].x, P[r].y, P[r].rot) for r in own}
    gaps = {}
    for r in own:
        if not re.match(r'^[RC]\d', r): continue
        o = [C[q].distance(C[r]) for q in G[own[r]] if q != r]
        if o: gaps[r] = min(o)
    g = np.array(list(gaps.values()))
    idx = collections.defaultdict(list)
    for r, p in P.items():
        if 0 <= p.x <= 60 and 0 <= p.y <= 127:
            for pd in pads_at(p, p.x, p.y, p.rot):
                if pd['net'] and pd['net'] not in PLANE: idx[pd['net']].append((r, pd['g'].centroid))
    wl = 0
    for n, lst in idx.items():
        if len(lst) > 8: continue
        for r, c in lst:
            o = [c2.distance(c) for r2, c2 in lst if r2 != r]
            if o: wl += min(o)
    print(f'{b.split("/")[-1]:22s} R/C {len(g)}: gap median {np.median(g):.2f} mm, mean {g.mean():.2f}; touching (<0.15) {np.mean(g < 0.15) * 100:.0f}%; '
          f'over 0.5 mm {np.sum(g > 0.5)}; over 1 mm {np.sum(g > 1.0)}; pad-to-partner sum {wl:.0f} mm')
