"""Comms band: tessellate the solved comms islands between the flight band (forward) and the CAN band (aft).
Edge connectors keep today's x (J4601 left, J4501 and J4401 right); everything drops forward. Hard limits:
USB nets >= 10 mm from RF copper, the crystal >= 15 mm (Seeed); checked on pads and the RF pin-to-SMA line.
python3 band3.py NSHUFFLE SEED [radio_variant gnss_variant]"""
import sys, json, math, random, itertools
sys.path.insert(0, '.')
import numpy as np
from isl import load, netrefs, crt_at, PLANE, pads_at
from tess import Isl, Band, compose
s, P = load('out5T.kicad_pcb'); NR = netrefs(P)
TOP, BOT = 45.1, 74.3
EDGEW = 0.3                                            # courtyard to board edge (SMAs sit at 0.33 today)
names = ['radio', 'gnss', 'usb', 'mcu', 'reset', 'uart', 'rreq']
D = {n: json.load(open(f'cm_{n}.json')) for n in names}
inband = set().union(*[set(D[n]['best'][1]) for n in names])
def glob_of(refs):
    rs = set(refs); tht = {pd['net'] for r in refs for pd in P[r].pads if pd['typ'] == 'thru_hole' and pd['net']}
    return {n for n, rr in NR.items() if rr - rs and rr & rs and n not in PLANE and n not in tht}
def mk(n, poses):
    I = Isl(n, P, {r: tuple(v) for r, v in poses.items()}, glob_of(poses), fixed_rot=(0 if n in ('radio', 'gnss', 'usb') else None))
    if n == 'usb':                                    # J4401's courtyard runs past the edge by design: clip it there
        from shapely.geometry import box
        cut = box(-99, -99, 60 - EDGEW - 56.3 - 0.05, 99)
        I.crt = I.crt.intersection(cut); I.shape = I.shape.intersection(cut)
        if I.alw is not None: I.alw = I.alw.intersection(cut)
    return I
RFN = {'LORA_RF_SUBG', 'GNSS_RF'}; USBN = {'USB_D+', 'USB_D-', 'USB_CONN_D+', 'USB_CONN_D-'}
XTAL = {'COMMS_HSE_IN', 'COMMS_HSE_OUT'}
def fresh():
    b = Band(TOP, BOT, edge=EDGEW)
    for r, p in P.items():
        if r in inband: continue
        g = crt_at(p, p.x, p.y, p.rot)
        if g.bounds[3] < TOP or g.bounds[1] > BOT: continue
        b.occ = np.maximum(b.occ, b.c.raster(g))
    b.rf = []                                         # RF segments placed so far: (x0, y0, x1, y1)
    return b
def rf_segments(I, R, X, Y):
    """RF pin -> ESD -> SMA centre as straight segments, board frame."""
    pts = {}
    for n, (x, y) in I.pads_at(R, X, Y):
        if n in RFN: pts.setdefault(n, []).append((x, y))
    out = []
    for n, pl in pts.items():
        pl = sorted(pl, key=lambda p: p[0])
        for a, b in zip(pl, pl[1:]): out.append((a[0], a[1], b[0], b[1]))
        if len(pl) == 1: out.append((pl[0][0], pl[0][1], pl[0][0], pl[0][1]))
    return out
def segdist(px, py, seg):
    x0, y0, x1, y1 = seg; dx, dy = x1 - x0, y1 - y0; L = dx * dx + dy * dy
    t = np.clip(((px - x0) * dx + (py - y0) * dy) / L, 0, 1) if L > 0 else 0
    return np.hypot(px - (x0 + t * dx), py - (y0 + t * dy))
pull = {'FLIGHT_TO_COMMS': ('top', 1.0), 'COMMS_TO_FLIGHT': ('top', 1.0), 'COMMS_RESET_REQUEST': ('top', 1.0),
        'FLIGHT_3V3': ('top', 0.3), 'COMMS_STATUS_LED': ('bot', 0.5), 'CC_BRANCH_FAULT_N': ('bot', 0.5)}
W = {'LORA_SCK': 1.0, 'LORA_MOSI': 1.0, 'LORA_MISO': 1.0, 'LORA_NCS': 1.0, 'LORA_BUSY': 1.0, 'LORA_DIO1': 1.0,
     'LORA_RESET_N': 1.0, 'GNSS_RX': 1.0, 'GNSS_TX': 1.0, 'GNSS_PPS': 1.0, 'GNSS_RESET_N': 1.0, 'USB_D+': 2.0, 'USB_D-': 2.0,
     'COMMS_SWDIO': 1.0, 'COMMS_SWCLK': 1.0, 'COMMS_SWO': 1.0, 'COMMS_NRST': 1.0, 'CC_COMMS_TO_FLIGHT': 1.0,
     'CC_FLIGHT_TO_COMMS': 1.0, 'COMMS_MR_N': 1.0, 'USB_VBUS': 1.0}
