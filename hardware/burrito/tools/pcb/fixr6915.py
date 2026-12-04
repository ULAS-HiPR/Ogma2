import sys, json
sys.path.insert(0, '.')
from isl import load, netrefs
from solve import Island
from card import card
s, P = load('base.kicad_pcb'); NR = netrefs(P)
runs = json.load(open('cell2_12x14.5_r90.json')); r0, pose = runs[1]
refs = list(pose)
W, H, rot = 12.0, 14.5, 90
lim = (-W / 2, -(H - 3.9), W / 2, 3.9)
best = None
for moves in (['R6915'], ['R6915', 'R6314'], ['R6915', 'R6913', 'R6914'], ['R6915', 'R6302', 'R6304', 'R6305']):
    for wl in (3.0, 6.0):
        w = {'OUTPUT1_HIGH': 2.0, 'OUTPUT1_LOW': wl, 'PYRO1_FIRE': 3.0, 'PYRO1_LS_SELECT': 1.5, 'PYRO1_CONT_MID': 0.3,
             'RECOVERY_ARMED_VBAT': 0.1, 'PYRO1_ENERGY': 3.0, 'PYRO1_CL': 3.0, 'PYRO1_GATE': 2.0, 'PYRO1_TEST_MID': 1.5, 'PYRO1_RETURN_MID': 1.5}
        fixed = {r: tuple(v) for r, v in pose.items() if r not in moves and r != 'U6304'}
        I = Island(P, refs, 'U6304', tuple(pose['U6304']), weights=w, window=14, lam=0.05, netrefs=NR, limit=lim, fixed=fixed)
        try:
            I.place(moves, passes=1)
        except RuntimeError as e:
            print(moves, wl, 'no fit'); continue
        rep = I.report(); print(moves, wl, rep)
        if best is None or (rep['cross'], -rep['pack_bbox']) < (best[0]['cross'], -best[0]['pack_bbox']): best = (rep, dict(I.pose), I)
card(best[2], 'cell_fixed.png', f'cell, R6915 re-placed {best[0]}')
json.dump([[best[0], {r: list(v) for r, v in best[1].items()}]], open('cell_fixed.json', 'w'))
