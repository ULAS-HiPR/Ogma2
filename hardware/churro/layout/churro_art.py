"""The churro rocket on Churro's back (D-27Dec.1): an original drawing, made here from code for layout/art_back.py.

Three churros in a paper cone, each cut flat at the top, the middle one tallest. The cone wears the sunglasses, the
grin and two fins, over one solid flame: a cousin for the rocket on Burrito's back (tools/layout/engine/art.py). It
replaces the single churro of 15 December.

Drawn upright at its real size, in mm, v down, about 6.9 x 22.6 mm. A churro is a star section of RIDGES ridges that
turns as it goes, seen from the side, so its edge is scalloped and its furrows run round it. Pieces keep GAP apart,
and clean() leaves no crumbs and no ink or gap thinner than 0.17 mm (the project's min_silk_clearance is 0.15 mm)."""
import math

import numpy as np
from shapely import affinity
from shapely.geometry import LineString, Polygon, box as sbox
from shapely.ops import unary_union

GAP = 0.22                                         # bare board between two pieces
R, RIDGES, DEPTH, PITCH = 1.12, 5, 0.36, 8.0       # a churro: radius, ridges, their depth (of R), mm per turn
STICKS = ((-2.34, 1.8, 0.3), (0.0, 0.0, 0.0), (2.34, 3.2, 0.9))    # each one's centre u, flat top v, phase (rad)
FOOT, CONE = 11.6, 16.4                            # where the churros end, inside the cone; the cone's foot
FURROW, RIM = 0.27, 0.34                           # the furrows' width, and where they start below the flat top


def smooth(pts, k=12):
    """A Catmull-Rom curve through the points."""
    p = np.array([pts[0], *pts, pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        out += [0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                for t in np.linspace(0, 1, k, endpoint=False)]
    return np.array(out + [p[-2]])


def stick(u, top, phase):
    """One churro from its flat top to FOOT: (silhouette, silhouette without the furrows that face us)."""
    s = np.linspace(0, FOOT - top, 500)
    turn = phase + 2 * math.pi * s / PITCH
    th = np.linspace(0, 2 * math.pi, 720, endpoint=False)
    star = 1 - DEPTH * (0.5 - 0.5 * np.cos(RIDGES * th)) ** 0.8
    x = R * star * np.sin(th + turn[:, None])
    v = top + s
    body = Polygon(np.vstack([np.c_[u - x.max(1), v], np.c_[u - x.min(1), v][::-1]])).buffer(0)
    furrows = []
    for j in range(RIDGES):
        a = turn + 2 * math.pi * (j + 0.5) / RIDGES
        seen = np.flatnonzero((np.cos(a) > math.sqrt(1 - 0.93 ** 2)) & (s >= RIM))
        for run in np.split(seen, np.flatnonzero(np.diff(seen) > 1) + 1):
            if len(run) > 6:
                furrows.append(LineString(np.c_[u - np.sin(a[run]) * R * (1 - DEPTH), v[run]]).buffer(FURROW / 2))
    return body, body.difference(unary_union(furrows))


def flame(w, h, side):
    """One solid flame, its base centred on (0, 0): three tongues in one piece, with a bare core."""
    def tongue(cx, bend, w, h):
        tip = (cx + bend, h)
        left = smooth([(cx - w / 2, 0), (cx - w * 0.62, h * 0.26), (cx - w * 0.30 + bend / 2, h * 0.62), tip])
        right = smooth([tip, (cx + w * 0.34 + bend / 2, h * 0.62), (cx + w * 0.62, h * 0.26), (cx + w / 2, 0)])
        return Polygon(np.vstack([left, right])).buffer(0)
    tongues = [tongue(0, 0, w * 0.62, h)] + [tongue(k * w * 0.27, k * w * 0.16, w * 0.46, h * side) for k in (-1, 1)]
    return unary_union(tongues).difference(affinity.translate(tongue(0, 0, w * 0.26, h * 0.46), 0, h * 0.10))


def face(s):
    """Sunglasses and a grin, centred on (0, 0), 2.9 mm wide at s = 1."""
    lenses = [Polygon([(u - 0.62, -0.42), (u + 0.62, -0.42), (u + 0.48, 0.28), (u - 0.42, 0.28)]).buffer(0.10)
              for u in (-0.80, 0.80)]
    grin = LineString([(0.72 * math.cos(math.radians(a)), 0.62 + 0.50 * math.sin(math.radians(a)))
                       for a in range(15, 166, 10)]).buffer(0.12)
    return affinity.scale(unary_union(lenses + [sbox(-1.45, -0.52, 1.45, -0.30), grin]), s, s, origin=(0, 0))


def clean(g, r=0.085):
    """No ink and no gap thinner than 2r, no bare spot under 0.16 mm2 and no crumb under 0.22 mm2."""
    g = g.buffer(-r).buffer(2 * r).buffer(-2 * r).buffer(r)
    return unary_union([Polygon(p.exterior, [h for h in p.interiors if Polygon(h).area > 0.16])
                        for p in getattr(g, 'geoms', [g]) if p.area > 0.22])


def rocket():
    """The whole drawing's ink, centred on (0, 0)."""
    left, middle, right = (stick(*q) for q in STICKS)
    # the paper cone: a zigzag edge at the top, the face cut out of it
    zigzag = [(-3.46 + 0.865 * i, 11.0 if i % 2 else 11.55) for i in range(9)]
    cone = Polygon([(-3.46, 10.7), (3.46, 10.7), (1.95, CONE), (-1.95, CONE)]).difference(
        Polygon([(-3.8, 9.0), (-3.8, 11.0)] + zigzag + [(3.8, 11.0), (3.8, 9.0)]))
    fire = affinity.translate(flame(3.9, 6.2, 0.66), 0, CONE + GAP)
    fin = [(2.0, -2.9), (3.46, -0.6), (3.46, 1.7), (1.8, 0.2)]
    fins = unary_union([Polygon([(k * u, CONE + v) for u, v in fin]) for k in (-1, 1)]).difference(
        unary_union([cone, fire]).buffer(GAP))
    churros = unary_union([middle[1], unary_union([left[1], right[1]]).difference(middle[0].buffer(GAP))]).difference(
        unary_union([cone, sbox(-4, 12, 4, 17)]).buffer(GAP))
    g = clean(unary_union([churros, cone.difference(affinity.translate(face(1.42), 0, 13.15)), fire, fins]))
    x0, y0, x1, y1 = g.bounds
    return affinity.translate(g, -(x0 + x1) / 2, -(y0 + y1) / 2).simplify(0.002)


def churro(pen, cu, cv):
    """Draw the rocket with its ink centred on (cu, cv); returns its outline, grown 0.6 mm, for spacing the rest."""
    g = affinity.translate(rocket(), cu, cv)
    pen.polygon(g)
    return g.buffer(0.6)
