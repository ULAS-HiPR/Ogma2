"""Pack each group's resistors and capacitors tight (Seán, 3 Dec: "grouped tighter", courtyards close, nothing jutting).
Each passive searches +-WIN mm on a 0.05 mm raster at four turns. Valid: courtyard clear of every other courtyard,
the mount-hole washers, visible silk and the edge; its copper (pads, and the vias/stubs that belong to it alone)
clear of other nets' copper by the DRU. Cost: distance from each pad to its net's nearest partner (rails: to the
group's IC pins; GND: none) + pull toward the group's fixed parts - contact with the group's courtyards + a little
for moving. The pyro channels move as one: a part and its two twins take the same move, valid in all three places.
Tracks between parts that moved are ripped and re-routed on L1 with the island router; a group whose copper won't
re-route gets the offending parts put back.  python3 compact.py IN OUT [GROUP,GROUP...]"""
import sys, re, math, json, time
sys.path.insert(0, '.')
import numpy as np
from scipy.signal import correlate
from scipy.ndimage import binary_dilation, binary_erosion, distance_transform_edt
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity
from isl import load, pads_at, crt_at, Canvas, netclass, clr, PLANE, OX, OY
from groups import groups
from router import Router
import silkaudit, writer, copper

IN, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
RES, WIN = 0.05, float(__import__('os').environ.get('WIN', 3.0))
W_WIRE, W_PULL, W_CONTACT, W_MOVE, W_TURN, W_ALIGN = 1.0, 0.3, 0.8, 0.05, 0.2, 0.4
s, P = load(IN); G = groups(s)
ON = sorted(r for r, p in P.items() if -1 <= p.x <= 61 and -1 <= p.y <= 128)
owner = {r: g for g, rs in G.items() for r in rs}
pose = {r: (P[r].x, P[r].y, P[r].rot) for r in ON}
pose0 = dict(pose)
FIXED_GROUPS = {'Pyro J6601', 'Arm J6101 + F6101'}
LGA = {'U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701'}
twins = json.load(open('pyro_twins.json'))
unit_of = {}
for a, (b, c) in twins.items(): unit_of[a] = (a, b, c)

def movable(r):
    if r not in owner or owner[r] in FIXED_GROUPS: return False
    if not re.match(r'^[RC]\d', r): return False
    if any(pd['net'] and netclass(pd['net']) == 'RF50' for pd in P[r].pads): return False
    if r in [b for a, (b, c) in twins.items()] + [c for a, (b, c) in twins.items()]: return False   # moved by their CH1 twin
    return True
MOV = [r for r in ON if movable(r)]

# ---- copper: items, components, what belongs to one part, what joins parts -----------------------------
CU = []
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    if m.group(1) == 'via':
        CU.append(dict(kind='via', net=n, pts=pts, d=float(re.search(r'\(size ([\d.]+)\)', b).group(1)),
                       dr=float(re.search(r'\(drill ([\d.]+)\)', b).group(1)), text=m.group(0)))
    else:
        CU.append(dict(kind='trk', net=n, pts=pts, w=float(re.search(r'\(width ([\d.]+)\)', b).group(1)), text=m.group(0)))
