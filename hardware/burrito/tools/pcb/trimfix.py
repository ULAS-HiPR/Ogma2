"""Trim track ends that KiCad calls dangling: each trial track is cut back to the span between its outermost real joins
(its own ends inside other copper, other items' anchors on it); a track with one join left is dropped.  Then the
per-net KiCad partition is checked by the caller.  python3 trimfix.py BOARD ADJ.json OUT"""
import sys, math, re
B, J, OUTF = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = ['cleanup2.py', B, '/dev/null', 'pk_all2.kicad_pcb', J]
exec(open('cleanup2.py').read().split("drop = []; adds = []")[0])
byid = {}
for n in items:
    for it in items[n] + pads[n]: byid[it['id']] = it
trims = []; drops = []
for n in items:
    for it in items[n]:
        if it['k'] != 'seg' or it['base'] or not KA.get(it['id'], {}).get('dangling'): continue
        a, b = it['anc']; L = math.dist(a, b)
        if L < 1e-6: continue
        ts = []
        for x in KA[it['id']]['nb']:
            o = byid.get(x)
            if o is None: continue
            r = o['w'] / 2 if o['k'] != 'pad' else 0.0
            for k, q in enumerate((a, b)):                      # our end in the other item
                if o['g'].intersects(Point(q).buffer(it['w'] / 2 - 0.002, 12)): ts.append(float(k))
            for q in o['anc']:                                    # the other item's anchor on us
                if it['g'].intersects(Point(q).buffer(r - 0.002, 12) if r > 0.003 else Point(q)):
                    t = ((q[0] - a[0]) * (b[0] - a[0]) + (q[1] - a[1]) * (b[1] - a[1])) / L / L; ts.append(min(1.0, max(0.0, t)))
        if not ts: continue
        t0, t1 = min(ts), max(ts)
        if t1 - t0 < 1e-3: drops.append(it['t']); continue
        if t0 < 1e-3 and t1 > 1 - 1e-3: continue
        na = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0); nb = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
        t2 = re.sub(r'\(start [\d.\-]+ [\d.\-]+\)', f'(start {na[0] + OX:.4f} {na[1] + OY:.4f})', it['t'], count=1)
        t2 = re.sub(r'\(end [\d.\-]+ [\d.\-]+\)', f'(end {nb[0] + OX:.4f} {nb[1] + OY:.4f})', t2, count=1)
        trims.append((it['t'], t2))
for t in drops: s = s.replace(t, '', 1)
for t, t2 in trims: s = s.replace(t, t2, 1)
open(OUTF, 'w').write(s); print('trimmed', len(trims), 'dropped', len(drops))
