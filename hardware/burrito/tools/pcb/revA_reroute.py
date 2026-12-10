"""revA_reroute.py: the copper changes of D-10Dec.1 (docs/briefs/burrito-revA-changes.md), applied to Burrito.kicad_pcb
as text so it stays KiCad 10. Each step asserts the copper it expects to find, so it runs once, on the board as it
was after df4fd49. Run from hardware/burrito with the step names to apply, e.g. `python3 tools/pcb/revA_reroute.py c1 c2`.
Checked step by step on a KiCad 9 copy (conv9.py, refill, DRC, bridge_scan.py).
"""
import math
import sys

sys.path.insert(0, 'tools/pcb')
from k10edit import Board  # noqa: E402


def seg(b, a, c, net, layer='F.Cu'):
    """The one segment of net on layer running a-c (either way round)."""
    out = [d for d in b.items('segment') if d['net'] == net and d['layer'] == layer and
           {tuple(round(v, 3) for v in d['a']), tuple(round(v, 3) for v in d['b'])} == {a, c}]
    assert len(out) == 1, (net, a, c, len(out))
    return out[0]['uuid']


def via_at(b, xy, net):
    out = [d for d in b.items('via') if d['net'] == net and math.dist(d['at'], xy) < 0.002]
    assert len(out) == 1, (net, xy, len(out))
    return out[0]['uuid']


# C1: the 3.9 kΩ test legs. R69n2 turns 180°, so its OUTPUTn_HIGH pad sits on the top row, beside R69n1's TEST_MID,
# and its TEST_MID pad on the bottom row, beside R69n1's FLIGHT_3V3: one bridge can no longer join 3.3 V to the
# igniter. OUTPUTn_HIGH reaches the top pad by a 0.18 mm track up the 0.6 mm gap beside the TPS1H100's exposed pad
# (fire copper inside its courtyard keeps 0.2 mm); TEST_MID goes round R69n1 on F.Cu (channels 1 and 3) or through
# two vias in the pads and In3.Cu (channel 2, where OUTPUT2_HIGH runs 1 mm wide just below on F.Cu).
CH = {  # channel: (R69n1, R69n2, pin-7 end of the OUT track, x of the OUT track, TEST_MID detour or None)
    1: ('R6911', 'R6912', (126.8, 63.4), 127.65, 130.95),
    2: ('R6921', 'R6922', (115.3, 63.4), 116.15, None),
    3: ('R6931', 'R6932', (153.8, 63.4), 154.65, 157.78),
}


def c1(b):
    for n, (r1, r2, pin7, xo, xd) in CH.items():
        out, mid = f'OUTPUT{n}_HIGH', f'PYRO{n}_TEST_MID'
        top2, bot2 = b.pad_xy(r2, '1'), b.pad_xy(r2, '2')       # before: TEST_MID on top, OUT below
        top1 = b.pad_xy(r1, '2')                                 # R69n1's TEST_MID, top row
        b.delete([seg(b, pin7, bot2, out), seg(b, top2, top1, mid)])
        b.rotate(r2, 180)
        assert b.pad_xy(r2, '2') == top2 and b.pad_xy(r2, '1') == bot2
        b.track([pin7, (xo, pin7[1]), (xo, top2[1]), top2], 0.18, 'F.Cu', out, f'c1/{n}/out')
        if xd:
            yb = bot2[1] + 1.0
            b.track([bot2, (bot2[0], yb), (xd, yb), (xd, top1[1]), top1], 0.15, 'F.Cu', mid, f'c1/{n}/mid')
        else:
            b.via(bot2, mid, f'c1/{n}/via-bot', size=0.45, drill=0.2)
            b.via(top1, mid, f'c1/{n}/via-top', size=0.45, drill=0.2)
            k = bot2[0] - top1[0]
            b.track([bot2, (bot2[0], top1[1] + abs(k)), top1], 0.15, 'In3.Cu', mid, f'c1/{n}/mid')


# C2: R8007's armed pad sat 0.655 mm from R6931's FLIGHT_3V3. Moving R8007 0.3 mm east opens that to 0.955 mm; its
# armed via (158.75, 63.6) and its PYRO_RAIL_MID track end both stay inside the moved pads.
def c2(b):
    assert b.fp_at('R8007')[:2] == (159.33, 63.625)
    b.move('R8007', 0.3, 0)


