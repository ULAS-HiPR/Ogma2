"""tees.py BOARD OUT.json : T joins in D-7Dec.3 (e)'s scope as Seán set it on 7 Dec ("3c"): a stub end lying on another
segment's body (not at a pad or via) where either leg is 0.4 mm or wider, or a same-net pad is within 1 mm."""
import sys, re, collections, json
import os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from shapely.geometry import Point, LineString
from isl import load, pads_at, OX, OY
s,P=load(sys.argv[1])
pads=collections.defaultdict(list)
for r,p in P.items():
    for pd in pads_at(p,p.x,p.y,p.rot):
        if pd['net']: pads[pd['net']].append((f"{r}.{pd['name']}",pd['g'],pd['typ']))
segs=collections.defaultdict(list); vias=collections.defaultdict(list)
for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)',s,re.S):
    b=m.group(2); n=re.search(r'\(net "([^"]*)"\)',b).group(1)
    pts=[(float(x)-OX,float(y)-OY) for x,y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)',b)]
    if m.group(1)=='via': vias[n].append((pts[0],float(re.search(r'\(size ([\d.]+)',b).group(1)))); continue
    segs[n].append((tuple(round(v,4) for v in pts[0]),tuple(round(v,4) for v in pts[1]),float(re.search(r'\(width ([\d.]+)',b).group(1)),re.search(r'\(layer "([^"]+)"\)',b).group(1)))
out=[]
for n,ss in segs.items():
    if n=='GND': continue
    def anch(q,l): return any((typ!='smd' or l=='F.Cu') and g.distance(Point(q))<0.05 for _,g,typ in pads[n]) or any(Point(v).distance(Point(q))<d/2 for v,d in vias[n])
    deg=collections.Counter()
    for a,b,w,l in ss: deg[(l,a)]+=1; deg[(l,b)]+=1
    for (l,q),d in deg.items():
        if d!=1 or anch(q,l): continue
        for a,b,w,l2 in ss:
            if l2!=l or q in (a,b): continue
            if LineString([a,b]).distance(Point(q))<w/2:
                stub=[x for x in ss if x[3]==l and q in (x[0],x[1])][0]
                near=min(((g.distance(Point(q)),ref) for ref,g,typ in pads[n] if typ!='smd' or l=='F.Cu'),default=(99,''))
                wmax=max(w,stub[2])
                if wmax>=0.4 or near[0]<=1.0:
                    out.append(dict(net=n,layer=l,q=q,main=[a,b,w],stub=[stub[0],stub[1],stub[2]],near=[round(near[0],3),near[1]],wide=wmax>=0.4))
                break
json.dump(out,open(sys.argv[2],'w'),indent=0)
print(len(out))
for t in out: print(t['net'],t['layer'],t['q'],'main',t['main'],'stub',t['stub'],'near',t['near'])
