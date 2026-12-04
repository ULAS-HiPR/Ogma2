"""Close Burrito up: comms, CAN·port and power slide forward (rigidly, copper with them) until each meets the band
above with 0.3 mm between courtyards and copper; the aft edge, the planes' outlines and H7/H8 follow.
python3 close.py IN OUT"""
import sys, json, re, math
sys.path.insert(0, '.')
import numpy as np
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from isl import load, crt_at, pads_at, is_son, OX, OY, Canvas
import writer
IN, OUT = sys.argv[1], sys.argv[2]
s, P = load(IN)
def refs(f): d = json.load(open(f)); return {r for n in d['poses'] for r in d['poses'][n]}
band = {}
for r in refs('band2_final.json') | {'H3', 'H4'}: band[r] = 'flight'
for r in refs('band3_final.json'): band[r] = 'comms'
for r in refs('band4_final.json') | {'H5', 'H6'}: band[r] = 'can'
for r in refs('band5_s13.json') | {'H7', 'H8', 'TP31', 'TP34', 'TP35'}: band[r] = 'power'
onb = {r for r, p in P.items() if 0 <= p.x <= 60 and 0 <= p.y <= 138.4}
for r in onb - set(band):
    band[r] = 'pyro' if P[r].y < 20 else 'power' if P[r].y > 100 else '?'
unk = [r for r in onb if band.get(r) == '?']
assert not unk, unk
ORDER = ['pyro', 'flight', 'comms', 'can', 'power']
# ---- geometry per band: courtyards (no-lead parts +0.5), hole keep-outs, copper ---------------------------------------
geo = {b: [] for b in ORDER}
for r in onb:
    p = P[r]
    if re.fullmatch(r'H\d+', r): g = Point(p.x, p.y).buffer(4.0, 32)
    else:
        g = crt_at(p, p.x, p.y, p.rot)
        if is_son(p.fp): g = g.buffer(0.5, join_style=2)
    geo[band[r]].append(g)
# the LED labels (silk, written later) ride with the CAN band and keep their room
from labels import add_labels
from tess import compose
PL = dict(P); add_labels(PL)
B4 = json.load(open('band4_final.json')); LBL = {}
for nm, (R_, X_, Y_) in B4['place'].items():
    for r, pz in B4['poses'][nm].items():
        if r.startswith('LBL_'):
            LBL[r] = compose(tuple(pz), R_, X_, Y_); geo['can'].append(crt_at(PL[r], *LBL[r]))
segs = [m for m in re.finditer(r'\n\t\(segment\n(.*?)\n\t\)', s, re.S)]
vias = [m for m in re.finditer(r'\n\t\(via\n(.*?)\n\t\)', s, re.S)]
def cu_of(m, kind):
    b = m.group(1)
    if kind == 'seg':
        a = re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b); e = re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b); w = float(re.search(r'\(width ([\d.]+)\)', b).group(1))
        return LineString([(float(a.group(1)) - OX, float(a.group(2)) - OY), (float(e.group(1)) - OX, float(e.group(2)) - OY)]).buffer(w / 2)
    a = re.search(r'\(at ([\d.\-]+) ([\d.\-]+)\)', b); d = float(re.search(r'\(size ([\d.]+)\)', b).group(1))
    return Point(float(a.group(1)) - OX, float(a.group(2)) - OY).buffer(d / 2, 12)
crt_all = [(band[r], crt_at(P[r], P[r].x, P[r].y, P[r].rot)) for r in onb]
from shapely.strtree import STRtree
tree = STRtree([g for _, g in crt_all])
cu_band = []
for kind, lst in (('seg', segs), ('via', vias)):
    for m in lst:
        g = cu_of(m, kind); i = tree.nearest(g); bd = crt_all[i][0]
        cu_band.append((kind, m, bd)); geo[bd].append(g.buffer(0.1))
