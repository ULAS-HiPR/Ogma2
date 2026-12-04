"""Flight band checks on the written board: sensor spacing (ST TN0018), IMU orientation, extents."""
import sys, json
sys.path.insert(0, '.')
from shapely.geometry import Point
from shapely import affinity
from isl import load, crt_at
s, P = load(sys.argv[1] if len(sys.argv) > 1 else 'out2.kicad_pcb')
D = json.load(open('band2_final.json')); refs = {r for n in D['poses'] for r in D['poses'][n]}
SENS = ['U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701']
c = lambda r: crt_at(P[r], P[r].x, P[r].y, P[r].rot)
b = [c(r).bounds for r in refs]
print('flight courtyards y %.2f .. %.2f' % (min(x[1] for x in b), max(x[3] for x in b)))
comms_top = 45.2; shift = comms_top - max(x[3] for x in b)
force = {r: c(r) for r in ('J6601', 'J2301')}
for r in ('J4201', 'J4601', 'J4501', 'J4401'): force[r + ' (comms closed up)'] = affinity.translate(c(r), 0, -shift)
holes = {h: Point(P[h].x, P[h].y).buffer(1.6, 32) for h in ('H3', 'H4')}
for r in SENS:
    g = c(r)
    fd = min((g.distance(f), k) for k, f in force.items())
    hd = min((g.distance(h), k) for k, h in holes.items())
    print(f'{r}: rot {P[r].rot:5.0f}  nearest plug/Tag-Connect {fd[0]:5.1f} mm ({fd[1]})  nearest hole edge {hd[0]:5.1f} mm ({hd[1]})  x {g.bounds[0]:.1f}-{g.bounds[2]:.1f}')
print('IMUs share a turn:', P['U3104'].rot % 360 == P['U3204'].rot % 360)
print('U201 rot', P['U201'].rot)
