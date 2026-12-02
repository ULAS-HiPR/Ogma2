#!/usr/bin/env python3
"""One-off (2 Dec 2026, D-1Dec.2/.3/.5/.6/.9/.10/.11): bring full-expected-pins.json to the sheets
tools/apply_1dec.py writes, without a KiCad netlist. Drops the removed parts, renames the folded nets, frees the pins
whose far side is gone, applies the single-pin moves, adds the four LED parts. Checked against netcheck on the new
sheets (every pin's expected name must be one of the names netcheck finds on it). Replace by
`check_schematic_full.py --write-expected` on Seán's next KiCad export.

    python3 tools/patch_expected_1dec.py <dir with the sheets before apply_1dec>
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import netcheck as N
from apply_1dec import RELABEL, FREE
HW = Path(__file__).resolve().parents[1]
b, _ = N.named(Path(sys.argv[1])); bn = dict(N.ALLN); N.ALLN.clear(); a, _ = N.named(HW); an = dict(N.ALLN)
removed = {p[0] for p in b} - {p[0] for p in a}
MOVES = {('J102', '5'): 'EXT_IO2', ('J102', '6'): 'EXT_IO1', ('R1205', '2'): 'FLIGHT_3V3',
         ('R7005', '1'): 'EXT_3V3', ('R7006', '1'): 'EXT_3V3',
         ('U6304', '12'): 'GND', ('U6404', '12'): 'GND', ('U6504', '12'): 'GND',
         ('U201', '2'): 'CAN_PEER_LED', ('U201', '39'): 'CAN2_PEER_LED', ('U201', '15'): 'EXT_IO2',
         ('U6103', '6'): None}
NEW = {'R518': {'1': 'CAN_PEER_LED', '2': 'Net-(D503-A)'}, 'D503': {'1': 'GND', '2': 'Net-(D503-A)'},
       'R519': {'1': 'CAN2_PEER_LED', '2': 'Net-(D504-A)'}, 'D504': {'1': 'GND', '2': 'Net-(D504-A)'}}
exp = json.loads((HW / 'full-expected-pins.json').read_text())
out = {}
for ref, pins in exp.items():
    if ref in removed:
        continue
    out[ref] = {p: MOVES[(ref, p)] if (ref, p) in MOVES else
                (None if n is None or n in FREE else RELABEL.get(n, n)) for p, n in pins.items()}
out.update(NEW)
bad = [(r, p, n, sorted(an.get((r, p), []))[:3]) for r, ps in out.items() for p, n in ps.items()
       if n and not n.startswith('Net-(') and n not in an.get((r, p), set())
       and exp.get(r, {}).get(p) in bn.get((r, p), set())]      # netcheck already disagreed before (R69x7): not ours
nc = [(r, p) for r, ps in out.items() for p, n in ps.items() if n is None and an.get((r, p))]
assert not bad and not nc, (bad[:10], nc[:10])
(HW / 'full-expected-pins.json').write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')
print('removed', len(removed), sorted(removed))
print('kept', len(out) - len(NEW), 'added', sorted(NEW))
