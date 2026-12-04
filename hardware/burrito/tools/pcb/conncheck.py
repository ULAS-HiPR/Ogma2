import sys; sys.argv=['cleanup.py','n9.kicad_pcb','/dev/null','pk_all2.kicad_pcb','HG_MOSI']
src=open('cleanup.py').read().split("drop = []; adds = []")[0]
exec(src)
for n in ["HG_MOSI","BAT_SHDN_N","TP_STROBE"]:
    nodes=items[n]+pads[n]; A=adj_of(nodes); P0,comps=partition(nodes,A,set())
    print(n, len(nodes), 'pad groups', [sorted(x) for x in P0])
import itertools
for n in ['HG_MOSI','TP_STROBE']:
    nodes=items[n]+pads[n]; A=adj_of(nodes); P0,comps=partition(nodes,A,set())
    print(n, 'comps', len(comps))
    for ca,cb in itertools.combinations(range(len(comps)),2):
        best=min(((nodes[i]['g'].distance(nodes[j]['g']),i,j) for i in comps[ca] for j in comps[cb] if nodes[i]['lay']&nodes[j]['lay']), default=None)
        if best and best[0]<0.01:
            d,i,j=best; print('  touching but not joined:', nodes[i]['k'], nodes[i]['lay'], [tuple(round(v,3) for v in q) for q in nodes[i]['anc']], nodes[i].get('w'), '|', nodes[j]['k'], nodes[j]['lay'], [tuple(round(v,3) for v in q) for q in nodes[j]['anc']], nodes[j].get('w'), nodes[j]['t'] if nodes[j]['k']=='pad' else '')
