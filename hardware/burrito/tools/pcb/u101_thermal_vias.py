"""U101's nine thermal holes become board vias, so JLC fills and caps them (D-17Dec.4).

JLC's via-covering page: "Vias are treated differently from pads (through-holes where components are installed),
and the via finish option does not apply to pads." The TPS26630RGER footprint carried its nine 0.3 mm thermal holes
as plated pads "25"; this replaces them, on the board and in the library footprint, with nine GND vias of the same
size (0.6/0.3 mm) in the same places. Text edits only, since the board is a KiCad 10 file; refill the zones and run
DRC in KiCad 10 afterwards. Idempotent: a second run changes nothing.

    python3 tools/pcb/u101_thermal_vias.py Burrito.kicad_pcb libraries/Ogma2.pretty/TPS26630RGER.kicad_mod
"""
import re
import sys
import uuid

BOARD, LIBFP = sys.argv[1], sys.argv[2]
NS = uuid.UUID('6f0b3c0e-2a4d-4f55-9d2e-17de12d40000')       # fixed, so the vias keep their UUIDs on a rerun

s = open(BOARD).read()
i = s.index('\t(footprint "Ogma2:TPS26630RGER"')
j = s.index('\n\t)\n', i) + 4
blk = s[i:j]
assert '"Reference" "U101"' in blk
fx, fy = map(float, re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)\)\n', blk).groups())
assert not re.search(r'\n\t\t\(at [-\d.]+ [-\d.]+ [-\d.]+\)\n', blk[:400]), 'U101 is rotated; this script assumes 0 deg'
pad = re.compile(r'\t\t\(pad "25" thru_hole circle\n\t\t\t\(at ([-\d.]+) ([-\d.]+)\)\n\t\t\t\(size 0\.6 0\.6\)\n'
                 r'\t\t\t\(drill 0\.3\)\n.*?\n\t\t\)\n', re.S)
holes = [(float(a), float(b)) for a, b in pad.findall(blk)]
vias = ''
if holes:
    assert len(holes) == 9, holes
    for k, (dx, dy) in enumerate(holes):
        assert '(net "GND")' in pad.search(blk).group(0)
        u = uuid.uuid5(NS, f'U101 thermal via {k}')
        vias += (f'\t(via\n\t\t(at {round(fx + dx, 4):g} {round(fy + dy, 4):g})\n\t\t(size 0.6)\n\t\t(drill 0.3)\n'
                 f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "{u}")\n\t)\n')
    s = s[:i] + pad.sub('', blk) + s[j:]
    v = s.index('\n\t(via\n') + 1
    s = s[:v] + vias + s[v:]
    open(BOARD, 'w').write(s)
print(f'board: {len(holes)} thermal pads replaced by vias at U101 ({fx}, {fy})')

f = open(LIBFP).read()
libpad = re.compile(r'  \(pad "25" thru_hole circle\n    \(at [-\d. ]+\)\n    \(size 0\.6 0\.6\)\n    \(drill 0\.3\)\n'
                    r'    \(property pad_prop_heatsink\)\n    \(layers "\*\.Cu"\)\n    \(remove_unused_layers no\)\)\n')
n = len(libpad.findall(f))
if n:
    assert n == 9, n
    f = libpad.sub('', f)
    f = f.replace('(descr "Texas RGE0024H VQFN, 24 Pin',
                  '(descr "Texas RGE0024H VQFN, 24 Pin; the nine thermal vias are board vias, filled and capped '
                  '(D-17Dec.4)', 1)
    open(LIBFP, 'w').write(f)
print(f'library: {n} thermal pads removed from {LIBFP}')
