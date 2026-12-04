import sys; sys.path.insert(0,'.')
from groute import GR, clr, cls
from isl import netclass
from shapely.geometry import LineString, Point, box
gr=GR(sys.argv[1])
for it in [t for t in sys.argv[2].split(';') if t]:
    net, lay, pts_ = it.split('|'); wq=float(pts_.split('~')[1]) if '~' in pts_ else 0.15; pts_=[tuple(map(float,q.split(','))) for q in pts_.split('~')[0].split('/')]
    if lay=='via': g=Point(pts_[0]).buffer(cls(net)[2]/2,16); li=None
    else: g=LineString(pts_).buffer(wq/2,8); li=['F.Cu','In2.Cu','B.Cu','In3.Cu'].index(lay)
    bad=[]
    for n2,l2,g2,k2 in gr.near(g.buffer(1.1)):
        if n2==net or not (li is None or l2 is None or l2==li): continue
        c=clr(net,n2); d=g.distance(g2)
        if d < c+0.02: bad.append((n2,l2,k2,round(d,3),c,[round(v,2) for v in g2.bounds]))
    print(net,lay,pts_, 'OK' if not bad else bad)
