"""Front silk: each LED's label where its island put it (it rode the CAN band when the board closed up), and J102's
pin label moved with J102.  python3 silk2.py IN OUT"""
import sys, re, uuid, json
sys.path.insert(0, '.')
from isl import load, OX, OY
from writer import fmt
from labels import TEXT, H, TH
IN, OUT = sys.argv[1], sys.argv[2]
s, P = load(IN); rep = json.load(open('close_report.json'))
items = []
for ref, (x, y, rot) in sorted(rep['labels'].items()):
    if ref == 'LBL_J102': continue
    led = ref[4:]; r = 90 if round(rot) % 180 == 90 else 0
    u = str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-silk/' + led))
    items.append(f'\t(gr_text "{TEXT[led]}"\n\t\t(at {fmt(x + OX)} {fmt(y + OY)}' + (f' {r})' if r else ')') + '\n\t\t(layer "F.SilkS")\n'
                 f'\t\t(uuid "{u}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size {fmt(H)} {fmt(H)})\n\t\t\t\t(thickness {fmt(TH)})\n\t\t\t)\n\t\t)\n\t)')
    print(f'{led:6s} "{TEXT[led]}" at ({x:.2f}, {y:.2f}) {"vertical" if r else "horizontal"}; LED at ({P[led].x:.2f}, {P[led].y:.2f})')
J = P['J102']; jx, jy, _ = rep['labels']['LBL_J102']
s2, n = re.subn(r'(\(gr_text "3v3\\nSCL[^"]*"\s*)\(at ([\d.\-]+) ([\d.\-]+)', lambda m: f'{m.group(1)}(at {fmt(jx + OX)} {fmt(jy + OY)}', s)
assert n == 1
k = s2.rstrip().rfind(')')
open(OUT, 'w').write(s2[:k] + '\n'.join(items) + '\n' + s2[k:])
print('J102 label now at', round(jx, 2), round(jy, 2), '(J102 at', round(J.x, 2), round(J.y, 2), ')')
