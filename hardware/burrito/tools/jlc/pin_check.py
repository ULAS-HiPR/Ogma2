#!/usr/bin/env python3
"""Pin-for-pin check of a proposed alternate against the pads it would sit on.

Run from hardware/burrito:  python3 tools/jlc/pin_check.py [ST_XML_DIR]

Two kinds of check:
- ST parts: ST's open pin data for the fitted part and the alternate, compared
  pin by pin (name, type, every alternate-function signal). ST_XML_DIR holds
  extra XMLs (default: libraries/inputs/st-open-pin-data). A row may name the
  peripherals the alternate lacks; the check then proves that nothing else is
  missing and that no pad the board uses is mapped to one of them.
- Other parts: the pin tables below, typed from the manufacturer's datasheet
  (document numbers given), compared against each pad's net on the board. A pin
  whose function differs between the two parts fails unless its pad is
  unconnected on the board.

Exit status 1 if any check fails.
"""
import csv
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'capture'))
from sexpr import parse, children, first  # noqa: E402

BOARD = 'Burrito.kicad_pcb'
ST_DIRS = ['libraries/inputs/st-open-pin-data'] + sys.argv[1:]


def expand(spec):
    out = {}
    for pins, name in spec:
        for p in pins.split(','):
            if '-' in p:
                a, b = p.split('-')
                for n in range(int(a), int(b) + 1):
                    out[str(n)] = name
            else:
                out[p.strip()] = name
    return out


# TI SLVSCM2D (Dec 2019) table 5-1, PWP: version A has ST on 14, version B has CS.
TPS1H100_B = expand([('1,4,11', 'NC'), ('2', 'GND'), ('3', 'IN'), ('5-7', 'OUT'), ('8-10', 'VS'),
                     ('12', 'DIAG_EN'), ('13', 'CL'), ('14', 'CS')])
TPS1H100_A = dict(TPS1H100_B, **{'14': 'ST'})
# TI SLPS488B (CSD18540Q5B) and SLPS322E (CSD18532Q5B): both DNK0008A, same top-view
# pin graphic (S 1-3, G 4, D 5-8 and the tab).
Q5B = expand([('1-3', 'S'), ('4', 'G'), ('5-8', 'D')])
# TI SLVSFS5A (TPSM63603, S) and SLVSGL3 (TPSM63603E) pin tables, pins 1-30.
TPSM = expand([('1', 'RT'), ('2', 'EN/SYNC'), ('3,4,18,19', 'VIN'), ('5,6,16,17,28,29', 'PGND'),
               ('7-10,12-15,30', 'VOUT'), ('11', 'SW'), ('20', 'CBOOT'), ('21', 'RBOOT'),
               ('22', 'VLDOIN'), ('23', 'VCC'), ('24,27', 'AGND'), ('25', 'FB'), ('26', 'PG')])
TPSM_E = dict(TPSM)
# TI SLYS021A (INA228, INA228-Q1) and SBOSA20A (INA237), DGS pins 1-10. Same pins and
# the same 0x40 at A1 = A0 = GND; the INA237 has no ENERGY or CHARGE registers.
INA228 = expand([('1', 'A1'), ('2', 'A0'), ('3', 'ALERT'), ('4', 'SDA'), ('5', 'SCL'), ('6', 'VS'),
                 ('7', 'GND'), ('8', 'VBUS'), ('9', 'IN-'), ('10', 'IN+')])
INA237 = dict(INA228)

TABLE_CHECKS = [
    # refs, fitted part, its table, alternate, its table, thermal-pad function
    (('U6304', 'U6404', 'U6504'), 'TPS1H100BQPWPRQ1', TPS1H100_B, 'TPS1H100AQPWPRQ1', TPS1H100_A, 'EP'),
    (('Q101',), 'CSD18540Q5B', Q5B, 'CSD18532Q5B', Q5B, 'D'),
    (('U1301',), 'TPSM63603(S)RDHR', TPSM, 'TPSM63603EXTRDHR', TPSM_E, None),
    (('U7101',), 'INA228AQDGSRQ1', INA228, 'INA237AIDGSR (pins only: loses ENERGY/CHARGE)', INA237, None),
]

ST_CHECKS = [
    # ref, fitted part's XML, alternate's XML
    ('U201', 'STM32H563VITx', 'STM32H563VGTx'),
    ('U201', 'STM32H563VITx', 'STM32H573VITx'),
    ('U401', 'STM32H563RITx', 'STM32H563RGTx'),
    ('U401', 'STM32H563RITx', 'STM32H562RGTx', ('ETH_', 'FDCAN2_'), 'libraries/inputs/comms-pinout.csv'),   # D-21Dec.1
]


