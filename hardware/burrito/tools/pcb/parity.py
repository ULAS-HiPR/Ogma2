"""U201/U401 pad nets on the board against the flight/comms pin maps (net column).  python3 parity.py BOARD"""
import sys, csv; sys.path.insert(0, '.')
from isl import load, pads_at
s, P = load(sys.argv[1]); R = str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'libraries/inputs') + '/'
for ref, f in (('U201', 'flight-pinout.csv'), ('U401', 'comms-pinout.csv')):
    rows = list(csv.DictReader(open(R + f)))
    pk = next(k for k in rows[0] if k.lower() in ('pin', 'pad', 'pin_number', 'number'))
    nk = next(k for k in rows[0] if 'net' in k.lower())
    want = {r[pk].strip(): r[nk].strip().split('/')[-1] for r in rows}
    p = P[ref]; have = {d['name']: d['net'] for d in pads_at(p, p.x, p.y, p.rot)}
    bad = [(k, have.get(k), want[k]) for k in want if (have.get(k) or '') != (want[k] if want[k] not in ('NC', '-', '') else '')]
    print(ref, f, 'pads', len(have), 'rows', len(want), 'mismatches', len(bad), bad[:12])
