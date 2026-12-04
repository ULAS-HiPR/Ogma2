"""Place one island: anchor fixed, each other part searched over position and rotation on a 0.05 mm raster.
Valid = courtyards don't overlap (SON/QFN parts keep 0.5 mm, JLC's 1.0 mm pad rule less two 0.25 mm margins) and
pad copper keeps Croi2.kicad_dru's clearances. Cost = weighted distance from each pad to its net's placed pads or
port target + growth of the island's bounding box."""
import math, numpy as np
from scipy.signal import fftconvolve
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Point, box
from shapely.ops import unary_union
from isl import Canvas, pads_at, crt_at, clr, netclass, is_son, PLANE, FIREC, place_geom as crt_at_geom

ROTS = (0, 90, 180, 270)

def allowances(p, glob, island_nets=None):
    """Via sites a part needs, in its footprint frame: a disc off the toe of each SMD pad on a plane net or a net that
    leaves the island. Radius = via radius + the clearance its net keeps (0.45 mm via, 0.6 mm for fire classes)."""
    from shapely.geometry import Point
    out = []
    for pd in p.pads:
        n = pd['net']
        if not n or pd['typ'] != 'smd' or not (n in PLANE or n in glob): continue
        if len(p.pads) > 4 and island_nets is not None:
            # an IC pin needs no via site of its own when a passive in the island carries the net out,
            # except fire copper (its wide track leaves from the pins), and GND (it goes to the exposed pad)
            if n == 'GND' and any(q['name'] in ('15', 'EP', '') and q['net'] == 'GND' for q in p.pads): continue
            if netclass(n) not in FIREC - {'FIRE_LOGIC'} and island_nets.get(n, 0) > 0: continue
        g = pd['g']; cx, cy = g.centroid.coords[0]
        if abs(cx) < 0.3 and abs(cy) < 0.3: continue                 # centre pads take vias inside
        fire = netclass(n) in FIREC
        vr = 0.3 if fire else 0.225; cl = 0.5 if fire else 0.15
        x0, y0, x1, y1 = g.bounds
        if abs(cx) >= abs(cy): vx, vy = (x1 if cx > 0 else x0) + math.copysign(vr + 0.05, cx), cy
        else: vx, vy = cx, (y1 if cy > 0 else y0) + math.copysign(vr + 0.05, cy)
        out.append(Point(vx, vy).buffer(vr + cl, 12))
    return unary_union(out) if out else None

