#!/usr/bin/env python3
"""D-9Dec.6: J501 and J502 become the through-hole Harwin G125-MV10605M2P (Gecko-SL, screw-lok, 5 mm M2 board studs).

Run once from hardware/burrito. It:
1. writes libraries/Ogma2.pretty/G125-MV10605M2P.kicad_mod from the SMT G125-MS10605M2P footprint: the six SMT pads
   become plated holes, the two stud holes stay;
2. swaps the footprint on J501 and J502 in Burrito.kicad_pcb, keeping position, nets, pad UUIDs and fields;
3. moves the CAN tracks onto the new holes and takes FLIGHT_COMMS_EN (In2.Cu) round the pin fields;
then tools/pcb/clip_backsilk.py J501,J502 cuts the back art clear of the new pads, and
tools/pcb/check_clearance_local.py checks the new pads and tracks against other nets' copper (zones excepted: refill
in KiCad).

Land pattern (inferred, see alternates.md and D-9Dec.6):
- Harwin DRG-02638 (G125-MV1XX05M2P), text only: 0.55 mm holes on 1.25 mm pitch, 2.25 mm stud holes ("2 POS"),
  10.30 mm between them for six contacts, 15.20 mm body. The SMT part's drawing gives the same 2.25 mm holes and
  10.30 mm, so the stud holes stay where they are (+-5.15 mm).
- Pads 0.95 mm round on 0.55 mm drills, as KiCad 9.0.7's G125-MVX0605L0X (same contacts, latched).
- Numbering per Harwin C125XX appendix 1: contacts 1-3 along one row, 4-6 along the other (KiCad's MVX footprints
  number odd/even across rows, which is not Harwin's). Pin 1 stays in the SMT part's corner, so the cable keeps
  its pinout: contacts sit on rows +-0.625 mm, where the SMT part's tails started.
"""
import math, re, sys, uuid
sys.path.insert(0, 'tools/capture')
from sexpr import parse, children, first

BOARD = 'Burrito.kicad_pcb'
LIB_MS = 'libraries/Ogma2.pretty/G125-MS10605M2P.kicad_mod'
LIB_MV = 'libraries/Ogma2.pretty/G125-MV10605M2P.kicad_mod'
PINS = {'1': (-1.25, 0.625), '2': (0, 0.625), '3': (1.25, 0.625),
        '4': (-1.25, -0.625), '5': (0, -0.625), '6': (1.25, -0.625)}
PAD_D, DRILL = 0.95, 0.55
DATASHEET = ('https://content.harwin.com/asset/9080e3a3-bca3-45d8-8fc9-6c172eec098d/'
             'DRG-02638-Technical-Drawing-Datasheet-G125-MV1XX05M2P-pdf.pdf')
DESCR = ('Harwin Gecko-SL male, vertical through-hole, 2x03 1.25 mm, screw-lok with 5 mm M2 board studs (nuts '
         'G125-4500000B or G125-4510000B), G125-MV10605M2P. Holes and studs from Harwin DRG-02638, pads as KiCad '
         'G125-MVX0605L0X, numbering per Harwin C125XX (D-9Dec.6)')
DESC_PROP = 'Gecko-SL 2x3 male, vertical through-hole, screw-lok fixings, 5 mm M2 board studs (D-18Nov.4, D-9Dec.6)'
LIB_CHECK = ('D-9Dec.6: drawn from Harwin DRG-02638 (0.55 mm holes, 1.25 mm pitch, 2.25 mm stud holes 10.30 mm '
             'apart) and C125XX (1-3 one row, 4-6 the other); pads as KiCad G125-MVX0605L0X. Stud holes as the SMT '
             'part. Check against the part before soldering.')


def u():
    return str(uuid.uuid4())


# ---- 1. library footprint
lib = open(LIB_MS).read()
lib = lib.replace('(footprint "G125-MS10605M2P"', '(footprint "G125-MV10605M2P"')
lib = re.sub(r'\(descr "[^"]*"\)', '(descr "%s")' % DESCR, lib)
lib = lib.replace('(property "Value" "G125-MS10605M2P"', '(property "Value" "G125-MV10605M2P"')
lib = lib.replace('(attr smd)', '(attr through_hole)')
lib = re.sub(r'\(start -3\.16 2\.56\)(\s*)\(end -5\.15 2\.56\)', r'(start 5.15 2.56)\1(end -5.15 2.56)', lib)
lib = re.sub(r'\(start -1\.86 -2\.56\)(\s*)\(end -5\.15 -2\.56\)', r'(start 5.15 -2.56)\1(end -5.15 -2.56)', lib)
for a, b in (('1.86 -2.56', '5.15 -2.56'), ('1.86 2.56', '5.15 2.56')):
    lib = re.sub(r'\n  \(fp_line\s*\(start %s\)\s*\(end %s\)[^)]*\)[^)]*\)\s*\(layer "F\.SilkS"\)\)'
                 % (re.escape(a), re.escape(b)), '', lib)
