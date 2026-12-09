#!/usr/bin/env python3
"""add_pin1_marks.py [--apply] [--render OUT.png] : add front-silk pin-1 / cathode marks that sit outside each
part's body, so they stay visible in JLC's placement preview with the part drawn on top (Seán, 9 Dec: "i just want
silkscreen indicators so no ambiguity").

Targets: U3701, U3604 and every diode (D*). Two-pad parts get a filled bar beyond the cathode pad (pad 1); if
there is no room there, they get a filled triangle pointing at pad 1, as the multi-pin parts do. Each mark keeps
0.2 mm from every pad (board silk clearance 0.15 mm + 0.05 mm), stays outside its own body and pads, keeps off other
parts' silk, text and courtyards (or, failing that, their bodies), and stays 0.3 mm inside the board. A triangle
must sit within about 0.9 mm of pad 1's edge (two-pad parts) or 1.25 mm of the pin-1 body corner (ICs), else the part is reported
and left alone, as is one whose mark would have another part's pads between it and its target. Parts that already carry a filled mark outside their body are left as they are. Existing silk stays.

Run from hardware/burrito. Without --apply it only reports (and renders); --board PATH reads another copy;
--redo REF,... removes those parts' marks first and plans them again. Marks are written into the footprints in
local coordinates, with uuid5 ids, so a second run finds them and changes nothing."""
import math, sys, uuid
sys.path.insert(0, 'tools/capture')
from sexpr import parse, children, first
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from shapely import affinity

B = sys.argv[sys.argv.index('--board') + 1] if '--board' in sys.argv else 'Burrito.kicad_pcb'
PAD_CLR, SILK_CLR, EDGE_CLR, BODY_CLR = 0.2, 0.2, 0.3, 0.15   # silk: board rule 0.15 mm + 0.05 mm
NS = uuid.UUID('6f1c2e1e-9d0b-4b55-9a51-0d1a5b1f9e01')
APPLY = '--apply' in sys.argv
OUT = sys.argv[sys.argv.index('--render') + 1] if '--render' in sys.argv else None

s = open(B).read()
REDO = sys.argv[sys.argv.index('--redo') + 1].split(',') if '--redo' in sys.argv else []
for r in REDO:                                   # take the named parts' marks out, to plan them again
    u = str(uuid.uuid5(uuid.UUID('6f1c2e1e-9d0b-4b55-9a51-0d1a5b1f9e01'), 'pin1mark:' + r))
    k = s.find('(uuid "' + u + '")')
    if k < 0:
        continue
    a = s.rfind('\n\t\t(fp_poly', 0, k)
    b = s.find('\n\t\t)', k) + 4
    s = s[:a] + s[b:]
t = parse(s)


def rot(x, y, a):                       # KiCad: positive angle turns anticlockwise on screen (y down)
    r = math.radians(a)
    return x * math.cos(r) + y * math.sin(r), -x * math.sin(r) + y * math.cos(r)


def num(v):
    return float(v)


def layer_of(n):
    l = first(n, 'layer')
    return l[1] if l else None


def pts_of(g):
    """points of a graphic item (local or board coords)"""
    k = g[0]
    if k.endswith('poly'):
        return [(num(p[1]), num(p[2])) for p in children(first(g, 'pts'), 'xy')]
    if k.endswith('line') or k.endswith('rect'):
        a, b = first(g, 'start'), first(g, 'end')
        return [(num(a[1]), num(a[2])), (num(b[1]), num(b[2]))]
    if k.endswith('circle'):
        c, e = first(g, 'center'), first(g, 'end')
        return [(num(c[1]), num(c[2])), (num(e[1]), num(e[2]))]
    if k.endswith('arc'):
        return [(num(first(g, w)[1]), num(first(g, w)[2])) for w in ('start', 'mid', 'end')]
    return []