def cgeom(c): return Point(c['pts'][0]).buffer(c['d'] / 2, 16) if c['kind'] == 'via' else LineString(c['pts']).buffer(c['w'] / 2, 8)
for c in CU: c['g'] = cgeom(c)
PADS = {r: pads_at(P[r], *pose[r]) for r in ON}
par = list(range(len(CU)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
T = STRtree([c['g'] for c in CU])
for i, c in enumerate(CU):
    for j in T.query(c['g'].buffer(0.01)):
        if j != i and CU[j]['net'] == c['net'] and c['g'].distance(CU[j]['g']) < 0.005: par[f(i)] = f(j)
comp = {}
for i in range(len(CU)): comp.setdefault(f(i), []).append(i)
padlist = [(r, pd) for r in ON for pd in PADS[r]]
TP_ = STRtree([pd['g'] for r, pd in padlist])
rigid = {r: [] for r in ON}; links = []
for k, idx in comp.items():
    net = CU[idx[0]]['net']; touched = set()
    for i in idx:
        for j in TP_.query(CU[i]['g'].buffer(0.01)):
            r, pd = padlist[j]
            if pd['net'] == net and pd['g'].distance(CU[i]['g']) < 0.005: touched.add((r, pd['name']))
    parts = {r for r, _ in touched}
    if len(parts) == 1: rigid[next(iter(parts))] += idx
    elif len(parts) > 1: links.append(dict(net=net, items=idx, terms=sorted(touched), ripped=False))
link_of = {}
for li, L in enumerate(links):
    for r, _ in L['terms']: link_of.setdefault(r, set()).add(li)

def xf_pt(pt, old, new):
    q = affinity.rotate(affinity.translate(Point(pt), -old[0], -old[1]), old[2], origin=(0, 0))
    q = affinity.translate(affinity.rotate(q, -new[2], origin=(0, 0)), new[0], new[1])
    return (q.x, q.y)
def xf_geom(g, old, new):
    g = affinity.rotate(affinity.translate(g, -old[0], -old[1]), old[2], origin=(0, 0))
    return affinity.translate(affinity.rotate(g, -new[2], origin=(0, 0)), new[0], new[1])

# ---- silk obstacles: board texts and other parts' visible texts ------------------------------------------
SILK = [(it['owner'], it['g']) for it in silkaudit.items(s, P)]
HOLES = [Point(P[r].x, P[r].y).buffer(4.0, 32) for r in ON if re.fullmatch(r'H\d+', r)]
EDGE_BLOCK = box(-5, -5, 65, 132).difference(box(0.25, 0.25, 59.75, 126.7))

def crt(r, ps=None): return crt_at(P[r], *(ps or pose[r]))
def copper_of(r, ps):
    """(net, geom) of r's pads and its own copper at pose ps."""
    out = [(pd['net'], pd['g']) for pd in pads_at(P[r], *ps)]
    for i in rigid[r]:
        c = CU[i]; out.append((c['net'], xf_geom(c['g'], pose[r], ps)))
    return out

def rebuild():
    global CRT, TC, OBJ, TO
    CRT = {r: crt(r) for r in ON}
    TC = STRtree([CRT[r] for r in ON])
    OBJ = []                                                  # (owner, net, geom): pads + copper not ripped
    for r in ON:
        for n, g in copper_of(r, pose[r]): OBJ.append((r, n, g))
    rig = {i for r in ON for i in rigid[r]}
    for li, L in enumerate(links):                             # a ripped link's old path stays a keep-out for other parts
        if REROUTING and L['ripped']: continue
        for i in L['items']: OBJ.append((('link', li), CU[i]['net'], CU[i]['g']))
    for k, (n_, a, b, w) in enumerate(NEWT): OBJ.append((('new', k), n_, LineString([a, b]).buffer(w / 2, 8)))
    global NETIDX
    NETIDX = {}
    for q in ON:
        for pd in PADS[q]:
            if pd['net']: NETIDX.setdefault(pd['net'], []).append((q, pd))
    for i, c in enumerate(CU):
        if i not in rig and not any(i in L['items'] for L in links): OBJ.append((None, c['net'], c['g']))
    TO = STRtree([o[2] for o in OBJ])

def partners(r, net, grp):
    """Points a pad on `net` is drawn to: GND none; rails (planes or >8 pads) the group's IC pins; else every
    other pad of the net on the board."""
    if not net or net == 'GND': return []
    allp = [(q, pd) for q, pd in NETIDX.get(net, []) if q != r]
    if net in PLANE or len(allp) > 8:
        allp = [(q, pd) for q, pd in allp if owner.get(q) == grp and not re.match(r'^[RC]\d', q)]
    return [pd['g'].centroid.coords[0] for q, pd in allp]

def evaluate(r, rots):
    """Cost grids for part r over the +-WIN window at each turn in rots: {rot: (cost, valid)}; index (N, N) = no move."""
    x, y, rot0 = pose[r]; grp = owner[r]; N = int(round(WIN / RES))
    geo0 = [g for n, g in copper_of(r, (0, 0, rot0))] + [crt(r, (0, 0, rot0))]
    ext = math.ceil((max(max(abs(v) for v in g.bounds) for g in geo0) + 1.2) / RES) * RES; E = int(round(ext / RES))
    x0, y0 = x - WIN - ext, y - WIN - ext; size = 2 * WIN + 2 * ext
    C = Canvas(x0, y0, x0 + size, y0 + size, RES); C.nx = C.ny = 2 * N + 2 * E
    win = box(x0, y0, x0 + size, y0 + size)
    others = [q for q in (ON[i] for i in TC.query(win)) if q != r]
    occ_g = [CRT[q] for q in others if not re.fullmatch(r'H\d+', q)] + [h for h in HOLES if h.intersects(win)] + [EDGE_BLOCK.intersection(win)]
    occ_g += [g for o, g in SILK if o != r and g.intersects(win)]
    occ = C.raster(unary_union(occ_g)) > 0.5
    same = [CRT[q] for q in others if owner.get(q) == grp]
    sg = C.raster(unary_union(same)) > 0.5 if same else np.zeros_like(occ)
    near = binary_dilation(sg, iterations=2) & ~sg
    near5 = binary_dilation(sg, iterations=10)
    fixed = [CRT[q] for q in others if owner.get(q) == grp and not re.match(r'^(R|C|TP)\d', q)]
    if fixed:
        fx = C.raster(unary_union(fixed)) > 0.5; Dfix = distance_transform_edt(~fx) * RES
    else: Dfix = np.zeros_like(occ, float)
    mine = {('link', li) for li in link_of.get(r, ())}
    objs = [OBJ[i] for i in TO.query(win) if OBJ[i][0] != r and OBJ[i][0] not in mine]
    mynets = sorted({n for n, g in copper_of(r, (0, 0, rot0))})
    occn = {}
    for n in mynets:
        gs = [g.buffer(clr(n or 'NC', m or 'NC') + 0.05, 8) for o, m, g in objs if (m or 'X') != (n or 'Y') or not n]
        occn[n] = C.raster(unary_union(gs)) > 0.5 if gs else np.zeros_like(occ)
    # pads' partner points
    out = {}
    jj = np.arange(2 * N + 1); X = x - WIN + jj * RES; Y = y - WIN + jj * RES
    XX, YY = np.meshgrid(X, Y)
    move = np.hypot(XX - x, YY - y)
    K = Canvas(-ext, -ext, ext, ext, RES); K.nx = K.ny = 2 * E
    for rr in rots:
        cp = crt(r, (0, 0, rr)); kc = K.raster(cp) > 0.5
        if not kc.any(): continue
        ring = kc & ~binary_erosion(kc)
        bad = correlate(occ.astype(np.float32), kc.astype(np.float32), mode='valid', method='fft')[:2 * N + 1, :2 * N + 1] > 0.5
        if sg.any():                                       # stays with its group: within 0.5 mm of one of its courtyards
            bad |= correlate(near5.astype(np.float32), kc.astype(np.float32), mode='valid', method='fft')[:2 * N + 1, :2 * N + 1] < 0.5
        contact = correlate(near.astype(np.float32), ring.astype(np.float32), mode='valid', method='fft')[:2 * N + 1, :2 * N + 1] * RES
        cu = copper_of(r, (0, 0, rr))
        for n in mynets:
            g = unary_union([gg for nn, gg in cu if nn == n])
            if g.is_empty: continue
            kn = K.raster(g) > 0.5
            bad |= correlate(occn[n].astype(np.float32), kn.astype(np.float32), mode='valid', method='fft')[:2 * N + 1, :2 * N + 1] > 0.5
        wire = np.zeros_like(move)
        for pd in pads_at(P[r], 0, 0, rr):
            pts = partners(r, pd['net'], grp)
            if not pts: continue
            ox, oy = pd['g'].centroid.coords[0]
            wire += W_WIRE * np.min([np.hypot(XX + ox - px, YY + oy - py) for px, py in pts], axis=0)
        cx, cy = cp.centroid.coords[0]
        ci = np.clip(((YY + cy - y0) / RES).astype(int), 0, Dfix.shape[0] - 1); cj = np.clip(((XX + cx - x0) / RES).astype(int), 0, Dfix.shape[1] - 1)
        pull = Dfix[ci, cj]
        # edges in line with a neighbour's edges (rows and columns, as a person lays passives out)
        bx0, by0, bx1, by1 = cp.bounds
        ex = np.array([v for q in others if owner.get(q) == grp for v in (CRT[q].bounds[0], CRT[q].bounds[2])] or [1e9])
        ey = np.array([v for q in others if owner.get(q) == grp for v in (CRT[q].bounds[1], CRT[q].bounds[3])] or [1e9])
        ax_ = np.minimum(np.min(np.abs((X + bx0)[:, None] - ex[None, :]), axis=1), np.min(np.abs((X + bx1)[:, None] - ex[None, :]), axis=1)) < 0.03
        ay_ = np.minimum(np.min(np.abs((Y + by0)[:, None] - ey[None, :]), axis=1), np.min(np.abs((Y + by1)[:, None] - ey[None, :]), axis=1)) < 0.03
        align = ax_[None, :].astype(float) + ay_[:, None].astype(float)
        cost = wire + W_PULL * pull - W_CONTACT * contact - W_ALIGN * align + W_MOVE * move + (W_TURN if rr % 360 != rot0 % 360 else 0)
        out[rr] = (cost, ~bad)
    return out, N

def exact_ok(r, ps):
    """Exact check of a pose: courtyard overlap (> 0.001 mm2), copper clearance."""
    g = crt(r, ps)
    for i in TC.query(g):
        q = ON[i]
        if q == r: continue
        if re.fullmatch(r'H\d+', q): continue
        if g.intersection(CRT[q]).area > 0.001: return False
    if any(g.intersects(h) for h in HOLES): return False
    mine = {('link', li) for li in link_of.get(r, ())}
    for n, cg in copper_of(r, ps):
        for i in TO.query(cg.buffer(1.0)):
            o, m, og = OBJ[i]
            if o == r or o in mine or (n and m == n): continue
            if cg.distance(og) < clr(n or 'NC', m or 'NC') - 1e-3: return False
    return True

def apply_move(r, ps):
    old = pose[r]; pose[r] = ps; PADS[r] = pads_at(P[r], *ps)
    for i in rigid[r]:
        c = CU[i]; c['g'] = xf_geom(c['g'], old, ps); c['pts'] = [xf_pt(p, old, ps) for p in c['pts']]; c['moved'] = True
    for li in link_of.get(r, ()): links[li]['ripped'] = True

NEWT = []; REROUTING = False
for L in links: L['len0'] = sum(LineString(CU[i]['pts']).length for i in L['items'] if CU[i]['kind'] == 'trk')
rebuild()
order = sorted(G, key=lambda g: g)
log = {}
t0 = time.time()
for grp in order:
    if ONLY and grp not in ONLY: continue
    if grp in FIXED_GROUPS or grp in ('Pyro CH2', 'Pyro CH3'): continue
    mv = [r for r in G[grp] if r in MOV]
    if not mv: continue
    fx = [r for r in G[grp] if r not in MOV and not r.startswith('TP')]
    cen = unary_union([CRT[q] for q in fx]).centroid if fx else unary_union([CRT[q] for q in G[grp]]).centroid
    moves = 0
    for sweep in range(4):
        changed = 0
        for r in sorted(mv, key=lambda q: CRT[q].distance(cen)):
            unit = unit_of.get(r, (r,))
            rots = sorted({pose[r][2] % 360, (pose[r][2] + 90) % 360, (pose[r][2] + 180) % 360, (pose[r][2] + 270) % 360})
            evs = []
            for u in unit:
                if u != r:                                 # twins: same move and turn as r
                    pose[u] = pose[u]
                ev, N = evaluate(u, rots); evs.append(ev)
            tot = {}
            for rr in rots:
                if not all(rr in ev for ev in evs): continue
                cost = sum(ev[rr][0] for ev in evs); ok = np.logical_and.reduce([ev[rr][1] for ev in evs])
                tot[rr] = (cost, ok)
            cur = tot[pose[r][2] % 360][0][N, N] if (pose[r][2] % 360) in tot else 1e9
            cands = []
            for rr, (cost, ok) in tot.items():
                c2 = np.where(ok, cost, np.inf)
                for k in np.argsort(c2, axis=None)[:12]:
                    i, j = divmod(int(k), c2.shape[1])
                    if np.isfinite(c2[i, j]): cands.append((float(c2[i, j]), rr, (j - N) * RES, (i - N) * RES))
            cands.sort()
            for cost, rr, dx, dy in cands:
                if cost > cur - 0.05: break
                if abs(dx) < 1e-9 and abs(dy) < 1e-9 and rr == pose[r][2] % 360: break
                new = {u: (pose[u][0] + dx, pose[u][1] + dy, rr) for u in unit}
                if all(exact_ok(u, new[u]) for u in unit):
                    for u in unit: apply_move(u, new[u])
                    rebuild(); changed += 1; moves += 1
                    break
        if not changed: break
    log[grp] = moves
    print(f'{grp:30s} moved {moves}  ({time.time() - t0:.0f} s)', flush=True)

# ---- re-route the tracks that joined parts which moved; parts whose tracks won't go back are put back ------
LGAKO = []
def ko():
    out = []
    for q in LGA & set(ON):
        body = CRT[q].buffer(-0.25, join_style=2); pl = unary_union([pd['g'].buffer(0.3) for pd in PADS[q]])
        out.append(('__KO__' + q, body.difference(pl)))
    return out
FINEG = None
def reroute():
    global NEWT, REROUTING
    NEWT = []; REROUTING = True; rebuild()
    fine = unary_union([CRT[q] for q in ON if re.search(r'TPS1H100|CSD17318|STM32H563', P[q].fp)])
    failed = []
    for li, L in enumerate(links):
        if not L['ripped']: continue
        pts = [[pd['g'] for pd in PADS[r] if pd['name'] == nm][0].centroid.coords[0] for r, nm in L['terms']]
        bx = box(*LineString(pts).bounds if len(pts) > 1 else Point(pts[0]).bounds).buffer(2.5).envelope
        RT = Router([], bx.bounds, fine=fine)
        RT.items = [(m if m else f'NC{i}', g) for i, (o, m, g) in enumerate(OBJ) if g.intersects(bx)] + [it for it in ko() if it[1].intersects(bx)]
        RT.items += [(n_, LineString([a, b]).buffer(w / 2, 8)) for n_, a, b, w in NEWT if LineString([a, b]).intersects(bx)]
        ok = RT.route(L['net'], pts); ln = sum(math.dist(a, b) for n_, a, b, w in RT.tracks)
        if ok and ln <= max(1.5 * L['len0'], L['len0'] + 1.5): NEWT += RT.tracks
        else: failed.append(li); L['why'] = 'no path' if not ok else f'{ln:.1f} mm vs {L["len0"]:.1f}'
    REROUTING = False
    return failed
def revert(parts):
    todo = set(parts); done = set()
    while todo:
        r = todo.pop(); done.add(r)
        for u in unit_of.get(r, (r,)):
            if pose[u] == pose0[u]: continue
            old = pose[u]; pose[u] = pose0[u]; PADS[u] = pads_at(P[u], *pose0[u])
            for i in rigid[u]:
                c = CU[i]; c['g'] = xf_geom(c['g'], old, pose0[u]); c['pts'] = [xf_pt(p, old, pose0[u]) for p in c['pts']]
        rebuild()
        for u in unit_of.get(r, (r,)):
            g = CRT[u]
            for i in TC.query(g):
                q = ON[i]
                if q != u and q not in done and pose[q] != pose0[q] and g.intersection(CRT[q]).area > 0.001: todo.add(q)
    for L in links: L['ripped'] = any(pose[r] != pose0[r] for r, _ in L['terms'])
for it in range(8):
    failed = reroute()
    print(f're-route pass {it}: {sum(L["ripped"] for L in links)} links, failed {[(links[li]["net"], links[li]["why"]) for li in failed]}', flush=True)
    if not failed: break
    revert({r for li in failed for r, _ in links[li]['terms'] if pose[r] != pose0[r]})
json.dump(dict(log=log, failed=[(links[li]['net'], links[li]['terms']) for li in failed],
               moved={r: [pose0[r], pose[r]] for r in ON if pose[r] != pose0[r]}), open(OUT + '.json', 'w'), indent=0)
# ---- write ---------------------------------------------------------------------------------------------------
t = s
drop = set()
for r in ON:
    if pose[r] != pose0[r]: drop |= set(rigid[r])
for L in links:
    if L['ripped']: drop |= set(L['items'])
for i in sorted(drop): t = t.replace(CU[i]['text'], '', 1)
newpose = {r: pose[r] for r in ON if pose[r] != pose0[r]}
t, n = writer.apply(t, newpose)
tracks = list(NEWT); vias = []
for r in newpose:
    for i in rigid[r]:
        c = CU[i]
        if c['kind'] == 'via': vias.append((c['net'], c['pts'][0], c['d'], c['dr']))
        else: tracks.append((c['net'], c['pts'][0], c['pts'][1], c['w']))
import hashlib
t, ids = copper.add(t, tracks, vias, {}, 'pack-' + hashlib.md5(s.encode()).hexdigest()[:8])
open(OUT, 'w').write(t)
print(f'moved {len(newpose)} parts; wrote {len(tracks)} tracks, {len(vias)} vias; dropped {len(drop)} old items')
