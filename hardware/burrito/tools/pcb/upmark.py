"""An up arrow and THIS WAY UP in the top-right corner (Seán, 3 Dec): the arrow points to the forward edge, the nose,
and the text reads the same way.  python3 upmark.py IN OUT"""
import sys, uuid; sys.path.insert(0, '.')
from shapely.geometry import Polygon
from isl import OX, OY
from writer import fmt
IN, OUT = sys.argv[1], sys.argv[2]
s = open(IN).read()
assert 'burrito-up-arrow' not in s
ax, tip, head, hw, sw, tail = 58.0, 0.8, 2.6, 1.4, 0.3, 10.7
arrow = [(ax, tip), (ax + hw, tip + head), (ax + sw, tip + head), (ax + sw, tail), (ax - sw, tail), (ax - sw, tip + head), (ax - hw, tip + head)]
pts = ' '.join(f'(xy {fmt(x + OX)} {fmt(y + OY)})' for x, y in arrow)
u1 = str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-up-arrow')); u2 = str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-up-text'))
items = (f'\t(gr_poly\n\t\t(pts\n\t\t\t{pts}\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u1}")\n\t)\n'
         f'\t(gr_text "THIS WAY UP"\n\t\t(at {fmt(55.3 + OX)} {fmt(5.75 + OY)} 90)\n\t\t(layer "F.SilkS")\n\t\t(uuid "{u2}")\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1 1)\n\t\t\t\t(thickness 0.15)\n\t\t\t)\n\t\t)\n\t)\n')
k = s.rstrip().rfind(')'); open(OUT, 'w').write(s[:k] + items + s[k:])
print('arrow', [tuple(round(v, 2) for v in p) for p in arrow])
