"""Close near misses: where KiCad leaves a net's pads split but the copper overlaps (a track end short of an oval pad's
rounded end, an end cap only grazing a pad), add a track from that track end to the pad's centre (or via centre, or the
nearest point of the other track) on the same layer and width.  python3 nearfix.py BOARD ADJ.json OUT"""
import sys, math, re, uuid
B, J, OUTF = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ['cleanup2.py', B, '/dev/null', 'pk_all2.kicad_pcb', J]
exec(open('cleanup2.py').read().split("drop = []; adds = []")[0])
from shapely.ops import nearest_points
adds = []
for n in sorted(items):
    if n in ZN or not pads[n]: continue
    nodes = items[n] + pads[n]; A = adj_of(nodes); AG = adj_geo(nodes)
    P0, comps = partition(nodes, A, set()); G0 = partition(nodes, AG, set())[0]
    if len(P0) == len(G0): continue
    cid = {i: k for k, c in enumerate(comps) for i in c}; done = set()
    for i in range(len(nodes)):
        for j in sorted(AG[i]):
            if cid[i] == cid[j] or (cid[i], cid[j]) in done: continue
            a, b = (nodes[i], nodes[j]) if nodes[i]['k'] == 'seg' else (nodes[j], nodes[i])
            if a['k'] != 'seg': continue
            if b['k'] == 'pad' and len({x['id'] for x in nodes if x['id'] == b['id']}) and sum(1 for x in nodes if x['id'] == b['id']) > 1: continue   # custom pad parts
            lay = next(iter(a['lay']))
            tgt_g = LineString(b['anc']) if b['k'] == 'seg' else Point(b['anc'][0])
            e = min(a['anc'], key=lambda q: Point(q).distance(b['g']))
            q = nearest_points(Point(e), tgt_g)[1].coords[0] if b['k'] == 'seg' else b['anc'][0]
            if math.dist(e, q) < 1e-4: continue
            t = re.sub(r'\(start [\d.\-]+ [\d.\-]+\)', f'(start {e[0] + OX:.4f} {e[1] + OY:.4f})', a['t'], count=1)
            t = re.sub(r'\(end [\d.\-]+ [\d.\-]+\)', f'(end {q[0] + OX:.4f} {q[1] + OY:.4f})', t, count=1)
            t = re.sub(r'\(uuid "[^"]+"\)', f'(uuid "{uuid.uuid4()}")', t)
            adds.append(t); done |= {(cid[i], cid[j]), (cid[j], cid[i])}
            print(f'{n}: {lay} ({e[0]:.3f},{e[1]:.3f}) -> ({q[0]:.3f},{q[1]:.3f}) {b["k"]} {b["id"] if b["k"] == "pad" else ""}')
k = s.rstrip().rfind(')'); open(OUTF, 'w').write(s[:k] + ''.join(adds) + '\n' + s[k:])
print('added', len(adds))
