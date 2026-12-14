"""Churro PROP and ACT at 2S: pack current and voltage at the servo (14 Dec 2026).

D-14Dec.5 puts every pack at 2S and runs the servos straight off it, with no
converter at the load. This reuses the servo model of actuator-branch-estimate.py
(same stall, move and idle figures, same sources) and adds what 2S changes: the
pack current is the servo current itself, and the servo sees the pack voltage less
the pack's sag, the board and the harness.

Sourced:
- Molicel INR21700-P45B: DC internal resistance 15 mOhm at 50% SOC; 45 A continuous;
  4.2 V charge, 2.5 V cut-off (Molicel P45B datasheet). Used as the default 21700.
- HV servos are specified 6.0-8.4 V (Hitec, Savox data sheets cited in the 6S file).
Not sourced (marked):
- Harness lengths: Salsa sits in the av-bay, Fajita in the propulsion bay. ASSUMED
  0.5 m and 2.5 m one way. Copper: 14 AWG 8.3 mOhm/m, 12 AWG 5.2 mOhm/m.
- Board path (connectors, fuse, eFuse, shunt): ASSUMED 10 mOhm.
- Pack at Go 8.2 V (held up by its charger); late in a mission 7.4 V.
Run: python3 docs/calculations/actuator-2s.py
"""

R_CELL = 0.015
R_BOARD = 0.010
AWG = {'14 AWG': 0.0083, '12 AWG': 0.0052}
LEN = {'ACT (Salsa)': 0.5, 'PROP (Fajita)': 2.5}
V_PACK = {'at Go': 8.2, 'late': 7.4}

VALVE_STALL_A = (6.5, 8.0, 12.3)
FIN_STALL_A = (4.0, 8.0, 12.3)
MOVE_FRACTION = (0.35, 0.5, 0.7)
GROUP = (2, 3, 4)
SOLENOID_W = (6.0, 12.0, 20.0)
FINS = 4


def prop_amps(c):
    n, stall = GROUP[c], VALVE_STALL_A[c]
    move = MOVE_FRACTION[c] * stall
    return {'together': (n + 1) * stall, 'staggered': stall + n * move}


def act_amps(c):
    stall = FIN_STALL_A[c]
    move = MOVE_FRACTION[c] * stall
    sol = 2 * SOLENOID_W[c] / 7.8
    return {'together': FINS * stall + sol, 'staggered': stall + (FINS - 1) * move + sol}


def at_servo(v, amps, cells_parallel, ohm_per_m, length):
    r = 2 * R_CELL / cells_parallel + R_BOARD + 2 * length * ohm_per_m
    return v - amps * r


if __name__ == '__main__':
    for name, fn in (('PROP (Fajita)', prop_amps), ('ACT (Salsa)', act_amps)):
        print(name, '- pack amps (low / central / high):')
        for k in ('together', 'staggered'):
            print(f'  {k:10}', ' / '.join(f'{fn(c)[k]:5.1f}' for c in range(3)))
        print('  volts at the servo, central case, staggered and together:')
        for p in (1, 2):
            for g, r in AWG.items():
                cells = []
                for vk, v in V_PACK.items():
                    s = at_servo(v, fn(1)['staggered'], p, r, LEN[name])
                    t = at_servo(v, fn(1)['together'], p, r, LEN[name])
                    cells.append(f'{vk} {s:4.1f} / {t:4.1f}')
                print(f'    2S{p}P, {g}: ' + ';  '.join(cells))
        print()
    print('HV servos are specified down to 6.0 V.')
    # D-14Dec.13: DFRobot SER0064 on both branches, stall 3.9 A at 7.4 V (element14), rated 5.0-8.4 V.
    VALVE_STALL_A = FIN_STALL_A = (3.9, 3.9, 3.9)
    print()
    print('SER0064, 3.9 A stall (D-14Dec.13):')
    for name, fn in (('PROP (Fajita)', prop_amps), ('ACT (Salsa)', act_amps)):
        a = fn(1)
        late = [at_servo(7.4, a[k], 2, AWG['12 AWG'], LEN[name]) for k in ('staggered', 'together')]
        print(f"  {name}: {a['staggered']:.1f} A staggered, {a['together']:.1f} A together; "
              f"late, 2S2P, 12 AWG: {late[0]:.1f} / {late[1]:.1f} V")
