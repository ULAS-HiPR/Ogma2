"""The cable pipe through the EuRoC tanks: the wires in it, and the bore they need (31 Dec 2026, D-31Dec.4).

Harness for the EuRoC rocket goes through a pipe in each tank (no raceways). This counts the wires and sizes the
bundle. Nothing is built: the wire list is the harness as designed on 31 December.

Stack, top to bottom (26 November meeting): av-bay, nitrogen bottle, e-reg 1 (fuel), fuel tank, e-reg 2 (nitrous),
nitrous tank, main valves and Fajita. The access panel sits low (D-21Nov.5), so its wires go past both tanks.
If both e-regs sit between the tanks instead, the third table is the fuel tank's pipe.
Burrito's USB stays in the av-bay on this rocket (D-1Jan.1). The second table is what its four wires would have taken.

Sourced:
- Outside diameters: M22759/11 wire, PTFE insulation, nominal, in inches (NASA NPSL page for the specification).
  10 AWG: 0.139 in, same specification.
Assumed:
- A hand-laid harness is 1.2 x the root of the sum of the squared diameters, and fills at most three quarters of the
  bore, so it can still be pulled through.
- Wire sizes: below, one a line. The servos' stay thick for their current; the rest goes as thin as its job allows.
  An e-reg's own pair is 18 AWG because it also feeds its two vents: about 9 A for a few seconds with both stuck.
Run: python3 docs/calculations/cable-pipe.py
"""
from math import sqrt

OD = {g: 25.4 * i for g, i in {28: .033, 26: .038, 22: .049, 20: .058, 18: .068, 12: .111, 10: .139}.items()}
TWIST3 = 1 + 2 / sqrt(3)            # three equal wires twisted together: their circle over one wire's
USB = [("Burrito's USB: a twisted pair for the data, 5 V and GND", 4, [2 * OD[28], OD[26], OD[26]])]


def shared(servo, key):
    """Both pipes: (what, how many wires, [diameters])."""
    return [
        ('valve servos: + down to the key on the panel', 1, [OD[servo]]),
        ('valve servos: + back up for the e-regs', 1, [OD[servo]]),
        ("valve servos: Fajita's GND", 1, [OD[servo]]),
        ("Fajita's electronics", 2, [OD[22]] * 2),
        ('CAN, Burrito to Fajita', 3, [TWIST3 * OD[28]]),
        ('CAN, the line the e-regs share', 3, [TWIST3 * OD[28]]),
        ('panel: pyro arm', 2, [OD[20]] * 2),
        ('panel: CATS Vega switch', 2, [OD[22]] * 2),
        ('panel: charging', 2, [OD[18]] * 2),
        ("panel: Burrito's on/off", 2, [OD[28]] * 2),
        ("panel: Salsa's arm key", 2, [OD[key]] * 2),
    ]


def fuel(servo, key):
    """The fuel tank's pipe also carries e-reg 2's own wires, from the av-bay."""
    return shared(servo, key) + [
        ("e-reg 2's electronics and its two vents", 2, [OD[18]] * 2),
        ("e-reg 2's valve servo: GND", 1, [OD[servo]]),
    ]



def together(servo, key):
    """The fuel tank's pipe with both e-regs between the tanks: their servo + and their CAN line stay below it."""
    return [r for r in shared(servo, key) if 'e-regs' not in r[0]] + [
        ("both e-regs' electronics and their four vents", 4, [OD[18]] * 4),
        ("the e-regs' valve servos: one GND that splits", 1, [OD[servo]]),
    ]


def bore(rows):
    return 1.2 * sqrt(sum(d * d for _, _, ds in rows for d in ds)) / 0.75


if __name__ == '__main__':
    for what, n, _ in fuel(12, 28):
        print(f'{n:3d}  {what}')
    print(f'{sum(n for _, n, _ in fuel(12, 28)):3d}  in the fuel tank\'s pipe, {sum(n for _, n, _ in shared(12, 28))} in the nitrous tank\'s\n')
    for usb, u in (([], ''), (USB, ", with Burrito's USB")):
        print(f'Bore needed{u}, mm (fuel tank / nitrous tank):')
        for servo, s in ((12, 'SER0064, servo wire 12 AWG'), (10, 'a stronger servo, 10 AWG')):
            for key, k in ((28, "Salsa's key a signal"), (12, "Salsa's key carrying its current")):
                print(f'  {bore(fuel(servo, key) + usb):4.1f} / {bore(shared(servo, key) + usb):4.1f}   {s}; {k}')
    print(f'Both e-regs between the tanks: {sum(n for _, n, _ in together(12, 28))} wires in the fuel tank\'s pipe, mm:')
    for servo, s in ((12, 'SER0064, servo wire 12 AWG'), (10, 'a stronger servo, 10 AWG')):
        for key, k in ((28, "Salsa's key a signal"), (12, "Salsa's key carrying its current")):
            print(f'  {bore(together(servo, key)):4.1f}   {s}; {k}')
