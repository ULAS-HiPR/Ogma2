import sys, time, json
sys.path.insert(0, '.')
from isl import load
from solve import Island
from card import card
s, P = load("base.kicad_pcb")
from isl import netrefs
NR = netrefs(P)
CH = {1: ('U6304','C6304','R6310','R6314','R6303','Q6301','R6302','R6304','R6305','R6911','R6912','R6913','R6914','R6915')}
refs = CH[1]
S, N = 20.0, -20.0
tg = {'OUTPUT1_HIGH': [(0, S)], 'OUTPUT1_LOW': [(0, S)], 'PYRO1_FIRE': [(0, S)], 'PYRO1_LS_SELECT': [(0, S)],
      'PYRO1_CONT_MID': [(0, S)], 'RECOVERY_ARMED_VBAT': [(0, N)]}
w = {'OUTPUT1_HIGH': 1.0, 'OUTPUT1_LOW': 1.0, 'PYRO1_FIRE': 0.4, 'PYRO1_LS_SELECT': 0.4, 'PYRO1_CONT_MID': 0.3,
     'RECOVERY_ARMED_VBAT': 0.2, 'PYRO1_ENERGY': 3.0, 'PYRO1_CL': 3.0, 'PYRO1_GATE': 2.0}
order = ['C6304','R6314','R6310','R6303','Q6301','R6304','R6305','R6302','R6912','R6911','R6913','R6914','R6915']
res = []
for rot in (0, 90, 180, 270):
    t = time.time()
    I = Island(P, refs, 'U6304', (0.0, 0.0, rot), targets=tg, weights=w, window=14, lam=0.15, netrefs=NR)
    I.place(order, passes=2)
    r = I.report(); r['rot'] = rot; r['t'] = round(time.time() - t, 1); res.append((r, dict(I.pose)))
    print(r, flush=True)
    card(I, f'cell_r{rot}.png', f'CH1 cell, U6304 at {rot}: {r}', ports=None)
json.dump(res, open('cell_runs.json', 'w'))
