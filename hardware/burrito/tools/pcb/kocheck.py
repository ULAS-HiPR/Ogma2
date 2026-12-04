import re,sys; sys.path.insert(0,'.')
from isl import OX,OY
from shapely.geometry import Point
from groute import GR
gr=GR(sys.argv[1]); KO=[k.buffer(-0.32, join_style=2) for k in gr.novia[-2:]]
s=open(sys.argv[1]).read()
for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)',s,re.S):
    b=m.group(1); x,y=map(float,re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)',b).groups()); q=(x-OX,y-OY)
    r=float(re.search(r'\(size ([\d.]+)',b).group(1))/2
    if any(Point(q).buffer(r).intersects(k) for k in KO): print('IN KEEPOUT', re.search(r'\(net "([^"]*)"\)',b).group(1), [round(v,3) for v in q])
