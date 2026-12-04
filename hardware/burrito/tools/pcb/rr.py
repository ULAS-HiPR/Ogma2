"""Rip-up and re-route (Seán, 3 Dec: "finish your work").  Rips the trial copper (copper not in BASE) of every net
that has trial copper inside one of the RIP boxes, except the classes in KEEP, then routes: PRIO nets first in the
order given, then every ripped net, then any other net named in MORE. Plane pads without a via get one (PLANES).
Each net: the route_band tries, then a wider second go; a route longer than 1.6 x MST + 2.5 mm is refused.
  python3 rr.py IN OUT BASE TAG --prio A,B --rip x0,y0,x1,y1[;x0,y0,x1,y1] [--more C,D] [--keep FIRE,PYRO_RAIL]
                 [--rip-nets E,F] [--planes]"""
import sys, re, math, json, time, argparse
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import netclass, pads_at, OX, OY
import rats
from groute import GR, cls, clr, LAYERS

ap = argparse.ArgumentParser()
ap.add_argument('IN'); ap.add_argument('OUT'); ap.add_argument('BASE'); ap.add_argument('TAG')
ap.add_argument('--prio', default=''); ap.add_argument('--rip', default=''); ap.add_argument('--more', default='')
ap.add_argument('--keep', default='FIRE,PYRO_RAIL,RF50'); ap.add_argument('--rip-nets', default=''); ap.add_argument('--keep-nets', default='')
ap.add_argument('--planes', action='store_true'); ap.add_argument('--maxexp', type=int, default=3_000_000)
ap.add_argument('--margin2', type=float, default=7.0); ap.add_argument('--detour', type=float, default=1.6)
ap.add_argument('--wfall', default='')            # NET:w1/w2/w3,...  narrower widths to try when the class width fails
ap.add_argument('--zones', default='')            # NET,NET: a pour over each net's copper on L1/L6 (priority above GND)
ap.add_argument('--zbuf', type=float, default=1.8)
ap.add_argument('--orders', default='')
ap.add_argument('--move', default='')            # REF:x,y,rot;REF:x,y,rot  (board-local mm) applied before routing
ap.add_argument('--dog', default='')
ap.add_argument('--split', default='')
ap.add_argument('--pre', default=''); ap.add_argument('--dry', action='store_true')
ap.add_argument('--resv', default='')            # REF:x0,y0,x1,y1:L;...  that box on layer L (or 'all') kept for nets with a pad on REF
ap.add_argument('--fanout', default='')          # REF: a stub + via escape (inward first) for every lone pad of REF on an open net
ap.add_argument('--rip-base', default='')        # NET,NET: also rip these nets' placement-stage (BASE) copper
ap.add_argument('--chain', action='store_true')   # daisy-chain multi-pad nets; thin branches leave from pads only
ap.add_argument('--cut', default='')
ap.add_argument('--skip', default='')
ap.add_argument('--keepfail', action='store_true')  # a ripped net whose reroute fails gets its old copper back (if it still fits)             # NET|F.Cu|x,y/x,y/...;NET|via|x,y  explicit copper added (exact-checked) before routing           # NET:minpad,...  wide copper only between pads at least minpad mm across; the rest joined at 0.3 mm             # NET:REF.PAD:ux,uy;...  stub + via escape from that pad, searched along (ux,uy)          # alternative PRIO orders 'A,B;B,A': the one joining most wins
A = ap.parse_args()
PRIO = [n for n in A.prio.split(',') if n]; MORE = [n for n in A.more.split(',') if n]
KEEP = set(A.keep.split(',')); RIPN = set(n for n in A.rip_nets.split(',') if n)
BOXES = [(box(*map(float, b.split('@')[0].split(','))), (b.split('@')[1] if '@' in b else None)) for b in A.rip.split(';') if b]
PLANES = {'GND', 'FLIGHT_3V3'}
WF = {k.split(':')[0]: [float(x) for x in k.split(':')[1].split('/')] for k in A.wfall.split(',') if ':' in k}
ZN = [n for n in A.zones.split(',') if n]

old = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open(A.BASE).read(), re.S)}
s = open(A.IN).read()
blocks = []
RB = set(n for n in A.rip_base.split(',') if n)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    if m.group(0) in old and n not in RB: continue
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    g = Point(pts[0]) if m.group(1) == 'via' else LineString(pts)
    lay = 'via' if m.group(1) == 'via' else re.search(r'\(layer "([^"]+)"\)', b).group(1)
    blocks.append((m.group(0), n, g, lay))
rip = set(RIPN)
for t, n, g, lay in blocks:
    if n in PLANES or netclass(n) in KEEP or n in A.keep_nets.split(','): continue
    if any(g.intersects(B) and (L is None or lay in ('via', L)) for B, L in BOXES): rip.add(n)
rip -= set(['GND', 'FLIGHT_3V3'])
n0 = 0; REMOVED = {}
for t, n, g, lay in blocks:
    if n in rip: s = s.replace(t, '', 1); n0 += 1; REMOVED.setdefault(n, []).append(t)
CUT = set()
for cu in [c for c in A.cut.split(';') if c]:            # NET,NET@x0,y0,x1,y1 : drop only those nets' copper touching the box
    nets_, bx = cu.split('@'); CB = box(*map(float, bx.split(','))); nets_ = set(nets_.split(','))
    for t, n, g, lay in blocks:
        if n in nets_ and n not in rip and g.intersects(CB) and t in s:
            s = s.replace(t, '', 1); n0 += 1; REMOVED.setdefault(n, []).append(t); CUT.add(n)
    rip |= CUT
for mv in [m for m in A.move.split(';') if m]:
    ref, v = mv.split(':'); x, y, rot = map(float, v.split(','))
    mm = re.search(r'\n\t\(footprint "[^"]*"\n(?:(?!\n\t\)).)*?\(property "Reference" "' + re.escape(ref) + r'"', s, re.S)
    st = mm.start(); en = s.index('\n\t)', mm.end())
    blk = s[st:en]
    blk2 = re.sub(r'^(\t\t\(at )[^)]*\)', lambda q: f'{q.group(1)}{x + OX:.4f} {y + OY:.4f}' + (f' {rot:g})' if rot else ')'), blk, count=1, flags=re.M)
    # pads carry the footprint rotation in their own (at x y rot): keep them relative, only the footprint origin moves
    s = s[:st] + blk2 + s[en:]
    print(f'moved {ref} to {x},{y},{rot}', flush=True)
tmp = A.OUT + '.in.kicad_pcb'; open(tmp, 'w').write(s)
print(f'ripped {n0} items of {len(rip)} nets', flush=True)

_, P, G, own, CL = rats.clusters(tmp)
SKIP = set(x for x in A.skip.split(',') if x)        # REF.PAD,...: leave these pads' clusters out (join the rest of the net)
if SKIP:
    for n_ in list(CL): CL[n_] = [c for c in CL[n_] if not any(f'{r_}.{p_}' in SKIP for r_, p_ in c['pads'])]
gr = GR(tmp); gr.chain = A.chain
for rv in [r for r in A.resv.split(';') if r]:
    ref, bx, ly = rv.split(':'); pp = gr.P[ref]
    okn = {pd['net'] for pd in pads_at(pp, pp.x, pp.y, pp.rot) if pd['net']}
    gr.keepouts.append((None if ly == 'all' else int(ly), box(*map(float, bx.split(','))), okn))
    print(f'reserved {bx} layer {ly} for {len(okn)} nets of {ref}', flush=True)
padg = {}
for r, p in gr.P.items():
    for pd in pads_at(p, p.x, p.y, p.rot): padg[(r, pd['name'])] = (pd['g'], pd['typ'] == 'thru_hole')
def term(cluster):
    gs = [padg[tuple(k)][0] for k in cluster]; th = any(padg[tuple(k)][1] for k in cluster)
    return unary_union(gs), ([0, 1, 2, 3] if th else [0])
