"""Join one net's clusters with GR.route at growing margins.  A cluster with vias starts from its vias (and inner-layer
tracks) on every layer; one without starts from its pads and F.Cu tracks on F.Cu.  python3 routeone.py IN OUT NET [m,m]"""
import sys; sys.path.insert(0, '.')
from shapely.ops import unary_union
from groute import GR
from isl import pads_at
IN, OUT, NET = sys.argv[1:4]; MS = [float(x) for x in (sys.argv[4] if len(sys.argv) > 4 else '4,10,20').split(',')]
gr = GR(IN)
its = [(l, g, k) for n, l, g, k in gr.items if n == NET]
par = list(range(len(its)))
def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i in range(len(its)):
    for j in range(i + 1, len(its)):
        li, lj = its[i][0], its[j][0]
        if (li is None or lj is None or li == lj) and its[i][1].distance(its[j][1]) < 1e-3: par[f(i)] = f(j)
comps = {}
for i in range(len(its)): comps.setdefault(f(i), []).append(i)
terms = []
for c in comps.values():
    if not any(its[i][2] == 'pad' for i in c): continue
    vias = [its[i][1] for i in c if its[i][0] is None]
    if vias: terms.append((unary_union(vias), [0, 1, 2, 3]))
    else: terms.append((unary_union([its[i][1] for i in c if its[i][0] in (0,)]), [0]))
print(NET, 'clusters', len(terms))
for m in MS:
    ok = gr.route(NET, terms, margin=m, max_exp=4000000)
    print(NET, 'margin', m, ok)
    if ok: break
gr.write(OUT, 'r1')
