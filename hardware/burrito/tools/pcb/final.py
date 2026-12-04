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
BJ, BASE, OUT, TAG = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
GNAME = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
s, P = load(BASE)
from labels import add_labels
add_labels(P); NR = netrefs(P)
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
FINE = unary_union([crt_at(P[r], *pose[r]) for r in refs if re.search(r'TPS1H100|CSD17318', P[r].fp)] or [Point(-99, -99).buffer(0.1)])
RT = Router([(pd['net'], pd['g']) for r, pd in pads], bb, fine=FINE)
# the six LGA sensors: no L1 track or via under the package (ST TN0018); tracks reach their pads from outside
LGA = {'U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701'}
KO = {}
for r in refs & LGA:
    body = crt_at(P[r], *pose[r]).buffer(-0.25, join_style=2)
    pl = unary_union([pd['g'].buffer(0.3) for pd in pads_at(P[r], *pose[r])])
    KO[r] = body.difference(pl)
    RT.items.append(('__KO__' + r, KO[r]))
KOU = unary_union(list(KO.values())) if KO else None
bynet = {}
for r, pd in pads:
    if pd['net'] and pd['net'] not in PLANE and not pd['net'].startswith('LBL_'): bynet.setdefault(pd['net'], []).append((r, pd))
routed, failed = [], []
def _span(n):
    pts = [pd['g'].centroid.coords[0] for _, pd in bynet[n]]
    return max(p[0] for p in pts) - min(p[0] for p in pts) + max(p[1] for p in pts) - min(p[1] for p in pts)
for n in sorted(bynet, key=lambda n: (netclass(n) not in FIREC, _span(n))):
    lst = bynet[n]
    if set(NR[n]) - refs: continue                                   # leaves the band: Seán's
    if len({owner[r] for r, _ in lst}) > 1: continue                 # joins two islands: Seán's
    if len(lst) < 2: continue
    if netclass(n) in ('FIRE', 'SRC_6A', 'LOGIC_FEED', 'PYRO_RAIL'): continue   # power and fire copper: the safety pass
    if netclass(n) in ('USB_DIFF', 'CAN_DIFF'): continue             # differential pairs: Seán routes them as pairs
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
    ox_, oy_ = pose[r][0], pose[r][1]
    eps = [pd for pd in pl if pd['net'] == 'GND' and pd['typ'] == 'smd' and pd['g'].area > 1.5 and pd['g'].distance(Point(ox_, oy_)) < 1.0]
    if not eps and len(pl) >= 8 and r not in LGA:         # an exposed pad drawn as several small GND pads (TPS26630)
        sub = [pd for pd in pl if pd['net'] == 'GND' and pd['typ'] == 'smd' and pd['g'].centroid.distance(Point(ox_, oy_)) < 1.7]
        if len(sub) >= 4:
            u = unary_union([pd['g'] for pd in sub]).convex_hull
            eps = [dict(sub[0], g=u)]
            for pd in sub[1:]: pd['_ep'] = True
    for ep in eps:                                         # exposed GND pad: a via array inside it, 1.0 mm pitch
        inner = ep['g'].buffer(-0.35)
        if inner.is_empty: continue
        x0, y0, x1, y1 = inner.bounds; k = 0
        for x in np.arange(x0 + ((x1 - x0) % 1.0) / 2, x1 + 1e-6, 1.0):
            for y in np.arange(y0 + ((y1 - y0) % 1.0) / 2, y1 + 1e-6, 1.0):
                if inner.contains(Point(x, y)):
                    RT.vias.append(('GND', (x, y), 0.6, 0.3)); RT.items.append(('GND', Point(x, y).buffer(0.3))); nvia += 1; k += 1
        if k == 0:
            c_ = ep['g'].centroid.coords[0]; RT.vias.append(('GND', c_, 0.6, 0.3)); nvia += 1
    for pd in pl:
        n = pd['net']
        if pd in eps or pd.get('_ep') or (eps and pd['net'] == 'GND' and pd['g'].within(eps[0]['g'].buffer(0.01))): continue
        if n == 'GND' and eps and pd['g'].distance(eps[0]['g']) < 0.9 and pd['g'].area < 1.0:
            a = pd['g'].centroid.coords[0]; cx, cy = eps[0]['g'].centroid.coords[0]
            tgt = (cx, a[1]) if abs(cx - a[0]) > abs(cy - a[1]) else (a[0], cy)
            RT.tracks.append(('GND', a, tgt, 0.25)); RT.items.append(('GND', LineString([a, tgt]).buffer(0.125))); continue
        if n in PLANE and pd['typ'] == 'smd':
            av = crt_at(P[r], *pose[r]).buffer(0.1) if r in LGA else None
            if RT.via_near(n, pd['g'], avoid=av) or RT.via_near(n, pd['g'], maxd=2.6, reach=1.6, avoid=av): nvia += 1
            else: novia.append(f'{r}.{pd["name"]}')
print(f'island nets routed ({len(routed)}): {" ".join(routed)}')
print(f'not routed: {failed}; vias {nvia}; plane pads without a via: {novia}')
# ---- write ----------------------------------------------------------------------------------------------
t, n = writer.apply(s, pose)
groups = {}
for r, nm in owner.items(): groups.setdefault(GNAME.get(nm, nm), []).append(r)
t, ids = copper.add(t, RT.tracks, RT.vias, {k: v for k, v in groups.items() if len(v) > 1}, TAG)
open(OUT, 'w').write(t)
print(f'moved {n} footprints; {len(RT.tracks)} track segments, {len(RT.vias)} vias, {len(groups)} groups written')
# ---- checks ---------------------------------------------------------------------------------------------
s2, P2 = load(OUT)
crt = {r: crt_at(P2[r], P2[r].x, P2[r].y, P2[r].rot) for r in P2 if -1 < P2[r].x < 61 and -1 < P2[r].y < 139}
ov = [(a, b) for i, a in enumerate(sorted(crt)) for b in sorted(crt)[i + 1:] if crt[a].intersection(crt[b]).area > 0.01 and (a in refs or b in refs)]
print('courtyard overlaps touching the band:', ov)
pp = [(r, pd) for r in refs if r in P2 for pd in pads_at(P2[r], P2[r].x, P2[r].y, P2[r].rot)]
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
        if (netclass(net) == 'RF50' and netclass(pd['net']) != 'GND') or (netclass(pd['net']) == 'RF50' and netclass(net) != 'GND'): need = 1.0
        if need == 0.5 and g.intersects(FINE) and (netclass(net) in ('FIRE_LOGIC', 'FIRE') or netclass(pd['net']) in ('FIRE_LOGIC', 'FIRE')): need = 0.2
        if d < need - 1e-3: tv.append((net, f'{r}.{pd["name"]}', round(d, 3)))
print('track clearance violations:', tv[:20], len(tv))
if KOU is not None:
    under = [n for n, A, B, w in RT.tracks if LineString([A, B]).buffer(w / 2).intersects(KOU)]
    under += [n for n, p_, d_, dr_ in RT.vias if Point(p_).buffer(d_ / 2).intersects(KOU)]
    print('copper under an LGA sensor:', under)
json.dump(dict(pose={r: list(v) for r, v in pose.items()}, routed=routed, failed=failed, novia=novia, overlaps=ov,
               padviol=bad, trackviol=tv), open(f'final_{TAG}_report.json', 'w'))
