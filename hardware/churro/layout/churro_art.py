"""The churro on Churro's back (15 Dec 2026): an original drawing, made here from code for layout/art_back.py.

A ridged, sugared churro as a rocket, its nose dipped in chocolate, squinting with a grin, two fins and a flame,
Burrito's burrito rocket's cousin (tools/layout/engine/art.py). Drawn about (0, 0), nose to +u; s = 1 is about
49 x 15 mm. Positions scale with s, line widths do not (0.15 mm and up, D-4Dec.10). Its own pieces either touch (one
mark) or keep SILK apart, the board's silk to silk clearance: the outline, chocolate, fins, flame and face are laid
first; the ridges stop SILK short of the chocolate and the face; a sugar dot, flame dot, speed line or sparkle that
would come closer than SILK to what is already drawn is left out. With pen=None it returns only its outline (grown
0.6 mm), for fitting."""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box as sbox
from shapely.ops import unary_union

from engine import art as A

SILK = 0.15


def churro(pen, cu, cv, s=1.0, tilt=0.0):
    T = lambda g: affinity.translate(affinity.rotate(affinity.scale(g, s, s, origin=(0, 0)), tilt, origin=(0, 0)), cu, cv)
    r = 3.0
    body = unary_union([A.capsule(0.0, 0.0, 22.0, r).difference(sbox(-20, -5, -11.0, 5)), sbox(-14.0, -r, -11.0, r)])
    fins = [Polygon([(-13.4, -3.0), (-9.4, -3.0), (-14.2, -6.6), (-16.6, -6.6)]),
            Polygon([(-13.4, 3.0), (-9.4, 3.0), (-14.2, 6.6), (-16.6, 6.6)])]
    tongues = [A.tongue((-14.0, 0.0), (-30.0, 0.0), 3.4), A.tongue((-14.0, -1.7), (-25.5, -4.8), 1.8),
               A.tongue((-14.0, 1.7), (-25.5, 4.8), 1.8)]
    core = A.tongue((-14.0, 0.0), (-24.0, 0.0), 1.6).difference(body)
    speed = [(-5.6, -31.5, -26.5), (5.6, -31.5, -26.5), (-7.8, -27.5, -22.5), (7.8, -27.5, -22.5)]
    sparkles = [(15.6, -3.6, 0.9), (17.0, 0.6, 0.7), (15.2, 4.0, 0.8)]
    outline = T(unary_union([body] + fins + tongues + [sbox(-31.8, -8.0, -21.2, 8.0),
                             unary_union([Point(x, y).buffer(z) for x, y, z in sparkles])]).buffer(0.6))
    if pen is None:
        return outline
    out, ink = [], []                                  # what to draw: ('poly', g) | ('line', pts, w) | ('dot', u, v, d)

    def lay(kind, *a):
        out.append((kind,) + a)
        ink.append(a[0] if kind == 'poly' else LineString(a[0]).buffer(a[1] / 2) if kind == 'line'
                   else Point(a[0], a[1]).buffer(a[2] / 2))

    def wline(g, w, min_len=0.3):
        for part in getattr(g, 'geoms', [g]):
            if part.geom_type in ('LineString', 'LinearRing') and part.length >= min_len:
                lay('line', list(part.coords), w)
            elif hasattr(part, 'geoms'):
                wline(part, w, min_len)

    def clear(g):
        return g.distance(unary_union(ink)) >= SILK + 1e-3

    # the chocolate on the nose, two drips running back, and a shine
    ys = np.linspace(-r - 0.2, r + 0.2, 61)
    edge = [(7.0 - 2.2 * math.exp(-((y + 1.1) / 0.42) ** 2) - 3.0 * math.exp(-((y - 1.3) / 0.5) ** 2), y) for y in ys]
    choc = T(body.intersection(Polygon(edge + [(20.0, r + 0.2), (20.0, -r - 0.2)])))
    shine = T(LineString([(11.6 + 2.4 * math.cos(math.radians(a)), 0.6 + 2.4 * math.sin(math.radians(a)))
                          for a in range(205, 252, 5)])).buffer(0.16)
    lay('poly', choc.difference(shine))
    wline(T(body.exterior), 0.26)
    wline(T(LineString([(-11.0, -r), (-11.0, r)])), 0.2)       # the cut end
    for f in fins:
        lay('poly', T(f))
    for t in tongues:                                  # the flame: three tongues from the nozzle, a solid core
        g = T(t.difference(body))
        wline(g.exterior if g.geom_type == 'Polygon' else g.convex_hull.exterior, 0.2)
    lay('poly', T(core))
    # the face, on the sugar behind the chocolate: squinting eyes and a grin, upright when the churro stands up
    fc = T(Point(1.3, 0.0))
    up = abs(tilt) >= 45
    k = max(s, 0.5)                                    # the face stays readable on a small churro
    F = lambda g: affinity.translate(affinity.rotate(affinity.scale(g, k, k, origin=(0, 0)), 0.0 if up else tilt,
                                                     origin=(0, 0)), fc.x, fc.y)
    face = []
    for e in (-1.05, 1.05):
        g = F(LineString([(e - 0.6, -0.45), (e, -1.15), (e + 0.6, -0.45)]))
        lay('line', list(g.coords), 0.24)
        face.append(g.buffer(0.12))
    arc = [(1.3 * math.cos(math.radians(a)), 0.25 + 1.1 * math.sin(math.radians(a))) for a in range(12, 172, 8)]
    g = F(Polygon(arc + [arc[0]]))
    lay('poly', g)
    face = unary_union(face + [g])
    # two ridges, the star nozzle's edges, from the cut end to SILK short of the chocolate and the face
    keep = unary_union([choc, face]).buffer(SILK + 0.09 + 0.01)
    for y in (-1.0, 1.0):
        wline(T(LineString([(-11.0, y), (9.0, y)])).difference(keep), 0.18)
    # sugar in the three grooves, denser on the shaded side
    for y, step in ((-2.0, 2.2), (0.0, 1.6), (2.0, 1.15)):
        x = -10.2 + (0.5 * step if y > 0 else 0.0)
        while x < 8.0:
            q = T(Point(x, y))
            g = q.buffer(0.13)
            if clear(g):
                lay('dot', q.x, q.y, 0.26)
            x += step
    # the flame's glow: dots shrinking away from the nozzle, wherever they clear the lines
    nozzle = T(Point(-14.0, 0.0))
    dots = []

    class Collect:
        dot = staticmethod(lambda u, v, d: dots.append((u, v, d)))
    plume = T(unary_union(tongues).difference(body))
    A.halftone(Collect, plume.difference(T(core)), lambda u, v: 0.9 - 0.7 * min(1.0, Point(u, v).distance(nozzle) / (14.0 * s)),
               pitch=0.62, angle=15.0, dmax=0.44)
    for u, v, d in dots:
        if clear(Point(u, v).buffer(d / 2)):
            lay('dot', u, v, d)
    for y0, x0, x1 in speed:
        wline(T(LineString([(x0, y0), (x1, y0)])).difference(unary_union(ink).buffer(SILK + 0.11 + 0.01)), 0.22)
    for sx, sy, sz in sparkles:                        # sugar sparkles off the nose
        cross = [T(LineString([(sx - sz, sy), (sx + sz, sy)])), T(LineString([(sx, sy - sz), (sx, sy + sz)]))]
        if clear(unary_union(cross).buffer(0.09)):
            for g in cross:
                lay('line', list(g.coords), 0.18)
    for o in out:
        if o[0] == 'poly':
            pen.polygon(o[1])
        elif o[0] == 'line':
            pen.line(o[1], o[2])
        else:
            pen.dot(o[1], o[2], o[3])
    return outline
