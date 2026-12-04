"""Island solver for Burrito: parts from the board file, rules from the project, placement by raster search.
Coordinates: board-local mm (KiCad x - 103.75, y - 50), y down. Rotations in KiCad's sense (CCW on screen)."""
import re, math, json, fnmatch, collections
import numpy as np
from scipy.signal import fftconvolve
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon, box, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from PIL import Image, ImageDraw

OX, OY = 103.75, 50.0
PRO = str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'Burrito.kicad_pro')
_pro = json.load(open(PRO))['net_settings']
PATTERNS = [(p['pattern'], p['netclass']) for p in _pro['netclass_patterns']]
def netclass(n):
    n = n.split('/')[-1]
    for pat, c in PATTERNS:
        if fnmatch.fnmatchcase(n, pat): return c
    return 'Default'
FIREC = {'FIRE', 'FIRE_LOGIC', 'PYRO_RAIL'}
PLANE = {'GND', 'FLIGHT_3V3'}               # reach their pads by a via, not a track
def clr(a, b):
    """Pad-to-pad clearance between different nets on different parts (Croi2.kicad_dru)."""
    ca, cb = netclass(a), netclass(b)
    c = 0.15
    if ca in FIREC or cb in FIREC: c = 0.5
    if ca == 'RF50' and cb != 'GND' or cb == 'RF50' and ca != 'GND': c = 1.0
    return c
SON_RE = r'CSD17318|CSD18540|TPS26630RGE|TPSM63603|LM73100|TPS7A9101DSK|QFN|SON|DFN|LGA'
def is_son(fp): return bool(re.search(SON_RE, fp))       # no-lead parts: JLC wants 1.0 mm to their pads

def _top_footprints(s):
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n(.*?)\n\t\)', s, re.S):
        yield m

class Part:
    pass

