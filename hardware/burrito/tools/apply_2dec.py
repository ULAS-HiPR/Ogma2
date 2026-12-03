#!/usr/bin/env python3
"""Apply D-2Dec.1 to Burrito's sheets: FLIGHT_COMMS_EN from a divider on 4V_PRE, R1205 100k over R1211 220k
(about 2.75 V at PC6), so the comms branch stays enabled with FLIGHT_3V3 dead.

    python3 tools/apply_2dec.py            # dry run
    python3 tools/apply_2dec.py --apply

Reads behind it: TI SLVS841 (TPS2553 EN: VIH 1.1 V min, VIL 0.66 V max, +/-0.5 uA, 7 V absolute); ST DS14258 table 14
(PC6 is FT_h, so 2.75 V with VDD at 0 is inside table 17's VDD + 4.0 V).
"""
import argparse, copy, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'capture'))
sys.path.insert(0, str(HERE))
import kicadsch as K
import netcheck as N
from sexpr import children, first
from apply_1dec import rename_pin_label
from apply_power_squash import patch_pin_positions

SH = '01b-bootstrap'
RELABEL = {}            # for netcheck --diff: no net renames


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--board', default=str(HERE.parent))
    a = ap.parse_args()
    board = Path(a.board)
    patch_pin_positions()
    t = K.load(board / f'{SH}.kicad_sch')
    log = []
    rename_pin_label(t, SH, 'R1205', '2', 'FLIGHT_3V3', '4V_PRE', log)
    src = K.symbols(t)['R1205']
    x, y = K.xy(src)
    s = K.move_symbol(copy.deepcopy(src), (x + 12.7, y))
    first(s, 'uuid')[1] = K.ident(SH, 'symbol', 'R1211')
    vals = {'Reference': 'R1211', 'Value': '220k', 'MPN': '0402WGF2203TCE', 'LCSC': 'C25767'}
    for pr in children(s, 'property'):
        if pr[1] in vals:
            pr[2] = vals[pr[1]]
    for pth in K.walk(s, 'path'):
        first(pth, 'reference')[1] = 'R1211'
    for pn in children(s, 'pin'):
        first(pn, 'uuid')[1] = K.ident(SH, 'pin', 'R1211', pn[1])
    K.add(t, s)
    p = N.sheet_pins(t, K.symbols(t)['R1211'])
    assert p['1'][1] < p['2'][1], p                       # pin 1 on top, as R1205
    top, bot = (p['1'][0], p['1'][1] - 5.08), (p['2'][0], p['2'][1] + 5.08)
    K.add(t, K.wire(p['1'], top, SH, '2dec.R1211.1'))
    K.add(t, K.global_label('FLIGHT_COMMS_EN', top, 90, SH, '2dec.R1211.1'))
    K.add(t, K.wire(p['2'], bot, SH, '2dec.R1211.2'))
    K.add(t, K.global_label('GND', bot, 270, SH, '2dec.R1211.2'))
    log.append(f'{SH}: R1211 220k from FLIGHT_COMMS_EN to GND at {K.xy(s)}')
    old = 'Comms enable: FLIGHT_COMMS_EN, pulled up by R1205 (on by default)'
    hits = [n for n in children(t, 'text') if old in n[1]]
    assert len(hits) == 1
    hits[0][1] = hits[0][1].replace(old, 'Comms enable: FLIGHT_COMMS_EN, R1205 100k from 4V_PRE over R1211 220k, '
                                         'about 2.75 V (on by default, and with FLIGHT_3V3 dead, D-2Dec.1)')
    log.append(f'{SH}: note updated')
    print('\n'.join(log))
    if a.apply:
        K.save(t, board / f'{SH}.kicad_sch')
        print('wrote', SH)
    else:
        print('dry run: nothing written.')


if __name__ == '__main__':
    main()