def board_pads():
    tree = parse(open(BOARD, encoding='utf-8').read())
    pads = {}
    for fp in children(tree, 'footprint'):
        ref = None
        for prop in children(fp, 'property'):
            if prop[1] == 'Reference':
                ref = prop[2]
        if ref is None:
            continue
        rows = pads.setdefault(ref, {})
        for pad in children(fp, 'pad'):
            num = pad[1]
            if not num:
                continue
            net = first(pad, 'net')
            name = net[-1] if net and len(net) > 1 else ''
            rows.setdefault(num, set()).add(str(name))
    return pads


def st_pins(name):
    for d in ST_DIRS:
        path = os.path.join(d, name + '.xml')
        if os.path.exists(path):
            root = ET.parse(path).getroot()
            ns = {'m': root.tag.split('}')[0].strip('{')}
            out = {}
            for pin in root.findall('m:Pin', ns):
                sigs = tuple(sorted(s.get('Name') for s in pin.findall('m:Signal', ns)))
                out[pin.get('Position')] = (pin.get('Name'), pin.get('Type'), sigs)
            return out
    return None


def main():
    pads = board_pads()
    failed = False
    for refs, a_name, a_tab, b_name, b_tab, ep in TABLE_CHECKS:
        for ref in refs:
            rows = pads.get(ref, {})
            bad, notes, seen = [], [], 0
            for num, nets in sorted(rows.items(), key=lambda kv: (len(kv[0]), kv[0])):
                net = '/'.join(sorted(nets))
                connected = bool(net) and not net.startswith('unconnected-')
                fa = a_tab.get(num, ep if num not in a_tab else None)
                fb = b_tab.get(num, ep if num not in b_tab else None)
                if fa is None and fb is None:
                    notes.append(f'pad {num} ({net}) in neither table')
                    continue
                seen += 1
                if fa != fb:
                    (bad if connected else notes).append(f'pad {num} {fa}->{fb} net {net or "none"}')
            present = {b_tab.get(n, ep) for n in rows}
            merged = [p for p in b_tab if p not in rows and b_tab[p] in present]
            missing = [p for p in b_tab if p not in rows and b_tab[p] not in present]
            if merged:
                notes.append('pins ' + ', '.join(merged) + ' share a pad with the same function (footprint merges them)')
            fnets = {}
            for num, nets in rows.items():
                fnets.setdefault(b_tab.get(num, ep), set()).update(nets)
            notes.append('; '.join(f'{f}: {"/".join(sorted(n))}' for f, n in sorted(fnets.items(), key=lambda x: str(x[0]))))
            status = 'FAIL' if bad or missing else 'PASS'
            failed |= status == 'FAIL'
            print(f'{status} {ref}: {a_name} -> {b_name}: {seen} pads compared')
            for line in bad + notes:
                print('     ' + line)
            if missing:
                print('     table pins with no pad: ' + ', '.join(missing))
    for ref, a, b, *less in ST_CHECKS:
        pa, pb = st_pins(a), st_pins(b)
        if pa is None or pb is None:
            print(f'SKIP {ref}: {a} or {b} XML not found')
            continue
        note = ''
        if less:                                  # peripherals the alternate lacks: none used, nothing else missing
            gone, used = less
            pa = {p: (n, t, tuple(s for s in sig if not s.startswith(gone))) for p, (n, t, sig) in pa.items()}
            rows_ = list(csv.DictReader(open(used)))
            hit = [r['pad'] for r in rows_ if any(g.rstrip('_') in (r['function'] + r['alternate_function']).upper() for g in gone)]
            assert len(rows_) == len(pa), used
            if hit:
                print(f'FAIL {ref}: {b} lacks {gone}, used on pads {hit}'); failed = True; continue
            note = f', less {"* and ".join(gone)}*, which none of its {len(rows_)} mapped pads uses'
        diff = [p for p in sorted(set(pa) | set(pb), key=lambda x: (len(x), x)) if pa.get(p) != pb.get(p)]
        rows = pads.get(ref, {})
        nopad = [p for p in pb if p not in rows]
        status = 'FAIL' if diff or nopad else 'PASS'
        failed |= status == 'FAIL'
        print(f'{status} {ref}: {a} -> {b}: {len(pa)} pins, name/type/signals identical{note}' if status == 'PASS'
              else f'{status} {ref}: {a} -> {b}: {len(diff)} pins differ')
        for p in diff[:20]:
            print(f'     pin {p}: {pa.get(p)} -> {pb.get(p)}')
        if nopad:
            print('     pins with no pad: ' + ', '.join(nopad))
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
