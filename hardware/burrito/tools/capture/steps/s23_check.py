"""Check for step 23: the three nets land on their new U201 pins, the pins they left are no-connect, and no other pin
changes; the pin map's ADC and AF rows match ST's pin data; one interrupt per EXTI line; the reset-state rules (A24,
A25) still pass; no new ERC finding.  Exports the netlist before the step as 's23pre' if it isn't there yet:
run it once before step 23 (python3 steps/s23_check.py --pre), then after."""
import csv
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture as C
import check_schematic_full as F
import s08_pinmaps as S8
from s19_pin_swaps import ST, MAPS
from s23_pin_swaps import MOVES

if __name__ == '__main__':
    if '--pre' in sys.argv:
        C.export('s23pre'); print('exported s23pre'); sys.exit(0)
    C.export('s23')
    expect = {}
    for net, a, b in MOVES:
        expect[('U201', b)] = net
        expect[('U201', a)] = 'NC'
    rep = C.check('s23pre', 's23', expect, expect_added=[], expect_removed=[], expect_changed={})
    fixed, new, counts = C.erc_delta('s23pre', 's23')

    S8.PINDATA = ST
    rows = list(csv.DictReader(open(MAPS['U201'])))
    af = S8.af_check(rows, 'STM32H563VITx.xml')
    lines = Counter(int(m.group(1)) for r in rows for m in [re.search(r'\bEXTI(\d+)\b', r['notes'])] if m)
    assert all(v == 1 for v in lines.values()), lines
    a24, a25 = F.reset_pin_faults(ET.parse(C.OUT / 's23' / 'net.xml').getroot())
    print('problems:', rep['problems'] or 'none', '| ERC fixed:', fixed, 'new:', new)
    print('A24 / A25:', a24, a25)
    assert not rep['problems'] and not new and not fixed
    assert a24 == [] and a25 == []
    print('step 23 ok:', rep['components'], rep['pins'], f"{rep['pin_changes']} pin changes;",
          f'{af} AF and ADC rows match ST;', 'EXTI lines', len(lines), dict(counts))
