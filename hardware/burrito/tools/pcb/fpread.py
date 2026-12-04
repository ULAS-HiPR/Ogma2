import re, math
def footprints(s):
    """[(ref, sheet, start, end, x, y, rot, courtyard pts local)] for each top-level footprint."""
    out=[]
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n(.*?)\n\t\)', s, re.S):
        f=m.group(2)
        ref=(re.search(r'\(property "Reference" "([^"]*)"',f) or [0,'?'])[1]
        sheet=(re.search(r'\(property "Sheetfile" "([^"]*)"',f) or re.search(r'\(sheetfile "([^"]*)"',f) or [0,'?'])[1].replace('.kicad_sch','')
        at=re.search(r'^\t\t\(at ([\d.\-]+) ([\d.\-]+)( [\d.\-]+)?\)',f,re.M)
        x,y,r=float(at.group(1)),float(at.group(2)),float(at.group(3) or 0)
        pts=[]
        for g in re.finditer(r'\((fp_\w+)(.*?)\(layer "([^"]+)"\)',f,re.S):
            if g.group(3)!='F.CrtYd' or g.group(1) not in ('fp_line','fp_rect','fp_poly','fp_circle','fp_arc'): continue
            body=g.group(2)
            if body.lstrip().startswith('(center'):
                c=re.search(r'\(center ([\d.\-]+) ([\d.\-]+)\)',body); e=re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)',body)
                cx,cy,ex,ey=map(float,(c.group(1),c.group(2),e.group(1),e.group(2))); rr=math.hypot(ex-cx,ey-cy)
                pts+= [(cx-rr,cy-rr),(cx+rr,cy+rr)]
            else:
                pts+=[(float(a),float(b)) for a,b in re.findall(r'\((?:start|end|xy|mid) ([\d.\-]+) ([\d.\-]+)\)',body)]
        if not pts:
            pp=[(float(a),float(b)) for a,b in re.findall(r'\(pad "[^"]*" \w+ \w+\s*\(at ([\d.\-]+) ([\d.\-]+)',f)]
            pts=pp or [(0,0)]
        th=math.radians(r); c,sn=math.cos(th),math.sin(th)
        ab=[(x+px*c+py*sn, y-px*sn+py*c) for px,py in pts]
        bb=(min(p[0] for p in ab),min(p[1] for p in ab),max(p[0] for p in ab),max(p[1] for p in ab))
        out.append(dict(ref=ref,sheet=sheet,x=x,y=y,r=r,bb=bb,span=(m.start(),m.end())))
    return out
