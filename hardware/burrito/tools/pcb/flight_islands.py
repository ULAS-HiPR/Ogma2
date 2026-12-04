"""Flight band islands, one per IC from the schematic (the supervisors share one; the rail dividers make one).
python3 flight_islands.py NAME"""
import sys, json, time
sys.path.insert(0, '.')
from isl import load, netrefs, crt_at
from solve import Island, untangle
from card import card
s, P = load('out3.kicad_pcb'); NR = netrefs(P)

def pin(n, ref='U201'):
    return [pd['g'].centroid.coords[0] for pd in P[ref].pads if pd['name'] == str(n)][0]
def dec(vdd, vss, net='FLIGHT_3V3'):
    return {net: [pin(vdd)], 'GND': [pin(vss)]}

def sensor(anchor, local, extra_w=None, order=None):
    refs = sorted(r for r, p in P.items() if p.sheet == P[anchor].sheet)
    w = {local: 3.0}
    for r in refs:
        for pd in P[r].pads:
            if pd['net'].endswith('_DAMP'): w[pd['net']] = 3.0
    w.update(extra_w or {})
    rest = [r for r in refs if r != anchor]
    rest.sort(key=lambda r: (not r.startswith('C'), r))
    return dict(anchor=anchor, refs=refs, order=order or rest, w=w)

ISL = {
 # flight MCU: one 100 nF per VDD pin at its VSS neighbour, VCAP at 48 and 98, VDDA at 21/22, VBAT at 6,
 # HSE crystal at 12/13 and LSE at 8/9 (AN2867), the reset-memory and strobe parts and the three PA test pads
 'mcu': dict(anchor='U201',
     refs=['U201', 'Y201', 'C215', 'C216', 'Y202', 'C217', 'C218', 'C201', 'C202', 'C203', 'C204', 'C205', 'C208', 'C206',
           'C209', 'C210', 'C212', 'C214', 'C211', 'C213', 'R201', 'C207', 'C219', 'D201', 'C220', 'D202', 'R202', 'R204',
           'TP8', 'R203', 'R205', 'TP9', 'TP10', 'TP11', 'TP12'],
     order=['Y201', 'C215', 'C216', 'Y202', 'C217', 'C218', 'C201', 'C202', 'C203', 'C204', 'C205', 'C208', 'C209', 'C210',
            'C212', 'C214', 'R201', 'C211', 'C213', 'C207', 'C219', 'D201', 'C206', 'C220', 'D202', 'R202', 'R204', 'TP8',
            'R203', 'R205', 'TP9', 'TP10', 'TP11', 'TP12'],
     reft={'C201': dec(11, 10), 'C202': dec(28, 27), 'C203': dec(50, 49), 'C204': dec(73, 74), 'C205': dec(75, 74),
           'C208': dec(100, 99), 'C206': dec(73, 74), 'C209': dec(48, 49, 'FLIGHT_VCAP'), 'C210': dec(98, 99, 'FLIGHT_VCAP'),
           'C212': dec(21, 20, 'FLIGHT_VDDA'), 'C214': dec(22, 20, 'FLIGHT_VDDA'), 'C207': dec(6, 10, 'FLIGHT_VBAT')},
     w={'FLIGHT_HSE_IN': 6.0, 'FLIGHT_HSE_OUT': 6.0, 'FLIGHT_LSE_IN': 6.0, 'FLIGHT_LSE_OUT': 6.0, 'FLIGHT_VCAP': 3.0,
        'FLIGHT_VDDA': 2.0, 'FLIGHT_VBAT': 2.0, 'RESET_MEMORY': 2.0, 'TP_STROBE': 1.0, 'TP_STROBE_PAD': 1.5,
        'TP_PA9': 1.0, 'TP_PA11': 1.0, 'TP_PA12': 1.0}),
 # flight reset: TPS3808 supervisor, TPS3430 watchdog, the Tag-Connect and their parts
 'reset': dict(anchor='U2301', refs=['U2301', 'U2302', 'J2301', 'C2301', 'C2302', 'C2303', 'R2301', 'R2302', 'R2303',
           'R2310', 'R2311', 'TP5', 'TP6', 'TP7'],
     order=['C2301', 'C2303', 'R2301', 'R2302', 'U2302', 'C2302', 'R2310', 'R2311', 'TP7', 'J2301', 'R2303', 'TP5', 'TP6'],
     w={'FLIGHT_MR_N': 2.0, 'FLIGHT_NRST': 2.0, 'WATCHDOG_CWD': 2.0, 'SUPERVISOR_WDI': 1.5, 'FLIGHT_BOOT0': 1.0}),
 # NOR flash: 22R at CLK, pull-ups at their pins, decoupling at VCC
 'nor': dict(anchor='U3604', refs=['U3604', 'C3603', 'C3604', 'C3605', 'C3606', 'R3605', 'R3606', 'R3607', 'R3608', 'R3609', 'R3610'],
     order=['C3604', 'C3605', 'C3606', 'C3603', 'R3609', 'R3605', 'R3606', 'R3610', 'R3607', 'R3608'],
     w={'NOR_CLK_DAMP': 3.0}),
 'st': sensor('U3104', 'ST_3V3'),
 'tdk': sensor('U3204', 'TDK_3V3'),
 'hg': sensor('U3304', 'HG_3V3'),
 'bmp': sensor('U3403', 'BMP_3V3'),
 'te': sensor('U3503', 'TE_3V3'),
 'mag': sensor('U3701', 'MAG_3V3'),
 # rail dividers to the flight ADC: three ladders, each with its 10 nF at the ADC node
 'rail': dict(anchor='R8003', refs=['R8003', 'R8002', 'R8001', 'C8001', 'R8006', 'R8005', 'R8004', 'C8002', 'R8009', 'R8008', 'R8007', 'C8003'],
     order=['R8002', 'C8001', 'R8001', 'R8006', 'R8005', 'C8002', 'R8004', 'R8009', 'R8008', 'C8003', 'R8007'],
     w={'ADC_VEHICLE_VBAT': 3.0, 'ADC_FLIGHT_3V3': 3.0, 'ADC_PYRO_RAIL': 3.0, 'VEHICLE_VBAT_MID': 3.0, 'FLIGHT_3V3_MID': 3.0,
        'PYRO_RAIL_MID': 3.0}),
 # continuity mux (from the pyro band): TMUX1511, its scaling dividers, the ADC-side resistors and test pads
 'mux': dict(anchor='U6901', refs=['U6901', 'C6901', 'R6916', 'R6917', 'R6926', 'R6927', 'R6936', 'R6937', 'R6714', 'R6724',
           'R6734', 'TP1', 'TP2', 'TP3'],
     order=['C6901', 'R6916', 'R6926', 'R6936', 'R6917', 'R6927', 'R6937', 'R6714', 'R6724', 'R6734', 'TP3', 'TP1', 'TP2'],
     w={'PYRO1_CONT_SCALED': 3.0, 'PYRO2_CONT_SCALED': 3.0, 'PYRO3_CONT_SCALED': 3.0, 'ADC_PYRO1_CONTINUITY': 2.0,
        'ADC_PYRO2_CONTINUITY': 2.0, 'ADC_PYRO3_CONTINUITY': 2.0}),
}
# the MCU core without the slow extras; they become their own small islands, placed by their pins
_core = ['U201', 'Y201', 'C215', 'C216', 'Y202', 'C217', 'C218', 'C201', 'C202', 'C203', 'C204', 'C205', 'C208', 'C206',
         'C209', 'C210', 'C212', 'C214', 'C211', 'C213', 'R201', 'C207']