# C6605's OUTPUT3_HIGH pad sat 0.595 mm from C6603's OUTPUT2_HIGH. Moved 0.25 mm east, with its GND via-in-pad;
# the GND track from C6603 is lengthened to reach it, and J6601's "+1-3 -4-6" label steps 0.25 mm east to clear C6605's mask.
def c6605(b):
    assert b.fp_at('C6605')[:2] == (145.225, 62.895)
    v = via_at(b, (145.225, 63.67), 'GND')
    b.delete([v, seg(b, (145.35, 62.0), (146.3, 62.0), 'OUTPUT3_HIGH')])
    b.move('C6605', 0.25, 0)
    b.track([(145.6, 62.0), (146.3, 62.0)], 1.0, 'F.Cu', 'OUTPUT3_HIGH', 'c6605/out')
    b.via((145.475, 63.67), 'GND', 'c6605/via')
    b.track([(144.76, 63.82), (145.35, 63.82)], 0.4, 'F.Cu', 'GND', 'c6605/gnd')
    j = b.fp('J6601')
    old = '(fp_text user "+1-3 -4-6"\n\t\t\t(at 10.913 0.879 90)'
    assert j.count(old) == 1
    b.set_fp('J6601', j.replace(old, old.replace('10.913', '11.163')))


# B-1: SET0 off GND onto WATCHDOG_SET0, pulled down by R2312 (10 kΩ 0402, as R2310) and taken to J2301 pin 6, which a
# flight debug cable with pin 6 strapped to pin 1 through 1 kΩ pulls high (watchdog off while it's plugged in).
# R2312 sits in the free patch left of U2302; SET0 leaves pad 3 west, drops past pads 4-5 and enters R2312's pad 1,
# which holds a via to In3.Cu; the In3 path (found by route_one.py on a KiCad 9 copy) runs under U2302 to a via beside
# J2301 pin 6.
SET0 = 'WATCHDOG_SET0'
R2312_SYM = '7d2c6a0e-6f4b-5d55-9a4e-2312d10dec01'   # the schematic symbol's uuid (02flight-reset-debug)
IN3 = [(140.11, 89.7), (142.65, 89.7), (143.7, 90.75), (147.4, 90.75), (148.2, 89.95), (151.7, 89.95), (153.05, 91.3)]


def set0(b):
    import re
    from k10edit import uid
    b.delete([seg(b, (141.424, 88.65), (142.899, 88.65), 'GND')])
    b.set_pad_net('U2302', '3', SET0)
    b.set_pad_net('J2301', '6', SET0)
    r = b.fp('R2310')
    new = r.replace('(property "Reference" "R2310"', '(property "Reference" "R2312"')
    new = re.sub(r'\(path "[^"]+"\)', f'(path "/a7d09d05-d25a-524e-adc9-0541be9c00f8/{R2312_SYM}")', new)
    n = [0]

    def fresh(m):
        n[0] += 1
        return f'(uuid "{uid(f"R2312/{n[0]}")}")'
    new = re.sub(r'\(uuid "[^"]+"\)', fresh, new)
    new = new.replace('(net "FLIGHT_3V3")', f'(net "{SET0}")').replace('(net "WATCHDOG_CWD")', '(net "GND")')
    j, k = b.fp_span('R2310')
    b.s = b.s[:k] + new + b.s[k:]
    b.rotate('R2312', 270)
    x, y, a = b.fp_at('R2312')
    b.move('R2312', 139.6 - x, 89.85 - y)
    assert b.pad_xy('R2312', '1') == (140.11, 89.85) and b.pad_xy('R2312', '2') == (139.09, 89.85), \
        (b.pad_xy('R2312', '1'), b.pad_xy('R2312', '2'))
    b.track([(141.4238, 88.65), (140.775, 88.65), (140.775, 89.85), (140.11, 89.85)], 0.15, 'F.Cu', SET0, 'set0/f1')
    b.via(IN3[0], SET0, 'set0/via-a', size=0.45, drill=0.2)
    b.track(IN3, 0.15, 'In3.Cu', SET0, 'set0/in3')
    b.via(IN3[-1], SET0, 'set0/via-b', size=0.45, drill=0.2)
    b.track([IN3[-1], (152.4235, 91.3)], 0.2, 'F.Cu', SET0, 'set0/f2')
    b.track([(139.09, 89.85), (138.222, 90.756)], 0.25, 'F.Cu', 'GND', 'set0/gnd')
    t = b.fp('TP8')                                       # TP8's label sat where R2312 now is: south-east of its pad
    old = '(property "Reference" "TP8"\n\t\t\t(at -1.9238 1.525 0)'
    assert t.count(old) == 1
    b.set_fp('TP8', t.replace(old, old.replace('-1.9238 1.525', '0.9 -2.3')))



