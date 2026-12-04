#!/bin/bash
# final.sh IN OUT : tidy the routed copper, then check it (clearance, courtyards, open nets, route stats)
set -e
cd "$(dirname "$0")"
IN=$1; OUT=$2
python3 tidy.py "$IN" "$OUT" pk_all2.kicad_pcb
python3 fcheck.py pk_all2.kicad_pcb "$OUT" | head -20
python3 - "$OUT" <<'EOF'
import sys; sys.path.insert(0,'.')
from isl import load, crt_at
from shapely.strtree import STRtree
s,P=load(sys.argv[1])
items=[(r,crt_at(p,p.x,p.y,p.rot),getattr(p,'side',None)) for r,p in P.items() if p.span is not None and -2<=p.x<=62 and -2<=p.y<=130]
T=STRtree([g for _,g,_ in items]); bad=[]
for i,(r,g,sd) in enumerate(items):
    for j in T.query(g):
        if j<=i: continue
        r2,g2,sd2=items[j]
        if sd==sd2 and g.intersection(g2).area>0.001: bad.append((r,r2))
print('courtyard overlaps',len(bad),bad[:5])
EOF
python3 openlist.py "$OUT"
python3 funky.py "$OUT" pk_all2.kicad_pcb 15