EDGE = {'radio': ('J4601', 'x0', 0.33), 'gnss': ('J4501', 'x1', 59.67), 'usb': ('J4401', 'at', 56.3)}
def drop(b, I, R, depth_w=1.0):
    try: X, Y, bb = b.candidates(I, R, True)
    except ValueError: return None                    # taller than the band
    if I.name in EDGE:
        ref, side, v = EDGE[I.name]
        x, y, rot = compose(I.poses[ref], R, 0, 0)
        g = crt_at(P[ref], x, y, rot).bounds
        e = {'x0': X + g[0], 'x1': X + g[2], 'at': X + x}[side]
        k = np.abs(e - v) < 0.051; X, Y = X[k], Y[k]
    if len(X) == 0: return None
    th = math.radians(R); c, sn = math.cos(th), math.sin(th)
    ok = np.ones(len(X), bool)
    # keep-clear: USB and crystal pads against RF lines already placed, and RF lines against USB / crystal pads placed
    for n, (x, y) in I.pads:
        lim = 10.0 if n in USBN else 15.0 if n in XTAL else None
        if lim is None: continue
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        for sg in b.rf: ok &= segdist(px, py, sg) >= lim
    if I.name in ('radio', 'gnss'):
        for (n, (tx, ty)) in b.sens:
            lim = 10.0 if n in USBN else 15.0
            for sg in rf_segments(I, R, 0, 0):
                ok &= segdist(tx - X, ty - Y, sg) >= lim
    X, Y = X[ok], Y[ok]
    if len(X) == 0: return None
    cost = depth_w * ((Y + bb[3]) + 0.3 * (Y + (bb[1] + bb[3]) / 2))
    for n, (x, y) in I.pads:
        px, py = X + x * c + y * sn, Y - x * sn + y * c
        tg = b.portpts.get(n, [])
        if n in W and tg:
            cost = cost + 0.15 * W[n] * np.min([np.abs(px - tx) + np.abs(py - ty) for tx, ty in tg], axis=0)
        if n in pull:
            side, w = pull[n]
            cost = cost + 0.1 * w * (np.abs(py - TOP) if side == 'top' else np.abs(BOT - py))
    k = int(np.argmin(cost)); return float(cost[k]), R, float(X[k]), float(Y[k])
def run(isl, order):
    b = fresh(); b.sens = []; plc = {}
    for n in order:
        I = isl[n]
        cands = [c for c in (drop(b, I, R) for R in I.rots) if c]
        if not cands: return None
        c, R, X, Y = min(cands); b.add_fixed(I, R, X, Y); plc[n] = (R, X, Y)
        if n in ('radio', 'gnss'): b.rf += rf_segments(I, R, X, Y)
        b.sens += [(m, pt) for m, pt in I.pads_at(R, X, Y) if m in USBN or m in XTAL]
    bot = max(isl[n].at(*plc[n], 'crt').bounds[3] for n in plc)
    occ = np.full(600, TOP)
    for n in plc:
        g = isl[n].at(*plc[n], 'crt'); x0, y0, x1, y1 = g.bounds
        i0, i1 = max(int(x0 / 0.1), 0), min(int(x1 / 0.1), 600); occ[i0:i1] = np.maximum(occ[i0:i1], y1)
    port = 0.0
    for n, pts in b.portpts.items():
        if n in W and len(pts) > 1: port += W[n] * np.mean([abs(a[0] - c[0]) + abs(a[1] - c[1]) for a in pts for c in pts])
    return dict(bot=bot, mean=float(occ.mean()), port=port, plc=plc)
if __name__ == '__main__':
    random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1); NS = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    vr = sorted(D['radio']['variants']) if len(sys.argv) < 4 or sys.argv[3] == 'all' else sys.argv[3].split(',')
    vg = sorted(D['gnss']['variants']) if len(sys.argv) < 5 or sys.argv[4] == 'all' else sys.argv[4].split(',')
    fixed = {n: mk(n, D[n]['best'][1]) for n in ('usb', 'mcu', 'reset', 'uart', 'rreq')}
    rest = ['mcu', 'reset', 'uart', 'rreq']
    orders = [rest, ['mcu', 'uart', 'rreq', 'reset']] + [random.sample(rest, len(rest)) for _ in range(NS)]
    results = []
    for a in vr:
        for g in vg:
            isl = dict(fixed); isl['radio'] = mk('radio', D['radio']['variants'][a][1]); isl['gnss'] = mk('gnss', D['gnss']['variants'][g][1])
            best = None
            for first in (['radio', 'gnss', 'usb'], ['radio', 'usb', 'gnss']):
                for o in orders:
                    r = run(isl, first + o)
                    if r is None: continue
                    sc = r['bot'] + 0.3 * r['mean'] + 0.002 * r['port']
                    if best is None or sc < best[0]: best = (sc, r)
            if best:
                r = best[1]; results.append((best[0], a, g, r))
                print(f"radio {a:8s} gnss {g:8s} depth {r['bot'] - TOP:5.2f} mean {r['mean'] - TOP:5.2f} port {r['port']:6.0f}", flush=True)
            else: print(f'radio {a} gnss {g}: no fit', flush=True)
    results.sort(key=lambda x: x[0])
    out = [dict(score=sc, radio=a, gnss=g, depth=r['bot'] - TOP, mean=r['mean'] - TOP, port=r['port'],
                place={k: list(v) for k, v in r['plc'].items()}) for sc, a, g, r in results]
    json.dump(out, open(f'band3_s{sys.argv[2] if len(sys.argv) > 2 else 1}{sys.argv[5] if len(sys.argv) > 5 else ""}.json', 'w'))
    for o in out[:5]: print(o['radio'], o['gnss'], round(o['depth'], 2), round(o['mean'], 2), o['place'])
