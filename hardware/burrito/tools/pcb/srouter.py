"""Safety-copper router for Burrito: grid A* (0.1 mm, 8 directions) over L1, L3 and L6 with through vias.
Each net has its width and allowed layers; other nets' copper is grown by the clearance the DRU asks (0.5 mm round
fire, arm and fire-logic copper, 0.2 mm inside the fine-pitch courtyards; 0.2 mm otherwise), plus half the width.
L6 copper stays 4 mm from hole centres (the mounts) and every layer 0.4 mm from the edge."""
import re, math, heapq, uuid
import numpy as np
from scipy.ndimage import binary_dilation
from shapely.geometry import Point, LineString, box, Polygon
from shapely.ops import unary_union
from isl import load, pads_at, crt_at, netclass, OX, OY, Canvas
from writer import fmt
LAYERS = ['F.Cu', 'In2.Cu', 'B.Cu']
FIREC = {'FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'}
RES = 0.1
MARGIN = 0.1          # raster slack: obstacles grow this much more than the rule asks
FINE_RE = r'TPS1H100|CSD17318|STM32H563V'
def clr(a, b, fine=False):
    if a == b: return 0.0
    ca, cb = netclass(a or 'NC'), netclass(b or 'NC')
    if ca in FIREC or cb in FIREC: return 0.2 if (fine and ({ca, cb} & {'FIRE', 'FIRE_LOGIC'})) else 0.5
    if (ca == 'RF50' and cb != 'GND') or (cb == 'RF50' and ca != 'GND'): return 1.0
    return 0.2
