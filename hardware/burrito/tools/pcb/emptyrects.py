import sys, re; sys.path.insert(0,'.')
import numpy as np
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
from isl import load, crt_at, OX, OY, Canvas
def occupancy(path, y0=0, y1=126.95, res=0.1, cu=True):
    s,P=load(path); g=[]
    for r,p in P.items():
        if not (0<=p.x<=60 and -5<=p.y<=y1+5): continue
        if re.fullmatch(r'H\d+',r): g.append(Point(p.x,p.y).buffer(4.0,32)); continue
        g.append(crt_at(p,p.x,p.y,p.rot))
    if cu:
        for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S):
            b=m.group(1); a=re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b); e=re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b); w=float(re.search(r'\(width ([\d.]+)\)', b).group(1))
            g.append(LineString([(float(a.group(1))-OX,float(a.group(2))-OY),(float(e.group(1))-OX,float(e.group(2))-OY)]).buffer(w/2+0.1))
        for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S):
            b=m.group(1); a=re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b); d=float(re.search(r'\(size ([\d.]+)\)', b).group(1))
            g.append(Point(float(a.group(1))-OX,float(a.group(2))-OY).buffer(d/2+0.1))
    c=Canvas(0,y0,60,y1,res); R=c.raster(unary_union(g))>0.5
    b=int(0.5/res); R[:, :b]=True; R[:, -b:]=True; R[:b,:]=True; R[-b:,:]=True
    return c,R
def rects(c,R,minh=3.0,minw=6.0):
    H,W=R.shape; heights=np.zeros(W,int); res=[]
    for i in range(H):
        heights=np.where(R[i],0,heights+1); st=[]
        for j in range(W+1):
            h=heights[j] if j<W else 0; start=j
            while st and st[-1][1]>=h:
                s0,hh=st.pop()
                if hh*c.res>=minh and (j-s0)*c.res>=minw: res.append(((hh*(j-s0))*c.res**2, s0*c.res, j*c.res, c.y0+(i-hh+1)*c.res, c.y0+(i+1)*c.res))
                start=s0
            st.append((start,h))
    res.sort(reverse=True); out=[]
    for r in res:
        if any(not (r[2]<=q[1] or r[1]>=q[2] or r[4]<=q[3] or r[3]>=q[4]) for q in out): continue
        out.append(r)
    return out
if __name__=='__main__':
    c,R=occupancy(sys.argv[1])
    for r in rects(c,R)[:20]: print([round(v,1) for v in r])