def set0_sch(_b):
    """The schematic and symbol side of set0: run with set0 so the board and sheet agree (same R2312 uuid)."""
    import re
    from k10edit import uid
    # U2302's readable symbol stacked SET0 (pin 3) on its GND pin; pin 3 gets its own place, right side, below CRST
    for f, gnd_old, gnd_new, name_old in (
            ('02flight-reset-debug.kicad_sch', 'GND_[11,3,6,5]', 'GND_[11,6,5]', '(name ""'),
            ('libraries/Ogma2_Readable_Core.kicad_sym', 'GND [11,3,6,5]', 'GND [11,6,5]', '(name "~"')):
        t = open(f).read()
        key = '(symbol "Ogma2_Readable_Core:Readable_U2302"' if f.endswith('sch') else '(symbol "Readable_U2302"'
        i = t.index(key)
        k = t.index('(number "3"', i)
        a = t.rindex('(pin ', 0, k)
        pin = t[a:k]
        assert '(at 0 -25.4 90)' in pin and name_old in pin, pin
        npin = pin.replace('(at 0 -25.4 90)', '(at 25.4 -17.78 180)').replace(name_old, '(name "SET0"')
        npin = re.sub(r'\)\s*\(hide yes\)\)\)', ')))', npin) if f.endswith('sym') else npin
        t = t[:a] + npin + t[k:]
        assert t.count(gnd_old) == 1, (f, gnd_old)
        t = t.replace(gnd_old, gnd_new)
        open(f, 'w').write(t)
    f = '02flight-reset-debug.kicad_sch'
    t = open(f).read()
    nc = re.search(r'\n\t\(no_connect\n\t\t\(at 414.02 160.02\)\n.*?\n\t\)', t, re.S)
    t = t[:nc.start()] + t[nc.end():]

    def wire(a, c, tag):
        return (f'\n\t(wire\n\t\t(pts\n\t\t\t(xy {a[0]} {a[1]}) (xy {c[0]} {c[1]})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n'
                f'\t\t\t(type default)\n\t\t)\n\t\t(uuid "{uid("sch/" + tag)}")\n\t)')

    def label(text, at, rot, tag):
        just = 'right' if rot == 180 else 'left'
        return (f'\n\t(global_label "{text}"\n\t\t(shape bidirectional)\n\t\t(at {at[0]} {at[1]} {rot})\n\t\t(effects\n'
                f'\t\t\t(font\n\t\t\t\t(size 0.9 0.9)\n\t\t\t)\n\t\t\t(justify {just})\n\t\t)\n'
                f'\t\t(uuid "{uid("sch/" + tag)}")\n\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}"\n'
                f'\t\t\t(at {at[0]} {at[1]} 0)\n\t\t\t(hide yes)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'
                f'\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)')
    add = (wire((127, 167.64), (139.7, 167.64), 'w1') + wire((139.7, 167.64), (152.4, 167.64), 'w2') +
           wire((139.7, 175.26), (139.7, 180.34), 'w3') + wire((414.02, 160.02), (419.1, 160.02), 'w4') +
           f'\n\t(junction\n\t\t(at 139.7 167.64)\n\t\t(diameter 0)\n\t\t(color 0 0 0 0)\n\t\t(uuid "{uid("sch/j1")}")\n\t)' +
           label('WATCHDOG_SET0', (152.4, 167.64), 0, 'l1') + label('GND', (139.7, 180.34), 180, 'l2') +
           label('WATCHDOG_SET0', (419.1, 160.02), 0, 'l3'))
    # R2312: R2310's symbol moved to (139.7, 171.45), with its own uuids
    i = t.index('(property "Reference" "R2310"')
    a = t.rindex('\n\t(symbol\n', 0, i)
    e = t.index('\n\t)', i) + 3
    r = t[a:e]
    dx, dy = 139.7 - 52.07, 171.45 - 120.65
    r = re.sub(r'\(at ([-\d.]+) ([-\d.]+)( [-\d.]+)?\)',
               lambda m: f'(at {round(float(m.group(1)) + dx, 4):g} {round(float(m.group(2)) + dy, 4):g}{m.group(3) or ""})', r)
    r = r.replace('"R2310"', '"R2312"')
    r = r.replace('(uuid "f904e91a-fc38-572f-8737-b84f5ee422f7")', f'(uuid "{R2312_SYM}")')
    n = [0]

    def fresh(m):
        n[0] += 1
        return f'(uuid "{uid(f"sch/R2312/{n[0]}")}")'
    r = re.sub(r'\(uuid "(?!' + R2312_SYM + r')[^"]+"\)', fresh, r)
    t = t[:e] + r + add + t[e:]
    open(f, 'w').write(t)