for n, (x, y) in PINS.items():
    shape = 'rect' if n == '1' else 'circle'
    new = ('(pad "%s" thru_hole %s\n    (at %g %g)\n    (size %g %g)\n    (drill %g)\n    (layers "*.Cu" "*.Mask")\n'
           '    (remove_unused_layers no))' % (n, shape, x, y, PAD_D, PAD_D, DRILL))
    lib = re.sub(r'\(pad "%s" smd roundrect.*?\(roundrect_rratio 0\.25\)\)' % n, new, lib, flags=re.S)
assert lib.count('thru_hole') == 8 and 'smd' not in lib.split('(attr')[1].split(')')[0], 'library edit failed'
open(LIB_MV, 'w').write(lib)

# ---- 2. board footprints
s = open(BOARD).read()


def block_span(text, ref):
    i = text.index('(property "Reference" "%s"' % ref)
    a = text.rindex('\n\t(footprint ', 0, i)
    b = text.index('\n\t)', i) + 3
    return a, b


for ref in ('J501', 'J502'):
    a, b = block_span(s, ref)
    blk = s[a:b]
    if 'G125-MV10605M2P' in blk.split('\n')[1]:
        continue
    blk = blk.replace('(footprint "Ogma2:G125-MS10605M2P"', '(footprint "Ogma2:G125-MV10605M2P"')
    blk = re.sub(r'\(descr "[^"]*"\)', '(descr "%s")' % DESCR, blk)
    blk = blk.replace('(property "Value" "G125-MS10605M2P"', '(property "Value" "G125-MV10605M2P"')
    blk = blk.replace('(property "MPN" "G125-MS10605M2P"', '(property "MPN" "G125-MV10605M2P"')
    blk = re.sub(r'\(property "Datasheet" "[^"]*"', '(property "Datasheet" "%s"' % DATASHEET, blk)
    blk = re.sub(r'\(property "Description" "[^"]*"', '(property "Description" "%s"' % DESC_PROP, blk)
    blk = re.sub(r'\(attr smd[^)]*\)', '(attr through_hole)', blk)
    blk = re.sub(r'\(start -3\.16 2\.56\)(\s*)\(end -5\.15 2\.56\)', r'(start 5.15 2.56)\1(end -5.15 2.56)', blk)
    blk = re.sub(r'\(start -1\.86 -2\.56\)(\s*)\(end -5\.15 -2\.56\)', r'(start 5.15 -2.56)\1(end -5.15 -2.56)', blk)
    for p, q in (('1.86 -2.56', '5.15 -2.56'), ('1.86 2.56', '5.15 2.56')):
        blk = re.sub(r'\n\t\t\(fp_line\n\t\t\t\(start %s\)\n\t\t\t\(end %s\).*?\n\t\t\)' % (re.escape(p), re.escape(q)),
                     '', blk, count=1, flags=re.S)
    for n, (x, y) in PINS.items():
        m = re.search(r'\n\t\t\(pad "%s" smd roundrect\n.*?\n\t\t\)' % n, blk, re.S)
        old = m.group(0)
        keep = [ln for ln in old.split('\n') if re.match(r'\t\t\t\((net|pinfunction|pintype|uuid) ', ln)]
        shape = 'rect' if n == '1' else 'circle'
        new = ('\n\t\t(pad "%s" thru_hole %s\n\t\t\t(at %g %g)\n\t\t\t(size %g %g)\n\t\t\t(drill %g)\n'
               '\t\t\t(layers "*.Cu" "*.Mask")\n\t\t\t(remove_unused_layers no)\n%s\n\t\t)'
               % (n, shape, x, y, PAD_D, PAD_D, DRILL, '\n'.join(keep)))
        blk = blk.replace(old, new)
    lc = re.search(r'\(property "Library_Check" "[^"]*"', blk)
    if lc:
        blk = blk.replace(lc.group(0), '(property "Library_Check" "%s"' % LIB_CHECK)
    assert blk.count('thru_hole') == 8, ref
    s = s[:a] + blk + s[b:]

