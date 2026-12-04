"""For each MCU and each turn (0/90/180/270 about its centre, alone): signal pins whose nearest partner pad
(>4 mm away) lies on the wrong side of the package (>90 deg off the pin's outward direction), and summed
pin-to-nearest-partner distance. Rails with many loads and GND left out."""
import sys, math, collections; sys.path.insert(0, '.')
from isl import load, pads_at
s, P = load(sys.argv[1])
cnt = collections.Counter(pd['net'] for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot) if pd['net'])
SKIP = {n for n, c in cnt.items() if c > 8} | {'GND'}
for m in sys.argv[2:]:
    p = P[m]
    others = collections.defaultdict(list)
    for r, q in P.items():
        if r == m or not (0 <= q.x <= 60 and 0 <= q.y <= 127): continue
        for pd in pads_at(q, q.x, q.y, q.rot):
            if pd['net'] and pd['net'] not in SKIP: others[pd['net']].append(pd['g'].centroid.coords[0])
    for R in (0, 90, 180, 270):
        rot = (p.rot + R) % 360
        wrong = 0; tot = 0; n = 0
        for pd in pads_at(p, p.x, p.y, rot):
            if not pd['net'] or pd['net'] not in others: continue
            c = pd['g'].centroid.coords[0]; ox, oy = c[0] - p.x, c[1] - p.y
            # outward direction: dominant axis of the pin's offset from centre
            out = (math.copysign(1, ox), 0) if abs(ox) > abs(oy) else (0, math.copysign(1, oy))
            q = min(others[pd['net']], key=lambda t: math.hypot(t[0] - c[0], t[1] - c[1]))
            d = math.hypot(q[0] - c[0], q[1] - c[1]); tot += d; n += 1
            if d > 4 and (q[0] - c[0]) * out[0] + (q[1] - c[1]) * out[1] < 0: wrong += 1
        print(f'{m} turn +{R:3d} (rot {rot:5.0f}): wrong-side {wrong:3d}/{n}  sum to partner {tot:6.0f} mm')