# ---- shifts ----------------------------------------------------------------------------------------------------------
c = Canvas(0, -1, 60, 140, 0.05)
ras = {b: c.raster(unary_union(geo[b]).buffer(0.03)) > 0.5 for b in ORDER}   # courtyards may touch, as inside a band
def up(r, k): return np.vstack([r[k:], np.zeros((k, r.shape[1]), bool)]) if k else r
A = ras['pyro'] | ras['flight']; shift = {'pyro': 0.0, 'flight': 0.0}
for b in ['comms', 'can', 'power']:
    k = 0
    while k < 600 and not (A & up(ras[b], k + 1)).any(): k += 1
    shift[b] = k * c.res; A = A | up(ras[b], k)
print('shifts forward (mm):', {k: round(v, 2) for k, v in shift.items()})
# ---- apply ---------------------------------------------------------------------------------------------------------
from writer import fmt
AFT0 = 138.4; AFT = round(AFT0 - shift['power'], 2)
pose = {r: (P[r].x, P[r].y - shift[band[r]], P[r].rot) for r in onb if shift[band[r]]}
t, n = writer.apply(s, pose)
# copper moves with its band
cu_shift = {}
for kind, m, bd in cu_band:
    if shift[bd]: cu_shift[m.group(0)] = shift[bd]
def mv(block, dy):
    return re.sub(r'\((start|end|at) ([\d.\-]+) ([\d.\-]+)\)', lambda q: f'({q.group(1)} {q.group(2)} {fmt(float(q.group(3)) - dy)})', block)
for blk, dy in cu_shift.items():
    assert t.count(blk) == 1
    t = t.replace(blk, mv(blk, dy))
# aft edge, the plane outlines
t = t.replace(f'{fmt(AFT0 + OY)})', f'{fmt(AFT + OY)})')
def zfix(zm):
    return re.sub(r'\(xy ([\d.\-]+) ' + re.escape(fmt(AFT0 + OY)) + r'\)', lambda q: f'(xy {q.group(1)} {fmt(AFT + OY)})', zm.group(0))
t = re.sub(r'\n\t\(zone\b.*?\n\t\)', zfix, t, flags=re.S)
# back-silk art beyond the new aft edge goes (the back silk is redrawn in its own pass)
dropped = 0
def bfix(gm):
    global dropped
    g = gm.group(0)
    if '(layer "B.SilkS")' not in g: return g
    xs = [float(v) for v in re.findall(r'\((?:start|end|center|xy|at) ([\d.\-]+) [\d.\-]+', g)]
    ys = [float(v) - OY for v in re.findall(r'\((?:start|end|center|xy|at) [\d.\-]+ ([\d.\-]+)', g)]
    onboard = xs and all(OX <= x <= OX + 60 for x in xs)
    if onboard and max(ys) > AFT - 0.2: dropped += 1; return ''
    return g
t = re.sub(r'\n\t\((?:gr_line|gr_circle|gr_poly|gr_text)\b.*?\n\t\)', bfix, t, flags=re.S)
open(OUT, 'w').write(t)
print(f'moved {n} footprints and {len(cu_shift)} copper items; aft edge {AFT0} -> {AFT}; back-silk items dropped: {dropped}')
LBLS = {r: [v[0], v[1] - shift['can'], v[2]] for r, v in LBL.items()}
json.dump(dict(shift=shift, aft=AFT, band=band, labels=LBLS), open('close_report.json', 'w'))
if '--diag' in sys.argv:
    A0 = ras['pyro'] | ras['flight'] | up(ras['comms'], int(round(shift['comms'] / c.res)))
    for k in (0, 1, 10):
        hit = A0 & up(ras['can'], k); ys, xs = np.nonzero(hit)
        if len(ys): print('CAN up', k * c.res, 'hits at x', round(xs.min() * c.res, 2), '-', round(xs.max() * c.res, 2), 'y', round(c.y0 + ys.min() * c.res, 2), '-', round(c.y0 + ys.max() * c.res, 2), len(ys))
    for nm in ('pyro', 'flight', 'comms'):
        r = ras[nm] if nm != 'comms' else up(ras['comms'], int(round(shift['comms'] / c.res)))
        print(nm, (r & up(ras['can'], 1)).sum())
    sys.exit()
