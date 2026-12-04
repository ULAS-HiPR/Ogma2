"""pairroute.py SPEC.json [IN OUT] : one differential pair as coupled tracks (Seán, 4 Dec: "Route the 4 diff pairs as coupled pairs").

A centreline, either given ("centre": {"layer", "pts"}) or routed by groute as one track as wide as the pair
(2w + gap) on one layer ("route": {"layer", "a", "b", "lead_a", "lead_b"}), is offset by ±(w + gap)/2 with mitred
corners into the + and - tracks, so every coupled section sits at exactly the pair's gap. "P_near" is a point near the
start: the lane nearer it is the + net. "ends" adds points after each lane's start or end (fan-outs to pads or vias,
written by hand so they diverge, never run parallel at the wrong gap); "add" and "vias" add other copper of the two nets.
"rip" deletes the pair's existing tracks and vias: "all", or a list of [layer or "*", x0, y0, x1, y1] boxes that a
track or via must lie wholly inside. Writes OUT, then checks clearances by groute's rules (verify) and prints the lanes.

spec: {"board", "out", "P", "N", "w", "gap", "rip", "centre" | "route", "P_near", "ends": {"P": {"start": [...],
"end": [...]}, "N": {...}}, "add": [[net, layer, w, [[x, y], ...]]], "vias": [[net, [x, y], d, drill]]}
"""
import sys, json, re, math
sys.path.insert(0, '.')
from shapely.geometry import Point, box
from groute import GR, LAYERS, OX, OY

def offset(pts, off):
    """Offset an open polyline by `off` along n = (-dy, dx) (the right-hand side in board coords, y down), mitred."""
    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); return dx / L, dy / L
    ds = [unit(a, b) for a, b in zip(pts, pts[1:])]
    ns = [(-d[1], d[0]) for d in ds]
    out = [(pts[0][0] + off * ns[0][0], pts[0][1] + off * ns[0][1])]
    for k in range(1, len(pts) - 1):
        n0, n1 = ns[k - 1], ns[k]; c = 1 + n0[0] * n1[0] + n0[1] * n1[1]
        out.append((pts[k][0] + off * (n0[0] + n1[0]) / c, pts[k][1] + off * (n0[1] + n1[1]) / c))
    out.append((pts[-1][0] + off * ns[-1][0], pts[-1][1] + off * ns[-1][1]))
    return out

def snap(chain, t):
    """The router may end a cell off its terminal: put the end nearest t exactly on t and move the corner before it
    along its incoming direction, so the last two segments keep their octilinear directions."""
    rev = math.dist(chain[0], t) < math.dist(chain[-1], t)
    c = chain[::-1] if rev else chain[:]
    if math.dist(c[-1], t) > 1e-9 and len(c) >= 3:
        p0, p1, p2 = c[-3], c[-2], c[-1]
        d0 = (p1[0] - p0[0], p1[1] - p0[1]); d1 = (p2[0] - p1[0], p2[1] - p1[1])
        den = d0[0] * d1[1] - d0[1] * d1[0]
        if abs(den) > 1e-12:
            s = ((t[0] - p0[0]) * d1[1] - (t[1] - p0[1]) * d1[0]) / den
            c[-2] = (p0[0] + s * d0[0], p0[1] + s * d0[1])
        c[-1] = t
    elif len(c) == 2: c[-1] = t
    return c[::-1] if rev else c

def rip(text, nets, boxes):
    def inside(b):
        n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if n not in nets: return False
        if boxes == 'all': return True
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        lm = re.search(r'\(layer "([^"]+)"\)', b); lay = lm.group(1) if lm else 'via'
        for bx in boxes:
            if bx[0] not in ('*', lay): continue
            if all(bx[1] - 1e-6 <= x <= bx[3] + 1e-6 and bx[2] - 1e-6 <= y <= bx[4] + 1e-6 for x, y in pts): return True
        return False
    out, n = [], 0
    for blk in re.split(r'(\n\t\((?:segment|via)\n.*?\n\t\))', text, flags=re.S):
        if re.match(r'\n\t\((?:segment|via)\n', blk) and inside(blk): n += 1; continue
        out.append(blk)
    return ''.join(out), n

