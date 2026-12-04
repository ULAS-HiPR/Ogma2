"""Pyro band: island poses + band placement -> absolute poses; island copper; write the board; checks; preview.
python3 final1.py band1b.json OUT.kicad_pcb"""
import sys, json, math, re
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
from isl import load, netrefs, pads_at, crt_at, PLANE, OX, OY, netclass, FIREC, clr
from tess import compose
from router import Router, tclr
import writer, copper
BJ, OUT = sys.argv[1], sys.argv[2]
s, P = load('base.kicad_pcb'); NR = netrefs(P)
D = json.load(open(BJ))
pose, owner = {}, {}
for nm, (R, X, Y) in D['place'].items():
    for r, pz in D['poses'][nm].items():
        pose[r] = compose(tuple(pz), R, X, Y); owner[r] = nm
for r, pz in D.get('extra', {}).items(): pose[r] = tuple(pz); owner[r] = 'mux'
refs = set(pose)
# ---- island copper ------------------------------------------------------------------------------------
pads = [(r, pd) for r in refs for pd in pads_at(P[r], *pose[r])]
bb = unary_union([crt_at(P[r], *pose[r]) for r in refs]).bounds
FINE = unary_union([crt_at(P[r], *pose[r]) for r in refs if re.search(r'TPS1H100|CSD17318', P[r].fp)])
RT = Router([(pd['net'], pd['g']) for r, pd in pads], bb, fine=FINE)
bynet = {}
for r, pd in pads:
    if pd['net'] and pd['net'] not in PLANE: bynet.setdefault(pd['net'], []).append((r, pd))
routed, failed = [], []
for n in sorted(bynet, key=lambda n: (netclass(n) not in FIREC, n)):
    lst = bynet[n]
    if set(NR[n]) - refs: continue                                   # leaves the band: Seán's
    if len({owner[r] for r, _ in lst}) > 1: continue                 # joins two islands: Seán's
    if len(lst) < 2: continue
    if netclass(n) == 'FIRE': continue                                # fire power copper: the safety pass
    # pads of one part joined in its own footprint (TPS1H100 OUT / VS pins) count once, then the tree
    pts = [pd['g'].centroid.coords[0] for _, pd in lst]
    (routed if RT.route(n, pts) else failed).append(n)
nvia, novia = 0, []
for r in sorted(refs):
    p = P[r]; pl = pads_at(p, *pose[r])
    if p.fp.endswith('TPS1H100BQPWPRQ1'):
        ep = [pd for pd in pl if pd['name'] == '15'][0]['g']
        cx, cy = ep.centroid.coords[0]; th = math.radians(pose[r][2])
        for i in (-1, 0, 1):
            for j in (-1.5, -0.5, 0.5, 1.5):
                lx, ly = i * 1.0, j * 1.1
                x = cx + lx * math.cos(th) + ly * math.sin(th); y = cy - lx * math.sin(th) + ly * math.cos(th)
                RT.vias.append(('GND', (x, y), 0.6, 0.3)); RT.items.append(('GND', Point(x, y).buffer(0.3))); nvia += 1
        for pd in pl:
            if pd['name'] in ('2', '12'):
                a = pd['g'].centroid.coords[0]
                # straight in from the pin to the exposed pad, inside the pin's own width
                tgt = (cx, a[1]) if abs(cx - a[0]) > abs(cy - a[1]) else (a[0], cy)
                RT.tracks.append(('GND', a, tgt, 0.3)); RT.items.append(('GND', LineString([a, tgt]).buffer(0.15)))
        continue
    for pd in pl:
        n = pd['net']
        if n in PLANE and pd['typ'] == 'smd':
            if RT.via_near(n, pd['g']): nvia += 1
            else: novia.append(f'{r}.{pd["name"]}')
print(f'island nets routed ({len(routed)}): {" ".join(routed)}')
print(f'not routed: {failed}; vias {nvia}; plane pads without a via: {novia}')
# ---- write ----------------------------------------------------------------------------------------------
t, n = writer.apply(s, pose)
groups = {}
for r, nm in owner.items(): groups.setdefault({'c1': 'Pyro CH1', 'c2': 'Pyro CH2', 'c3': 'Pyro CH3', 'J': 'Pyro J6601', 'mux': 'Pyro continuity mux'}.get(nm, nm), []).append(r)
t, ids = copper.add(t, RT.tracks, RT.vias, {k: v for k, v in groups.items() if len(v) > 1}, 'band1')
open(OUT, 'w').write(t)
print(f'moved {n} footprints; {len(RT.tracks)} track segments, {len(RT.vias)} vias, {len(groups)} groups written')
# ---- checks ---------------------------------------------------------------------------------------------
s2, P2 = load(OUT)
crt = {r: crt_at(P2[r], P2[r].x, P2[r].y, P2[r].rot) for r in P2 if -1 < P2[r].x < 61 and -1 < P2[r].y < 140}
ov = [(a, b) for i, a in enumerate(sorted(crt)) for b in sorted(crt)[i + 1:] if crt[a].intersection(crt[b]).area > 0.01 and (a in refs or b in refs)]
print('courtyard overlaps touching the band:', ov)
pp = [(r, pd) for r in refs for pd in pads_at(P2[r], P2[r].x, P2[r].y, P2[r].rot)]
bad = []
for i in range(len(pp)):
    for j in range(i + 1, len(pp)):
        (ra, a), (rb, b) = pp[i], pp[j]
        if ra == rb or (a['net'] and a['net'] == b['net']): continue
        d = a['g'].distance(b['g']); need = clr(a['net'] or 'NC', b['net'] or 'NC')
        if d < need - 1e-3: bad.append((f'{ra}.{a["name"]}', f'{rb}.{b["name"]}', round(d, 3), need))
print('pad clearance violations:', bad[:20], len(bad))
tv = []
for net, A, B, w in RT.tracks:
    g = LineString([A, B]).buffer(w / 2)
    for r, pd in pp:
        if pd['net'] == net: continue
        d = g.distance(pd['g']); need = max(0.1, 0.5 if (netclass(net) in FIREC or netclass(pd['net']) in FIREC) else 0.1)
        if need == 0.5 and g.intersects(FINE) and (netclass(net) in ('FIRE_LOGIC', 'FIRE') or netclass(pd['net']) in ('FIRE_LOGIC', 'FIRE')): need = 0.2
        if d < need - 1e-3: tv.append((net, f'{r}.{pd["name"]}', round(d, 3)))
print('track clearance violations:', tv[:20], len(tv))
json.dump(dict(pose={r: list(v) for r, v in pose.items()}, routed=routed, failed=failed, novia=novia, overlaps=ov,
               padviol=bad, trackviol=tv), open('final1_report.json', 'w'))