def geom_of(g, tf):
    """shapely shape of a silk/courtyard graphic, transformed by tf"""
    k = g[0]
    w = num(first(first(g, 'stroke') or ['stroke', ['width', '0.1']], 'width')[1]) if first(g, 'stroke') else 0.1
    p = [tf(*q) for q in pts_of(g)]
    fill = first(g, 'fill')
    filled = bool(fill) and fill[1] in ('yes', 'solid')
    if k.endswith('poly'):
        return Polygon(p).buffer(w / 2) if filled else LineString(p + [p[0]]).buffer(w / 2)
    if k.endswith('rect'):
        (x1, y1), (x2, y2) = p
        r = box(min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))
        return r.buffer(w / 2) if filled else r.exterior.buffer(w / 2)
    if k.endswith('circle'):
        c, e = p
        rr = math.dist(c, e)
        return Point(c).buffer(rr + w / 2) if filled else Point(c).buffer(rr).exterior.buffer(w / 2)
    return LineString(p).buffer(w / 2)


def text_geom(n, tf, frot):
    at = first(n, 'at')
    eff = first(n, 'effects') or []
    font = first(eff, 'font') or []
    sz = first(font, 'size') or ['size', '1', '1']
    h, w = num(sz[1]), num(sz[2])
    txt = n[2] if n[0] == 'property' else n[2]
    L = max(1, max(len(x) for x in str(txt).split('\n'))) * w * 0.9
    cx, cy = tf(num(at[1]), num(at[2]))
    a = num(at[3]) if len(at) > 3 else 0
    just = [x for x in (first(eff, 'justify') or [])[1:]]
    x0 = cx if 'left' in just else cx - L if 'right' in just else cx - L / 2
    lines = str(txt).count('\n') + 1
    y0 = cy if 'top' in just else cy - h * 0.6 * lines if 'bottom' in just else cy - h * 0.6
    return affinity.rotate(box(x0, y0, x0 + L, y0 + h * 1.2 * lines), -a, origin=(cx, cy))


def hidden(n):
    if any(x == 'hide' for x in n if not isinstance(x, list)):
        return True
    h = first(n, 'hide')
    if h and (len(h) == 1 or h[1] == 'yes'):
        return True
    eff = first(n, 'effects')
    return bool(eff) and (any(x == 'hide' for x in eff if not isinstance(x, list)) or
                          (first(eff, 'hide') and first(eff, 'hide')[-1] == 'yes'))


# ---- board model -------------------------------------------------------------------------------------------
fps = []
for fp in children(t, 'footprint'):
    ref = next((p[2] for p in children(fp, 'property') if p[1] == 'Reference'), '')
    at = first(fp, 'at')
    fx, fy, fr = num(at[1]), num(at[2]), num(at[3]) if len(at) > 3 else 0.0

    def tf(x, y, fx=fx, fy=fy, fr=fr):
        dx, dy = rot(x, y, fr)
        return fx + dx, fy + dy
    pads = []
    for pad in children(fp, 'pad'):
        pa = first(pad, 'at'); sz = first(pad, 'size')
        lx, ly = num(pa[1]), num(pa[2]); pa_ang = num(pa[3]) if len(pa) > 3 else 0.0
        w, h = num(sz[1]), num(sz[2])
        layers = first(pad, 'layers')[1:]
        if not any(l in ('F.Cu', '*.Cu') for l in layers):
            continue
        cx, cy = tf(lx, ly)
        shp = pad[3]
        if shp == 'circle':
            g = Point(cx, cy).buffer(w / 2)
        elif shp == 'oval':
            d = (max(w, h) - min(w, h)) / 2
            g = LineString([(-d, 0), (d, 0)] if w >= h else [(0, -d), (0, d)]).buffer(min(w, h) / 2)
            g = affinity.translate(affinity.rotate(g, -pa_ang, origin=(0, 0)), cx, cy)
        else:
            g = affinity.translate(affinity.rotate(box(-w / 2, -h / 2, w / 2, h / 2), -pa_ang, origin=(0, 0)), cx, cy)
        pads.append({'num': pad[1], 'geom': g, 'local': (lx, ly), 'lang': pa_ang - fr, 'size': (w, h)})
    silk, crt, fab, texts, marks = [], [], [], [], []
    for g in fp:
        if not isinstance(g, list) or not g or not str(g[0]).startswith('fp_'):
            continue
        L = layer_of(g)
        if g[0] == 'fp_text':
            if L == 'F.SilkS' and not hidden(g):
                texts.append(text_geom(g, tf, fr))
            continue
        if L == 'F.SilkS':
            silk.append(geom_of(g, tf))
            if g[0] == 'fp_poly' and first(g, 'fill') and first(g, 'fill')[1] in ('yes', 'solid'):
                marks.append(silk[-1])
        elif L == 'F.CrtYd':
            crt.extend(tf(*q) for q in pts_of(g))
        elif L == 'F.Fab':
            fab.extend(pts_of(g))
    for p in children(fp, 'property'):
        if layer_of(p) == 'F.SilkS' and not hidden(p) and p[2]:
            texts.append(text_geom(p, tf, fr))
    fps.append({'ref': ref, 'node': fp, 'at': (fx, fy, fr), 'tf': tf, 'pads': pads, 'silk': silk, 'texts': texts,
                'marks': marks,
                'crt': Polygon(crt).convex_hull if len(crt) >= 3 else None,
                'fab': Polygon([tf(min(p[0] for p in fab), min(p[1] for p in fab)), tf(max(p[0] for p in fab), min(p[1] for p in fab)),
                                tf(max(p[0] for p in fab), max(p[1] for p in fab)), tf(min(p[0] for p in fab), max(p[1] for p in fab))])
                if len(fab) >= 3 else None})   # body = the Fab outline's bounding box, chamfers squared off

