"""Hand-fix engine: drop/add segments and vias on a board, check new copper against the DRU via groute.GR."""
import re, math, uuid, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shapely.geometry import Point, LineString
from groute import GR, clr, LAYERS
from isl import netclass, OX, OY
K = lambda p: (round(p[0], 4), round(p[1], 4))
class Bd:
    def __init__(s, path):
        s.s = open(path).read(); s.adds = []; s.log = []
        s.gr = GR(path)
    def segs(s, net=None, layer=None):
        out = []
        for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s.s, re.S):
            t = m.group(1); n = re.search(r'\(net "([^"]*)"\)', t).group(1); l = re.search(r'\(layer "([^"]+)"\)', t).group(1)
            if (net and n != net) or (layer and l != layer): continue
            p = [K((float(x) - OX, float(y) - OY)) for x, y in re.findall(r'\((?:start|end) ([\d.\-]+) ([\d.\-]+)\)', t)]
            out.append((n, l, p[0], p[1], float(re.search(r'\(width ([\d.]+)', t).group(1)), m.group(0)))
        return out
    def vias(s, net=None):
        out = []
        for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s.s, re.S):
            t = m.group(1); n = re.search(r'\(net "([^"]*)"\)', t).group(1)
            if net and n != net: continue
            x, y = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)', t).groups()
            out.append((n, K((float(x) - OX, float(y) - OY)), float(re.search(r'\(size ([\d.]+)', t).group(1)), m.group(0)))
        return out
    def drop(s, net, layer, a, b, tol=0.02):
        for n, l, p, q, w, blk in s.segs(net, layer):
            if (math.dist(p, a) < tol and math.dist(q, b) < tol) or (math.dist(p, b) < tol and math.dist(q, a) < tol):
                s.s = s.s.replace(blk, '', 1); s.log.append(('drop', net, layer, a, b, w)); return w
        raise KeyError(f'no seg {net} {layer} {a} {b}')
    def dropvia(s, net, q, tol=0.02):
        for n, p, d, blk in s.vias(net):
            if math.dist(p, q) < tol: s.s = s.s.replace(blk, '', 1); s.log.append(('dropvia', net, q)); return
        raise KeyError(f'no via {net} {q}')
    def add(s, net, layer, w, pts):
        for a, b in zip(pts, pts[1:]):
            if math.dist(a, b) < 1e-4: continue
            blk = f'\n\t(segment\n\t\t(start {a[0] + OX:.4f} {a[1] + OY:.4f})\n\t\t(end {b[0] + OX:.4f} {b[1] + OY:.4f})\n\t\t(width {w})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)'
            k = s.s.rstrip().rfind(')'); s.s = s.s[:k] + blk + '\n' + s.s[k:]
            s.adds.append((net, layer, w, (K(a), K(b))))
    def via(s, net, q, d=0.6, dr=0.3):
        blk = f'\n\t(via\n\t\t(at {q[0] + OX:.4f} {q[1] + OY:.4f})\n\t\t(size {d})\n\t\t(drill {dr})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)'
        k = s.s.rstrip().rfind(')'); s.s = s.s[:k] + blk + '\n' + s.s[k:]; s.adds.append((net, None, d, (K(q),)))
    def check(s, net, layer, w, pts, ignore=()):
        """violations of a proposed polyline (or via if layer None), segment by segment as KiCad's DRU does"""
        if layer and len(pts) > 2:
            out = []
            for a, b in zip(pts, pts[1:]): out += s.check(net, layer, w, [a, b], ignore)
            return out
        g = LineString(pts).buffer(w / 2) if layer else Point(pts[0]).buffer(w / 2)
        li = LAYERS.index(layer) if layer in LAYERS else None
        bad = []
        for n2, l2, g2, k2 in s.gr.near(g.buffer(1.2)):
            if n2 == net or n2 in ignore: continue
            if layer and l2 is not None and l2 != li: continue
            if layer and layer not in LAYERS and l2 is not None: continue
            c = clr(net, n2)
            if c == 0.5 and ((netclass(net) in ('FIRE', 'FIRE_LOGIC') and g.intersects(s.gr.fine)) or (netclass(n2) in ('FIRE', 'FIRE_LOGIC') and g2.intersects(s.gr.fine))): c = 0.2
            d = g.distance(g2)
            if d < c - 0.001: bad.append((n2, k2, round(d, 3), c))
        if layer in ('F.Cu', 'B.Cu') and net != 'GND':
            for h in s.gr.washers:
                if g.intersects(h): bad.append(('washer', '', 0, 0))
        for l, kg, ok in s.gr.keepouts:
            if (l is None or l == li) and net not in ok and g.intersects(kg): bad.append(('keepout', '', 0, 0))
        if layer is None:
            for nv in s.gr.novia:
                if g.intersects(nv): bad.append(('novia', '', 0, 0))
        return bad
    def save(s, path): open(path, 'w').write(s.s)
def chamfer(a, p, b, c):
    """corner p between legs to a and b: points c along each leg"""
    ua = ((a[0]-p[0])/math.dist(a,p), (a[1]-p[1])/math.dist(a,p)); ub = ((b[0]-p[0])/math.dist(b,p), (b[1]-p[1])/math.dist(b,p))
    return K((p[0]+ua[0]*c, p[1]+ua[1]*c)), K((p[0]+ub[0]*c, p[1]+ub[1]*c))
