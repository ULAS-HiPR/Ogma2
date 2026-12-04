"""Score CAN·port layouts by how far the bands close up: comms, CAN and power slide forward (courtyards, labels, holes;
copper of the other bands from the board).  python3 eval4.py RESULTS.json N"""
import sys, json, re
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
from isl import load, crt_at, is_son, Canvas
from labels import add_labels
from tess import compose
s, P = load('out2.kicad_pcb'); PL = dict(P); add_labels(PL)
def refs(f): d = json.load(open(f)); return {r for n in d['poses'] for r in d['poses'][n]}
fl = refs('band2_final.json') | {'H3', 'H4'}; cm = refs('band3_final.json')
canr = {r for n in ('can1', 'can2', 'ext', 'canpwr', 'buzz', 'leds') for r in json.load(open(f'cn_{n}.json'))['best'][1]} | {'H5', 'H6'}
pw = refs('band5_s13.json') | {'H7', 'H8', 'TP31', 'TP34', 'TP35', 'C1003'}
def g_of(r, x, y, rot):
    if re.fullmatch(r'H\d+', r): return Point(x, y).buffer(4.0, 32)
    g = crt_at(PL[r], x, y, rot)
    return g.buffer(0.5, join_style=2) if is_son(PL[r].fp) else g
c = Canvas(0, -1, 60, 140, 0.05)
def ras(gs): return c.raster(unary_union(gs).buffer(0.03)) > 0.5
onb = {r for r, p in P.items() if 0 <= p.x <= 60 and 0 <= p.y <= 138.4}
pyro = [g_of(r, P[r].x, P[r].y, P[r].rot) for r in onb if r not in fl | cm | canr | pw]
base = {'pyro': ras(pyro), 'flight': ras([g_of(r, P[r].x, P[r].y, P[r].rot) for r in fl]),
        'comms': ras([g_of(r, P[r].x, P[r].y, P[r].rot) for r in cm]), 'power': ras([g_of(r, P[r].x, P[r].y, P[r].rot) for r in pw if r in P])}
def up(r, k): return np.vstack([r[k:], np.zeros((k, r.shape[1]), bool)]) if k else r
res = json.load(open(sys.argv[1]))[:int(sys.argv[2])]
for i, R in enumerate(res):
    pl = dict(R['place']); y = max(pl['h5'][2], pl['h6'][2]); pl['h5'] = [0, pl['h5'][1], y]; pl['h6'] = [0, pl['h6'][1], y]
    gs = []
    for nm, (R_, X_, Y_) in pl.items():
        poses = {nm.upper(): (0, 0, 0)} if nm in ('h5', 'h6') else {r: tuple(v) for r, v in json.load(open(f'cn_{nm}.json'))['best'][1].items()}
        for r, pz in poses.items(): gs.append(g_of(r, *compose(pz, R_, X_, Y_)))
    cr = ras(gs); A = base['pyro'] | base['flight']; sh = {}
    for nm, r in (('comms', base['comms']), ('can', cr), ('power', base['power'])):
        k = 0
        while k < 600 and not (A & up(r, k + 1)).any(): k += 1
        sh[nm] = k * c.res; A = A | up(r, k)
    print(i, R['order'][-3:], 'shifts', {k: round(v, 2) for k, v in sh.items()}, 'aft', round(138.4 - sh['power'], 2))
