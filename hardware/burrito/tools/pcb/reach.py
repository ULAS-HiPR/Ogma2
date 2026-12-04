"""Why does a net fail? Flood-fill each open cluster of the net over L1/L3/L6 (vias where a via fits) at the net's
thinnest width and report: cells reachable from each cluster, and which clusters meet.  A tiny region = the pad is
boxed in (needs an escape); big regions that never meet = a wall between them.
python3 reach.py BOARD NET[,NET] [w] [res]"""
import sys, numpy as np
from collections import deque
sys.path.insert(0, '.')
from shapely.geometry import box
from shapely.ops import unary_union
import rats
from groute import GR, cls
from isl import pads_at, Canvas
B = sys.argv[1]; NETS = sys.argv[2].split(','); W0 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.15
res = float(sys.argv[4]) if len(sys.argv) > 4 else 0.05
_, P, G, own, CL = rats.clusters(B); gr = GR(B)
padg = {(r, pd['name']): (pd['g'], pd['typ'] == 'thru_hole') for r, p in gr.P.items() for pd in pads_at(p, p.x, p.y, p.rot)}
for n in NETS:
    cl = CL[n]
    if len(cl) < 2: print(n, 'joined'); continue
    terms = []
    for c in cl:
        gs = [padg[tuple(k)][0] for k in c['pads']]; th = any(padg[tuple(k)][1] for k in c['pads'])
        terms.append((unary_union(gs), [0, 1, 2, 3] if th or c["via"] else [0], c['pads']))
    W = box(*unary_union([g for g, _, _ in terms]).bounds).buffer(float(__import__("os").environ.get("RW", "6")), join_style=2).intersection(box(0, 0, 60, 126.95))
    C = Canvas(*W.bounds, res); M = 0.05
    blk = {l: gr._blocked(C, W, n, W0, l, M) for l in (0, 1, 2, 3)}
    vb = gr._via_blocked(C, W, n, cls(n)[2], M)
    def fill(k):
        g, ls, _ = terms[k]; mk = C.raster(g.buffer(-0.02) if g.area > 0.02 else g.buffer(0.03)) > 0.5
        seen = np.zeros((4, C.ny, C.nx), bool); dq = deque()
        for i, j in zip(*np.nonzero(mk)):
            for l in ls:
                seen[l, i, j] = True; dq.append((l, i, j))
        while dq:
            l, i, j = dq.popleft()
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                a, b = i + di, j + dj
                if 0 <= a < C.ny and 0 <= b < C.nx and not seen[l, a, b] and not blk[l][a, b]: seen[l, a, b] = True; dq.append((l, a, b))
            if not vb[i, j]:
                for l2 in (0, 1, 2, 3):
                    if not seen[l2, i, j] and not blk[l2][i, j]: seen[l2, i, j] = True; dq.append((l2, i, j))
        return seen, mk
    S = [fill(k) for k in range(len(terms))]
    print(f'{n}  (w {W0}, window {[round(v,1) for v in W.bounds]})')
    for k, (seen, mk) in enumerate(S):
        meets = [m for m in range(len(terms)) if m != k and (seen.any(0) & S[m][1]).any()]
        area = seen.sum() * res * res
        print(f'  {"+".join(f"{r}.{p}" for r, p in terms[k][2][:3]):28s} reach {area:7.1f} mm2  (L1 {seen[0].sum()*res*res:6.1f})  meets {meets}')
    if '--png' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        cols = [(0.2, 0.5, 1.0), (1.0, 0.45, 0.2), (0.2, 0.75, 0.3), (0.75, 0.3, 0.85), (0.9, 0.8, 0.1)]
        fig, axs = plt.subplots(1, 3, figsize=(18, 18 * C.ny / C.nx / 3 + 1))
        for l, ax in enumerate(axs):
            img = np.ones((C.ny, C.nx, 3)); img[blk[l]] = (0.75, 0.75, 0.75)
            for k, (seen, mk) in enumerate(S): img[seen[l]] = cols[k % 5]
            for k, (seen, mk) in enumerate(S): img[mk] = (0, 0, 0)
            ax.imshow(img, extent=(C.x0, C.x0 + C.nx * C.res, C.y0 + C.ny * C.res, C.y0)); ax.set_title(f'{n} {["L1", "L3", "L6"][l]}')
        fig.tight_layout(); fig.savefig(f'reach_{n}.png', dpi=70); plt.close(fig)
