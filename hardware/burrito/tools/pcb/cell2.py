import sys, json, itertools
sys.path.insert(0, '.')
from isl import load, netrefs
from solve import Island
from card import card
s, P = load('base.kicad_pcb'); NR = netrefs(P)
refs = ('U6304','C6304','R6310','R6314','R6303','Q6301','R6302','R6304','R6305','R6911','R6912','R6913','R6914','R6915')
w = {'OUTPUT1_HIGH': 2.0, 'OUTPUT1_LOW': 2.0, 'PYRO1_FIRE': 3.0, 'PYRO1_LS_SELECT': 1.5, 'PYRO1_CONT_MID': 0.3,
     'RECOVERY_ARMED_VBAT': 0.1, 'PYRO1_ENERGY': 3.0, 'PYRO1_CL': 3.0, 'PYRO1_GATE': 2.0, 'PYRO1_TEST_MID': 1.5, 'PYRO1_RETURN_MID': 1.5}
orders = [['C6304','R6310','R6314','R6303','R6912','R6911','Q6301','R6304','R6305','R6302','R6913','R6914','R6915'],['C6304','R6314','R6310','R6303','Q6301','R6304','R6305','R6302','R6912','R6911','R6913','R6914','R6915'],
          ['C6304','R6310','R6314','Q6301','R6304','R6305','R6302','R6913','R6914','R6915','R6303','R6912','R6911']]
W, H = float(sys.argv[1]), float(sys.argv[2]); rot = int(sys.argv[3])
out = []
for oi, order in enumerate(orders):
    for top in (True, False):
        # anchor at the top (or the bottom) of the box, centred across
        hh = 3.9 if rot in (90, 270) else 2.75; ww = 2.75 if rot in (90, 270) else 3.9
        lim = (-W / 2, -hh - 0.0, W / 2, H - hh) if top else (-W / 2, -(H - hh), W / 2, hh)
        I = Island(P, refs, 'U6304', (0.0, 0.0, rot), weights=w, window=14, lam=0.05, netrefs=NR, limit=lim)
        try:
            I.place(order, passes=2)
        except RuntimeError as e:
            print(W, H, rot, oi, top, 'no fit', e); continue
        r = I.report(); print(W, H, rot, oi, top, r, flush=True)
        out.append((r, dict(I.pose)))
        card(I, f'cell2_{W:g}x{H:g}_r{rot}_{oi}{"t" if top else "b"}.png', f'{W}x{H} r{rot} o{oi} {r}')
json.dump(out, open(f'cell2_{W:g}x{H:g}_r{rot}.json', 'w'))
