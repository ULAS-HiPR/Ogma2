import sys, json, itertools
sys.path.insert(0, '.')
from isl import load, netrefs, crt_at
from solve import Island, untangle
from card import card
from power_islands import ISL
s, P = load('base2.kicad_pcb'); NR = netrefs(P)
d = ISL['entry']; a = 'J101'; rot = P[a].rot
cb = crt_at(P[a], 0, 0, rot).bounds; lim = (-6, -40, 40, cb[3])
R, U = 22.0, -22.0
tg = {'VBAT_SHUNT_IN': [(R, -3)], 'ENERGY_TAP': [(R, -3)], 'VBAT_PROTECTED': [(R, -3)], 'BAT_SHDN_N': [(R, 3)],
      'BRANCH_FAULT_N': [(5, U)], 'BAT_SOURCE_PG': [(5, U)], 'FLIGHT_3V3': []}
w = dict(d['w']); w.update({'VBAT_SHUNT_IN': 1.0, 'VBAT_PROTECTED': 0.5, 'BAT_SHDN_N': 0.5, 'BRANCH_FAULT_N': 0.2, 'BAT_SOURCE_PG': 0.3,
                           'BAT_UV_DIV': 3.0, 'BAT_OV_DIV': 3.0, 'BAT_PG_DIV': 3.0, 'BAT_BLOCK_DRV': 3.0, 'BAT_SOURCE_FAULT_N': 2.0})
res = []
for ur, qr in itertools.product((0, 90, 270), (0,)):
    for lam in (0.05, 0.12):
        I = Island(P, d['refs'], a, (0.0, 0.0, rot), targets=tg, weights=w, window=20, lam=lam, netrefs=NR, limit=lim,
                   rots={'U101': (ur,), 'Q101': (qr,)})
        try: I.place(d['order'], passes=2)
        except RuntimeError as e: print(ur, lam, 'no fit', e); continue
        untangle(I); r = I.report(); r.update(ur=ur, lam=lam); print(r, flush=True)
        res.append((r, {k: list(v) for k, v in I.pose.items()}, I))
best = min(res, key=lambda x: (x[0]['cross'], -x[0]['pack_bbox']))
card(best[2], 'pw_entry.png', f'entry: {best[0]}')
json.dump(dict(best=[best[0], best[1]]), open('pw_entry.json', 'w'))
print('BEST', best[0])
