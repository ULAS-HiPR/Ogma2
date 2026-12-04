"""Free boxed-in pads one at a time: for each NET:REF.PAD, rip the nets whose trial copper crowds the pad (F.Cu near the
pad, any layer just outside it), escape the pad first (stub + via), route NET, then route the ripped nets back.  Keep the
result only if fixloss shows fewer gaps and nothing lost; else keep the board as it was.
python3 liberate.py IN OUT "NET:REF.PAD[:dir],..." [r]"""
import sys, re, subprocess, math, shutil
sys.path.insert(0, '.')
from shapely.geometry import Point, LineString
from isl import load, pads_at, netclass, OX, OY
IN, OUT, JOBS = sys.argv[1], sys.argv[2], [j for j in sys.argv[3].split(',') if j]
R = float(sys.argv[4]) if len(sys.argv) > 4 else 0.9
DET = sys.argv[5] if len(sys.argv) > 5 else '1.6'; NB = int(sys.argv[6]) if len(sys.argv) > 6 else 6
base = {m.group(0) for m in re.finditer(r'\n\t\((?:segment|via)\n.*?\n\t\)', open('pk_all2.kicad_pcb').read(), re.S)}
KEEPC = ('FIRE', 'FIRE_LOGIC', 'PYRO_RAIL', 'RF50')
cur = IN
def gaps(path):
    out = subprocess.run(['python3', 'openlist.py', path], capture_output=True, text=True).stdout.split('\n')
    return int(out[0]), out[1]
def blockers(path, net, ref, pad, dirn='auto'):
    s, P = load(path); p = P[ref]
    pg = [d['g'] for d in pads_at(p, p.x, p.y, p.rot) if d['name'] == pad][0]
    c = pg.centroid; dx, dy = c.x - p.x, c.y - p.y
    ux, uy = (math.copysign(1, dx), 0.0) if abs(dx) >= abs(dy) else (0.0, math.copysign(1, dy))
    if dirn == 'in': ux, uy = -ux, -uy
    tip = max(abs((x - c.x) * ux + (y - c.y) * uy) for x, y in pg.exterior.coords)
    out_pt = Point(c.x + ux * (tip + 1.0), c.y + uy * (tip + 1.0))
    global CUTBOX
    from shapely.geometry import box as _b
    ex = LineString([(c.x, c.y), (c.x + ux * (tip + 1.4), c.y + uy * (tip + 1.4))]).buffer(0.65, cap_style=2)
    CUTBOX = ','.join(f'{v:.3f}' for v in ex.bounds)
    B = {}
    for m in re.finditer(r'\n\t\((segment|via)\n(.*?)\n\t\)', s, re.S):
        if m.group(0) in base: continue
        b = m.group(2); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
        if n == net or n in ('GND', 'FLIGHT_3V3') or netclass(n) in KEEPC or n == 'TP_STROBE': continue
        pts = [(float(x) - OX, float(y) - OY) for x, y in re.findall(r'\((?:start|end|at) ([\d.\-]+) ([\d.\-]+)\)', b)]
        g = Point(pts[0]) if m.group(1) == 'via' else LineString(pts)
        lay = 'via' if m.group(1) == 'via' else re.search(r'\(layer "([^"]+)"\)', b).group(1)
        d1 = g.distance(pg); d2 = g.distance(out_pt)
        if (lay in ('F.Cu', 'via') and d1 < R) or d2 < R: B[n] = min(B.get(n, 9), d1)
    return sorted(B, key=B.get)
g0, ol = gaps(cur); print(f'start: {g0} open', flush=True)
for k, job in enumerate(JOBS):
    net, rp = job.split(':')[:2]; dirn = job.split(':')[2] if job.count(':') > 1 else 'auto'; ref, pad = rp.split('.')
    if f' {net}(' not in ' ' + ol and not ol.startswith(net + '('): print(f'{net}: already joined'); continue
    bl = blockers(cur, net, ref, pad, dirn)[:NB]
    tag = f'le{k}'; trial = f'{tag}.kicad_pcb'
    cmd = ['python3', 'rr.py', cur, trial, 'pk_all2.kicad_pcb', tag, '--keep', 'FIRE,PYRO_RAIL,RF50,FIRE_LOGIC', '--keep-nets', 'TP_STROBE',
           '--dog', f'{net}:{ref}.{pad}:{dirn}', '--prio', ','.join([net] + bl), '--chain', '--keepfail', '--maxexp', '1500000', '--detour', DET]
    if bl: cmd += ['--cut', ','.join(bl) + '@' + CUTBOX]
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = [l.strip() for l in r.stdout.split('\n') if l.strip().startswith(tuple([net] + bl)) or 'dogbone' in l]
    subprocess.run(['python3', 'prune.py', trial, trial, ','.join([net] + bl)], capture_output=True, text=True)
    fx = subprocess.run(['python3', 'fixloss.py', cur, trial, f'{tag}f.kicad_pcb'], capture_output=True, text=True).stdout
    g1, ol1 = gaps(f'{tag}f.kicad_pcb')
    ok = g1 < g0
    print(f'{net} {ref}.{pad}: rip {bl} -> open {g0} -> {g1} {"KEPT" if ok else "dropped"}  | ' + ' ; '.join(lines[:8]), flush=True)
    if ok: cur = f'{tag}f.kicad_pcb'; g0, ol = g1, ol1
shutil.copy(cur, OUT); print(f'end: {g0} open -> {OUT}')
