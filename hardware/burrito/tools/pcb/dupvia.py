"""Vias whose drills sit closer than JLC's hole-to-hole minimum (0.5 mm centre gap minus... we use edge gap < 0.25 mm).  python3 dupvia.py BOARD"""
import sys, re, math, collections; sys.path.insert(0, '.')
from isl import OX, OY
s = open(sys.argv[1]).read(); V = []
for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S):
    b = m.group(1); x, y = map(float, re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b).groups())
    V.append((x - OX, y - OY, float(re.search(r'\(drill ([\d.]+)', b).group(1)), re.search(r'\(net "([^"]*)"\)', b).group(1)))
bad = collections.Counter(); ex = []
for i in range(len(V)):
    for j in range(i + 1, len(V)):
        a, b = V[i], V[j]
        if abs(a[0] - b[0]) > 1 or abs(a[1] - b[1]) > 1: continue
        g = math.dist(a[:2], b[:2]) - (a[2] + b[2]) / 2
        if g < 0.25: bad[a[3] if a[3] == b[3] else a[3] + '|' + b[3]] += 1; ex.append((round(g, 3), a, b))
print('vias', len(V), 'close pairs', sum(bad.values()))
print(bad.most_common(60))
