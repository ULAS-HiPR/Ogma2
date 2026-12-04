import sys; sys.path.insert(0,'.')
import rats
from isl import netclass
s,P,G,own,CL=rats.clusters(sys.argv[1])
op=sorted([(netclass(n),n,len(c)) for n,c in CL.items() if len(c)>1 and n not in ('GND','FLIGHT_3V3')])
print(len(op)); print(' '.join(f'{n}({k})' for c,n,k in op))
print('planes', [(n,sum(1 for c in CL[n] if not c['via'])) for n in ('GND','FLIGHT_3V3')])