class Board:
    def __init__(s, path):
        s.path = path; s.s, s.P = load(path); s.c = Canvas(0, 0, 60, 126.95, RES)
        s.items = []                                      # (net, layer index or None for all, geom)
        for r, p in s.P.items():
            if not (-2 <= p.x <= 62 and -2 <= p.y <= 130): continue
            for pd in pads_at(p, p.x, p.y, p.rot):
                lay = None if pd['typ'] in ('thru_hole', 'np_thru_hole') else 0      # holes go through every layer
                s.items.append((pd['net'] or f'NC:{r}.{pd["name"]}', lay, pd['g'], r))
        for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s.s, re.S):
            b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1).split('/')[-1]
            pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
            if m.group(1) == 'via':
                d = float(re.search(r'\(size ([\d.]+)\)', b).group(1)); s.items.append((n, None, Point(pts[0]).buffer(d / 2, 12), 'via'))
            else:
                w = float(re.search(r'\(width ([\d.]+)\)', b).group(1)); ln = re.search(r'\(layer "([^"]+)"\)', b).group(1)
                if ln in LAYERS: s.items.append((n, LAYERS.index(ln), LineString(pts).buffer(w / 2), 'trk'))
                elif ln in ('In1.Cu', 'In3.Cu', 'In4.Cu'): pass
        s.fine = unary_union([crt_at(p, p.x, p.y, p.rot) for r, p in s.P.items() if re.search(FINE_RE, p.fp)])
        s.holes = [Point(p.x, p.y) for r, p in s.P.items() if re.fullmatch(r'H\d+', r)]
        s.keep_via = []                                   # extra no-via areas (LGA sensors)
        for r, p in s.P.items():
            if re.search(r'LGA', p.fp): s.keep_via.append(crt_at(p, p.x, p.y, p.rot))
        s.new_tracks, s.new_vias = [], []
    def blocked(s, net, w, layer, extra=0.0):
        """Cells where the centre of a track of `net`, width w, may not go on `layer`. The DRU's fine-pitch rule:
        fire copper that touches U201's, a TPS1H100's or a CSD17318's courtyard keeps 0.2 mm, elsewhere 0.5 mm."""
        def grown(c_fire):
            gs = []
            for n, lay, g, o in s.items:
                if n == net or (lay is not None and lay != layer): continue
                c = clr(net, n)
                if c == 0.5 and c_fire is not None: c = c_fire
                gs.append(g.buffer(w / 2 + c + extra + MARGIN, 8))
            if layer == 2: gs += [h.buffer(4.0 + w / 2) for h in s.holes]
            return s.c.raster(unary_union(gs)) > 0.5
        if netclass(net) in ('FIRE', 'FIRE_LOGIC'):
            fz = s.c.raster(s.fine.buffer(w / 2)) > 0.5
            m = (grown(None) & ~fz) | (grown(0.2) & fz)
        else: m = grown(None)
        e = int(math.ceil((0.4 + w / 2) / RES)); m[:, :e] = True; m[:, -e:] = True; m[:e, :] = True; m[-e:, :] = True
        return m
    def via_blocked(s, net, d=0.6):
        gs = []
        for n, lay, g, o in s.items:
            if n == net: continue
            gs.append(g.buffer(d / 2 + clr(net, n) + MARGIN, 8))
        gs += [h.buffer(4.0 + d / 2) for h in s.holes] + [k.buffer(0.2) for k in s.keep_via]
        m = s.c.raster(unary_union(gs)) > 0.5
        e = int(math.ceil((0.5 + d / 2) / RES)); m[:, :e] = True; m[:, -e:] = True; m[:e, :] = True; m[-e:, :] = True
        return m
    def cell(s, x, y): return int(round(y / RES)), int(round(x / RES))
    def xy(s, i, j): return j * RES, i * RES
    def necks_for(s, net, refs=None, length=1.2):
        """Escape zones for the pads of `net` on fine-pitch parts: each pad stretched outward along its long axis."""
        from shapely import affinity
        out = []
        for r, p in s.P.items():
            if refs is not None and r not in refs: continue
            if refs is None and not re.search(FINE_RE, p.fp): continue
            cx, cy = crt_at(p, p.x, p.y, p.rot).centroid.coords[0]
            for pd in pads_at(p, p.x, p.y, p.rot):
                if pd['net'] != net: continue
                g = pd['g']; mrr = g.minimum_rotated_rectangle; xs = list(mrr.exterior.coords)[:4]
                e = [(xs[k + 1][0] - xs[k][0], xs[k + 1][1] - xs[k][1]) for k in range(2)]
                L = [math.hypot(*v) for v in e]; li = 0 if L[0] >= L[1] else 1
                if L[li] < 1e-6 or max(L) > 2.0: continue            # exposed pads take the full width
                ux, uy = e[li][0] / L[li], e[li][1] / L[li]; px, py = g.centroid.coords[0]
                if (px - cx) * ux + (py - cy) * uy < 0: ux, uy = -ux, -uy
                ln = LineString([(px, py), (px + ux * (L[li] / 2 + length), py + uy * (L[li] / 2 + length))])
                out.append((ln.buffer(min(L) / 2, cap_style=2), round(min(L) - 0.02, 3)))
        return out
    def route(s, net, w, layers, terminals, via_cost=40.0, layer_cost=None, max_exp=4_000_000, region=None, vias_per=1, necks=()):
        """terminals: list of (geom, [layer indices]) to join. Returns True if all joined."""
        L = len(LAYERS); layer_cost = layer_cost or {l: 1.0 for l in layers}
        blk = {l: s.blocked(net, w, l) for l in layers}
        s._necks = necks; s._blk = blk
        if necks:
            nk = s.c.raster(unary_union([g for g, _ in necks])) > 0.5
            blk[0] = blk[0] & ~nk
        for l, g in getattr(s, 'avoid', {}).items():                  # per-net keep-outs the caller sets
            if l in blk: blk[l] = blk[l] | (s.c.raster(g) > 0.5)
        vb = s.via_blocked(net) if len(layers) > 1 else None
        if vb is not None and 'via' in getattr(s, 'avoid', {}): vb = vb | (s.c.raster(s.avoid['via']) > 0.5)
        s._vb = vb
        if region is not None:
            outside = ~(s.c.raster(region) > 0.5)
            for l in layers: blk[l] = blk[l] | outside
            if vb is not None: vb = vb | outside
        cells = []
        for g, ls in terminals:
            m = s.c.raster(g.buffer(-min(0.05, w / 4)) if g.area > 0.05 else g.buffer(0.05)) > 0.5
            if not m.any(): m = s.c.raster(g.centroid.buffer(0.08)) > 0.5
            ii, jj = np.nonzero(m)
            cs = {(l, i, j) for l in ls if l in layers for i, j in zip(ii, jj)}
            free = {c for c in cs if not blk[c[0]][c[1], c[2]]}          # end only where the whole track width clears
            if not free:
                ci, cj = s.cell(*g.centroid.coords[0]); free = {(l, ci, cj) for l in ls if l in layers}
            cells.append(free)
        tree = set(cells[0]); left = list(range(1, len(cells))); paths = []
        for i0, j0 in [(i, j) for _, i, j in cells[0]]: pass
        while left:
            tgt = set().union(*[cells[k] for k in left])
            path = s._astar(tree, tgt, blk, vb, layers, via_cost, layer_cost, max_exp)
            if path is None: return False, paths
            paths.append(path); tree |= set(path)
            end = path[-1]; left = [k for k in left if end not in cells[k]]
            # pads the path happens to run into count as joined too
            left = [k for k in left if not (cells[k] & set(path))]
        for path in paths: s._commit(net, w, path, vias_per)
        return True, paths
    def _astar(s, src, tgt, blk, vb, layers, via_cost, layer_cost, max_exp):
        tg = np.array([(i, j) for _, i, j in tgt]);
        def h(i, j): return float(np.min(np.hypot(tg[:, 0] - i, tg[:, 1] - j))) if len(tg) < 400 else float(np.min(np.abs(tg[:, 0] - i) + np.abs(tg[:, 1] - j))) * 0.7
        hc = {}
        def H(i, j):
            k = (i // 8, j // 8)
            if k not in hc: hc[k] = h(i, j)
            return hc[k]
        openh = []; g = {}; par = {}
        for n in src:
            if blk[n[0]][n[1], n[2]] and n not in tgt: pass
            g[n] = 0.0; heapq.heappush(openh, (H(n[1], n[2]), n))
        D8 = [(-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.414), (-1, 1, 1.414), (1, -1, 1.414), (1, 1, 1.414)]
        ny, nx = s.c.ny, s.c.nx; exp = 0
        while openh:
            f, n = heapq.heappop(openh); exp += 1
            if exp > max_exp: return None
            if n in tgt:
                path = [n]
                while path[-1] in par: path.append(par[path[-1]])
                return path[::-1]
            l, i, j = n; gn = g[n]
            for di, dj, c in D8:
                a, b = i + di, j + dj
                if not (0 <= a < ny and 0 <= b < nx): continue
                m = (l, a, b)
                if blk[l][a, b] and m not in tgt: continue
                # no corner cutting on diagonals
                if di and dj and (blk[l][i, b] or blk[l][a, j]) and m not in tgt: continue
                ng = gn + c * layer_cost[l] + (0.3 if (n in par and (par[n][1] - i, par[n][2] - j) != (-di, -dj)) else 0)
                if ng < g.get(m, 1e18): g[m] = ng; par[m] = n; heapq.heappush(openh, (ng + H(a, b), m))
            if vb is not None and not vb[i, j]:
                for l2 in layers:
                    if l2 == l: continue
                    m = (l2, i, j)
                    if blk[l2][i, j] and m not in tgt: continue
                    ng = gn + via_cost
                    if ng < g.get(m, 1e18): g[m] = ng; par[m] = n; heapq.heappush(openh, (ng + H(i, j), m))
        return None
    def _commit(s, net, w, path, vias_per=1):
        # split into runs per layer; at each layer change a via, and a second one beside it if it fits
        runs = []; cur = [path[0]]
        for k, a in enumerate(path[1:], 1):
            if a[0] != cur[-1][0]:
                runs.append(cur); p = s.xy(a[1], a[2]); s._via(net, p, vias_per)
                if vias_per > 1: s._second_via(net, w, path, k)
                cur = [a]
            else: cur.append(a)
        runs.append(cur)
        for run in runs:
            if len(run) < 2: continue
            pts = [run[0]]
            for k in range(1, len(run) - 1):
                d0 = (run[k][1] - pts[-1][1], run[k][2] - pts[-1][2]); d1 = (run[k + 1][1] - run[k][1], run[k + 1][2] - run[k][2])
                n0 = max(abs(d0[0]), abs(d0[1])) or 1
                if (d0[0] // n0 if d0[0] else 0, d0[1] // n0 if d0[1] else 0) != (np.sign(d1[0]), np.sign(d1[1])): pts.append(run[k])
            pts.append(run[-1]); l = run[0][0]
            for a, b in zip(pts, pts[1:]):
                p0, p1 = s.xy(a[1], a[2]), s.xy(b[1], b[2])
                if p0 == p1: continue
                for q0, q1, ww in s._split_necks(p0, p1, w, l):
                    s.new_tracks.append((net, LAYERS[l], q0, q1, ww)); s.items.append((net, l, LineString([q0, q1]).buffer(ww / 2), 'trk'))
    def _split_necks(s, p0, p1, w, l):
        nk = getattr(s, '_necks', ())
        if l != 0 or not nk: return [(p0, p1, w)]
        n = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 0.05))
        pts = [(p0[0] + (p1[0] - p0[0]) * k / n, p0[1] + (p1[1] - p0[1]) * k / n) for k in range(n + 1)]
        def wid(q):
            ws = [nw for g, nw in nk if g.buffer(0.01).contains(Point(q))]
            return min(ws) if ws else w
        out = []; a = pts[0]; wa = wid(a)
        for q in pts[1:]:
            wq = wid(q)
            if wq != wa: out.append((a, q, min(wa, wq))); a, wa = q, wq
        out.append((a, pts[-1], wa)) if a != pts[-1] else None
        return [o for o in out if o[0] != o[1]]
    def _clear_line(s, layer, p0, p1):
        blk = s._blk.get(layer)
        if blk is None: return False
        n = max(2, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / (RES / 2)))
        for k in range(n + 1):
            x = p0[0] + (p1[0] - p0[0]) * k / n; y = p0[1] + (p1[1] - p0[1]) * k / n
            i, j = s.cell(x, y)
            if not (0 <= i < s.c.ny and 0 <= j < s.c.nx) or blk[i, j]: return False
        return True
    def _second_via(s, net, w, path, k, gap=0.95):
        """A second via beside the drop at path[k]: along the new layer's run (an old-layer stub joins it) or back
        along the old layer's run (a new-layer stub joins it), wherever both the via and the stub stay clear."""
        a = path[k]; la, lb = path[k - 1][0], a[0]; p = s.xy(a[1], a[2])
        def unit(q):
            dx, dy = q[0] - p[0], q[1] - p[1]; d = math.hypot(dx, dy); return (dx / d, dy / d) if d else None
        cands = []
        for idx, stub_layer in ((min(k + 6, len(path) - 1), la), (max(k - 7, 0), lb)):
            u = unit(s.xy(path[idx][1], path[idx][2]))
            if u: cands.append(((p[0] + u[0] * gap, p[1] + u[1] * gap), stub_layer))
        for d in range(8):                                       # any direction, as a last resort
            th = d * math.pi / 4; cands.append(((p[0] + math.cos(th) * gap, p[1] + math.sin(th) * gap), None))
        for q, stub in cands:
            i, j = s.cell(*q)
            if not (0 <= i < s.c.ny and 0 <= j < s.c.nx) or s._vb is None or s._vb[i, j]: continue
            stubs = [stub] if stub is not None else [la, lb]
            if all(s._clear_line(l, p, q) for l in stubs):
                s._via(net, q)
                for l in stubs: s.add_track(net, LAYERS[l], p, q, w)
                return True
        s.single_vias = getattr(s, 'single_vias', []) + [(net, p)]
        return False
    def _via(s, net, p, n=1, d=0.6, drill=0.3):
        s.new_vias.append((net, p, d, drill)); s.items.append((net, None, Point(p).buffer(d / 2, 12), 'via'))
    def add_track(s, net, layer, p0, p1, w):
        s.new_tracks.append((net, layer, p0, p1, w)); s.items.append((net, LAYERS.index(layer), LineString([p0, p1]).buffer(w / 2), 'trk'))
    def add_via(s, net, p, d=0.6, drill=0.3): s._via(net, p, 1, d, drill)
    def write(s, out, tag):
        t = s.s; k = t.rstrip().rfind(')'); items = []
        for i, (n, lay, p0, p1, w) in enumerate(s.new_tracks):
            u = uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}/t/{i}/{n}/{p0}/{p1}')
            items.append(f'\t(segment\n\t\t(start {fmt(p0[0] + OX)} {fmt(p0[1] + OY)})\n\t\t(end {fmt(p1[0] + OX)} {fmt(p1[1] + OY)})\n\t\t(width {fmt(w)})\n\t\t(layer "{lay}")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
        for i, (n, p, d, dr) in enumerate(s.new_vias):
            u = uuid.uuid5(uuid.NAMESPACE_URL, f'{tag}/v/{i}/{n}/{p}')
            items.append(f'\t(via\n\t\t(at {fmt(p[0] + OX)} {fmt(p[1] + OY)})\n\t\t(size {fmt(d)})\n\t\t(drill {fmt(dr)})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
        open(out, 'w').write(t[:k] + ('\n'.join(items) + '\n' if items else '') + t[k:])
    def pad(s, ref, name):
        p = s.P[ref]; q = [pd for pd in pads_at(p, p.x, p.y, p.rot) if pd['name'] == name][0]
        return q['g'], ([0] if q['typ'] != 'thru_hole' else [0, 1, 2])
