#!/usr/bin/env python3
"""Clearance of chosen copper to every other net's copper, layer by layer (tracks, arcs, vias, pads; not zones,
which KiCad refills). Not a DRC: a quick check of a local edit before KiCad's own DRC.

Usage, from hardware/burrito:
  python3 tools/pcb/check_clearance_local.py REF[,REF...] NET[,NET...] x0 y0 x1 y1 [min_mm] [hole_mm]
Checks every pad of the named footprints, and every track or via of the named nets inside the box, against all
copper of other nets. Prints the closest approaches and exits 1 if any edge gap is under min_mm (default 0.2) or
any track or via edge comes within hole_mm (default 0.28) of another net's plated hole.
"""
import math, sys
sys.path.insert(0, 'tools/capture')
from sexpr import parse, children, first

CU = ['F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu']


def layers_of(tokens):
    out = set()
    for t in tokens:
        if t == '*.Cu':
            out |= set(CU)
        elif t in CU:
            out.add(t)
    return out


def rot(x, y, deg):
    a = math.radians(-deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def pseg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def inter(a, b, c, d):
    d1, d2, d3, d4 = cross(c, d, a), cross(c, d, b), cross(a, b, c), cross(a, b, d)
    return d1 * d2 < 0 and d3 * d4 < 0


def segseg(a, b, c, d):
    if inter(a, b, c, d):
        return 0.0
    return min(pseg(a, c, d), pseg(b, c, d), pseg(c, a, b), pseg(d, a, b))


def inside(p, poly):
    s = [cross(poly[i], poly[(i + 1) % len(poly)], p) for i in range(len(poly))]
    return all(v >= 0 for v in s) or all(v <= 0 for v in s)


class Shape:
    """A capsule (segment a-b, radius r) or a convex polygon grown by r."""
    def __init__(self, a=None, b=None, r=0.0, poly=None):
        self.a, self.b, self.r, self.poly = a, b, r, poly


def dist(s, t):
    if s.poly is None and t.poly is None:
        return segseg(s.a, s.b, t.a, t.b) - s.r - t.r
    if s.poly is not None and t.poly is not None:
        d = min(segseg(s.poly[i], s.poly[(i + 1) % len(s.poly)], t.poly[j], t.poly[(j + 1) % len(t.poly)])
                for i in range(len(s.poly)) for j in range(len(t.poly)))
        if inside(s.poly[0], t.poly) or inside(t.poly[0], s.poly):
            d = 0
        return d - s.r - t.r
    if s.poly is None:
        s, t = t, s
    # s polygon, t capsule
    if inside(t.a, s.poly) or inside(t.b, s.poly):
        return -t.r - s.r
    d = min(segseg(s.poly[i], s.poly[(i + 1) % len(s.poly)], t.a, t.b) for i in range(len(s.poly)))
    return d - t.r - s.r


def load(board):
    t = parse(open(board).read())
    objs = []   # (kind, owner, net, layers, shape, hole) hole = (centre, radius) or None
    for s in children(t, 'segment'):
        st, en = first(s, 'start'), first(s, 'end')
        a, b = (float(st[1]), float(st[2])), (float(en[1]), float(en[2]))
        objs.append(('track', '', first(s, 'net')[-1], {first(s, 'layer')[1]}, Shape(a, b, float(first(s, 'width')[1]) / 2), None))
    for s in children(t, 'arc'):
        pts = [first(s, k) for k in ('start', 'mid', 'end')]
        pts = [(float(p[1]), float(p[2])) for p in pts]
        for a, b in zip(pts, pts[1:]):
            objs.append(('arc', '', first(s, 'net')[-1], {first(s, 'layer')[1]}, Shape(a, b, float(first(s, 'width')[1]) / 2), None))
    for v in children(t, 'via'):
        at = first(v, 'at'); c = (float(at[1]), float(at[2]))
        objs.append(('via', '', first(v, 'net')[-1], set(CU), Shape(c, c, float(first(v, 'size')[1]) / 2),
                     (c, float(first(v, 'drill')[1]) / 2)))
    for fp in children(t, 'footprint'):
        ref = next((p[2] for p in children(fp, 'property') if p[1] == 'Reference'), '')
        at = first(fp, 'at'); fx, fy = float(at[1]), float(at[2]); fr = float(at[3]) if len(at) > 3 else 0.0
        for pad in children(fp, 'pad'):
            pat = first(pad, 'at'); px, py = float(pat[1]), float(pat[2]); pr = float(pat[3]) if len(pat) > 3 else fr
            sz = first(pad, 'size'); w, h = float(sz[1]), float(sz[2])
            dx, dy = rot(px, py, fr); c = (fx + dx, fy + dy)
            shape = pad[3]
            net = first(pad, 'net'); net = net[-1] if net else ''
            lays = layers_of(first(pad, 'layers')[1:])
            if not lays:
                continue
            if shape == 'circle':
                sh = Shape(c, c, w / 2)
            elif shape == 'oval':
                if w >= h:
                    e = rot((w - h) / 2, 0, pr)
                    sh = Shape((c[0] - e[0], c[1] - e[1]), (c[0] + e[0], c[1] + e[1]), h / 2)
                else:
                    e = rot(0, (h - w) / 2, pr)
                    sh = Shape((c[0] - e[0], c[1] - e[1]), (c[0] + e[0], c[1] + e[1]), w / 2)
            else:   # rect, roundrect, trapezoid, custom: the bounding rectangle
                corners = [rot(sx * w / 2, sy * h / 2, pr) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                sh = Shape(poly=[(c[0] + x, c[1] + y) for x, y in corners])
            drill = first(pad, 'drill')
            hole = None
            if drill and pad[2] == 'thru_hole':
                vals = [float(x) for x in drill[1:] if not isinstance(x, list) and x not in ('oval',)]
                hole = (c, min(vals) / 2)
            objs.append(('pad', '%s.%s' % (ref, pad[1]), net, lays, sh, hole))
    return objs


def main():
    refs = set(sys.argv[1].split(','))
    nets = set(sys.argv[2].split(','))
    x0, y0, x1, y1 = map(float, sys.argv[3:7])
    lim = float(sys.argv[7]) if len(sys.argv) > 7 else 0.2
    hlim = float(sys.argv[8]) if len(sys.argv) > 8 else 0.28
    objs = load('Burrito.kicad_pcb')
    def inbox(sh):
        pts = sh.poly or [sh.a, sh.b]
        return any(x0 <= x <= x1 and y0 <= y <= y1 for x, y in pts)
    mine = [o for o in objs if (o[0] == 'pad' and o[1].split('.')[0] in refs) or
            (o[0] in ('track', 'arc', 'via') and o[2] in nets and inbox(o[4]))]
    worst, bad = [], 0
    for m in mine:
        best = None
        for o in objs:
            if o is m or o[2] == m[2] and o[2] != '':
                continue
            if m[0] == 'pad' and o[0] == 'pad' and o[1] == m[1]:
                continue
            common = m[3] & o[3]
            if common:
                d = dist(m[4], o[4])
                if best is None or d < best[0]:
                    best = (d, o, sorted(common)[0], 'copper')
            for hole_owner, other in ((o, m), (m, o)):
                if hole_owner[5] and other[0] in ('track', 'arc', 'via'):
                    c, r = hole_owner[5]
                    dh = dist(Shape(c, c, r), other[4])
                    if dh < hlim and (best is None or dh - hlim < best[0] - lim):
                        best = (dh, hole_owner, 'hole', 'hole')
        if best is None:
            continue
        kind = best[3]
        need = hlim if kind == 'hole' else lim
        flag = best[0] < need - 1e-6
        bad += flag
        worst.append((best[0] - need, m, best))
    worst.sort(key=lambda w: w[0])
    for margin, m, (d, o, layer, kind) in worst[:25]:
        print('%s %-5s %-22s %-18s -> %-5s %-16s %-14s %s gap %.3f (need %.2f)' % (
            'FAIL' if margin < -1e-6 else 'ok  ', m[0], m[1] or '', m[2], o[0], o[1] or '', o[2], layer, d,
            hlim if kind == 'hole' else lim))
    print('%d objects checked, %d under the limit' % (len(mine), bad))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
