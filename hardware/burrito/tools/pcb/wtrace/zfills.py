import re,sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
OX,OY=103.75,50
def fills(path):
    s=open(path).read(); out={}
    for m in re.finditer(r'\n\t\(zone\n(.*?)\n\t\)',s,re.S):
        b=m.group(1)
        if 'keepout' in b: continue
        m_=re.search(r'\(net "([^"]*)"\)',b) or re.search(r'\(net_name "([^"]*)"\)',b); net=m_.group(1)
        for fm in re.finditer(r'\(filled_polygon\s*\(layer "([^"]+)"\)(.*?)\n\t\t\)',b,re.S):
            pts=[(float(x)-OX,float(y)-OY) for x,y in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)',fm.group(2))]
            if len(pts)>2: out.setdefault((net,fm.group(1)),[]).append(Polygon(pts).buffer(0))
    return {k:unary_union(v) for k,v in out.items()}
if __name__=='__main__':
    F=fills(sys.argv[1])
    for k,v in F.items():
        if k[1] in ('F.Cu','B.Cu') and k[0]!='GND': print(k, round(v.area,1), [round(c,1) for c in v.bounds])
