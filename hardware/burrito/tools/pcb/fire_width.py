import sys; sys.path.insert(0, '.')
from shapely.ops import unary_union
from srouter import Board
from isl import pads_at
TAPS = {'R6912', 'R6913', 'R6915', 'R6922', 'R6923', 'R6925', 'R6932', 'R6933', 'R6935'}
B0 = Board(str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'Burrito.kicad_pcb'))
import copy
def terms(B, net):
    t = {}
    for r, p in B.P.items():
        if r in TAPS: continue
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net'] == net: t.setdefault(r, []).append(pd['g'])
    return [(unary_union(g), [0]) for r, g in t.items()]
for net in ['OUTPUT1_HIGH', 'OUTPUT2_HIGH', 'OUTPUT3_HIGH', 'OUTPUT1_LOW', 'OUTPUT2_LOW', 'OUTPUT3_LOW']:
    best = None
    for w in (1.0, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3):
        B = copy.copy(B0); B.items = list(B0.items); B.new_tracks = []; B.new_vias = []
        ok, _ = B.route(net, w, [0], terms(B, net), necks=B.necks_for(net), max_exp=1_500_000)
        if ok: best = w; break
    print(f'{net:13s} widest that routes alone on L1: {best}', flush=True)
