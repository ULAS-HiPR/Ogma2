"""Make the board 60 x 138.4 (D-2Dec.3): aft edge and plane outlines to KiCad y 188.4, H7/H8 forward 11.6 mm,
stale plane fills dropped. Parts already packed above the edge stay."""
import sys, re
sys.path.insert(0, '.')
from sx import top_children, head
from isl import load
import writer
IN, OUT = sys.argv[1:3]
s, P = load(IN)
assert any(abs(float(y) - 200) < 1e-6 for y in re.findall(r'\(gr_line\s*\(start [\d.\-]+ ([\d.\-]+)\)', s)), 'outline is not at 200'
pose = {h: (P[h].x, P[h].y - 11.6, P[h].rot) for h in ('H7', 'H8')}
s, n = writer.apply(s, pose)
out, last = [], 0
for a, b in top_children(s):
    t = s[a:b]; h = head(t)
    if (h == 'gr_line' and 'Edge.Cuts' in t) or h == 'zone':
        t = re.sub(r'\((start|end|xy) ([\d.\-]+) 200\)', lambda m: f'({m.group(1)} {m.group(2)} 188.4)', t)
        if h == 'zone': t = re.sub(r'\n\t\t\(filled_polygon\n.*?\n\t\t\)', '', t, flags=re.S)
    out += [s[last:a], t]; last = b
out.append(s[last:]); s = ''.join(out)
open(OUT, 'w').write(s)
s2, P2 = load(OUT)
print('moved', n, '| outline y values:', sorted({round(float(v), 2) for v in re.findall(r'\(gr_line\s*\(start [\d.\-]+ ([\d.\-]+)\)', s2) if float(v) > 150}))
print('parts below the aft edge:', sorted(r for r, p in P2.items() if p.y > 138.4))
