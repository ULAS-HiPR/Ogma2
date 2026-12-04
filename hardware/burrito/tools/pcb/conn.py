"""Exact connectivity of nets (pads, tracks per layer, vias through all): python3 conn.py BOARD NET,NET"""
import sys, re; sys.path.insert(0,'.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
B=sys.argv[1]; NETS=sys.argv[2].split(',')
s,P=load(B)
LAYS=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
for n in NETS:
    its=[]
    for r,p in P.items():
        for pd in pads_at(p,p.x,p.y,p.rot):
            if pd['net']==n: its.append((set(LAYS) if pd['typ']=='thru_hole' else {'F.Cu'}, pd['g'], f'{r}.{pd["name"]}'))
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        b=m.group(2)
        if f'(net "{n}")' not in b: continue
        pts=[(float(x)-OX,float(y)-OY) for x,y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        if m.group(1)=='via': its.append((set(LAYS), Point(pts[0]).buffer(float(re.search(r'\(size ([\d.]+)',b).group(1))/2), 'via'))
        else: its.append(({re.search(r'\(layer "([^"]+)"\)',b).group(1)}, LineString(pts).buffer(float(re.search(r'\(width ([\d.]+)',b).group(1))/2), 'trk'))
    par=list(range(len(its)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i in range(len(its)):
        for j in range(i+1,len(its)):
            if its[i][0]&its[j][0] and its[i][1].distance(its[j][1])<1e-3: par[f(i)]=f(j)
    comps={}
    for i,it in enumerate(its): comps.setdefault(f(i),[]).append(it[2])
    pads=[sorted(x for x in c if x not in ('via','trk')) for c in comps.values()]
    pads=[p for p in pads if p]
    print(n, 'joined' if len(pads)==1 else f'SPLIT {len(pads)}: {pads}')