def load(path):
    s = open(path).read(); parts = {}
    for m in _top_footprints(s):
        fp, t = m.group(1), m.group(2)
        p = Part(); p.fp = fp; p.span = m.span()
        p.ref = re.search(r'\(property "Reference" "([^"]*)"', t).group(1)
        p.value = re.search(r'\(property "Value" "([^"]*)"', t).group(1)
        sh = re.search(r'\(property "Sheetfile" "([^"]*)"', t) or re.search(r'\(sheetfile "([^"]*)"', t)
        p.sheet = sh.group(1).replace('.kicad_sch', '') if sh else '?'
        at = re.search(r'^\t\t\(at ([\d.\-]+) ([\d.\-]+)( [\d.\-]+)?\)', t, re.M)
        p.x, p.y, p.rot = float(at.group(1)) - OX, float(at.group(2)) - OY, float(at.group(3) or 0)
        p.dnp = bool(re.search(r'\(attr[^)]*\bdnp\b', t))
        p.pads = []
        for pm in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([\d.\-]+) ([\d.\-]+)(?: ([\d.\-]+))?\)\s*\(size ([\d.\-]+) ([\d.\-]+)\)(.*?)\n\t\t\)', t, re.S):
            name, typ, shape = pm.group(1), pm.group(2), pm.group(3)
            px, py = float(pm.group(4)), float(pm.group(5)); ang = float(pm.group(6) or 0) - p.rot
            sx, sy = float(pm.group(7)), float(pm.group(8))
            lay = re.search(r'\(layers ([^)]*)\)', pm.group(9))
            if lay and 'Cu' not in lay.group(1): continue          # paste or mask only: no copper
            net = re.search(r'\(net (?:\d+ )?"([^"]*)"\)', pm.group(9))
            net = net.group(1).split('/')[-1] if net else ''
            if net.startswith('unconnected'): net = ''
            drill = re.search(r'\(drill ([\d.]+)', pm.group(9))
            if shape == 'circle': g = Point(px, py).buffer(sx / 2, 16)
            else: g = affinity.rotate(box(px - sx / 2, py - sy / 2, px + sx / 2, py + sy / 2), -ang, origin=(px, py))
            p.pads.append(dict(name=name, typ=typ, net=net, g=g, drill=float(drill.group(1)) if drill else 0))
        # courtyard, footprint frame
        segs = []
        for g in re.finditer(r'\n\t\t\(fp_(line|rect|poly|circle|arc)\b(.*?)\n\t\t\)', t, re.S):
            kind, body = g.group(1), g.group(2)
            if '(layer "F.CrtYd")' not in body: continue
            if kind == 'line':
                a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', body); b = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', body)
                segs.append(LineString([(float(a.group(1)), float(a.group(2))), (float(b.group(1)), float(b.group(2)))]))
            elif kind == 'rect':
                a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', body); b = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', body)
                x0, y0, x1, y1 = float(a.group(1)), float(a.group(2)), float(b.group(1)), float(b.group(2))
                segs.append(box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))
            elif kind == 'poly':
                pts = [(float(a), float(b)) for a, b in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', body)]
                segs.append(Polygon(pts))
            elif kind == 'circle':
                c = re.search(r'\(center ([\d.\-]+) ([\d.\-]+)\)', body); e = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', body)
                cx, cy = float(c.group(1)), float(c.group(2)); r = math.hypot(float(e.group(1)) - cx, float(e.group(2)) - cy)
                segs.append(Point(cx, cy).buffer(r, 16))
        polys = [g for g in segs if g.geom_type == 'Polygon']
        lines = [g for g in segs if g.geom_type == 'LineString']
        if lines:
            polys += list(polygonize(unary_union(lines)))
        if polys: crt = unary_union(polys)
        else: crt = unary_union([pd['g'] for pd in p.pads]).envelope.buffer(0.25, join_style=2) if p.pads else box(-0.5, -0.5, 0.5, 0.5)
        p.crt = crt
        parts[p.ref] = p
    return s, parts

def place_geom(g, x, y, rot):
    """Footprint frame -> board frame at (x, y), KiCad rotation rot (CCW on screen = CW in y-down maths)."""
    return affinity.translate(affinity.rotate(g, -rot, origin=(0, 0)), x, y)

def pads_at(p, x, y, rot):
    return [dict(pd, g=place_geom(pd['g'], x, y, rot)) for pd in p.pads]

def crt_at(p, x, y, rot): return place_geom(p.crt, x, y, rot)

# ---- raster canvas -----------------------------------------------------------------------------------
class Canvas:
    def __init__(s, x0, y0, x1, y1, res=0.05):
        s.x0, s.y0, s.res = x0, y0, res
        s.nx, s.ny = int(math.ceil((x1 - x0) / res)), int(math.ceil((y1 - y0) / res))
    def raster(s, geom, dx=0.0, dy=0.0, shape=None):
        """Rasterise a shapely geometry (board frame) onto this canvas (or a local array with offset)."""
        nx, ny = (s.nx, s.ny) if shape is None else (shape[1], shape[0])
        img = Image.new('1', (nx, ny), 0); d = ImageDraw.Draw(img)
        gs = [geom] if geom.geom_type == 'Polygon' else list(getattr(geom, 'geoms', []))
        holed = []
        for g in gs:
            if g.is_empty or g.geom_type != 'Polygon': continue
            if g.interiors: holed.append(g); continue
            d.polygon([((x - s.x0 - dx) / s.res, (y - s.y0 - dy) / s.res) for x, y in g.exterior.coords], fill=1, outline=1)
        out = np.array(img, dtype=np.float32)
        for g in holed:                                    # a polygon with holes on its own layer, so its holes never
            im2 = Image.new('1', (nx, ny), 0); d2 = ImageDraw.Draw(im2)   # erase another polygon drawn inside them
            d2.polygon([((x - s.x0 - dx) / s.res, (y - s.y0 - dy) / s.res) for x, y in g.exterior.coords], fill=1, outline=1)
            for hole in g.interiors:
                d2.polygon([((x - s.x0 - dx) / s.res, (y - s.y0 - dy) / s.res) for x, y in hole.coords], fill=0)
            out = np.maximum(out, np.array(im2, dtype=np.float32))
        return out

def kernel(c, geom):
    """Rasterise a geometry given relative to a reference point (0,0) into a small kernel; returns (array, ox, oy)
    where ox, oy are the cells from the kernel's corner to the reference point."""
    x0, y0, x1, y1 = geom.bounds
    k = Canvas(x0 - c.res, y0 - c.res, x1 + c.res, y1 + c.res, c.res)
    a = k.raster(geom)
    return a, (0 - k.x0) / c.res, (0 - k.y0) / c.res

def netrefs(parts):
    d = {}
    for r, p in parts.items():
        for pd in p.pads:
            if pd['net']: d.setdefault(pd['net'], set()).add(r)
    return d
