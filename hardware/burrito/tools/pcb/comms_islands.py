"""Comms band islands, one per IC or connector, from the schematic. Edge connectors anchor their islands; variants by
the big part's turn are all kept for the tessellator.  python3 comms_islands.py NAME"""
import sys, json, time
sys.path.insert(0, '.')
from isl import load, netrefs, crt_at
from solve import Island, untangle
from card import card
s, P = load('out5T.kicad_pcb'); NR = netrefs(P)

# U401 pins in its own frame (LQFP-64): targets for the parts that serve one pin
def pin(n):
    return [pd['g'].centroid.coords[0] for pd in P['U401'].pads if pd['name'] == str(n)][0]
def dec(vdd, vss, net='COMMS_3V3'):
    return {net: [pin(vdd)], 'GND': [pin(vss)]}

ISL = {
 # LoRa: J4601 on the left edge; the Wio's RF pin (10) next to it, D4601 on the line; 470R at the module (Seeed);
 # 10 uF + 100 nF at VCC_IN
 'radio': dict(anchor='U4606', edge='x0', conn='J4601',
     refs=['U4606', 'J4601', 'D4601', 'C4611', 'C4612', 'C4613', 'R4614', 'R4615', 'R4616', 'R4617', 'R4621',
           'C4601', 'C4603', 'C4604', 'R4604', 'R4605'],
     order=['J4601', 'D4601', 'C4611', 'C4612', 'C4613', 'R4617', 'R4614', 'R4615', 'R4616', 'R4621', 'R4604', 'R4605',
            'C4601', 'C4604', 'C4603'],
     w={'LORA_RF_SUBG': 10.0, 'LORA_SCK_MOD': 3.0, 'LORA_MOSI_MOD': 3.0, 'LORA_MISO_MOD': 3.0, 'LORA_NCS_MOD': 3.0,
        'COMMS_3V3': 1.5}),
 # GNSS: J4501 on the right edge; RF pin (11) next to it, D4501 on the line; caps at VCC (7, 8)
 'gnss': dict(anchor='U4504', edge='x1', conn='J4501',
     refs=['U4504', 'J4501', 'D4501', 'C4501', 'C4503', 'C4504', 'C4505', 'C4506', 'R4504', 'TP14'],
     order=['J4501', 'D4501', 'C4505', 'C4506', 'C4503', 'C4504', 'C4501', 'R4504', 'TP14'],
     w={'GNSS_RF': 10.0, 'COMMS_3V3': 2.0, 'GNSS_RESET_N': 1.5}),
 # USB-C on the right edge, its edge line on the board edge (x 56.3 as now); ESD, then 22R, CC pull-downs
 'usb': dict(anchor='J4401', edge='usb', fixed_rot=90,
     refs=['J4401', 'D4401', 'R4405', 'R4406', 'R4401', 'R4402', 'C4401', 'C4402', 'TP16'],
     order=['D4401', 'R4405', 'R4406', 'R4401', 'R4402', 'C4401', 'C4402', 'TP16'],
     w={'USB_CONN_D+': 4.0, 'USB_CONN_D-': 4.0, 'USB_CC1': 2.0, 'USB_CC2': 2.0, 'USB_VBUS': 2.0, 'USB_D+': 2.0, 'USB_D-': 2.0},
     targets={'USB_D+': [(-13.0, -5.5)], 'USB_D-': [(-13.0, -5.5)]},
     # ESD in the upper half, by the upper VBUS pins; the VBUS caps by the lower ones (keeps the pair off the GNSS RF)
     reft={'D4401': {'USB_VBUS': [(-6.0, -3.0)], 'USB_CONN_D+': [(-4.5, -0.75)], 'USB_CONN_D-': [(-4.5, -0.25)]},
           'C4401': {'USB_VBUS': [(-4.5, 2.4)]}, 'C4402': {'USB_VBUS': [(-4.5, 2.4)]}}),     # the pair leaves up and inboard, away from GNSS RF
 # comms MCU: one 100 nF per VDD pin at its VSS neighbour, VCAP at 30 and 62, VDDA at 13, HSE crystal at 5/6
 'mcu': dict(anchor='U401',
     refs=['U401', 'Y401', 'C415', 'C416', 'C404', 'C410', 'C401', 'C406', 'C402', 'C409', 'C403', 'C407', 'C412', 'C414',
           'R401', 'C411', 'C413', 'R1208', 'R1209', 'R4203', 'TP15'],
     order=['Y401', 'C415', 'C416', 'C404', 'C410', 'C401', 'C402', 'C409', 'C403', 'C407', 'C412', 'C414', 'R401',
            'C411', 'C413', 'C406', 'R1208', 'R1209', 'R4203', 'TP15'],
     reft={'C404': dec(64, 63), 'C401': dec(48, 47), 'C402': dec(32, 31), 'C403': dec(19, 18), 'C407': {'COMMS_3V3': [pin(1)]},
           'C406': dec(48, 47), 'C410': dec(62, 63, 'COMMS_VCAP'), 'C409': dec(30, 31, 'COMMS_VCAP'),
           'C412': dec(13, 12, 'COMMS_VDDA'), 'C414': dec(13, 12, 'COMMS_VDDA')},
     w={'COMMS_HSE_IN': 6.0, 'COMMS_HSE_OUT': 6.0, 'COMMS_VDDA': 2.0, 'USB_VBUS_PRESENT': 2.0, 'COMMS_BOOT0': 2.0,
        'COMMS_VCAP': 3.0, 'COMMS_3V3': 0.5}),
 # comms reset: TPS3808 with its caps and pull-ups, the Tag-Connect, the GND hook
 'reset': dict(anchor='U4201', refs=['U4201', 'C4201', 'C4202', 'C4203', 'R4201', 'R4202', 'J4201', 'TP13'],
     order=['C4201', 'C4203', 'R4201', 'R4202', 'C4202', 'J4201', 'TP13'],
     w={'COMMS_NRST': 3.0, 'COMMS_MR_N': 2.0, 'COMMS_3V3': 1.5}),
 # flight <-> comms UART translator (TXU0202), its two supply caps and pull-ups
 'uart': dict(anchor='U4301', refs=['U4301', 'C4301', 'C4302', 'C4306', 'R4302', 'R4303'],
     order=['C4301', 'C4302', 'R4302', 'R4303', 'C4306'],
     w={'FLIGHT_3V3': 1.0, 'COMMS_3V3': 2.0, 'COMMS_TO_FLIGHT': 2.0, 'CC_FLIGHT_TO_COMMS': 2.0}),
 # reset-request translator (TXU0101)
 'rreq': dict(anchor='U4302', refs=['U4302', 'C4303', 'C4304', 'R4301'], order=['C4303', 'C4304', 'R4301'],
     w={'FLIGHT_3V3': 1.0, 'COMMS_3V3': 2.0, 'COMMS_RESET_REQUEST': 2.0}),
}