board_silk = [geom_of(g, lambda x, y: (x, y)) for g in t if isinstance(g, list) and g and str(g[0]).startswith('gr_')
              and g[0] != 'gr_text' and layer_of(g) == 'F.SilkS']
board_text = [text_geom(g, lambda x, y: (x, y), 0) for g in children(t, 'gr_text') if layer_of(g) == 'F.SilkS' and not hidden(g)]
edge = [q for g in t if isinstance(g, list) and g and str(g[0]).startswith('gr_') and layer_of(g) == 'Edge.Cuts'
        for q in pts_of(g)]
xs, ys = [p[0] for p in edge], [p[1] for p in edge]
inside = box(min(xs), min(ys), max(xs), max(ys)).buffer(-EDGE_CLR)

from shapely.strtree import STRtree
pad_items = [(f, pp['geom']) for f in fps for pp in f['pads']]
pad_tree = STRtree([g for _, g in pad_items])
silk_items = [(f, g, 0) for f in fps for g in f['silk']] + [(f, g, 1) for f in fps for g in f['texts']] + [(None, g, 1) for g in board_silk + board_text]
silk_tree = STRtree([g for _, g, _ in silk_items])
crt_items = [(f, f['crt']) for f in fps if f['crt'] is not None]
crt_tree = STRtree([g for _, g in crt_items])
fab_items = [(f, f['fab']) for f in fps if f['fab'] is not None]
fab_tree = STRtree([g for _, g in fab_items])


def tri(cx, cy, dx, dy, s):
    """filled triangle of base s, centred at (cx,cy), tip pointing along (dx,dy) (unit)"""
    px, py = -dy, dx
    tip = (cx + dx * s * 0.5, cy + dy * s * 0.5)
    b1 = (cx - dx * s * 0.4 + px * s * 0.5, cy - dy * s * 0.4 + py * s * 0.5)
    b2 = (cx - dx * s * 0.4 - px * s * 0.5, cy - dy * s * 0.4 - py * s * 0.5)
    return [tip, b1, b2]


def own_env(f):
    if 'env' not in f:
        f['env'] = unary_union([p['geom'] for p in f['pads']] + ([f['fab']] if f['fab'] is not None else []))
        f['env_b'] = f['env'].buffer(BODY_CLR)
    return f['env']


def check(f, shape_abs, strict=True):
    """list of reasons this mark is not allowed (empty if fine)"""
    why = []
    if not inside.contains(shape_abs):
        why.append('edge')
    own_env(f)
    if f['env_b'].intersects(shape_abs):
        why.append('own body')
    for i in pad_tree.query(shape_abs, predicate='dwithin', distance=PAD_CLR):
        why.append('pad ' + pad_items[i][0]['ref'])
    for i in silk_tree.query(shape_abs, predicate='dwithin', distance=SILK_CLR):
        o, _, is_text = silk_items[i]
        if o is not f or is_text:             # KiCad checks a part's own text against its silk too
            why.append('silk ' + (o['ref'] if o else 'board'))
    items, tree = (crt_items, crt_tree) if strict else (fab_items, fab_tree)
    for i in tree.query(shape_abs, predicate='intersects'):
        if items[i][0] is not f:
            why.append(('courtyard ' if strict else 'body ') + items[i][0]['ref'])
    return why