class Island:
    def __init__(s, parts, refs, anchor, pose=(0.0, 0.0, 0.0), targets=None, weights=None, window=16.0, lam=0.08,
                 rots=None, fixed=None, netrefs=None, allow=True, limit=None, reft=None, lock=None):
        s.limit = limit                      # (x0, y0, x1, y1): every courtyard and via site stays inside
        s.reft = reft or {}                  # ref -> {net: [(x, y)]}: this part's pad on net goes to these points only
        s.lock = lock or {}                  # ref -> {'x0'|'x1'|'y0'|'y1': value}: a courtyard side pinned to a line
        s.P = parts; s.refs = list(refs); s.anchor = anchor
        s.glob = set()
        if netrefs:
            rs = set(refs)
            s.glob = {n for n, rr in netrefs.items() if rr - rs and rr & rs and n not in PLANE}
        others = {}
        for r in refs:
            for n in {pd['net'] for pd in parts[r].pads if pd['net']}:
                others.setdefault(n, set()).add(r)
        s.allow = {r: (allowances(parts[r], s.glob, {n: len(rr - {r}) for n, rr in others.items()}) if allow else None) for r in refs}
        s.targets = targets or {}            # net -> [(x, y)] virtual port targets
        s.weights = weights or {}            # net -> weight (default 1; planes 0)
        s.lam = lam; s.rots = rots or {}     # ref -> allowed rotations
        x, y, _ = pose
        s.c = Canvas(x - window, y - window, x + window, y + window, 0.05)
        s.pose = {anchor: pose}
        for r, pz in (fixed or {}).items(): s.pose[r] = pz
    # -- state rasters ---------------------------------------------------------------------------------
    def _rebuild(s, skip=None):
        c = s.c; s.occ = np.zeros((c.ny, c.nx), np.float32)
        s.cop = {}                            # net -> {0.15: raster, 0.5: raster, 1.0: raster}
        s.netpts = {}; s.netgeo = {}
        s.bb = None
        for r, (x, y, rot) in s.pose.items():
            if r == skip: continue
            p = s.P[r]; g = crt_at(p, x, y, rot)
            gk = g.buffer(0.5, join_style=2) if is_son(p.fp) else g
            al = s.allow.get(r)
            if al is not None: gk = gk.union(crt_at_geom(al, x, y, rot))
            s.occ = np.maximum(s.occ, c.raster(gk))
            b = g.bounds; s.bb = b if s.bb is None else (min(s.bb[0], b[0]), min(s.bb[1], b[1]), max(s.bb[2], b[2]), max(s.bb[3], b[3]))
            for i, pd in enumerate(pads_at(p, x, y, rot)):
                key = pd['net'] or f'NC:{r}:{i}'
                d = s.cop.setdefault(key, {})
                for cc in (0.15, 0.5, 1.0):
                    d[cc] = np.maximum(d.get(cc, 0), c.raster(pd['g'].buffer(cc)))
                if pd['net']:
                    s.netpts.setdefault(pd['net'], []).append(pd['g'].centroid.coords[0])
                    s.netgeo.setdefault(pd['net'], []).append(pd['g'])
    def _forbid(s, net):
        acc = np.zeros((s.c.ny, s.c.nx), np.float32)
        for m, d in s.cop.items():
            if m == net and net: continue
            acc = np.maximum(acc, d[clr(net or 'NC', m if not m.startswith('NC:') else 'NC')])
        return acc
    def _dist(s, net):
        pts = list(s.netpts.get(net, [])) + list(s.targets.get(net, []))
        if not pts: return None
        c = s.c; m = np.ones((c.ny, c.nx), bool)
        if s.netgeo.get(net):                    # distance to the nearest edge of the net's pads, not their centres
            m &= ~(c.raster(unary_union(s.netgeo[net])) > 0.5)
            pts = list(s.targets.get(net, []))
        for x, y in pts:
            i, j = int((y - c.y0) / c.res), int((x - c.x0) / c.res)
            i = min(max(i, 0), c.ny - 1); j = min(max(j, 0), c.nx - 1); m[i, j] = False
        return distance_transform_edt(m) * c.res
    def _distpts(s, pts):
        c = s.c; m = np.ones((c.ny, c.nx), bool)
        for x, y in pts:
            i, j = int((y - c.y0) / c.res), int((x - c.x0) / c.res)
            m[min(max(i, 0), c.ny - 1), min(max(j, 0), c.nx - 1)] = False
        return distance_transform_edt(m) * c.res
    # -- search ----------------------------------------------------------------------------------------
    def best(s, ref):
        s._rebuild(skip=ref)
        p = s.P[ref]; c = s.c; best = None
        forb = {}; dist = {}
        for rot in s.rots.get(ref, ROTS):
            g = crt_at(p, 0, 0, rot); gs = g.buffer(0.5, join_style=2) if is_son(p.fp) else g
            al = s.allow.get(ref)
            if al is not None: gs = gs.union(crt_at_geom(al, 0, 0, rot))
            pads = pads_at(p, 0, 0, rot)
            bx = unary_union([gs] + [pd['g'].buffer(1.0) for pd in pads]).bounds
            loc = Canvas(bx[0] - 0.1, bx[1] - 0.1, bx[2] + 0.1, bx[3] + 0.1, c.res)
            oyc, oxc = -loc.y0 / c.res, -loc.x0 / c.res          # kernel cell of the part's origin
            km = loc.raster(gs)
            hit = fftconvolve(s.occ, km[::-1, ::-1], mode='valid') > 0.5
            nets = {}
            for i, pd in enumerate(pads):
                nets.setdefault(pd['net'] or f'NC:{i}', []).append(pd)
            for n, pl in nets.items():
                key = n if not n.startswith('NC:') else ''
                if key not in forb: forb[key] = s._forbid(key)
                kn = loc.raster(unary_union([pd['g'] for pd in pl]))
                hit |= fftconvolve(forb[key], kn[::-1, ::-1], mode='valid') > 0.5
            valid = ~hit
            if not valid.any(): continue
            A, Bc = np.nonzero(valid)
            X = c.x0 + (Bc + oxc) * c.res; Y = c.y0 + (A + oyc) * c.res      # part origin for each valid cell
            if s.limit is not None:
                gb2 = gs.bounds; L = s.limit
                k = (X + gb2[0] >= L[0]) & (Y + gb2[1] >= L[1]) & (X + gb2[2] <= L[2]) & (Y + gb2[3] <= L[3])
                A, Bc, X, Y = A[k], Bc[k], X[k], Y[k]
                if len(A) == 0: continue
            if ref in s.lock:
                gb3 = g.bounds; k = np.ones(len(A), bool)
                for side, v in s.lock[ref].items():
                    e = {'x0': X + gb3[0], 'y0': Y + gb3[1], 'x1': X + gb3[2], 'y1': Y + gb3[3]}[side]
                    k &= np.abs(e - v) < 0.051
                A, Bc, X, Y = A[k], Bc[k], X[k], Y[k]
                if len(A) == 0: continue
            cost = np.zeros(len(A))
            for pd in pads:
                n = pd['net']
                if not n: continue
                rt = s.reft.get(ref, {}).get(n)
                w = s.weights.get(n, 0.0 if n in PLANE else 1.0)
                if rt is not None: w = max(w, 1.0)
                if w == 0: continue
                if rt is not None:
                    key = ('rt', n, tuple(rt))
                    if key not in dist: dist[key] = s._distpts(rt)
                    D = dist[key]
                else:
                    if n not in dist: dist[n] = s._dist(n)
                    D = dist[n]
                if D is None: continue
                cx, cy = pd['g'].centroid.coords[0]
                ii = np.clip(((Y + cy - c.y0) / c.res).astype(int), 0, c.ny - 1)
                jj = np.clip(((X + cx - c.x0) / c.res).astype(int), 0, c.nx - 1)
                cost += w * D[ii, jj]
            gb = g.bounds
            if s.bb is not None:
                b0 = np.minimum(s.bb[0], X + gb[0]); b1 = np.minimum(s.bb[1], Y + gb[1])
                b2 = np.maximum(s.bb[2], X + gb[2]); b3 = np.maximum(s.bb[3], Y + gb[3])
                area0 = (s.bb[2] - s.bb[0]) * (s.bb[3] - s.bb[1])
                cost += s.lam * ((b2 - b0) * (b3 - b1) - area0)
            k = int(np.argmin(cost))
            if best is None or cost[k] < best[0]: best = (cost[k], (float(X[k]), float(Y[k]), rot))
        return best
    def place(s, order, passes=2):
        for r in order:
            b = s.best(r)
            if b is None: raise RuntimeError(f'{r}: no room in the window')
            s.pose[r] = b[1]
        for _ in range(passes):
            for r in order:
                old = s.pose.pop(r); b = s.best(r)
                s.pose[r] = b[1] if b else old
        return s.pose
    # -- reports ---------------------------------------------------------------------------------------
    def shapes(s):
        return {r: (crt_at(s.P[r], *pz), pads_at(s.P[r], *pz)) for r, pz in s.pose.items()}
    def report(s):
        sh = s.shapes(); crt = unary_union([g for g, _ in sh.values()])
        area = sum(g.area for g, _ in sh.values()); hull = crt.convex_hull
        b = crt.bounds
        segs = []
        from shapely.geometry import LineString
        np_ = {}
        for r, (g, pads) in sh.items():
            for pd in pads:
                if pd['net'] and pd['net'] not in PLANE: np_.setdefault(pd['net'], []).append(pd['g'].centroid.coords[0])
        for n, pts in np_.items():
            rest = pts[1:]; done = [pts[0]]
            while rest:
                a_, b_ = min(((a_, b_) for a_ in done for b_ in rest), key=lambda ab: (ab[0][0]-ab[1][0])**2 + (ab[0][1]-ab[1][1])**2)
                segs.append((n, LineString([a_, b_]))); done.append(b_); rest.remove(b_)
        cross = sum(1 for i in range(len(segs)) for j in range(i + 1, len(segs))
                    if segs[i][0] != segs[j][0] and segs[i][1].crosses(segs[j][1]))
        return dict(parts=len(sh), crt_area=round(area, 1), bbox=(round(b[2] - b[0], 2), round(b[3] - b[1], 2)), cross=cross,
                    pack_bbox=round(area / ((b[2] - b[0]) * (b[3] - b[1])), 3), pack_hull=round(area / hull.area, 3))