def plane_via(net, cluster):
    g0, ls = term(cluster)
    if 1 in ls: return True
    k = [tuple(c) for c in cluster][0]; pg = padg[k][0]; c = pg.centroid.coords[0]
    d, dr = cls(net)[2], cls(net)[3]; sw = 0.3 if net == 'GND' else 0.4
    for rr in np.arange(0, 2.01, 0.05):
        n = max(1, int(2 * math.pi * rr / 0.1))
        for t in range(n):
            q = (c[0] + rr * math.cos(2 * math.pi * t / n), c[1] + rr * math.sin(2 * math.pi * t / n))
            vg = Point(q).buffer(d / 2 + 0.02)
            if not box(0.6, 0.6, 59.4, 126.35).contains(vg): continue
            if any(vg.intersects(g) for g in gr.novia) or (net != 'GND' and any(vg.intersects(h) for h in gr.washers)): continue
            st = LineString([c, q]).buffer(sw / 2) if rr > 0 else None
            bad = False
            for n2, l2, g2, k2 in gr.near(vg.buffer(1.5) if st is None else st.union(vg).buffer(1.5)):
                if n2 == net: continue
                cc = clr(net, n2)
                if vg.distance(g2) < cc + 0.02 or (st is not None and (l2 is None or l2 == 0) and st.distance(g2) < cc + 0.02): bad = True; break
            if bad: continue
            if rr > 0 and not pg.contains(Point(q)): gr.add_track(net, 'F.Cu', c, q, sw)
            gr.add_via(net, q, d, dr); return True
    return False
DOGT = {}
def ok_item(net, layer, g):
    fire = netclass(net) in ('FIRE', 'FIRE_LOGIC')
    if not box(0, 0, 60, 126.95).buffer(-0.4).contains(g): return False
    if layer != 1 and net != 'GND' and any(g.intersects(h) for h in gr.washers): return False
    for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
        if n2 == net or not (layer is None or l2 is None or l2 == layer): continue
        c = clr(net, n2)
        if c == 0.5:
            f2 = netclass(n2) in ('FIRE', 'FIRE_LOGIC')
            if (fire and g.intersects(gr.fine)) or (f2 and g2.intersects(gr.fine)): c = 0.2
        if g.distance(g2) < c + 0.02: return False
    return True
DOGS = [d for d in A.dog.split(';') if d]
for fo in [f for f in A.fanout.split(',') if f]:
    ref, dirn = (fo.split(':') + ['in'])[:2]; fan = []
    for n, cl in CL.items():
        if n in PLANES or netclass(n) in ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL', 'RF50') or len(cl) < 2: continue
        for c in cl:
            if len(c['pads']) == 1 and c['pads'][0][0] == ref and not c['via']: fan.append((n, c['pads'][0][1]))
    # alternate pins round the ring so neighbours stagger
    fan.sort(key=lambda t: int(t[1]) if t[1].isdigit() else 0)
    fan = fan[0::2] + fan[1::2]
    DOGS += [f'{n}:{ref}.{p_}:{dirn}' for n, p_ in fan]
    print(f'fanout {ref} ({dirn}): {len(fan)} pins', flush=True)
