"""Fire power nets in the pyro band: OUTPUTx_HIGH / OUTPUTx_LOW / PYROx_ENERGY at 1.0 mm, 0.5 mm clear, L1 first."""
import sys, time; sys.path.insert(0, '.')
from shapely.ops import unary_union
from srouter import Board
from isl import pads_at
IN, OUT = sys.argv[1], sys.argv[2]; LAY = [int(v) for v in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0]
B = Board(IN)
from shapely.geometry import box
REGION = box(0, 0, 60, float(sys.argv[4]) if len(sys.argv) > 4 else 16.5)
def terms(net, thin=()):
    t = []; P = B.P
    for r, p in P.items():
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net'] == net: t.append((r, pd['name'], pd['g'], [0] if pd['typ'] != 'thru_hole' else [0, 1, 2]))
    return t
order = ['PYRO1_ENERGY', 'PYRO2_ENERGY', 'PYRO3_ENERGY'] + (sys.argv[5].split(',') if len(sys.argv) > 5 else ['OUTPUT2_HIGH', 'OUTPUT2_LOW', 'OUTPUT1_HIGH', 'OUTPUT1_LOW', 'OUTPUT3_HIGH', 'OUTPUT3_LOW'])
TAPS = {'R6912', 'R6913', 'R6915', 'R6922', 'R6923', 'R6925', 'R6932', 'R6933', 'R6935'}
res = {}
for net in order:
    t0 = time.time(); T = terms(net)
    main = [x for x in T if x[0] not in TAPS]; taps = [x for x in T if x[0] in TAPS]
    # pads of one part on one net are joined by the part's own copper only if they touch; join groups per part
    ok, paths = B.route(net, 1.0, LAY, [(unary_union([g for r2, n2, g, l in main if r2 == r]), l) for r, l in {(x[0], tuple(x[3])) for x in main}], via_cost=150, layer_cost={0: 1.0, 1: 1.2, 2: 1.15}, necks=B.necks_for(net), vias_per=2, region=REGION)
    res[net] = ok
    tap_ok = []
    for r, n, g, l in taps:
        ok2, _ = B.route(net, 0.3, [0], [(unary_union([x[2] for x in main] + [B.items[k][2] for k in range(len(B.items)) if B.items[k][0] == net and B.items[k][3] == 'trk']), [0]), (g, [0])], via_cost=60, max_exp=600000)
        tap_ok.append((r, ok2))
    print(f'{net:14s} main {"ok" if ok else "FAILED"}  taps {tap_ok}  {time.time() - t0:.0f} s', flush=True)
B.write(OUT, 'burrito-fire')
print('tracks', len(B.new_tracks), 'vias', len(B.new_vias))