def has_outside_mark(f):
    env = own_env(f)
    return any(not m.intersects(env.buffer(0.05)) for m in f['marks'])


def local_env(f):
    """own pads and body in footprint coordinates"""
    fx, fy, fr = f['at']
    return affinity.rotate(affinity.translate(own_env(f), -fx, -fy), fr, origin=(0, 0))


def plan(f):
    tfm = f['tf']
    numbered = [p for p in f['pads'] if p['num']]
    p1 = next(p for p in numbered if p['num'] == '1')
    lp1 = p1['local']
    if len({p['num'] for p in numbered}) == 2:       # two-terminal: cathode bar beyond pad 1
        p2 = next(p for p in numbered if p['num'] == '2')
        ux, uy = lp1[0] - p2['local'][0], lp1[1] - p2['local'][1]
        n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
        vx, vy = -uy, ux
        w, h = p1['size']
        corners = [rot(sx * w / 2, sy * h / 2, p1['lang']) for sx in (-1, 1) for sy in (-1, 1)]
        along = max(cx * ux + cy * uy for cx, cy in corners)
        span = max(abs(cx * vx + cy * vy) for cx, cy in corners)
        for strict in (True, False):
            for gap in (0.2, 0.25, 0.3, 0.4):
                for bw in (0.3, 0.25):
                    a0 = along + gap
                    q = [(lp1[0] + ux * aa + vx * bb, lp1[1] + uy * aa + vy * bb)
                         for aa, bb in ((a0, -span), (a0 + bw, -span), (a0 + bw, span), (a0, span))]
                    shp = Polygon([tfm(*pp) for pp in q])
                    if not check(f, shp, strict):
                        return 'bar', q, shp, strict
        # no room for a bar: a triangle beside pad 1, nearer it than pad 2
        target = lp1
        ok = lambda c: math.dist(c, lp1) < 0.75 * math.dist(c, p2['local'])
        sizes = (0.5, 0.45)
        reach = 0.9 + max(p1['size']) / 2              # from pad 1's centre: about 0.9 mm past its edge
    else:                                             # IC: triangle at the pin-1 corner of the body
        x0, y0, x1, y1 = local_env(f).bounds
        cs = [(x, y) for x in (x0, x1) for y in (y0, y1)]
        target = min(cs, key=lambda c: math.dist(c, lp1))
        ok = lambda c: min(cs, key=lambda k: math.dist(k, c)) == target
        big = max(x1 - x0, y1 - y0) > 6
        sizes = (0.8, 0.6, 0.5) if big else (0.5, 0.45)
        reach = 1.25                                  # further out, a mark reads as a neighbour's
    for strict in (True, False):
        for size in sizes:
            best = None
            for ix in range(-50, 51):
                for iy in range(-50, 51):
                    cx, cy = target[0] + ix * 0.05, target[1] + iy * 0.05
                    d = math.dist((cx, cy), target)
                    if d < 0.2 or d > reach or not ok((cx, cy)) or (best and d >= best[0]):
                        continue
                    dx, dy = target[0] - cx, target[1] - cy
                    n = math.hypot(dx, dy) or 1
                    q = tri(cx, cy, dx / n, dy / n, size)
                    shp = Polygon([tfm(*pp) for pp in q])
                    if check(f, shp, strict):
                        continue
                    sight = LineString([tfm(*q[0]), tfm(*target)])   # nothing of another part between mark and target
                    if any(pad_items[i][0] is not f for i in pad_tree.query(sight, predicate='dwithin', distance=0.05)):
                        continue
                    best = (d, q, shp)
            if best:
                return 'triangle', best[1], best[2], strict
    return None, None, None, None


targets = [f for f in fps if f['ref'] in ('U3701', 'U3604') or (f['ref'][:1] == 'D' and f['ref'][1:].isdigit())]
targets.sort(key=lambda f: (f['ref'][0], int(f['ref'][1:])))
results = []
for f in targets:
    uid = str(uuid.uuid5(NS, 'pin1mark:' + f['ref']))
    if uid in s:
        print(f['ref'], 'already marked'); results.append((f, None, None, None, None)); continue
    if has_outside_mark(f):
        print(f"{f['ref']:6} kept      already has a pin-1 mark outside its body"); results.append((f, None, None, None, None)); continue
    kind, q, shp, strict = plan(f)
    print(f"{f['ref']:6} {kind or 'NONE':9} {'clear of courtyards' if strict else 'inside a neighbour courtyard, off its body' if kind else ''}")
    results.append((f, kind, q, shp, uid))