for dg in DOGS:
    net, rp, uv = dg.split(':'); ref, pad = rp.split('.')
    pg = padg[(ref, pad)][0]; c0 = pg.centroid.coords[0]
    if uv.startswith('@'):                           # explicit L1 polyline from the pad centre; the last point is the via
        wq = float(uv.split('~')[1]) if '~' in uv else None; uv = uv.split('~')[0]
        pts = [c0] + [tuple(map(float, q.split(','))) for q in uv[1:].split('/')]
        w = wq or min(cls(net)[0], 0.2); d, dr = cls(net)[2], cls(net)[3]; q = pts[-1]
        st = LineString(pts).buffer(w / 2, 8); vg = Point(q).buffer(d / 2, 16)
        ok1, ok2 = ok_item(net, 0, st), ok_item(net, None, vg)
        if ok1 and ok2:
            for a_, b_ in zip(pts, pts[1:]): gr.add_track(net, 'F.Cu', a_, b_, w)
            gr.add_via(net, q, d, dr); DOGT[(net, ref, pad)] = vg
        print(f'  dogbone {net} {ref}.{pad}: via at {q} ' + ('placed' if ok1 and ok2 else f'REFUSED stub {ok1} via {ok2}'), flush=True)
        continue
    if uv in ('auto', 'in'):
        pp = gr.P[ref]; dx, dy = c0[0] - pp.x, c0[1] - pp.y
        ux, uy = ((math.copysign(1, dx), 0.0) if abs(dx) >= abs(dy) else (0.0, math.copysign(1, dy)))
        if uv == 'in': ux, uy = -ux, -uy
    else: ux, uy = map(float, uv.split(','))
    tip = max(abs((x - c0[0]) * ux + (y - c0[1]) * uy) for x, y in pg.exterior.coords)
    w = min(cls(net)[0], 0.2); d, dr = cls(net)[2], cls(net)[3]; done = False
    for t in np.arange(0.25, 3.0, 0.05):
        for lat in (0, 0.25, -0.25, 0.5, -0.5, 0.75, -0.75):
            q = (c0[0] + ux * (tip + t) - uy * lat, c0[1] + uy * (tip + t) + ux * lat)
            vg = Point(q).buffer(d / 2, 16)
            if any(vg.intersects(g) for g in gr.novia): continue
            e = (c0[0] + ux * (tip + t), c0[1] + uy * (tip + t))
            s0 = (c0[0] + ux * max(0.0, tip - 0.12), c0[1] + uy * max(0.0, tip - 0.12))   # start at the pad's end, not its middle
            st = LineString([s0, e] + ([q] if lat else [])).buffer(w / 2, 8)
            if ok_item(net, 0, st) and ok_item(net, None, vg):
                gr.add_track(net, 'F.Cu', s0, e, w)
                if lat: gr.add_track(net, 'F.Cu', e, q, w)
                gr.add_via(net, q, d, dr); DOGT[(net, ref, pad)] = vg; done = True; break
        if done: break
    if not done and uv == 'in': DOGS.append(f'{net}:{ref}.{pad}:auto')
    print(f'  dogbone {net} {ref}.{pad} {uv}: ' + (f'via at ({q[0]:.2f},{q[1]:.2f})' if done else 'NO ROOM'), flush=True)
PRE_NETS = set()
for it in [t for t in A.pre.split(';') if t]:
    net, lay, pts_ = it.split('|'); PRE_NETS.add(net); wq = float(pts_.split('~')[1]) if '~' in pts_ else None
    pts_ = [tuple(map(float, q.split(','))) for q in pts_.split('~')[0].split('/')]
    if lay == 'via':
        d, dr = cls(net)[2], cls(net)[3]; vg = Point(pts_[0]).buffer(d / 2, 16); ok = ok_item(net, None, vg)
        if ok: gr.add_via(net, pts_[0], d, dr)
    else:
        w = wq or cls(net)[0]; li = LAYERS.index(lay); g = LineString(pts_).buffer(w / 2, 8); ok = ok_item(net, li, g)
        if ok:
            for a_, b_ in zip(pts_, pts_[1:]): gr.add_track(net, lay, a_, b_, w)
    print(f'  pre {net} {lay} {pts_}: ' + ('placed' if ok else 'REFUSED'), flush=True)
if A.dry: gr.write(A.OUT, A.TAG); sys.exit(0)
def mst(cen):
    tree = [cen[0]]; rest = cen[1:]; tot = 0.0
    while rest:
        d, k = min((min(math.dist(p, q) for q in tree), k) for k, p in enumerate(rest)); tot += d; tree.append(rest.pop(k))
    return tot
SPLIT = {k.split(':')[0]: float(k.split(':')[1]) for k in A.split.split(',') if ':' in k}
def padmin(k):
    g = padg[tuple(k)][0]; r = g.minimum_rotated_rectangle; xs = list(r.exterior.coords)
    return min(math.dist(xs[0], xs[1]), math.dist(xs[1], xs[2]))
