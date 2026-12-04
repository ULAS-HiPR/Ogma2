"""Nets whose pads KiCad's connections split but the copper's overlap joins (near misses), with the touching pair.
python3 splits.py BOARD ADJ.json"""
import sys, itertools
B, J = sys.argv[1], sys.argv[2]
sys.argv = ['cleanup2.py', B, '/dev/null', 'pk_all2.kicad_pcb', J]
exec(open('cleanup2.py').read().split("drop = []; adds = []")[0])
out = []
for n in sorted(items):
    if n in ZN or not pads[n]: continue
    nodes = items[n] + pads[n]; A = adj_of(nodes); AG = adj_geo(nodes)
    P0, comps = partition(nodes, A, set()); G0 = partition(nodes, AG, set())[0]
    if len(P0) == len(G0): continue
    print(n, 'KiCad groups', len(P0), 'overlap groups', len(G0))
    cid = {i: k for k, c in enumerate(comps) for i in c}
    for i in range(len(nodes)):
        for j in AG[i]:
            if j > i and cid[i] != cid[j]:
                a, b = nodes[i], nodes[j]
                print('   ', a['k'], sorted(a['lay'])[0] if len(a['lay']) == 1 else 'all', [tuple(round(v, 3) for v in q) for q in a['anc']], a.get('w'), '|', b['k'], sorted(b['lay'])[0] if len(b['lay']) == 1 else 'all', [tuple(round(v, 3) for v in q) for q in b['anc']], b.get('w'), b['id'] if b['k'] == 'pad' else '')
