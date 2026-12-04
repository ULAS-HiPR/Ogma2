"""Rip the routed copper of some nets (copper not in BASE) and route them again.  python3 fixnets.py IN OUT BASE NET,NET"""
import sys, re, math; sys.path.insert(0, '.')
from shapely.ops import unary_union
IN, OUT, BASE, NETS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
old = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open(BASE).read(), re.S)}
s = open(IN).read(); n0 = 0
for m in list(re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S)):
    if m.group(0) in old: continue
    if re.search(r'\(net "([^"]*)"\)', m.group(2)).group(1) in NETS: s = s.replace(m.group(0), '', 1); n0 += 1
tmp = OUT + '.in.kicad_pcb'; open(tmp, 'w').write(s); print('ripped', n0)
import rats
from groute import GR
from isl import pads_at
_, P, G, own, CL = rats.clusters(tmp)
gr = GR(tmp)
padg = {(r, pd['name']): (pd['g'], pd['typ'] == 'thru_hole') for r, p in gr.P.items() for pd in pads_at(p, p.x, p.y, p.rot)}
for n in NETS:
    if n not in CL or len(CL[n]) < 2: print(n, 'already joined'); continue
    terms = [(unary_union([padg[tuple(k)][0] for k in c['pads']]), [0, 1, 2] if any(padg[tuple(k)][1] for k in c['pads']) else [0]) for c in CL[n]]
    ok = False
    for rr in (0.05, 0.025):
        ok = gr.route(n, terms, layers=(0, 1, 2), res=rr, margin=4.0, max_exp=4_000_000)
        if ok: break
    print(n, ok)
gr.write(OUT, 'fixnets')
