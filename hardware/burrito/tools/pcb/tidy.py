"""Tidy routed copper (Seán, 3 Dec: no jerky, wrapping traces): every chain of track segments between anchors (vias,
pads, junctions) is pulled taut with octilinear hops (straight, or one 45 plus one straight), each candidate checked
exactly against other nets' copper by the DRU clearances. Only segments not in BASE are touched.
python3 tidy.py IN OUT BASE"""
import sys, re, math, collections; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString, box
from shapely.strtree import STRtree
from isl import load, pads_at, netclass, OX, OY
from groute import clr, LAYERS
from writer import fmt
import uuid
IN, OUT, BASE = sys.argv[1:4]
s, P = load(IN)
old = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open(BASE).read(), re.S)}
FINE = None
from shapely.ops import unary_union
from isl import crt_at
FINE = unary_union([crt_at(p, p.x, p.y, p.rot) for r, p in P.items() if re.search(r'TPS1H100|CSD17318|STM32H563', p.fp)])
washers = [Point(p.x, p.y).buffer(4.0, 32) for r, p in P.items() if re.fullmatch(r'H\d+', r)]
items = []                                                         # (net, layer or None, geom, kind)
for r, p in P.items():
    if not (-2 <= p.x <= 62 and -2 <= p.y <= 130): continue
    for pd in pads_at(p, p.x, p.y, p.rot):
        items.append((pd['net'] or f'NC:{r}', None if pd['typ'] in ('thru_hole', 'np_thru_hole') else 0, pd['g'], 'pad'))
