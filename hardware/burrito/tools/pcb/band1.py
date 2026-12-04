import sys, json, copy, itertools, time
sys.path.insert(0, '.')
import numpy as np
from isl import load, netrefs, PLANE
from solve import Island, allowances
from tess import Isl, Band, compose
from card import card
s, P = load('base.kicad_pcb'); NR = netrefs(P)
D = json.load(open('pyro_islands.json'))
def glob_of(refs):
    rs = set(refs)
    tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
# J6601 island again, now without via sites on nets its own through-hole pins carry
jref = ['J6601'] + [f'C660{i}' for i in range(1, 7)]
J = Island(P, jref, 'J6601', (0.0, 0.0, 0.0), window=14, lam=0.3, netrefs=NR,
           weights={f'OUTPUT{i}_{h}': 3.0 for i in (1, 2, 3) for h in ('HIGH', 'LOW')})
J.glob = glob_of(jref); J.allow = {r: allowances(P[r], J.glob) for r in jref}
J.place(jref[1:], passes=2); print('J6601 island', J.report()); card(J, 'isl_j6601.png', f'J6601 + C6601-6 {J.report()}')
isl = {'J': Isl('J', P, dict(J.pose), glob_of(jref), fixed_rot=0)}
for k in ('1', '2', '3'):
    poses = {r: tuple(v) for r, v in D['cells'][k].items()}; isl['c' + k] = Isl('c' + k, P, poses, glob_of(poses))
mp = {r: tuple(v) for r, v in D['mux'].items()}; isl['mux'] = Isl('mux', P, mp, glob_of(mp))
tp = {'TP4': (0.0, 0.0, 0.0)}; isl['tp4'] = Isl('tp4', P, tp, glob_of(tp), fixed_rot=0)
SOUTH = (30.0, 40.0)
pull = {}
for k in (1, 2, 3):
    pull[f'PYRO{k}_FIRE'] = {'pts': [SOUTH], 'w': 0.25}; pull[f'PYRO{k}_LS_SELECT'] = {'pts': [SOUTH], 'w': 0.25}
    pull[f'ADC_PYRO{k}_CONTINUITY'] = {'pts': [SOUTH], 'w': 0.15}
    pull[f'OUTPUT{k}_HIGH'] = {'w': 0.6}; pull[f'OUTPUT{k}_LOW'] = {'w': 0.6}; pull[f'PYRO{k}_CONT_MID'] = {'w': 0.3}
pull['RECOVERY_ARMED_VBAT'] = {'w': 0.0}
jb = isl['J'].at(0, 0, 0).bounds; JY = 0.4 - jb[1]
best = None; t0 = time.time()
LIM = float(sys.argv[1]) if len(sys.argv) > 1 else 40
for jx in np.arange(-jb[0] + 0.4, 60 - jb[2] - 0.4 + 1e-6, 3.0):
    base = Band(0, 40); base.add_fixed(isl['J'], 0, float(jx), JY)
    for order in itertools.permutations(['c1', 'c2', 'c3', 'mux']):
        b = copy.deepcopy(base); ok = True; plc = {'J': (0, float(jx), JY)}
        for nm in order:
            r = b.drop(isl[nm], pull, maxdepth=LIM)
            if r is None: ok = False; break
            plc[nm] = r[1:]
        if not ok: continue
        r = None
        for xr in ((0, 3.0), (57.0, 60)):
            bb = copy.deepcopy(b); rr = bb.drop(isl['tp4'], {}, xrange=xr, maxdepth=LIM)
            if rr and (r is None or rr[0] < r[0][0]): r = (rr, bb)
        if r is None: continue
        plc['tp4'] = r[0][1:]; b = r[1]
        prof = b.profile(); mean, mx = float(prof.mean()), float(prof.max())
        # port length: each fire output to its J6601 pin, Manhattan
        port = 0.0
        for n, pts in b.portpts.items():
            if len(pts) > 1 and (n.startswith('OUTPUT') or 'CONT_MID' in n):
                port += sum(abs(a[0] - c[0]) + abs(a[1] - c[1]) for a in pts for c in pts) / (2 * len(pts))
        score = mean + 0.01 * port
        if best is None or score < best[0]: best = (score, mean, mx, port, plc, b)
if best is None: print('no fit under', LIM); sys.exit(1)
print(f'searched in {time.time() - t0:.0f} s; best mean depth {best[1]:.2f} mm, max {best[2]:.2f} mm, fire/continuity port length {best[3]:.0f} mm')
print(best[4])
json.dump(dict(place={k: list(v) for k, v in best[4].items()}, mean=best[1], max=best[2]), open(f'band1_{LIM:g}.json', 'w'))
np.save(f'band1_{LIM:g}_profile.npy', best[5].profile())
