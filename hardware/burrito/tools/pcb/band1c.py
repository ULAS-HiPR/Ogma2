"""Pyro band, laid left to right along the forward edge: c2 | c1 | J6601 | c3 | mux; every island as high as it goes."""
import sys, json, re, itertools, copy
sys.path.insert(0, '.')
import numpy as np
from isl import load, netrefs, PLANE
from solve import Island, allowances
from tess import Isl, Band
from card import card
s, P = load('base.kicad_pcb'); NR = netrefs(P)
cellfile, cellidx = sys.argv[1], int(sys.argv[2])
cell1 = {r: tuple(v) for r, v in json.load(open(cellfile))[cellidx][1].items()}
def role(r, k):
    return (P[r].fp, tuple(sorted(re.sub(r'(PYRO|OUTPUT)%d' % k, r'\1#', pd['net']) for pd in P[r].pads if pd['net'])))
def chan(k):
    pool = {r for r, p in P.items() if p.sheet in (f'06pyro{k}', '06e-continuity')}; m = {}
    for r in cell1:
        hit = [q for q in pool if role(q, k) == role(r, 1) and q not in m.values()]; assert len(hit) == 1; m[r] = hit[0]
    return {m[r]: v for r, v in cell1.items()}
def glob_of(refs):
    rs = set(refs); tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
jref = ['J6601'] + [f'C660{i}' for i in range(1, 7)]
J = Island(P, jref, 'J6601', (0.0, 0.0, 0.0), window=14, lam=0.3, netrefs=NR,
           weights={f'OUTPUT{i}_{h}': 3.0 for i in (1, 2, 3) for h in ('HIGH', 'LOW')})
J.glob = glob_of(jref); J.allow = {r: allowances(P[r], J.glob) for r in jref}; J.place(jref[1:], passes=2)
poses = {'J': dict(J.pose), 'c1': cell1, 'c2': chan(2), 'c3': chan(3)}
isl = {k: Isl(k, P, v, glob_of(v), fixed_rot=(0 if k == 'J' else None)) for k, v in poses.items()}
jb = isl['J'].at(0, 0, 0, 'crt').bounds
best = None
poses['tp4'] = {'TP4': (0.0, 0.0, 0.0)}; isl['tp4'] = Isl('tp4', P, poses['tp4'], glob_of(poses['tp4']), fixed_rot=0)
for seq in (['c2', 'c1', 'J', 'c3', 'tp4'], ['c1', 'J', 'c3', 'c2', 'tp4'], ['tp4', 'c2', 'c1', 'J', 'c3']):
    for rots in itertools.product((0, 180), repeat=3):
        for mrot in (0,):
            b = Band(0, 40); ok = True; plc = {}; xcur = 0.0
            rr = dict(zip(('c1', 'c2', 'c3'), rots)); rr['tp4'] = 0; rr['J'] = 0
            for nm in seq:
                X, Y, bb = b.candidates(isl[nm], rr[nm], use_border=(nm != 'J'))
                if nm == 'J':
                    k = np.abs(Y + bb[1] - 0.4) < 0.06; X, Y = X[k], Y[k]
                elif nm != 'tp4':
                    k = Y + bb[1] <= 1.2; X, Y = X[k], Y[k]            # one row along the forward edge
                if len(X) == 0: ok = False; break
                c = (X + bb[0]) * 1.0 + 2.0 * (Y + bb[1])       # leftmost, then highest
                if nm == 'tp4':                                  # the black GND loop on a side edge
                    k = (X + bb[0] < 1.0) | (X + bb[2] > 59.0); X, Y = X[k], Y[k]
                    if len(X) == 0: ok = False; break
                    c = (Y + bb[3]) * 1.0
                i = int(np.argmin(c)); b.add_fixed(isl[nm], rr[nm], float(X[i]), float(Y[i])); plc[nm] = (rr[nm], float(X[i]), float(Y[i]))
            if not ok: continue
            if any(nm not in plc for nm in seq): continue
            prof = b.profile(); mean, mx = float(prof.mean()), float(prof.max())
            right = max(isl[n].at(*plc[n], 'crt').bounds[2] for n in plc)
            if right > 59.6: continue
            port = 0.0
            for n, pts in b.portpts.items():
                if len(pts) > 1 and (n.startswith('OUTPUT') or 'CONT_MID' in n):
                    port += sum(abs(a[0] - c2[0]) + abs(a[1] - c2[1]) for a in pts for c2 in pts) / (2 * len(pts))
            sc = mx + 0.3 * mean + 0.005 * port
            if best is None or sc < best[0]: best = (sc, mean, mx, port, seq, plc)
if best is None: print('no arrangement fits'); sys.exit(1)
print(f'mean depth {best[1]:.2f}, max {best[2]:.2f}, port {best[3]:.0f} mm, order {best[4]}')
print(best[5])
json.dump(dict(poses={k: {r: list(v) for r, v in d.items()} for k, d in poses.items()}, place={k: list(v) for k, v in best[5].items()},
               mean=best[1], max=best[2]), open('band1c.json', 'w'))
