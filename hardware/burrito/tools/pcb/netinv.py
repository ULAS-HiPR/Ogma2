"""Safety nets on the board: pads, copper, and how many separate pieces each net is in now.  python3 netinv.py BOARD"""
import sys, re, json; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from isl import load, pads_at, netclass, OX, OY
s, P = load(sys.argv[1])
CL = ('SRC_6A', 'PYRO_RAIL', 'FIRE', 'FIRE_LOGIC', 'LOGIC_FEED')
cu = {}
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1).split('/')[-1]
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)\)', b).group(1)); lay = re.findall(r'"([FB]\.Cu|In\d\.Cu)"', b)
    cu.setdefault(n, []).append(((LineString(pts) if len(pts) > 1 else Point(pts[0])).buffer(w / 2), m.group(1), w, lay))
out = {}
for c in CL:
    nets = sorted({pd['net'] for p in P.values() for pd in p.pads if pd['net'] and netclass(pd['net']) == c})
    for n in nets:
        pads = [(r, pd['name'], pd['g']) for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot) if pd['net'] == n]
        geo = [g for _, _, g in pads] + [g for g, *_ in cu.get(n, [])]
        u = unary_union([g.buffer(0.005) for g in geo]); k = len(getattr(u, 'geoms', [u]))
        refs = sorted({r for r, _, _ in pads})
        ws = sorted({w for _, _, w, _ in cu.get(n, [])}); lays = sorted({l for *_, ls in cu.get(n, []) for l in ls})
        print(f'{c:10s} {n:22s} pads {len(pads):2d} pieces {k:2d} cu {len(cu.get(n, [])):3d} w {ws} {lays}  {" ".join(refs)[:110]}')
        out[n] = dict(cls=c, pads=[(r, nm, list(g.centroid.coords[0])) for r, nm, g in pads], pieces=k)
json.dump(out, open('safety_nets.json', 'w'), indent=0)
