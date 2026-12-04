"""Front silk: a label beside each indicator LED, and J102's pin label moved with J102.
A label takes the nearest spot to its LED where it clears every pad by 0.15 mm, every other part's courtyard, the holes'
keep-outs, the edge and the other front silk.  python3 silk.py IN OUT"""
import sys, re, uuid, json
sys.path.insert(0, '.')
from shapely.geometry import Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from isl import load, pads_at, crt_at, OX, OY
from writer import fmt
IN, OUT = sys.argv[1], sys.argv[2]
s, P = load(IN); AFT = json.load(open('close_report.json'))['aft']
LABELS = {'D9301': 'PWR', 'D9001': 'READY', 'D9101': 'NOT RDY', 'D9201': 'COMMS', 'D503': 'CAN1', 'D504': 'CAN2'}
H, TH = 1.0, 0.15                                              # JLC: 1.0 mm text, 0.15 mm line
def tbox(cx, cy, text, rot):
    w = len(text) * 0.92 * H + TH; h = H + TH
    return box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2) if rot == 0 else box(cx - h / 2, cy - w / 2, cx + h / 2, cy + w / 2)
# obstacles
pads = [pd['g'].buffer(0.15) for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot)]
crts = {r: crt_at(p, p.x, p.y, p.rot) for r, p in P.items() if 0 <= p.x <= 60 and 0 <= p.y <= AFT}
holes = [Point(P[h].x, P[h].y).buffer(4.0) for h in P if re.fullmatch(r'H\d+', h)]
silk = []
for m in re.finditer(r'\n\t\(footprint "[^"]+"\n(.*?)\n\t\)', s, re.S):          # visible TP numbers
    b = m.group(1); ref = re.search(r'\(property "Reference" "([^"]*)"', b).group(1)
    pr = re.search(r'\(property "Reference" "[^"]*"\s*\(at ([\d.\-]+) ([\d.\-]+)', b)
    if not ref.startswith('TP') or '(hide yes)' in b.split('(property "Value"')[0]: continue
    p = P[ref]; silk.append(Point(p.x, p.y).buffer(1.6))
for m in re.finditer(r'\n\t\(gr_text "([^"]*)"\s*\(at ([\d.\-]+) ([\d.\-]+)[^)]*\)\s*\(layer "F.SilkS"\)', s):
    x, y = float(m.group(2)) - OX, float(m.group(3)) - OY
    if 0 <= x <= 60 and 0 <= y <= AFT: silk.append(Point(x, y).buffer(3.0))
inside = box(0.5, 0.5, 59.5, AFT - 0.5)
out_items = []; placed = []
for led, text in LABELS.items():
    p = P[led]; cx0, cy0 = p.x, p.y
    others = [g for r, g in crts.items() if r != led]
    obs = unary_union(pads + others + holes + silk + placed)
    best = None
    for rot in (0, 90):
        for dx in [i * 0.1 for i in range(-80, 81)]:
            for dy in [i * 0.1 for i in range(-60, 61)]:
                d = (dx * dx + dy * dy) ** 0.5 + (0.6 if rot else 0)
                if best and d >= best[0]: continue
                g = tbox(cx0 + dx, cy0 + dy, text, rot)
                if not g.within(inside) or g.intersects(obs): continue
                best = (d, cx0 + dx, cy0 + dy, rot, g)
    if best is None: print('no room for', led); continue
    d, x, y, rot, g = best; placed.append(g.buffer(0.2))
    print(f'{led} "{text}" at ({x:.1f}, {y:.1f}) rot {rot}, {d:.1f} mm from the LED')
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-silk/' + led))
    out_items.append(f'\t(gr_text "{text}"\n\t\t(at {fmt(x + OX)} {fmt(y + OY)} {rot})\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u}")\n'
                     f'\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {fmt(H)} {fmt(H)})\n\t\t\t\t(thickness {fmt(TH)})\n\t\t\t)\n\t\t)\n\t)')
# J102's pin label rides with J102 (it was placed against J102 at 2 Dec: same offset)
J = P['J102']
def jfix(m):
    x, y = float(m.group(2)), float(m.group(3))
    return m.group(0).replace(f'(at {m.group(2)} {m.group(3)}', f'(at {m.group(2)} {fmt(J.y + OY + (139.03 - 139.0))}')
s2 = re.sub(r'(\(gr_text "3v3\\nSCL[^"]*"\s*)\(at ([\d.\-]+) ([\d.\-]+)', lambda m: f'{m.group(1)}(at {m.group(2)} {fmt(J.y + OY + 0.03)}', s)
k = s2.rstrip().rfind(')')
s2 = s2[:k] + '\n'.join(out_items) + '\n' + s2[k:]
open(OUT, 'w').write(s2)
lab = tbox(53.3 - 1.0, J.y, 'SCL', 0)
print('J102 label moved to y', round(J.y + 0.03, 2))
