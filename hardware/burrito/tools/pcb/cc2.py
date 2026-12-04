import sys
B=sys.argv[1]; NETS=sys.argv[2].split(',')
sys.argv=['cleanup.py',B,'/dev/null','pk_all2.kicad_pcb']
exec(open('cleanup.py').read().split("drop = []; adds = []")[0])
import itertools
for n in NETS:
    nodes=items[n]+pads[n]; A=adj_of(nodes); P0,comps=partition(nodes,A,set())
    print(n, 'groups', [sorted(x) for x in P0])
    for ca,cb in itertools.combinations(range(len(comps)),2):
        best=min(((nodes[i]['g'].distance(nodes[j]['g']),i,j) for i in comps[ca] for j in comps[cb] if nodes[i]['lay']&nodes[j]['lay']), default=None)
        if best and best[0]<0.01:
            d,i,j=best; print('  touching, not joined:', nodes[i]['k'], sorted(nodes[i]['lay'])[:1], [tuple(round(v,3) for v in q) for q in nodes[i]['anc']], nodes[i].get('w'), '|', nodes[j]['k'], sorted(nodes[j]['lay'])[:1], [tuple(round(v,3) for v in q) for q in nodes[j]['anc']], nodes[j].get('w'), nodes[j]['t'] if nodes[j]['k']=='pad' else '')
