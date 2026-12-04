"""Pyro band islands: the channel cell (solved once, copied), J6601 with its caps, the continuity mux."""
import sys, json, re
sys.path.insert(0, '.')
from isl import load, netrefs
from solve import Island
from card import card
s, P = load('base.kicad_pcb'); NR = netrefs(P)
runs = json.load(open('cell_runs.json'))
best = max(runs, key=lambda r: r[0]['pack_bbox']); cell1 = best[1]          # ref -> [x, y, rot], U6304 at origin
print('cell variant', best[0])
def role(r, k):
    return (P[r].fp, tuple(sorted(re.sub(r'(PYRO|OUTPUT)%d' % k, r'\1#', pd['net']) for pd in P[r].pads if pd['net'])))
def chan_map(k):
    pool = {r for r, p in P.items() if p.sheet in (f'06pyro{k}', '06e-continuity')}
    m = {}
    for r in cell1:
        want = role(r, 1); hit = [q for q in pool if role(q, k) == want and q not in m.values()]
        assert len(hit) == 1, (r, k, hit); m[r] = hit[0]
    return m
cells = {1: {r: tuple(v) for r, v in cell1.items()}}
for k in (2, 3):
    mp = chan_map(k); cells[k] = {mp[r]: tuple(v) for r, v in cell1.items()}
    print(k, ' '.join(f'{a}>{b}' for a, b in mp.items()))
# J6601 + its 1 nF caps, J6601 fixed square to the forward edge
jref = ['J6601'] + [f'C660{i}' for i in range(1, 7)]
J = Island(P, jref, 'J6601', (0.0, 0.0, 0.0), window=14, lam=0.3, netrefs=NR,
           weights={f'OUTPUT{i}_{h}': 3.0 for i in (1, 2, 3) for h in ('HIGH', 'LOW')},
           rots=None)
# the caps may not sit in front of the mouth: forbid y < -9.42 (the body), i.e. keep them behind the body line
J.place(jref[1:], passes=2); print('J6601 island', J.report()); card(J, 'isl_j6601.png', 'J6601 + C6601-6')
# continuity mux
mref = ['U6901', 'C6901', 'R6714', 'R6724', 'R6734', 'R6917', 'R6927', 'R6937', 'R6916', 'R6926', 'R6936', 'TP1', 'TP2', 'TP3']
w = {'FLIGHT_3V3': 0.0}
for k in (1, 2, 3): w.update({f'PYRO{k}_CONT_SCALED': 2.0, f'ADC_PYRO{k}_CONTINUITY': 1.5})
M = Island(P, mref, 'U6901', (0.0, 0.0, 0.0), window=14, lam=0.15, netrefs=NR, weights=w)
order = ['C6901', 'R6917', 'R6927', 'R6937', 'R6916', 'R6926', 'R6936', 'R6714', 'R6724', 'R6734', 'TP1', 'TP2', 'TP3']
best_m = None
for rot in (0, 90):
    M = Island(P, mref, 'U6901', (0.0, 0.0, rot), window=14, lam=0.15, netrefs=NR, weights=w)
    M.place(order, passes=2); r = M.report(); print('mux', rot, r)
    if best_m is None or r['pack_bbox'] > best_m[0]['pack_bbox']: best_m = (r, dict(M.pose), M)
card(best_m[2], 'isl_mux.png', f'Continuity mux {best_m[0]}')
out = dict(cells={k: {r: list(v) for r, v in c.items()} for k, c in cells.items()},
           j6601={r: list(v) for r, v in J.pose.items()}, mux={r: list(v) for r, v in best_m[1].items()})
json.dump(out, open('pyro_islands.json', 'w'), indent=0)