# ---- 3. tracks
SEG = re.compile(r'\n\t\(segment\n\t\t\(start ([-\d.]+) ([-\d.]+)\)\n\t\t\(end ([-\d.]+) ([-\d.]+)\)\n'
                 r'\t\t\(width ([\d.]+)\)\n\t\t\(layer "([^"]+)"\)\n\t\t\(net "([^"]*)"\)\n\t\t\(uuid "[^"]+"\)\n\t\)')


def seg_text(x1, y1, x2, y2, w, layer, net):
    return ('\n\t(segment\n\t\t(start %g %g)\n\t\t(end %g %g)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n'
            '\t\t(uuid "%s")\n\t)' % (x1, y1, x2, y2, w, layer, net, u()))


def find(net, layer, p, q):
    for m in SEG.finditer(s):
        a = (float(m.group(1)), float(m.group(2))); b = (float(m.group(3)), float(m.group(4)))
        if m.group(7) == net and m.group(6) == layer and {a, b} == {p, q}:
            return m
    raise SystemExit('segment not found: %s %s %s %s' % (net, layer, p, q))


EDITS = []   # (net, layer, old start, old end, [new points] or None to delete)
for dy, sfx, ref in ((0.0, '', 'J501'), (-7.4, '2', 'J502')):
    Y = lambda y: round(y + dy, 4)
    canp, canm, ref_net = 'CAN%s+' % sfx, 'CAN%s-' % sfx, '/05-can/CAN%s_REF' % sfx
    EDITS += [
        # the pair stays coupled (0.205 mm gap) up the board to the pins, then CAN+ leaves at 45 degrees for pin 1
        (canp, 'F.Cu', (119.25, Y(133.805)), (112.65, Y(133.805)),
         [(119.25, Y(133.805)), (112.4822, Y(133.805)), (111.845, Y(133.1678)), (111.845, Y(131.375)), (111.0, Y(130.53))]),
        (canp, 'F.Cu', (112.65, Y(133.805)), (111.3, Y(133.805)), None),
        (canp, 'F.Cu', (111.3, Y(133.805)), (111.0, Y(133.505)), None),
        (canp, 'F.Cu', (111.0, Y(133.505)), (111.0, Y(132.9)), None),
        (canm, 'F.Cu', (112.65, Y(133.4)), (112.2, Y(132.95)), [(112.65, Y(133.4)), (112.25, Y(133.0)), (112.25, Y(130.53))]),
        (ref_net, 'F.Cu', (120.55, Y(127.405)), (116.4, Y(127.405)), [(120.55, Y(127.405)), (116.2, Y(127.405))]),
        (ref_net, 'F.Cu', (116.4, Y(127.405)), (113.5, Y(130.305)),
         [(116.2, Y(127.405)), (114.6, Y(129.005)), (114.6, Y(129.43)), (113.5, Y(130.53))]),
        (ref_net, 'F.Cu', (113.5, Y(130.305)), (113.5, Y(131.755)), None),
    ]
EDITS += [
    ('FLIGHT_COMMS_EN', 'In2.Cu', (113.58, 100.475), (113.58, 129.725),
     [(113.58, 100.475), (113.58, 119.5), (114.6, 120.52), (114.6, 130.73), (111.73, 133.6)]),
    ('FLIGHT_COMMS_EN', 'In2.Cu', (113.58, 129.725), (111.73, 131.575), None),
    ('FLIGHT_COMMS_EN', 'In2.Cu', (111.73, 131.575), (111.73, 136.225), [(111.73, 133.6), (111.73, 136.225)]),
]
NEW = []
for net, layer, p, q, pts in EDITS:
    m = find(net, layer, p, q)
    w = float(m.group(5))
    rep = ''
    if pts:
        for i in range(len(pts) - 1):
            rep += seg_text(*pts[i], *pts[i + 1], w, layer, net)
            NEW.append((net, layer, w, pts[i], pts[i + 1]))
    s = s[:m.start()] + rep + s[m.end():]
open(BOARD, 'w').write(s)
print('footprints swapped, %d track edits, %d new segments' % (len(EDITS), len(NEW)))
