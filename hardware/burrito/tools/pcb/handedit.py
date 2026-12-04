"""Hand edits to a board: drop segments of NET between given points, add segments.  python3 handedit.py IN OUT SPEC.json
SPEC: {"drop": [[net, layer, [x0,y0], [x1,y1]], ...], "add": [[net, layer, width, [[x,y],[x,y],...]], ...]}  (board-local mm)"""
import sys, re, json, math, uuid
sys.path.insert(0, '.')
from isl import OX, OY
IN, OUT, SP = sys.argv[1:4]; spec = json.load(open(SP)); s = open(IN).read()
segs = list(re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S)); dropped = 0
for net, lay, a, b in spec.get('drop', []):
    for m in segs:
        t = m.group(1)
        if f'(net "{net}")' not in t or f'(layer "{lay}")' not in t: continue
        p = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end) ([\d.\-]+) ([\d.\-]+)\)', t)]
        if (math.dist(p[0], a) < 0.02 and math.dist(p[1], b) < 0.02) or (math.dist(p[0], b) < 0.02 and math.dist(p[1], a) < 0.02):
            s = s.replace(m.group(0), '', 1); dropped += 1; break
    else: print('NOT FOUND', net, lay, a, b)
adds = []
for net, lay, w, pts in spec.get('add', []):
    for a, b in zip(pts, pts[1:]):
        adds.append(f'\n\t(segment\n\t\t(start {a[0] + OX:.4f} {a[1] + OY:.4f})\n\t\t(end {b[0] + OX:.4f} {b[1] + OY:.4f})\n\t\t(width {w})\n\t\t(layer "{lay}")\n\t\t(net "{net}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
for v in spec.get('vias', []):
    net, q, d, dr = v
    adds.append(f'\n\t(via\n\t\t(at {q[0] + OX:.4f} {q[1] + OY:.4f})\n\t\t(size {d})\n\t\t(drill {dr})\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{net}")\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
k = s.rstrip().rfind(')'); s = s[:k] + ''.join(adds) + '\n' + s[k:]
open(OUT, 'w').write(s); print('dropped', dropped, 'added', len(adds))