def route_split(n):
    cl = CL[n]; mp = SPLIT[n]
    big = [c for c in cl if any(padmin(k) >= mp or padg[tuple(k)][1] for k in c['pads'])]
    small = [c for c in cl if c not in big]
    nt, nv = len(gr.new_tracks), len(gr.new_vias); r1 = 'joined'
    if len(big) > 1:
        CL[n] = big; r1 = route_net(n, split=False); CL[n] = cl
        if r1 not in ('ok', 'joined'): gr.undo_to(nt, nv); return r1 + ' (wide part)'
    if not small: return r1
    bad = []; jp = [padg[tuple(k)][0] for b in big for k in b['pads']]
    # nearest small clusters first, each joined on its own to the net's copper so far (pads included)
    for c in sorted(small, key=lambda c: min(padg[tuple(k)][0].centroid.distance(unary_union([padg[tuple(q)][0] for b in big for q in b['pads']])) for k in c['pads'])):
        allcu = unary_union(jp + [g for n2, l2, g, k in gr.items if n2 == n and (l2 == 0 or l2 is None) and k in ('trk', 'via', 'pad')])
        jpu = unary_union(jp)
        own = unary_union([q for q in ([allcu] if allcu.geom_type == 'Polygon' else list(allcu.geoms)) if q.intersects(jpu)])
        if A.chain: own = jpu                         # branch from a pad, so the width steps down at a pad
        dg = [DOGT[(n, r, p_)] for r, p_ in c['pads'] if (n, r, p_) in DOGT]
        t1 = (unary_union(dg), [0, 1, 2, 3]) if dg else term([list(k) for k in c['pads']])
        if t1[0].intersects(own.buffer(-0.01)): continue
        terms = [(own, [0]), t1]
        nt2, nv2 = len(gr.new_tracks), len(gr.new_vias); ok = False
        for rr_, mg, ww in ((0.05, 2.0, 0.3), (0.025, 2.0, 0.2), (0.025, 4.0, 0.15)):
            ok = gr.route(n, terms, layers=(0, 1, 2, 3), res=rr_, margin=mg, max_exp=A.maxexp, w=ww)
            if ok: break
            gr.undo_to(nt2, nv2)
        if not ok: bad.append('/'.join(f'{r}.{p_}' for r, p_ in c['pads'][:2]))
        else: jp += [padg[tuple(k)][0] for k in c['pads']]
    return ('ok' if not bad else 'FAILED (thin part: ' + ' '.join(bad) + ')') + f' wide {len(big)} thin {len(small)}'
def route_net(n, split=True):
    if split and n in SPLIT and n in CL and len(CL[n]) > 1: return route_split(n)
    cl = CL.get(n)
    if not cl or len(cl) < 2: return 'joined'
    terms = []
    for c in cl:
        dg = [DOGT[(n, r, p_)] for r, p_ in c['pads'] if (n, r, p_) in DOGT]
        terms.append((unary_union(dg), [0, 1, 2, 3]) if dg else term([list(k) for k in c['pads']]))
    c_ = netclass(n); nt, nv = len(gr.new_tracks), len(gr.new_vias)
    tries = [((0,), 0.05)] if c_ == 'RF50' else [((0,), 0.05), ((0, 2), 0.05), ((0, 1, 2, 3), 0.05)] if c_ in ('SRC_6A', 'LOGIC_FEED') \
        else [((0, 1, 2, 3), 0.025)] if c_ == 'FIRE_LOGIC' else [((0, 1, 2, 3), 0.05)]
    ok = False
    for layers, res_ in tries:
        W = box(*unary_union([g for g, _ in terms]).bounds)
        big = (W.bounds[2] - W.bounds[0]) * (W.bounds[3] - W.bounds[1]) > 700
        for rr in ([0.1, 0.05] if big and res_ >= 0.05 else [res_]):
            ok = gr.route(n, terms, layers=layers, res=rr, margin=3.0 if not big else 4.0, max_exp=A.maxexp)
            if not ok and getattr(gr, 'last_bad', None):
                gr.last_bad = None
                ok = gr.route(n, terms, layers=layers, res=min(rr, 0.025), margin=3.0 if not big else 4.0, max_exp=A.maxexp)
            if ok: break
            gr.undo_to(nt, nv)
        if ok: break
    for wf in (WF.get(n, []) if not ok else []):
        for layers in ((0,), (0, 2), (0, 1, 2, 3)):
            ok = gr.route(n, terms, layers=layers, res=0.05, margin=4.0, max_exp=A.maxexp, w=wf)
            if ok: break
            gr.undo_to(nt, nv)
        if ok: print(f'    {n} at {wf} mm', flush=True); break
    if not ok and c_ not in ('RF50',):
        ww = 0.25 if c_ == 'RAIL_3V3' else None
        for rr in (0.05, 0.025):
            ok = gr.route(n, terms, layers=(0, 1, 2, 3), res=rr, margin=A.margin2, max_exp=int(A.maxexp * 1.7), w=ww)
            if ok: break
            gr.undo_to(nt, nv)
    if not ok and c_ not in ('RF50', 'SRC_6A', 'LOGIC_FEED'):        # tight spots: finer grid, thinner safety margin (verify is exact)
        gr.Mdef, gr.Mfire = 0.02, 0.04
        for rr_, mg in ((0.025, 1.5), (0.025, 3.0)):
            ok = gr.route(n, terms, layers=(0, 1, 2, 3), res=rr_, margin=mg, max_exp=A.maxexp, w=0.25 if c_ == 'RAIL_3V3' else None)
            if ok: break
            gr.undo_to(nt, nv)
        gr.Mdef, gr.Mfire = 0.05, 0.1
    if ok:
        ln = sum(math.dist(a, b) for n_, l, a, b, w in gr.new_tracks[nt:])
        m = mst([g.centroid.coords[0] for g, _ in terms])
        if ln > A.detour * m + 2.5:
            gr.undo_to(nt, nv)
            ok = gr.route(n, terms, layers=(0, 1, 2, 3), res=0.05, margin=4.0, max_exp=A.maxexp, lcost={0: 2.0, 1: 1.0, 2: 1.05, 3: 2.5},
                          w=0.25 if c_ == 'RAIL_3V3' else None)
            if ok:
                ln = sum(math.dist(a, b) for n_, l, a, b, w in gr.new_tracks[nt:])
                if ln > A.detour * m + 2.5: gr.undo_to(nt, nv); ok = False
            if not ok: return 'DETOUR'
    return 'ok' if ok else 'FAILED'

