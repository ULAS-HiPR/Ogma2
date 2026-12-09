"""Single-bridge hazard scan for Burrito: pad pairs that one solder bridge could join to harm.

A solder bridge between two neighbouring pads of different parts is the cheapest assembly fault. This lists every pad
pair closer than a rule's gap where the bridge would (a) put a supply onto an igniter's high side, past the arm switch
and the high-side switch; (b) put the pack or the armed rail onto a 3.3 V or 4 V rail; (c) join two channels' high
sides; or (d) bypass Q101's reverse-polarity block. Pads of the same part are skipped (an IC's own pitch is the
part's). Pad shapes are taken as their bounding boxes, so a reported gap is never larger than the real one.

Rev A review, 9 Dec 2026 (C1, C2 and the second check): docs/reviews/2026-12-09-burrito-revA/README.md.

Run with KiCad's own Python (it needs pcbnew), from hardware/burrito:
    python3 tools/pcb/bridge_scan.py Burrito.kicad_pcb
or inside KiCad's scripting console with the board open:
    exec(open('tools/pcb/bridge_scan.py').read())
Exit status 1 if any rule is broken.
"""
import fnmatch
import sys

import pcbnew

MM = pcbnew.ToMM

LOW_RAILS = ['FLIGHT_3V3', 'COMMS_3V3', 'CAN_3V3', 'CAN_SWITCH_OUT', 'EXT_3V3', 'EXT_3V3_PRELINK', '*_3V3',
             '*_3V3_PRELINK', '4V_PRE', 'CORE_HELD_4V', 'USB_VBUS']
PACK = ['VBAT_BURRITO_INPUT', 'ENERGY_TAP', 'VBAT_SHUNT_IN', 'VBAT_PROTECTED', 'RECOVERY_ARMED_VBAT', 'PYRO?_ENERGY']
HIGH = ['OUTPUT?_HIGH']

# (name, nets on one side, nets on the other, least pad-to-pad gap in mm)
RULES = [
    ('supply onto an igniter high side', LOW_RAILS + PACK, HIGH, 0.8),
    ('pack or armed rail onto a logic rail', PACK, LOW_RAILS, 0.8),
    ('two channels\' high sides joined', HIGH, HIGH, 0.8),
    ('Q101 reverse block bypassed', ['VBAT_BURRITO_INPUT'], ['ENERGY_TAP', 'VBAT_SHUNT_IN', 'VBAT_PROTECTED'], 0.8),
]

# Pairs left as they are, each with the check that finds the bridge on arrival (Rev A review README).
ACCEPTED = {
    frozenset({('C1304', '1'), ('C1306', '1')}): 'buck input and output caps; U1401 OVLO guards the core; meter TP19 to TP18',
    frozenset({('C1304', '1'), ('C1305', '1')}): 'buck input and output caps; U1401 OVLO guards the core; meter TP19 to TP18',
    frozenset({('R7101', '2'), ('C1305', '1')}): 'buck input and output; U1401 OVLO guards the core; meter TP19 to TP18',
    frozenset({('C1002', '1'), ('C1004', '1')}): 'needs a reversed pack too; Q101 in diode mode reads one way only',
}


def match(net, pats):
    return any(fnmatch.fnmatchcase(net, p) for p in pats)


def gap(a, b):
    dx = max(a[0] - b[2], b[0] - a[2], 0.0)
    dy = max(a[1] - b[3], b[1] - a[3], 0.0)
    return (dx * dx + dy * dy) ** 0.5


def scan(board):
    pads = []
    for f in board.GetFootprints():
        for p in f.Pads():
            if not (p.IsOnLayer(pcbnew.F_Cu) or p.IsOnLayer(pcbnew.B_Cu)):
                continue
            bb = p.GetBoundingBox()
            pads.append((f.GetReference(), p.GetNumber(), p.GetNetname(),
                         (MM(bb.GetLeft()), MM(bb.GetTop()), MM(bb.GetRight()), MM(bb.GetBottom())),
                         p.IsOnLayer(pcbnew.F_Cu), p.IsOnLayer(pcbnew.B_Cu)))
    found = []
    for name, side_a, side_b, least in RULES:
        A = [p for p in pads if match(p[2], side_a)]
        B = [p for p in pads if match(p[2], side_b)]
        seen = set()
        for a in A:
            for b in B:
                if a[0] == b[0] or a[2] == b[2] or not ((a[4] and b[4]) or (a[5] and b[5])):
                    continue
                key = tuple(sorted([(a[0], a[1]), (b[0], b[1])]))
                if key in seen:
                    continue
                seen.add(key)
                g = gap(a[3], b[3])
                if g < least:
                    found.append((name, least, g, a, b, ACCEPTED.get(frozenset(key))))
    return found


def main(board):
    found = scan(board)
    broken = [x for x in found if not x[5]]
    for name, least, g, a, b, why in sorted(found, key=lambda x: (bool(x[5]), x[0], x[2])):
        tag = f'accepted ({why})' if why else 'BROKEN'
        print(f'{g:.3f} mm < {least} mm  {name}:  {a[0]}.{a[1]} {a[2]}  <->  {b[0]}.{b[1]} {b[2]}  {tag}')
    print(f'{len(broken)} broken, {len(found) - len(broken)} accepted')
    return 1 if broken else 0


if __name__ == '__main__':
    if len(sys.argv) > 1:
        sys.exit(main(pcbnew.LoadBoard(sys.argv[1])))
    main(pcbnew.GetBoard())
