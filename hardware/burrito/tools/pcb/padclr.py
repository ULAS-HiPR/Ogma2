"""Pads of the named parts against other nets' copper (tracks, vias) on F.Cu (SMD) by groute.clr.  python3 padclr.py BOARD REF,REF"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
from groute import clr
s, P = load(sys.argv[1]); refs = sys.argv[2].split(',')
cu = []
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
    b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1); lay = re.search(r'\(layer "([^"]+)"\)', b)
    if lay and lay.group(1) != 'F.Cu': continue
    pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
    w = float(re.search(r'\((?:width|size) ([\d.]+)', b).group(1))
    cu.append((n, (Point(pts[0]) if m.group(1) == 'via' else LineString(pts)).buffer(w / 2, 16)))
bad = 0
for r in refs:
    p = P[r]
    for pd in pads_at(p, p.x, p.y, p.rot):
        for n, g in cu:
            if n == pd['net']: continue
            c = clr(pd['net'] or 'NC:x', n); d = g.distance(pd['g'])
            if d < c - 1e-3: print(f'{r}.{pd["name"]} {pd["net"]} vs {n}: {d:.3f} < {c}'); bad += 1
print('pad clearance problems', bad)
