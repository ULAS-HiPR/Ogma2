"""CAN·port band islands: each CAN channel (connector, ESD, termination, transceiver, peer LED), the CAN power switch,
the external port with its switch, the sounder, the indicators.  python3 can_islands.py NAME"""
import sys, json, time
sys.path.insert(0, '.')
from isl import load, netrefs, crt_at
from solve import Island, untangle
from card import card
s, P = load('out3.kicad_pcb')
# silk labels as parts: each a text box with a 0.15 mm margin, tied to its LED by a pull (no copper: nets LBL_*)
from labels import add_labels
LABELS = add_labels(P)
NR = netrefs(P)

ISL = {
 # each channel: ESD and the 120R at the connector, in line to the transceiver; the peer LED beside the connector (D-1Dec.6)
 'can1': dict(anchor='J501', edge='x0', flat=True, refs=['J501', 'D501', 'R510', 'U503', 'C505', 'C509', 'R504', 'R506', 'R516', 'F501', 'D503', 'R518', 'LBL_D503'],
     order=['D501', 'R510', 'U503', 'C505', 'R516', 'F501', 'D503', 'LBL_D503', 'R518', 'R504', 'R506', 'C509'],
     w={'LBL_D503': 6.0, 'CAN+': 4.0, 'CAN-': 4.0, 'CAN_REF': 3.0, 'Net-(F501-Pad1)': 3.0, 'Net-(D503-A)': 3.0, 'CAN_3V3': 1.5, 'CAN_TX': 1.5, 'CAN_RX': 1.5}),
 'can2': dict(anchor='J502', edge='x0', flat=True, refs=['J502', 'D502', 'R515', 'U505', 'C506', 'C510', 'R511', 'R512', 'R517', 'F502', 'D504', 'R519', 'LBL_D504'],
     order=['D502', 'R515', 'U505', 'C506', 'R517', 'F502', 'D504', 'LBL_D504', 'R519', 'R511', 'R512', 'C510'],
     w={'LBL_D504': 6.0, 'CAN2+': 4.0, 'CAN2-': 4.0, 'CAN2_REF': 3.0, 'Net-(F502-Pad1)': 3.0, 'Net-(D504-A)': 3.0, 'CAN_3V3': 1.5, 'CAN2_TX': 1.5, 'CAN2_RX': 1.5}),
 # CAN power switch (TPS2553) with its limit resistor, enable pull-down, output link and caps
 'canpwr': dict(anchor='U501', refs=['U501', 'R501', 'R502', 'R503', 'C501', 'C502', 'TP18', 'R505', 'R509'],
     order=['C501', 'R502', 'R501', 'C502', 'R503', 'R505', 'R509', 'TP18'],
     w={'CAN_ILIM': 3.0, 'CAN_SWITCH_OUT': 3.0, 'CAN_POWER_EN': 2.0, 'CAN_3V3': 1.5}),
 # external port J102 with its own TPS2553 and pull-ups
 'ext': dict(anchor='J102', edge='x1', fixed={'LBL_J102': None}, refs=['J102', 'LBL_J102', 'U7001', 'C7001', 'C7002', 'R7001', 'R7002', 'R7003', 'R7004', 'R7005', 'R7006', 'R7007', 'R7008', 'TP17'],
     order=['U7001', 'C7001', 'R7004', 'R7001', 'C7002', 'R7002', 'R7005', 'R7006', 'R7008', 'R7003', 'R7007', 'TP17'],
     w={'EXT_3V3_ILIM': 3.0, 'EXT_3V3_PRELINK': 3.0, 'EXT_3V3': 2.0, 'EXT_SCL': 1.5, 'EXT_SDA': 1.5, 'EXT_IO2': 1.5}),
 # sounder: low-side FET, flyback diode, gate resistors
 'buzz': dict(anchor='BZ9001', refs=['BZ9001', 'Q9001', 'D9002', 'R9002', 'R9003'], order=['Q9001', 'D9002', 'R9003', 'R9002'],
     w={'BUZZER_LOW': 3.0, 'BUZZER_GATE': 3.0}),
 # status LEDs, the inverter and their resistors
 'leds': dict(anchor='U9101', refs=['U9101', 'C9101', 'D9001', 'D9101', 'D9201', 'D9301', 'R9001', 'R9004', 'R9101', 'R9102', 'R9201', 'R9301',
                                    'LBL_D9001', 'LBL_D9101', 'LBL_D9201', 'LBL_D9301'],
     order=['C9101', 'R9101', 'D9101', 'LBL_D9101', 'R9001', 'D9001', 'LBL_D9001', 'R9102', 'R9201', 'D9201', 'LBL_D9201', 'R9301', 'D9301',
            'LBL_D9301', 'R9004'],
     w={'LBL_D9001': 6.0, 'LBL_D9101': 6.0, 'LBL_D9201': 6.0, 'LBL_D9301': 6.0, 'FLIGHT_STATUS_LED1_A': 3.0, 'FLIGHT_STATUS_LED2_A': 3.0, 'COMMS_STATUS_LED_A': 3.0, 'PWR_LED_A': 3.0, 'FLIGHT_NOT_READY': 3.0,
        'FLIGHT_STATUS_LED1': 2.0}),
}
WIN = {'can1': 28, 'can2': 28, 'ext': 13, 'buzz': 10, 'leds': 10, 'canpwr': 9}

if __name__ == '__main__':
    name = sys.argv[1]; d = ISL[name]; t0 = time.time(); res = []
    a = d['anchor']; arot = P[a].rot if d.get('edge') else 0
    cb = crt_at(P[a], 0, 0, arot).bounds
    lim = None
    if d.get('edge') == 'x0': lim = (cb[0], -60, 60, 60)
    if d.get('flat'): lim = (cb[0], cb[1] - 1.5, 60, cb[3] + 1.5)   # a strip no taller than its connector
    if d.get('edge') == 'x1': lim = (-60, -60, cb[2], 60)
    for order in (d['order'], list(reversed(d['order']))):
        for lam in (0.05, 0.15):
            from labels import J102_LABEL_POSE
            fx = {'LBL_J102': J102_LABEL_POSE} if 'fixed' in d else None
            I = Island(P, d['refs'], a, (0.0, 0.0, arot), weights=d['w'], window=WIN.get(name, 10), lam=lam, netrefs=NR, limit=lim, fixed=fx)
            try: I.place(order, passes=2)
            except RuntimeError as e: print(name, 'no fit', e, flush=True); continue
            untangle(I)
            r = I.report(); r.update(rot=arot, lam=lam, bigrot=None, flush=False)
            res.append((r, {k: list(v) for k, v in I.pose.items()}))
            print(name, r, flush=True)
    best = min(res, key=lambda x: (x[0]['cross'], -x[0]['pack_bbox']))
    json.dump(dict(best=best, variants={'None/0/0': best}), open(f'cn_{name}.json', 'w'))
    I = Island(P, d['refs'], a, tuple(best[1][a]), netrefs=NR, fixed={k: tuple(v) for k, v in best[1].items()})
    card(I, f'cn_{name}.png', f'{name}: {best[0]}')
    print(name, 'BEST', best[0], f'{time.time() - t0:.0f} s')