# A1: VBAT_SHUNT_IN, all logic power from U101 to the shunt R7101, ran 0.3 mm on In2.Cu with one via at each end.
# The In2 run moves 0.095 mm east and widens to 0.6 mm, the most that fits between BAT_SHDN_N's via (134.2, 164.4)
# and the 4V_PRE and BAT_OV_DIV vias west of it; the GND stitching via at (134.15, 162.275) steps 0.45 mm east to
# make room. The F.Cu ends widen to 0.6 mm. Second vias: feeds.
def shunt(b):
    S = 'VBAT_SHUNT_IN'
    b.delete([seg(b, (131.155, 154.47), (133.355, 156.67), S, 'In2.Cu'),
              seg(b, (133.355, 156.67), (133.355, 165.77), S, 'In2.Cu'),
              seg(b, (133.355, 165.77), (133.905, 166.32), S, 'In2.Cu')])
    b.track([(131.155, 154.47), (133.45, 156.765), (133.45, 165.865), (133.905, 166.32)], 0.6, 'In2.Cu', S, 'a1/in2')
    for a, c in (((133.905, 166.32), (133.405, 166.82)), ((133.405, 166.82), (133.405, 168.37)),
                 ((130.755, 152.72), (130.755, 154.07)), ((130.755, 154.07), (131.155, 154.47))):
        b.set_width(seg(b, a, c, S), 0.6)
    b.move_via((134.15, 162.275), (134.6, 162.275), 'GND')



# A1/A2, Q101 to U101: U101's IN pins sat on their own small F.Cu island of the ENERGY_TAP pour, joined to Q101's
# drain only through one via (129.05, 168.32) and the B.Cu pour. What split the F.Cu pour was BAT_BLOCK_GATE's
# F.Cu branch from U101 pin 3 north to Q102 and TP30. That branch now runs on In2.Cu from its via (127.75, 169.2)
# to a via at Q102 pin 3 (path from route_one.py), so the refill joins U101's input to Q101's drain on F.Cu.
GATE_IN2 = [(127.75, 169.2), (127.95, 169.0), (127.95, 166.35), (129.55, 164.75), (129.55, 163.9)]


def gate(b):
    N = 'BAT_BLOCK_GATE'
    pts = [(127.85, 168.999), (128.0, 168.849), (128.0, 167.949), (127.3, 167.249), (126.2, 167.249),
           (125.8, 166.849), (125.8, 166.049), (127.75, 164.099), (128.9, 164.099)]
    b.delete([seg(b, a, c, N) for a, c in zip(pts, pts[1:])])
    b.track(GATE_IN2, 0.15, 'In2.Cu', N, 'gate/in2')
    b.via(GATE_IN2[-1], N, 'gate/via', size=0.45, drill=0.2)



# A2: a second via beside each single via on the feeds, where one fits (sites from route_one.py on a KiCad 9 copy,
# each inside the same pour as the first via on F.Cu and B.Cu, or joined on In2 by a short stub). No room beside the
# two VBAT_SHUNT_IN vias (R1002, R1406 and the In2 ENERGY_TAP run crowd them); after gate, U101's input no longer
# depends on its via.
VIAS2 = [  # net, first via, second via, In2 stub width or None
    ('ENERGY_TAP', (125.75, 168.52), (126.55, 168.47), 1.0),
    ('ENERGY_TAP', (158.1, 150.87), (157.3, 150.87), None),
    ('4V_PRE', (125.57, 150.15), (126.092, 150.7562), None),
    ('4V_PRE', (130.92, 159.75), (130.87, 158.95), None),
    ('VBAT_PROTECTED', (128.12, 145.55), (128.27, 146.35), 1.0),
    ('VBAT_PROTECTED', (123.62, 146.65), (123.07, 147.25), 1.0),
    ('VBAT_PROTECTED', (122.32, 152.45), (122.27, 151.65), 1.0),
]


def vias(b):
    for net, v, p, w in VIAS2:
        via_at(b, v, net)
        b.via(p, net, f'a2/{net}/{v}')
        if w:
            b.track([v, p], w, 'In2.Cu', net, f'a2/{net}/{v}/in2')


STEPS = {'c1': c1, 'c2': c2, 'c6605': c6605, 'set0': set0, 'set0_sch': set0_sch, 'shunt': shunt, 'gate': gate, 'vias': vias}

if __name__ == '__main__':
    path = 'Burrito.kicad_pcb'
    args = sys.argv[1:]
    if args and args[0].startswith('--board='):
        path = args.pop(0).split('=', 1)[1]
    b = Board(path)
    for a in args:
        STEPS[a](b)
        print('applied', a)
    b.save()
