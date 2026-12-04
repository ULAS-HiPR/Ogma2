import sys; sys.path.insert(0,'.')
from isl import load, pads_at
s,P=load(sys.argv[1])
for a in sys.argv[2:]:
    r,n=a.split('.'); p=P[r]
    for d in pads_at(p,p.x,p.y,p.rot):
        if d['name']==n:
            b=d['g'].bounds; print(a, d['net'], 'c=(%.3f,%.3f)'%(d['g'].centroid.x,d['g'].centroid.y), 'bounds', tuple(round(v,3) for v in b))