WIN = {'radio': 19, 'gnss': 17, 'usb': 14, 'mcu': 16, 'reset': 14, 'uart': 10, 'rreq': 10}
# the comms core: the MCU island with the reset, Tag-Connect and both translators tucked round it (each stays its own group)
_m, _r, _u, _q = ISL['mcu'], ISL['reset'], ISL['uart'], ISL['rreq']
ISL['core'] = dict(anchor='U401', refs=_m['refs'] + _r['refs'] + _u['refs'] + _q['refs'],
    order=_m['order'][:11] + ['U4201', 'C4201', 'C4203', 'R4201', 'R4202', 'U4301', 'C4301', 'C4302', 'R4302', 'R4303',
                              'U4302', 'C4303', 'C4304', 'R4301'] + _m['order'][11:] + ['J4201', 'C4202', 'C4306', 'TP13'],
    reft=_m['reft'], w={**_m['w'], **_r['w'], **_u['w'], **_q['w'], 'COMMS_SWDIO': 1.0, 'COMMS_SWCLK': 1.0, 'COMMS_SWO': 1.0,
                        'CC_COMMS_TO_FLIGHT': 1.5, 'CC_FLIGHT_TO_COMMS': 1.5, 'COMMS_3V3': 0.5})
WIN['core'] = 17
def solve(name, d):
    res = []
    a = d['anchor']; arot = d.get('fixed_rot', 0)
    cb = crt_at(P[a], 0, 0, arot).bounds
    lim = None
    if d.get('edge') == 'usb': lim = (-60, -60, (60 - 0.4) - P[a].x, 60)     # nothing past the edge but J4401
    orders = [d['order'], [d['order'][0]] + list(reversed(d['order'][1:]))]
    lams = (0.05, 0.15)
    variants = [(arot, None, None)]
    if d.get('conn'):                     # module islands: the module anchors, its SMA goes on the edge side
        c = d['conn']; orders = [d['order']]; lams = (0.08,)
        variants = []
        for r in (0, 90, 180, 270):
            mb = crt_at(P[a], 0, 0, r).bounds; w = crt_at(P[c], 0, 0, 0).bounds; sw = w[2] - w[0]
            if d['edge'] == 'x0':
                variants.append((r, 'flush', ({c: {'x0': mb[0]}}, (mb[0], -60, 60, 60))))
                variants.append((r, 'beside', ({c: {'x1': mb[0] - 0.1}}, (mb[0] - 0.1 - sw, -60, 60, 60))))
            else:
                variants.append((r, 'flush', ({c: {'x1': mb[2]}}, (-60, -60, mb[2], 60))))
                variants.append((r, 'beside', ({c: {'x0': mb[2] + 0.1}}, (-60, -60, mb[2] + 0.1 + sw, 60))))
    for rot, kind, lk in variants:
        lock, lim2 = (lk if lk else ({}, lim))
        rots = {d['conn']: [0]} if d.get('conn') else {}
        for order in orders:
            for lam in lams:
                I = Island(P, d['refs'], a, (0.0, 0.0, rot), weights=d['w'], window=WIN.get(name, 16), lam=lam, netrefs=NR,
                           limit=lim2, rots=rots, reft=d.get('reft'), lock=lock, targets=d.get('targets'))
                try: I.place(order, passes=2)
                except RuntimeError as e: print(name, rot, kind, 'no fit', e, flush=True); continue
                untangle(I)
                r = I.report(); r.update(rot=rot, lam=lam, bigrot=rot if kind else None, flush=kind == 'flush')
                res.append((r, {k: list(v) for k, v in I.pose.items()}))
                print(name, r, flush=True)
    return res

if __name__ == '__main__':
    name = sys.argv[1]; d = ISL[name]; t0 = time.time()
    res = solve(name, d)
    # best per variant (big part's turn, flush), by crossings then packing
    best = {}
    for r, pz in res:
        k = f"{r['bigrot']}/{int(r['flush'])}/{r['rot']}"
        if k not in best or (r['cross'], -r['pack_bbox']) < (best[k][0]['cross'], -best[k][0]['pack_bbox']): best[k] = (r, pz)
    top = min(best.values(), key=lambda x: (x[0]['cross'], -x[0]['pack_bbox']))
    json.dump(dict(best=top, variants=best), open(f'cm_{name}.json', 'w'))
    for k, (r, pz) in sorted(best.items()):
        I = Island(P, d['refs'], d['anchor'], tuple(pz[d['anchor']]), netrefs=NR, fixed={q: tuple(v) for q, v in pz.items()})
        card(I, f'cm_{name}_{k.replace("/", "_")}.png', f'{name} {k}: {r}')
    print(name, 'BEST', top[0], f'{time.time() - t0:.0f} s')
