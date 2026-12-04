"""dpcheck.py BOARD [PAIR ...] : KiCad's diff-pair gap test, offline. For each track of the + net, the nearest parallel
track of the - net on the same layer whose projections overlap is its coupled partner, unless some other copper item
crosses either line joining the two coupled sections' ends (KiCad drc_test_provider_diff_pair_coupling: tracks of the
pair's own nets don't count; their pads and vias don't either, as the 4 Dec DRC shows). A coupled gap outside the pair's [min, max] is a violation.
PAIR is a base name (USB_D, USB_CONN_D, CAN, CAN2); default all four. Zones are not counted (conservative)."""
import sys, re, math
sys.path.insert(0, '.')
from shapely.geometry import LineString, Point
from groute import GR, LAYERS
RULE = {'USB_D': (0.154, 0.2, 0.25), 'USB_CONN_D': (0.154, 0.2, 0.25), 'CAN': (0.2, 0.2, 0.3), 'CAN2': (0.2, 0.2, 0.3)}
import os
CROSS = os.environ.get('CROSS', '0') == '1'; BLOCK = set(os.environ.get('BLOCK', 'pad,via').split(','))
B = sys.argv[1]; pairs = [a for a in sys.argv[2:] if a != '-v'] or list(RULE)
gr = GR(B)
segs = {}
for n, l, p0, p1, w in []: pass
for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', gr.s, re.S):
    b = m.group(1); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    (x0, y0), (x1, y1) = [(float(x) - 103.75, float(y) - 50) for x, y in re.findall(r'\((?:start|end) ([\d.\-]+) ([\d.\-]+)\)', b)]
    lay = re.search(r'\(layer "([^"]+)"\)', b).group(1); w = float(re.search(r'\(width ([\d.]+)\)', b).group(1))
    segs.setdefault(n, []).append((lay, (x0, y0), (x1, y1), w))
def para(a0, a1, b0, b1):
    """KiCad SEG::ApproxParallel: b's two end points at (nearly) equal distance from a's line."""
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]; L = math.hypot(dx, dy)
    if L < 1e-9: return False
    d0 = (dx * (b0[1] - a0[1]) - dy * (b0[0] - a0[0])) / L; d1 = (dx * (b1[1] - a0[1]) - dy * (b1[0] - a0[0])) / L
    return abs(d0 - d1) <= 2e-6
def proj(a0, a1, p):
    dx, dy = a1[0] - a0[0], a1[1] - a0[1]; L2 = dx * dx + dy * dy
    return ((p[0] - a0[0]) * dx + (p[1] - a0[1]) * dy) / L2
def at(a0, a1, t): return (a0[0] + t * (a1[0] - a0[0]), a0[1] + t * (a1[1] - a0[1]))
tot = 0
for base in pairs:
    P, N = (base + '+', base + '-')
    w, gmin, gmax = RULE[base]; bad = []; coupled = 0
    for lay, a0, a1, wa in segs.get(P, []):
        best = None
        for lay2, b0, b1, wb in segs.get(N, []):
            if lay2 != lay or not para(a0, a1, b0, b1): continue
            t0, t1 = sorted((proj(a0, a1, b0), proj(a0, a1, b1)))
            lo, hi = max(0.0, t0), min(1.0, t1)
            if hi <= lo + 1e-9: continue
            pa, pb = at(a0, a1, lo), at(a0, a1, hi)
            # the matching points on the - track
            u0, u1 = proj(b0, b1, pa), proj(b0, b1, pb); na, nb = at(b0, b1, u0), at(b0, b1, u1)
            if CROSS and ((a1[0] - a0[0]) * (b1[0] - b0[0]) + (a1[1] - a0[1]) * (b1[1] - b0[1])) < 0: na, nb = nb, na
            cgap = math.dist(pa, na)
            if best is None or cgap < best[0]: best = (cgap, pa, pb, na, nb, (b0, b1, wb))
        if best is None: continue
        cgap, pa, pb, na, nb, (b0, b1, wb) = best
        li = LAYERS.index(lay) if lay in LAYERS else None
        blocked = False
        for chk in (LineString([pa, na]), LineString([pb, nb])):
            if chk.length < 1e-9: continue
            for n2, l2, g2, k2 in gr.near(chk):
                if (l2 is not None and l2 != li): continue
                if n2 in (P, N) or k2 not in BLOCK: continue
                if g2.intersects(chk): blocked = (n2, k2, l2); break
            if blocked: break
        if blocked:
            if '-v' in sys.argv: print('   blocked', lay, tuple(round(v, 2) for v in a0 + a1), blocked)
            continue
        coupled += 1
        gap = cgap - (wa + wb) / 2
        if gap < gmin - 1e-4 or gap > gmax + 1e-4:
            bad.append((round(gap, 3), lay, tuple(round(v, 3) for v in a0 + a1), tuple(round(v, 3) for v in b0 + b1)))
    tot += len(bad)
    print(f'{base}: {coupled} coupled sections, {len(bad)} out of [{gmin}, {gmax}]')
    for b in bad: print('   gap', b[0], b[1], '+', b[2], '-', b[3])
print('total violations', tot)
