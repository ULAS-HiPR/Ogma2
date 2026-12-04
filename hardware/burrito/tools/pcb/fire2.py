"""Fire copper trial with the two channel-2 fixes: C6603 moved (pose given), the cap GND vias in the strip under
J6601 lifted, then put back beside their pads once the fire nets are down.
python3 fire2.py IN OUT PLAN.json
PLAN: {"poses": {"C6603": [x, y, rot]}, "lift": [[x, y], ...], "caps": ["C6602", ...],
       "nets": [["OUTPUT2_HIGH", [0, 2]], ...], "region_y": 16.5}"""
import sys, re, json, math, time; sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import box, Point, LineString
from shapely.ops import unary_union
import writer
from isl import pads_at, OX, OY
IN, OUT, PLAN = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3]))
s = open(IN).read()
if PLAN.get('poses'):
    s, n = writer.apply(s, {r: tuple(v) for r, v in PLAN['poses'].items()})
lifted = []
def lift(m):
    b = m.group(0); x, y = [float(v) for v in re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b).groups()]
    for q in PLAN.get('lift', []):
        if abs(x - OX - q[0]) < 0.02 and abs(y - OY - q[1]) < 0.02 and '(net "GND")' in b: lifted.append(q); return ''
    return b
s = re.sub(r'\n\t\(via\n.*?\n\t\)', lift, s, flags=re.S)
tmp = OUT + '.in.kicad_pcb'; open(tmp, 'w').write(s)
from srouter import Board, LAYERS, RES
B = Board(tmp)
REGION = box(0, 0, 60, PLAN.get('region_y', 16.5))
TAPS = {'R6912', 'R6913', 'R6915', 'R6922', 'R6923', 'R6925', 'R6932', 'R6933', 'R6935'}
def terms(net):
    t = []
    for r, p in B.P.items():
        for pd in pads_at(p, p.x, p.y, p.rot):
            if pd['net'] == net: t.append((r, pd['name'], pd['g'], [0] if pd['typ'] != 'thru_hole' else [0, 1, 2]))
    return t
from srouter import clr
FINE = unary_union([B.s and __import__('isl').crt_at(B.P[r], B.P[r].x, B.P[r].y, B.P[r].rot) for r in ['U201', 'U6304', 'U6404', 'U6504', 'Q6301', 'Q6401', 'Q6501']])
def narrow(g):
    m = g.minimum_rotated_rectangle; xs = list(m.exterior.coords)
    return min(math.hypot(xs[1][0] - xs[0][0], xs[1][1] - xs[0][1]), math.hypot(xs[2][0] - xs[1][0], xs[2][1] - xs[1][1]))
joined = {}
def join_pads(net):
    """Pads of one part on one fire net that do not touch (the TPS1H100's OUT and VS pins, the CSD17318's drain pins)
    are joined on L1 by straight tracks between pad centres, along a spanning tree, as wide as the pads allow."""
    out = []
    for r, p in B.P.items():
        pads = [pd for pd in pads_at(p, p.x, p.y, p.rot) if pd['net'] == net and pd['typ'] != 'thru_hole']
        if len(pads) < 2: continue
        comp = list(range(len(pads)))
        def f(i):
            while comp[i] != i: i = comp[i]
            return i
        for i in range(len(pads)):
            for j in range(i + 1, len(pads)):
                if pads[i]['g'].distance(pads[j]['g']) < 1e-4: comp[f(i)] = f(j)
        edges = sorted((pads[i]['g'].distance(pads[j]['g']), i, j) for i in range(len(pads)) for j in range(i + 1, len(pads)))
        for d, i, j in edges:
            if f(i) == f(j): continue
            a, b = pads[i]['g'].centroid.coords[0], pads[j]['g'].centroid.coords[0]
            w = round(min(0.9 * min(narrow(pads[i]['g']), narrow(pads[j]['g'])), 1.0), 2)
            others = [it for it in B.items if it[0] != net and (it[1] is None or it[1] == 0)]
            while w >= 0.2:
                g = LineString([a, b]).buffer(w / 2)
                c_of = lambda n: (0.2 if g.intersects(FINE) else clr(net, n))
                if all(g.distance(it[2]) >= c_of(it[0]) - 1e-3 for it in others if it[2].distance(g) < 0.6): break
                w = round(w - 0.05, 2)
            if w < 0.2: out.append((r, pads[i]['name'], pads[j]['name'], None)); continue
            B.add_track(net, 'F.Cu', a, b, w); comp[f(i)] = f(j); out.append((r, pads[i]['name'], pads[j]['name'], w))
    joined[net] = out
    return out