if OUT:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    n = len(results); cols = 5; rows = math.ceil(n / cols)
    fig, axs = plt.subplots(rows, cols, figsize=(cols * 3.2, rows * 3.4))
    for ax, (f, kind, q, shp, uid) in zip(axs.flat, results):
        fx, fy, fr = f['at']
        env = unary_union([p['geom'] for p in f['pads']] + ([f['fab']] if f['fab'] is not None else []))
        x0, y0, x1, y1 = env.bounds
        m = 2.2
        win = box(x0 - m, y0 - m, x1 + m, y1 + m)
        ax.set_facecolor('#1d5c2e')
        for o in fps:
            for p in o['pads']:
                if p['geom'].intersects(win):
                    xx, yy = p['geom'].exterior.xy; ax.fill(xx, yy, color='#c8a24a', lw=0)
            for g in o['silk'] + o['texts']:
                if g.intersects(win):
                    for gg in getattr(g, 'geoms', [g]):
                        xx, yy = gg.exterior.xy; ax.fill(xx, yy, color='white', lw=0)
            if o is not f and o['crt'] is not None and o['crt'].intersects(win):
                xx, yy = o['crt'].exterior.xy; ax.plot(xx, yy, color='#7fb08a', lw=0.5, ls=':')
        if f['fab'] is not None:
            xx, yy = f['fab'].exterior.xy; ax.plot(xx, yy, color='#9ad0ff', lw=0.6, ls='--')
        if shp is not None:
            xx, yy = shp.exterior.xy; ax.fill(xx, yy, color='#ff3b30', lw=0)
        p1 = next(p for p in f['pads'] if p['num'] == '1')
        c = p1['geom'].centroid
        ax.annotate('1', (c.x, c.y), color='black', fontsize=7, ha='center', va='center', weight='bold')
        ax.set_xlim(x0 - m, x1 + m); ax.set_ylim(y1 + m, y0 - m); ax.set_aspect('equal')
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{f['ref']}  rot {fr:g}°  ({kind or ('no room' if uid else 'has one')})", fontsize=9)
    for ax in list(axs.flat)[n:]:
        ax.axis('off')
    fig.suptitle('Burrito front silk: new pin-1 / cathode marks in red (top view, board as in the Gerbers). '
                 'Gold = pads, white = existing silk (blocks = text areas), blue dashes = part body, dotted = neighbours\' courtyards',
                 fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(OUT, dpi=170)
    print('rendered', OUT)

if APPLY:
    out = s
    for f, kind, q, shp, uid in results:
        if not kind:
            continue
        pts = ' '.join(f'(xy {x:.4f} {y:.4f})' for x, y in q)
        block = ('\t\t(fp_poly\n\t\t\t(pts\n\t\t\t\t' + pts + '\n\t\t\t)\n\t\t\t(stroke\n\t\t\t\t(width 0.1)\n'
                 '\t\t\t\t(type solid)\n\t\t\t)\n\t\t\t(fill yes)\n\t\t\t(layer "F.SilkS")\n\t\t\t(uuid "' + uid + '")\n\t\t)\n')
        i = out.find('(property "Reference" "' + f['ref'] + '"')
        st = out.rfind('\n\t(footprint ', 0, i)
        en = out.find('\n\t(footprint ', i)
        en = len(out) if en < 0 else en
        j = out.find('\n\t\t(pad ', st, en)
        assert st >= 0 and j > 0, f['ref']
        out = out[:j + 1] + block + out[j + 1:]
    open(B, 'w').write(out)
    print('written', B)

if '--list' in sys.argv:
    for f, kind, q, shp, uid in results:
        if kind:
            c = shp.centroid
            print(f"{f['ref']:6} {kind:8} centre ({c.x:.2f}, {c.y:.2f}) mm  size {shp.bounds[2]-shp.bounds[0]:.2f} x {shp.bounds[3]-shp.bounds[1]:.2f}")
