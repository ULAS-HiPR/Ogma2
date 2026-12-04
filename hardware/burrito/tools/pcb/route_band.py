"""Route a band group by group: every net with a pad cluster in the group that copper hasn't joined yet is routed
(start from the group's cluster), plane pads without a via get one; after each group the board is written and the
group's window rendered for a look.  python3 route_band.py IN OUT BASE TAG "Group A|Group B|..." """
import sys, re, json, math, time, subprocess; sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import netclass
import rats
from groute import GR, cls, clr
IN, OUT, BASE, TAG = sys.argv[1:5]; GROUPS = sys.argv[5].split('|')
s, P, G, own, CL = rats.clusters(IN)
gr = GR(IN)
PLANES = {'GND', 'FLIGHT_3V3'}
padg = {}
for r, p in gr.P.items():
    from isl import pads_at
    for pd in pads_at(p, p.x, p.y, p.rot): padg[(r, pd['name'])] = (pd['g'], pd['typ'] == 'thru_hole')
def term(cluster):
    gs = [padg[tuple(k)][0] for k in cluster]; th = any(padg[tuple(k)][1] for k in cluster)
    return unary_union(gs), ([0, 1, 2] if th else [0])
def plane_via(net, cluster):
    """A via for a plane pad cluster: in the pad if it clears, else the nearest clear spot within 1.6 mm, L1 stub."""
    g0, ls = term(cluster)
    if 1 in ls: return True                                   # through-hole pads reach the planes themselves
    k = [tuple(c) for c in cluster][0]; pg = padg[k][0]; c = pg.centroid.coords[0]
    d, dr = cls(net)[2], cls(net)[3]; sw = 0.3 if net == 'GND' else 0.4
    for rr in np.arange(0, 1.61, 0.05):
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
log = json.load(open(OUT + '.log.json')) if False else {}
done = set()
order_cls = {'RF50': 0, 'USB_DIFF': 1, 'CAN_DIFF': 2, 'LOGIC_FEED': 3, 'SRC_6A': 3, 'FIRE_LOGIC': 4, 'RAIL_3V3': 5, 'Default': 6}
for grp in GROUPS:
    t0 = time.time(); mine = set(G[grp]); res = []
    nets = [n for n, cl in CL.items() if n not in done and any(r in mine for c in cl for r, _ in c['pads'])]
    def span(n):
        b = unary_union([term([list(k) for k in c['pads']])[0] for c in CL[n]]).bounds; return (b[2] - b[0]) + (b[3] - b[1])
    nets.sort(key=lambda n: (order_cls.get(netclass(n), 6), -span(n)))
    for n in nets:
        cl = CL[n]
        if n in PLANES:
            loose = [c for c in cl if not c['via'] and any(r in mine for r, _ in c['pads'])]
            ok = [plane_via(n, [list(k) for k in c['pads']]) for c in loose]
            res.append((n, f'{sum(ok)}/{len(ok)} vias')); continue
        done.add(n)
        cs = sorted(cl, key=lambda c: 0 if any(r in mine for r, _ in c['pads']) else 1)
        terms = [term([list(k) for k in c['pads']]) for c in cs]
        c_ = netclass(n); nt, nv = len(gr.new_tracks), len(gr.new_vias)
        tries = [((0,), 0.05)] if c_ == 'RF50' else [((0,), 0.05), ((0, 2), 0.05)] if c_ in ('SRC_6A', 'LOGIC_FEED') else [((0, 1, 2), 0.025)] if c_ == 'FIRE_LOGIC' else [((0, 1, 2), 0.05)]
        ok = False
        for layers, res_ in tries:
            W = box(*unary_union([g for g, _ in terms]).bounds)
            big = (W.bounds[2] - W.bounds[0]) * (W.bounds[3] - W.bounds[1]) > 700
            for rr in ([0.1, 0.05] if big and res_ >= 0.05 else [res_]):
                ok = gr.route(n, terms, layers=layers, res=rr, margin=3.0 if not big else 4.0, max_exp=2_500_000)
                if not ok and getattr(gr, 'last_bad', None):
                    gr.last_bad = None
                    ok = gr.route(n, terms, layers=layers, res=min(rr, 0.025), margin=3.0 if not big else 4.0, max_exp=3_000_000)
                if ok: break
                gr.undo_to(nt, nv)
            if ok: break
        if not ok and c_ in ('RAIL_3V3', 'Default', 'FIRE_LOGIC', 'USB_DIFF', 'CAN_DIFF'):   # second go: wider window, more search, rails thinner
            ww = 0.25 if c_ == 'RAIL_3V3' else None
            for rr in (0.05, 0.025):
                ok = gr.route(n, terms, layers=(0, 1, 2), res=rr, margin=7.0, max_exp=5_000_000, w=ww)
                if ok: break
                gr.undo_to(nt, nv)
        if ok:                                             # a route that wanders far round things is worse than none
            ln = sum(math.dist(a, b) for n_, l, a, b, w in gr.new_tracks[nt:])
            cen = [g.centroid.coords[0] for g, _ in terms]; tree = [cen[0]]; rest = cen[1:]; mst = 0.0
            while rest:
                d, k = min((min(math.dist(p, q) for q in tree), k) for k, p in enumerate(rest)); mst += d; tree.append(rest.pop(k))
            if ln > 1.6 * mst + 2.5:
                gr.undo_to(nt, nv); ok = False
                ok = gr.route(n, terms, layers=(0, 1, 2), res=0.05, margin=4.0, max_exp=3_000_000, lcost={0: 2.0, 1: 1.0, 2: 1.05},
                              w=0.25 if c_ == 'RAIL_3V3' else None)
                if ok:
                    ln = sum(math.dist(a, b) for n_, l, a, b, w in gr.new_tracks[nt:])
                    if ln > 1.6 * mst + 2.5: gr.undo_to(nt, nv); ok = False
                if not ok: res.append((n, 'DETOUR')); continue
        res.append((n, 'ok' if ok else 'FAILED'))
    gr.write(OUT, TAG)
    newc = [LineString([a, b]) for n_, l, a, b, w in gr.new_tracks]
    fails = [n for n, r_ in res if r_ in ('FAILED', 'DETOUR')]
    print(f'{grp:32s} {len(res):3d} nets  failed {len(fails)} {fails[:8]}  ({time.time() - t0:.0f} s)', flush=True)
    log[grp] = res
    json.dump(log, open(OUT + '.log.json', 'w'), indent=0)
    from isl import crt_at
    gb = unary_union([crt_at(gr.P[r], gr.P[r].x, gr.P[r].y, gr.P[r].rot) for r in mine]).bounds
    x0, y0, x1, y1 = max(0, gb[0] - 3), max(0, gb[1] - 3), min(60, gb[2] + 3), min(126.95, gb[3] + 3)
    if x1 - x0 < 14: x0, x1 = max(0, (x0 + x1) / 2 - 7), min(60, (x0 + x1) / 2 + 7)
    if y1 - y0 < 10: y0, y1 = max(0, (y0 + y1) / 2 - 5), min(126.95, (y0 + y1) / 2 + 5)
    safe = re.sub(r'[^A-Za-z0-9]+', '_', grp)
    subprocess.run(['python3', 'rview.py', OUT, BASE, f'g_{TAG}_{safe}.png', str(x0), str(y0), str(x1), str(y1), f'{grp}: {len(res)} nets, failed {fails}'])