res = {}
for net, lay in PLAN['nets']:
    t0 = time.time(); jn = join_pads(net); T = terms(net)
    main = [x for x in T if x[0] not in TAPS]; taps = [x for x in T if x[0] in TAPS]
    jg = [it[2] for it in B.items if it[0] == net and it[3] == 'trk']
    groups = [(unary_union([g for r2, n2, g, l in main if r2 == r] + [j for j in jg if any(j.intersects(g) for r2, n2, g, l in main if r2 == r)]), list(l)) for r, l in sorted({(x[0], tuple(x[3])) for x in main})]
    if any(x[3] is None for x in jn): print(net, 'pad joins that do not fit:', [x for x in jn if x[3] is None])
    # driver first (the TPS1H100 or the CSD17318), then the connector pin, then the rest off the pin
    rank = lambda gi: 0 if re.match(r'(U6.04|Q6.01)$', gi[0]) else 1 if gi[0] == 'J6601' else 2
    named = sorted([(r, (unary_union([g for r2, n2, g, l in main if r2 == r] + [j for j in jg if any(j.intersects(g) for r2, n2, g, l in main if r2 == r)]), list(l))) for r, l in sorted({(x[0], tuple(x[3])) for x in main})], key=rank)
    av = PLAN.get('avoid', {}).get(net, [])
    B.avoid = {}
    for x0, y0, x1, y1, l in av:
        B.avoid[l] = unary_union([B.avoid[l], box(x0, y0, x1, y1)]) if l in B.avoid else box(x0, y0, x1, y1)
    kw = dict(via_cost=PLAN.get('via_cost', 150), layer_cost={0: 1.0, 1: 1.2, 2: 1.15}, necks=B.necks_for(net), vias_per=2, region=REGION, max_exp=PLAN.get('max_exp', 4_000_000))
    if PLAN.get('seq', True) and len(named) > 2:
        ok, paths = B.route(net, 1.0, lay, [named[0][1], named[1][1]], **kw)
        pin = named[1][1]
        for r, gl in named[2:]:
            if not ok: break
            ok, p2 = B.route(net, 1.0, lay, [pin, gl], **kw); paths += p2
    else:
        ok, paths = B.route(net, 1.0, lay, [g for r, g in named], **kw)
    B.avoid = {}
    tap_ok = []
    if ok:
        for r, n, g, l in taps:
            mine = unary_union([x[2] for x in main] + [it[2] for it in B.items if it[0] == net and it[3] == 'trk' and it[1] == 0])
            ok2, _ = B.route(net, 0.3, [0], [(mine, [0]), (g, [0])], via_cost=60, max_exp=600000)
            if not ok2: ok2, _ = B.route(net, 0.3, [0, 2], [(mine, [0]), (g, [0])], via_cost=60, max_exp=900000)
            tap_ok.append((r, ok2))
    res[net] = (ok, tap_ok)
    print(f'{net:14s} {lay} main {"ok" if ok else "FAILED"}  taps {tap_ok}  {time.time() - t0:.0f} s', flush=True)
# GND vias back: in the pad if it clears, else the nearest clear spot within 1.6 mm with a 0.4 mm L1 stub
placed = []
if PLAN.get('caps'):
    vb = B.via_blocked('GND'); bl = B.blocked('GND', 0.4, 0)
    def clear_line(p0, p1):
        n = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / (RES / 2)))
        for k in range(n + 1):
            i, j = B.cell(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n)
            if bl[i, j]: return False
        return True
    for r in PLAN['caps']:
        p = B.P[r]; pd = [q for q in pads_at(p, p.x, p.y, p.rot) if q['net'] == 'GND'][0]
        c = pd['g'].centroid.coords[0]; best = None
        for rr in np.arange(0, 1.61, 0.05):
            for k in range(max(1, int(2 * math.pi * rr / 0.1))):
                th = 2 * math.pi * k / max(1, int(2 * math.pi * rr / 0.1))
                q = (round(c[0] + rr * math.cos(th), 2), round(c[1] + rr * math.sin(th), 2)); i, j = B.cell(*q)
                if vb[i, j]: continue
                inpad = pd['g'].contains(Point(q))
                vg = Point(q).buffer(0.3)
                if any(vg.distance(it[2]) < clr('GND', it[0]) for it in B.items if it[0] != 'GND' and it[2].distance(vg) < 0.6): continue
                if not inpad and not clear_line(c, q): continue
                best = (q, inpad); break
            if best: break
        if best is None: print(r, 'GND via: NO SPOT'); placed.append((r, None)); continue
        q, inpad = best; B.add_via('GND', q)
        if not inpad: B.add_track('GND', 'F.Cu', c, q, 0.4)
        vb = B.via_blocked('GND'); bl = B.blocked('GND', 0.4, 0)
        placed.append((r, q, round(math.hypot(q[0] - c[0], q[1] - c[1]), 2)))
        print(r, 'GND via', q, 'in pad' if inpad else f'stub {math.hypot(q[0] - c[0], q[1] - c[1]):.2f} mm')
B.write(OUT, 'burrito-fire2')
print('lifted', lifted)
print('tracks', len(B.new_tracks), 'vias', len(B.new_vias), 'single vias', getattr(B, 'single_vias', []))
json.dump({'res': res, 'placed': placed, 'lifted': lifted}, open(OUT + '.json', 'w'))
