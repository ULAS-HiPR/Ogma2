"""Power band islands, one per IC or connector, from the schematic. Each solved at four anchor turns (connectors
keep theirs), the best kept by crossings, then packing."""
import sys, json, time
sys.path.insert(0, '.')
from isl import load, netrefs, crt_at
from solve import Island
from card import card
s, P = load('base2.kicad_pcb'); NR = netrefs(P)
ISL = {
 # source path (block template: J101 -> Q101 -> U101; Q101's drain close to U101's input; C1002 at IN_SYS; R_ILIM short)
 'entry': dict(anchor='J101', fixed_rot=True, edge='bottom',
     refs=['J101','Q101','Q102','U101','C1001','C1002','C1004','C1005','R1001','R1002','R1003','R1004','R1005','R1006',
           'R1007','R1008','R1009','R1010','R1011','TP32','TP33','TP28'],
     order=['Q101','U101','C1002','C1004','C1005','Q102','R1005','C1001','R1009','R1006','R1001','R1002','R1003','R1004',
            'R1007','R1008','R1010','R1011','TP32','TP33','TP28'],
     w={'VBAT_BURRITO_INPUT': 3.0, 'ENERGY_TAP': 3.0, 'BAT_BLOCK_GATE': 2.0, 'BAT_ILIM': 4.0, 'BAT_SLEW': 2.0, 'BAT_IMON': 2.0}),
 # shunt + INA228 (Kelvin from R7101's inner pad edges through R7102 / R7103 / C7101; 0.1 uF at the INA228)
 'shunt': dict(anchor='U7101', refs=['U7101','R7101','R7102','R7103','C7101','R7104','C7102','R7105','C7103','TP24'],
     order=['C7103','R7102','R7103','C7101','R7101','R7104','C7102','R7105','TP24'],
     w={'BURRITO_IN_PLUS': 3.0, 'BURRITO_IN_MINUS': 3.0, 'VBAT_SHUNT_IN': 2.0, 'VBAT_PROTECTED': 2.0, 'BURRITO_MON_3V3': 4.0}),
 # buck (input caps tight between VIN and PGND; FB divider at FB; 1 uF on VCC close)
 'buck': dict(anchor='U1301', refs=['U1301','C1303','C1304','C1301','C1305','C1306','R1301','R1302','R1303','R1304','C1302','TP19','TP23'],
     order=['C1303','C1304','C1301','C1305','C1306','R1302','R1301','R1303','C1302','R1304','TP19','TP23'],
     w={'VBAT_PROTECTED': 4.0, 'BUCK_VCC': 4.0, 'BUCK_FB': 3.0, 'BUCK_RT': 2.0, '4V_PRE': 2.0}),
 # held core (0.1 uF at IN, the can at OUT, set resistors close, R_IMON close)
 'held': dict(anchor='U1401', refs=['U1401','C1401','C1402','C1403','R1401','R1402','R1403','R1404','R1405','R1406','R1210','R1204','TP26'],
     order=['C1401','C1403','C1402','R1406','R1401','R1402','R1403','R1404','R1210','R1204','R1405','TP26'],
     w={'4V_PRE': 3.0, 'CORE_HELD_4V': 3.0, 'CORE_SLEW': 3.0, 'CORE_IMON': 3.0, 'CORE_OV_DIV': 2.0, 'CORE_PG_DIV': 2.0, 'CORE_INPUT_EN': 2.0}),
 # the two TPS7A91 LDOs (caps grounded together at GND; FB top at the output cap; NR at its pin)
 'ldo_f': dict(anchor='U1701', refs=['U1701','C1701','C1702','C1703','C1704','C1705','C1706','R1701','R1702','R1703','R1704','TP29','TP25'],
     order=['C1703','C1705','C1706','C1701','R1701','R1702','C1702','R1704','C1704','R1703','TP29','TP25'],
     w={'CORE_HELD_4V': 3.0, 'FLIGHT_3V3_PRELINK': 3.0, 'FLIGHT_LDO_NR': 4.0, 'FLIGHT_LDO_FB': 3.0}),
 'ldo_c': dict(anchor='U1801', refs=['U1801','C1801','C1802','C1803','C1804','C1805','C1806','R1801','R1802','R1803','R1804','TP27','TP30'],
     order=['C1803','C1805','C1806','C1801','R1801','R1802','C1802','R1804','C1804','R1803','TP27','TP30'],
     w={'COMMS_LDO_IN': 3.0, 'COMMS_3V3_PRELINK': 3.0, 'COMMS_LDO_NR': 4.0, 'COMMS_LDO_FB': 3.0}),
 # comms limiter (TPS2553) with the comms-enable divider at its EN
 'limit': dict(anchor='U1501', refs=['U1501','C1501','C1502','R1501','R1503','R1504','R1205','R1211','TP20'],
     order=['C1501','R1504','R1501','C1502','R1503','R1205','R1211','TP20'],
     w={'4V_PRE': 3.0, 'COMMS_LDO_IN_ILIM': 4.0, 'COMMS_LDO_IN_PRELINK': 3.0, 'FLIGHT_COMMS_EN': 3.0}),
 # arm connector + its fuse at ENERGY_TAP
 'arm': dict(anchor='J6101', fixed_rot=True, edge='right', refs=['J6101','F6101'], order=['F6101'],
     w={'RECOVERY_ARM_FEED': 4.0}),
 # arm sense (TPS3700 and its divider)
 'armsense': dict(anchor='U6103', refs=['U6103','R6101','R6102','R6105','R6107','C6103','TP22'],
     order=['C6103','R6102','R6101','R6105','R6107','TP22'], w={'REC_ARM_DIV': 3.0, 'RECOVERY_ARM_VALID': 2.0}),
 # master enable (J103 loop, the LM4040 and its feed)
 'enable': dict(anchor='J103', fixed_rot=True, edge='bottom', refs=['J103','U1002','D1002','R1012','R1013','C1006'],
     order=['C1006','U1002','R1013','R1012','D1002'], w={'BAT_SHDN_N': 3.0, 'BAT_SWITCH_3V': 3.0, 'BAT_SW_RMID': 2.0, 'BAT_SW_DIODE': 2.0}),
 # power hold RC on BAT_SHDN_N
 'hold': dict(anchor='C1007', refs=['C1007','D1003','D1004','R1014','R1015','TP21'], order=['D1003','D1004','R1014','R1015','TP21'],
     w={'POWER_HOLD_RC': 3.0, 'FC_POWER_HOLD': 2.0}),
}
if __name__ == '__main__':
    name = sys.argv[1]; d = ISL[name]; t0 = time.time(); res = []
    a = d['anchor']; rots = [P[a].rot] if d.get('fixed_rot') else [0, 90, 180, 270]
    for rot in rots:
        lim = None
        I0 = Island(P, d['refs'], a, (0.0, 0.0, rot), netrefs=NR)
        cb = crt_at(P[a], 0, 0, rot).bounds
        if d.get('edge') == 'bottom': lim = (-40, -40, 40, cb[3])
        if d.get('edge') == 'right': lim = (-40, -40, cb[2], 40)
        for order in (d['order'], list(reversed(d['order']))):
            for lam in (0.05, 0.15):
                I = Island(P, d['refs'], a, (0.0, 0.0, rot), weights=d['w'], window=18, lam=lam, netrefs=NR, limit=lim)
                try: I.place(order, passes=2)
                except RuntimeError as e: print(name, rot, 'no fit', e, flush=True); continue
                from solve import untangle
                untangle(I)
                r = I.report(); r.update(rot=rot, lam=lam); res.append((r, {k: list(v) for k, v in I.pose.items()}))
                print(name, r, flush=True)
    best = min(res, key=lambda x: (x[0]['cross'], -x[0]['pack_bbox']))
    json.dump(dict(best=best, all=res), open(f'pw_{name}.json', 'w'))
    I = Island(P, d['refs'], a, tuple(best[1][a]), netrefs=NR, fixed={k: tuple(v) for k, v in best[1].items()})
    card(I, f'pw_{name}.png', f'{name}: {best[0]}')
    print(name, 'BEST', best[0], f'{time.time() - t0:.0f} s')