segs = []                                                          # editable: dict(net, layer, a, b, w, text, new)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via':
        items.append((n, None, Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)', b).group(1)) / 2, 12), 'via'))
    else:
        l = re.search(r'\(layer "([^"]+)"\)', b).group(1); w = float(re.search(r'\(width ([\d.]+)', b).group(1))
        segs.append(dict(net=n, layer=l, a=(round(pts[0][0], 4), round(pts[0][1], 4)), b=(round(pts[1][0], 4), round(pts[1][1], 4)), w=w, text=m.group(0), new=m.group(0) not in old))
static = [it for it in items]
def seg_items(exclude):
    return [(d['net'], LAYERS.index(d['layer']) if d['layer'] in LAYERS else -1, LineString([d['a'], d['b']]).buffer(d['w'] / 2, 8), 'trk') for k, d in enumerate(segs) if k not in exclude and d is not None]
def ok_geom(net, layer, g, others_tree, others):
    fire = netclass(net) in ('FIRE', 'FIRE_LOGIC'); touch = fire and g.intersects(FINE)
    if not box(0, 0, 60, 126.95).buffer(-0.35).contains(g): return False
    if layer in (0, 2) and net != 'GND' and any(g.intersects(h) for h in washers): return False
    for k in others_tree.query(g.buffer(1.1)):
        n2, l2, g2, _ = others[k]
        if n2 == net or not (l2 is None or l2 == layer): continue
        c = clr(net, n2)
        if c == 0.5 and touch: c = 0.2
        if g.distance(g2) < c + 0.01: return False
    return True
def octi(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) < 1e-6 or abs(dy) < 1e-6 or abs(abs(dx) - abs(dy)) < 1e-6: return [[b]]
    d = min(abs(dx), abs(dy)); sx, sy = math.copysign(1, dx), math.copysign(1, dy)
    return [[(a[0] + sx * d, a[1] + sy * d), b], [(b[0] - sx * d, b[1] - sy * d), b]]
nets = sorted({d['net'] for d in segs if d['new']})
changed = 0
for net in nets:
    for layer in LAYERS:
        idx = [k for k, d in enumerate(segs) if d is not None and d['new'] and d['net'] == net and d['layer'] == layer]
        if len(idx) < 2: continue
        # anchors: endpoints with degree != 2, or touching a via/pad of the net, or any old segment of the net
        deg = collections.Counter();
        for k in idx: deg[segs[k]['a']] += 1; deg[segs[k]['b']] += 1
        fixed = set(p for p, c in deg.items() if c != 2)
        wat = collections.defaultdict(set)
        for k in idx: wat[segs[k]['a']].add(segs[k]['w']); wat[segs[k]['b']].add(segs[k]['w'])
        fixed |= {p for p, ws in wat.items() if len(ws) > 1}      # a width change is an anchor (necks, taps)
        for it in items:
            if it[0] == net and it[3] in ('via', 'pad'):
                for p in deg:
                    if it[2].distance(Point(p)) < 1e-3 and (it[3] == 'via' or True): fixed.add(p)
        # chains
        adj = collections.defaultdict(list)
        for k in idx: adj[segs[k]['a']].append(k); adj[segs[k]['b']].append(k)
        used = set()
        for k0 in idx:
            if k0 in used: continue
            # walk to one end
            chain_k = [k0]; used.add(k0)
            for end in ('a', 'b'):
                p = segs[k0][end]; prev = k0
                while p not in fixed:
                    nxt = [k for k in adj[p] if k != prev and k not in used]
                    if not nxt: break
                    k = nxt[0]; used.add(k)
                    chain_k = (chain_k + [k]) if end == 'b' else ([k] + chain_k)
                    p = segs[k]['b'] if segs[k]['a'] == p else segs[k]['a']; prev = k
            if len(chain_k) < 2: continue
            # ordered points
            pts = []
            a, b = segs[chain_k[0]]['a'], segs[chain_k[0]]['b']
            if len(chain_k) > 1 and (a == segs[chain_k[1]]['a'] or a == segs[chain_k[1]]['b']): a, b = b, a
            pts = [a, b]
            for k in chain_k[1:]:
                q = segs[k]['b'] if segs[k]['a'] == pts[-1] else segs[k]['a']; pts.append(q)
            w = segs[chain_k[0]]['w']
            others = static + seg_items(set(chain_k)); T = STRtree([o[2] for o in others])
            li = LAYERS.index(layer)
            out = [pts[0]]; i = 0
            while i < len(pts) - 1:
                done = False
                for j in range(len(pts) - 1, i + 1, -1):
                    for cand in octi(pts[i], pts[j]):
                        poly = [pts[i]] + cand
                        if all(ok_geom(net, li, LineString([u, v]).buffer(w / 2, 8), T, others) for u, v in zip(poly, poly[1:])):
                            out += cand; i = j; done = True; break
                    if done: break
                if not done: out.append(pts[i + 1]); i += 1
            if len(out) < len(pts):
                # everything of this net that touched the old chain must still touch the new one
                oldg = unary_union([LineString([segs[k]['a'], segs[k]['b']]).buffer(w / 2, 8) for k in chain_k])
                newg = unary_union([LineString([u, v]).buffer(w / 2, 8) for u, v in zip(out, out[1:]) if math.dist(u, v) > 1e-4])
                touching = [o[2] for o in others if o[0] == net and (o[1] is None or o[1] == li) and o[2].distance(oldg) < 1e-3]
                if any(g.distance(newg) > 1e-3 for g in touching): continue
                for k in chain_k: segs[k] = None
                for u, v in zip(out, out[1:]):
                    if math.dist(u, v) > 1e-4: segs.append(dict(net=net, layer=layer, a=u, b=v, w=w, text=None, new=True))
                changed += 1
# write
t = s
for d in segs:
    pass
drop = [m.group(0) for m in re.finditer(r'\n\t\(segment\n.*?\n\t\)', s, re.S)]
keep = {d['text'] for d in segs if d is not None and d['text']}
for txt in drop:
    if txt not in keep: t = t.replace(txt, '', 1)
add = []
for i, d in enumerate(segs):
    if d is None or d['text']: continue
    u = uuid.uuid5(uuid.NAMESPACE_URL, f'tidy/{i}/{d["net"]}/{d["a"]}/{d["b"]}')
    add.append(f'\t(segment\n\t\t(start {fmt(d["a"][0] + OX)} {fmt(d["a"][1] + OY)})\n\t\t(end {fmt(d["b"][0] + OX)} {fmt(d["b"][1] + OY)})\n\t\t(width {fmt(d["w"])})\n\t\t(layer "{d["layer"]}")\n\t\t(net "{d["net"]}")\n\t\t(uuid "{u}")\n\t)')
k = t.rstrip().rfind(')'); t = t[:k] + ('\n'.join(add) + '\n' if add else '') + t[k:]
open(OUT, 'w').write(t)
print('chains tidied', changed, 'segments now', sum(1 for d in segs if d is not None))