# ---- untangle: same-footprint swaps and 180-degree turns that cut ratsnest crossings --------------------
def _segs(I):
    from shapely.geometry import LineString
    sh = I.shapes(); np_ = {}
    for r, (g, pads) in sh.items():
        for pd in pads:
            if pd['net'] and pd['net'] not in PLANE: np_.setdefault(pd['net'], []).append(pd['g'].centroid.coords[0])
    segs = []; L = 0.0
    for n, pts in np_.items():
        rest = pts[1:]; done = [pts[0]]
        while rest:
            a_, b_ = min(((a_, b_) for a_ in done for b_ in rest), key=lambda ab: (ab[0][0]-ab[1][0])**2 + (ab[0][1]-ab[1][1])**2)
            segs.append((n, LineString([a_, b_]))); L += segs[-1][1].length; done.append(b_); rest.remove(b_)
    cross = sum(1 for i in range(len(segs)) for j in range(i + 1, len(segs)) if segs[i][0] != segs[j][0] and segs[i][1].crosses(segs[j][1]))
    return cross, L
def _legal(I, moved):
    sh = I.shapes()
    for r in moved:
        g, pads = sh[r]
        for q, (gq, pq) in sh.items():
            if q == r: continue
            gb = gq.buffer(0.5, join_style=2) if is_son(I.P[q].fp) else gq
            ga = g.buffer(0.5, join_style=2) if is_son(I.P[r].fp) else g
            if ga.intersection(gb).area > 1e-3: return False
            for a in pads:
                for b in pq:
                    if a['net'] and a['net'] == b['net']: continue
                    if a['g'].distance(b['g']) < clr(a['net'] or 'NC', b['net'] or 'NC') - 1e-6: return False
    return True
def untangle(I, rounds=3):
    best = _segs(I)
    movable = [r for r in I.pose if r != I.anchor]
    for _ in range(rounds):
        improved = False
        for r in movable:                                  # turn 180
            if len(I.P[r].pads) > 3: continue
            old = I.pose[r]; I.pose[r] = (old[0], old[1], (old[2] + 180) % 360)
            c = _segs(I)
            if c < best and _legal(I, [r]): best = c; improved = True
            else: I.pose[r] = old
        for i, a in enumerate(movable):                    # swap like parts
            for b in movable[i + 1:]:
                if I.P[a].fp != I.P[b].fp: continue
                pa, pb = I.pose[a], I.pose[b]; I.pose[a], I.pose[b] = pb, pa
                c = _segs(I)
                if c < best and _legal(I, [a, b]): best = c; improved = True
                else: I.pose[a], I.pose[b] = pa, pb
        if not improved: break
    return best
