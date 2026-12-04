"""Per open net: each cluster's pads (ref.pad), and its MST length.  python3 openmap.py BOARD"""
import sys; sys.path.insert(0,'.')
import rats, math
from isl import pads_at
s,P,G,own,CL=rats.clusters(sys.argv[1])
def ctr(r,pn):
    p=P[r]
    for pd in pads_at(p,p.x,p.y,p.rot):
        if pd['name']==pn: c=pd['g'].centroid; return (c.x,c.y)
for n,cl in sorted(CL.items()):
    if len(cl)<2 or n in ('GND','FLIGHT_3V3'): continue
    parts=[]
    for c in cl:
        pads=c['pads']; parts.append(' '.join(f'{r}.{pn}' for r,pn in pads[:4])+(' +%d'%(len(pads)-4) if len(pads)>4 else ''))
    print(f'{n:22s} '+' | '.join(parts))