ISL['core'] = dict(ISL['mcu'], refs=_core, order=[r for r in ISL['mcu']['order'] if r in _core])
ISL['vbat'] = dict(anchor='C219', refs=['C219', 'D201'], order=['D201'], w={'FLIGHT_VBAT': 3.0})
ISL['rmem'] = dict(anchor='C220', refs=['C220', 'D202', 'R202', 'R204', 'TP8'], order=['D202', 'R202', 'R204', 'TP8'],
                   w={'RESET_MEMORY': 3.0, 'Net-(D202-K)': 3.0})
ISL['strobe'] = dict(anchor='TP9', refs=['TP9', 'R203', 'R205'], order=['R203', 'R205'], w={'TP_STROBE_PAD': 3.0})
ISL['pa'] = dict(anchor='TP11', refs=['TP11', 'TP10', 'TP12'], order=['TP10', 'TP12'], w={})
# the rail dividers split: the pyro-rail ladder goes to the corridor edge, the other two stay by the ADC
ISL['railp'] = dict(anchor='R8008', refs=['R8008', 'R8007', 'R8009', 'C8003'], order=['R8007', 'R8009', 'C8003'],
                    w={'PYRO_RAIL_MID': 3.0, 'ADC_PYRO_RAIL': 3.0})
ISL['railv'] = dict(anchor='R8003', refs=['R8003', 'R8002', 'R8001', 'C8001', 'R8006', 'R8005', 'R8004', 'C8002'],
                    order=['R8002', 'C8001', 'R8001', 'R8006', 'R8005', 'C8002', 'R8004'],
                    w={'ADC_VEHICLE_VBAT': 3.0, 'ADC_FLIGHT_3V3': 3.0, 'VEHICLE_VBAT_MID': 3.0, 'FLIGHT_3V3_MID': 3.0})
WIN = {'railp': 6, 'railv': 9, 'core': 15, 'vbat': 6, 'rmem': 7, 'strobe': 6, 'pa': 5, 'mcu': 16, 'reset': 13, 'nor': 13, 'rail': 11, 'mux': 13}

if __name__ == '__main__':
    name = sys.argv[1]; d = ISL[name]; t0 = time.time(); res = []
    a = d['anchor']
    orders = [d['order'], list(reversed(d['order']))] if name not in ('mcu', 'core') else [d['order']]
    for order in orders:
        for lam in (0.05, 0.15):
            I = Island(P, d['refs'], a, (0.0, 0.0, 0), weights=d['w'], window=WIN.get(name, 9), lam=lam, netrefs=NR,
                       reft=d.get('reft'))
            try: I.place(order, passes=2)
            except RuntimeError as e: print(name, 'no fit', e, flush=True); continue
            untangle(I)
            r = I.report(); r.update(rot=0, lam=lam, bigrot=None, flush=False)
            res.append((r, {k: list(v) for k, v in I.pose.items()}))
            print(name, r, flush=True)
    best = min(res, key=lambda x: (x[0]['cross'], -x[0]['pack_bbox']))
    json.dump(dict(best=best, variants={'None/0/0': best}), open(f'fl_{name}.json', 'w'))
    I = Island(P, d['refs'], a, tuple(best[1][a]), netrefs=NR, fixed={k: tuple(v) for k, v in best[1].items()})
    card(I, f'fl_{name}.png', f'{name}: {best[0]}')
    print(name, 'BEST', best[0], f'{time.time() - t0:.0f} s')