order_cls = {'RF50': 0, 'FIRE_LOGIC': 1, 'USB_DIFF': 2, 'CAN_DIFF': 3, 'LOGIC_FEED': 4, 'SRC_6A': 4, 'RAIL_3V3': 5, 'Default': 6}
def span(n):
    b = unary_union([term([list(k) for k in c['pads']])[0] for c in CL[n]]).bounds; return (b[2] - b[0]) + (b[3] - b[1])
rest = sorted([n for n in rip if n not in PRIO and n in CL and len(CL[n]) > 1], key=lambda n: (order_cls.get(netclass(n), 6), span(n)))
more = [n for n in MORE if n not in PRIO and n not in rest]
res = {}
t0 = time.time()
NT0, NV0 = len(gr.new_tracks), len(gr.new_vias)
if A.orders:
    best = None
    for oi, od in enumerate([PRIO] + [o.split(',') for o in A.orders.split(';')]):
        rs = {n: route_net(n) for n in od}
        k = sum(1 for v in rs.values() if v in ('ok', 'joined'))
        ln = sum(math.dist(a, b) for n_, l, a, b, w in gr.new_tracks[NT0:])
        print(f'  order {oi}: {k}/{len(od)} {rs}  len {ln:.0f}  ({time.time() - t0:.0f} s)', flush=True)
        if best is None or (k, -ln) > (best[0], -best[1]): best = (k, ln, od)
        gr.undo_to(NT0, NV0)
    PRIO = best[2]; print('  chosen', PRIO, flush=True)
def ok_exact(net, layer, g):
    fire = netclass(net) in ('FIRE', 'FIRE_LOGIC')
    for n2, l2, g2, k2 in gr.near(g.buffer(1.1)):
        if n2 == net or not (layer is None or l2 is None or l2 == layer): continue
        c = clr(net, n2)
        if c == 0.5:
            f2 = netclass(n2) in ('FIRE', 'FIRE_LOGIC')
            if (fire and g.intersects(gr.fine)) or (f2 and g2.intersects(gr.fine)): c = 0.2
        if g.distance(g2) < c - 0.003: return False
    return True
def restore(n):
    adds = []
    for t in REMOVED.get(n, []):
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', t)]
        if '(via' in t[:8]:
            d = float(re.search(r'\(size ([\d.]+)', t).group(1)); dr = float(re.search(r'\(drill ([\d.]+)', t).group(1))
            g = Point(pts[0]).buffer(d / 2, 16)
            if not ok_exact(n, None, g): return False
            adds.append(('v', pts[0], d, dr))
        else:
            l = re.search(r'\(layer "([^"]+)"\)', t).group(1); w = float(re.search(r'\(width ([\d.]+)', t).group(1))
            if l not in LAYERS: continue
            g = LineString(pts).buffer(w / 2, 8)
            if not ok_exact(n, LAYERS.index(l), g): return False
            adds.append(('t', l, pts[0], pts[1], w))
    for a in adds:
        if a[0] == 'v': gr.add_via(n, a[1], a[2], a[3])
        else: gr.add_track(n, a[1], a[2], a[3], a[4])
    return True
