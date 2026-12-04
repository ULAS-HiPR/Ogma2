"""Turn 2-pad parts 180 degrees in place (footprint and pad angles), dropping vias inside their pads and tracks of the
pads' nets that touch them.  python3 rot180.py IN OUT REF,REF"""
import sys, re; sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
IN, OUT, REFS = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
s, P = load(IN); drop = 0
for r in REFS:
    p = P[r]; pads = [(d['net'], d['g']) for d in pads_at(p, p.x, p.y, p.rot)]
    for m in list(re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S)):
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        g = Point(pts[0]) if m.group(1) == 'via' else LineString(pts)
        if any(n == pn and g.intersects(pg) for pn, pg in pads): s = s.replace(m.group(0), '', 1); drop += 1
    i = s.find(f'"Reference" "{r}"'); a = s.rfind('\n\t(footprint', 0, i); b = s.find('\n\t)\n', i)
    fp = s[a:b]
    fp2 = re.sub(r'(\n\t\t\(at [\d.\-]+ [\d.\-]+)(?: ([\d.\-]+))?\)',
                 lambda m: f'{m.group(1)} {(float(m.group(2) or 0) + 180) % 360:g})', fp, count=1)
    fp2 = re.sub(r'(\(pad "[^"]+" smd [^\n]*\n\t\t\t\(at [\d.\-]+ [\d.\-]+)(?: ([\d.\-]+))?\)',
                 lambda m: f'{m.group(1)} {(float(m.group(2) or 0) + 180) % 360:g})', fp2)
    s = s[:a] + fp2 + s[b:]
open(OUT, 'w').write(s); print('dropped', drop, 'items on the turned parts\' pads')
