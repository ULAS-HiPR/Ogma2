"""Per-net KiCad pad partition from an ADJ json (kadj.py), compared between two boards.  python3 kpart.py A.json B.json"""
import json, sys, collections
def parts(f):
    d = json.load(open(f)); adj = collections.defaultdict(set); net = {}
    for k, v in d.items():
        net[k] = v['net']
        for x in v['nb']: adj[k].add(x); adj[x].add(k)
    seen = set(); P = collections.defaultdict(set)
    for k in d:
        if k in seen: continue
        st = [k]; seen.add(k); comp = [k]
        while st:
            u = st.pop()
            for v in adj[u]:
                if v not in seen and v in d: seen.add(v); st.append(v); comp.append(v)
        pads = frozenset(x for x in comp if d[x]['kind'] == 'pad')
        if pads: P[d[k]['net']].add(pads)
    return P
A, B = parts(sys.argv[1]), parts(sys.argv[2])
worse = sorted(n for n in set(A) | set(B) if len(B.get(n, ())) > len(A.get(n, ())))
better = sorted(n for n in set(A) | set(B) if len(B.get(n, ())) < len(A.get(n, ())))
print('worse:', worse); print('better:', better)