for n in PRIO + rest + more:
    if n in PRE_NETS: res[n] = 'pre'; continue
    ntb, nvb = len(gr.new_tracks), len(gr.new_vias)
    r = route_net(n)
    if A.keepfail and not (r.startswith('ok') or r == 'joined') and n in REMOVED:
        gr.undo_to(ntb, nvb)
        r = r + (' -> old copper back' if restore(n) else ' -> old copper CLASHES, left open')
    res[n] = r
    print(f'  {n:24s} {r}  ({time.time() - t0:.0f} s)', flush=True)
if A.planes:
    for n in ('GND', 'FLIGHT_3V3'):
        loose = [c for c in CL.get(n, []) if not c['via']]
        ok = [plane_via(n, [list(k) for k in c['pads']]) for c in loose]
        print(f'  {n} plane vias {sum(ok)}/{len(ok)}', flush=True); res[n] = f'{sum(ok)}/{len(ok)}'
zones = []
if ZN:
    import uuid
    from isl import crt_at
    from writer import fmt
    edge = box(0, 0, 60, 126.95).buffer(-0.5, join_style=2)
    for zi, n in enumerate(ZN):
        for li, lname in ((0, 'F.Cu'), (2, 'B.Cu')):
            cu = [g for n2, l2, g, k in gr.items if n2 == n and k in ('trk',) and l2 == li]
            if not cu: continue
            pads_ = [g for n2, l2, g, k in gr.items if n2 == n and k == 'pad' and (l2 is None or l2 == li)]
            body = unary_union(cu + pads_).buffer(A.zbuf, join_style=1).intersection(edge)
            for h in gr.washers: body = body.difference(h)
            body = body.simplify(0.05)
            polys = [body] if body.geom_type == 'Polygon' else list(body.geoms)
            for pk, poly in enumerate(polys):
                if poly.area < 2.0: continue
                ext = list(poly.exterior.coords)[:-1]
                pts = ' '.join(f'(xy {fmt(x + OX)} {fmt(y + OY)})' for x, y in ext)
                u = uuid.uuid5(uuid.NAMESPACE_URL, f'{A.TAG}/zone/{n}/{lname}/{pk}')
                zones.append(f'\t(zone\n\t\t(net "{n}")\n\t\t(layer "{lname}")\n\t\t(uuid "{u}")\n\t\t(name "{n} pour {lname}")\n'
                             f'\t\t(hatch edge 0.5)\n\t\t(priority {10 + zi})\n\t\t(connect_pads yes\n\t\t\t(clearance 0.2)\n\t\t)\n'
                             f'\t\t(min_thickness 0.25)\n\t\t(fill yes\n\t\t\t(thermal_gap 0.3)\n\t\t\t(thermal_bridge_width 0.4)\n'
                             f'\t\t\t(island_removal_mode 0)\n\t\t)\n\t\t(polygon\n\t\t\t(pts\n\t\t\t\t{pts}\n\t\t\t)\n\t\t)\n\t)')
                print(f'  zone {n} {lname} {poly.area:.1f} mm2', flush=True)
if ZN:
    for n in ZN:
        for m in list(re.finditer(r'\n\t\(zone\n(?:(?!\n\t\)).)*?\(name "' + re.escape(n) + r' pour [^"]*"\).*?\n\t\)', gr.s, re.S)):
            gr.s = gr.s.replace(m.group(0), '', 1)
gr.write(A.OUT, A.TAG)
if zones:
    t = open(A.OUT).read(); k = t.rstrip().rfind(')')
    open(A.OUT, 'w').write(t[:k] + '\n'.join(zones) + '\n' + t[k:])
json.dump(res, open(A.OUT + '.rr.json', 'w'), indent=0)
fails = [n for n, r in res.items() if r in ('FAILED', 'DETOUR')]
print('failed', len(fails), fails)
