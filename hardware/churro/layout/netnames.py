"""netnames.py IN.kicad_pcb OUT.kicad_pcb: a copy of a KiCad 9 board whose tracks and vias name their net, as KiCad
10 writes them, so Burrito's copper checks (hardware/burrito/tools/pcb: weird.py, junctions.py, dupvia.py,
wtrace/tees.py), which parse KiCad 10 boards, read Churro unchanged. Each net is named as those checks' isl.py names
pads' nets, by its last path part ('/Charger AV/SW' is 'SW'); the three chargers' like-named nets lie 14 mm or more
apart, beyond any of the checks' 1 mm reach. A check's copy only; never the board itself."""
import re
import sys

s = open(sys.argv[1]).read()
names = dict(re.findall(r'^\t\(net (\d+) "([^"]*)"\)$', s, re.M))
out, n = re.subn(r'\(net (\d+)\)', lambda m: f'(net "{names[m.group(1)].split("/")[-1]}")', s)
open(sys.argv[2], 'w').write(out)
print(f'{n} net references named ({len(names)} nets)')