def main(spec):
    P, N, w, gap = spec['P'], spec['N'], spec['w'], spec['gap']
    text = open(spec['board']).read()
    text, nrip = rip(text, {P, N}, spec.get('rip', []))
    tmp = spec['out'] + '.ripped'; open(tmp, 'w').write(text)
    gr = GR(tmp)
    if 'centre' in spec:
        lay = spec['centre']['layer']; cpts = [tuple(p) for p in spec['centre']['pts']]
    else:
        r = spec['route']; lay = r['layer']; li = LAYERS.index(lay)
        a, b = tuple(r['a']), tuple(r['b'])
        ok = gr.route(P, [(Point(a).buffer(0.01), [li]), (Point(b).buffer(0.01), [li])], layers=(li,), w=2 * w + gap,
                      margin=r.get('margin', 3.0), res=r.get('res', 0.05), window=box(*r['window']) if 'window' in r else None)
        if not ok: print('centreline: no route', getattr(gr, 'last_bad', '')); sys.exit(1)
        segs = [(p0, p1) for n, l, p0, p1, ww in gr.new_tracks]
        gr.undo_to(0, 0)
        # chain the centreline segments from a
        chain = [a]; left = segs[:]
        while left:
            k = min(range(len(left)), key=lambda i: min(math.dist(chain[-1], left[i][0]), math.dist(chain[-1], left[i][1])))
            p0, p1 = left.pop(k)
            if math.dist(chain[-1], p1) < math.dist(chain[-1], p0): p0, p1 = p1, p0
            if math.dist(chain[-1], p0) > 1e-6: chain.append(p0)
            chain.append(p1)
        chain = snap(snap(chain, a), b)
        cpts =[tuple(p) for p in r.get('lead_a', [])][::-1] + chain + [tuple(p) for p in r.get('lead_b', [])]
        # drop collinear points
        c2 = [cpts[0]]
        for q in cpts[1:]:
            if math.dist(q, c2[-1]) < 1e-6: continue
            if len(c2) >= 2:
                a0, a1 = c2[-2], c2[-1]
                if abs((a1[0] - a0[0]) * (q[1] - a1[1]) - (a1[1] - a0[1]) * (q[0] - a1[0])) < 1e-9: c2[-1] = q; continue
            c2.append(q)
        cpts = c2
    d = (w + gap) / 2
    L1, L2 = offset(cpts, +d), offset(cpts, -d)
    pn = tuple(spec['P_near'])
    if math.dist(L2[0], pn) < math.dist(L1[0], pn): L1, L2 = L2, L1
    lanes = {P: L1, N: L2}
    print('centre', lay, [tuple(round(v, 4) for v in p) for p in cpts])
    for net, key in ((P, 'P'), (N, 'N')):
        e = spec.get('ends', {}).get(key, {})
        pts = [tuple(p) for p in e.get('start', [])][::-1] + lanes[net] + [tuple(p) for p in e.get('end', [])]
        lanes[net] = pts
        print(net, 'lane', [tuple(round(v, 4) for v in p) for p in pts])
        for a, b in zip(pts, pts[1:]):
            if math.dist(a, b) > 1e-6: gr.add_track(net, lay, (round(a[0], 6), round(a[1], 6)), (round(b[0], 6), round(b[1], 6)), w)
    for net, l, ww, pts in spec.get('add', []):
        for a, b in zip(pts, pts[1:]): gr.add_track(net, l, tuple(a), tuple(b), ww)
    for net, p, dd, dr in spec.get('vias', []): gr.add_via(net, tuple(p), dd, dr)
    bad = []
    for net in (P, N):
        # verify only this net's new copper: move it to the end
        mine_t = [t for t in gr.new_tracks if t[0] == net]; mine_v = [v for v in gr.new_vias if v[0] == net]
        others_t = [t for t in gr.new_tracks if t[0] != net]; others_v = [v for v in gr.new_vias if v[0] != net]
        gr.new_tracks, gr.new_vias = others_t + mine_t, others_v + mine_v
        gr.undo_to(len(gr.new_tracks), len(gr.new_vias))
        bad += gr.verify(net, len(others_t), len(others_v))
    print('ripped', nrip, '| added', len(gr.new_tracks), 'tracks', len(gr.new_vias), 'vias | clearance', bad or 'ok')
    gr.write(spec['out'], spec.get('tag', 'pair-' + P))

if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    if len(sys.argv) > 3: spec['board'], spec['out'] = sys.argv[2], sys.argv[3]
    main(spec)
