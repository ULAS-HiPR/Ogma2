"""Duplicate trial vias of one net (drills closer than 0.25 mm): drop one when everything it joins also reaches the other
by KiCad's rule (a track's end cap or a pad overlapping the kept via's copper on that layer).  Zone nets included.
python3 dupfix.py BOARD ADJ.json OUT"""
import sys, math
B, J, OUTF = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ['cleanup2.py', B, '/dev/null', 'pk_all2.kicad_pcb', J]
exec(open('cleanup2.py').read().split("drop = []; adds = []")[0])
byid = {}
for n in items:
    for it in items[n] + pads[n]: byid[it['id']] = it
gone = set(); drop = []
def reaches(o, v):
    if o['k'] == 'seg': return any(v['g'].intersects(Point(q).buffer(o['w'] / 2 - 0.002, 12)) for q in o['anc'])
    if o['k'] == 'pad': return o['g'].intersects(Point(v['anc'][0]).buffer(v['w'] / 2 - 0.002, 12))
    return v['g'].intersects(Point(o['anc'][0]).buffer(o['w'] / 2 - 0.002, 12))
for n in items:
    vs = [it for it in items[n] if it['k'] == 'via' and not it['base']]
    allv = [it for it in items[n] if it['k'] == 'via']
    for a in vs:
        for b in allv:
            if a is b or a['id'] in gone or b['id'] in gone: continue
            dr = 0.3 if a['w'] >= 0.6 else 0.2
            if math.dist(a['anc'][0], b['anc'][0]) - dr >= 0.25: continue
            nb = [byid[x] for x in KA.get(a['id'], {}).get('nb', []) if x in byid and x != b['id']]
            if all(reaches(o, b) for o in nb): gone.add(a['id']); drop.append(a['t']); print(f'{n}: drop via ({a["anc"][0][0]:.3f},{a["anc"][0][1]:.3f}), keep ({b["anc"][0][0]:.3f},{b["anc"][0][1]:.3f})')
for t in drop: s = s.replace(t, '', 1)
open(OUTF, 'w').write(s); print('dropped', len(drop))
