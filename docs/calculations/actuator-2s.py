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
- The solenoids in the lab: 24 V, 80 W to open and 4 W to hold (their label). The RCS has two (D-19Nov.6).
Not sourced (marked):
- A boost on Salsa from 2S to 24 V: ASSUMED 90 % efficient.
- Salsa's arm key on EuRoC's low panel (D-21Nov.5) adds a run down and back to ACT's positive lead: about 6 m, INFERRED
  (docs/briefs/churro-power-review.md); no harness is designed.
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


LAB_OPEN_W = 80.0
BOOST = 0.9
KEY_RUN = 6.0


def act_lab(opening, v):
    """ACT with the four fin servos stalled and `opening` lab solenoids pulling in, v volts at Salsa."""
    return FINS * FIN_STALL_A[1] + opening * LAB_OPEN_W / BOOST / v


def act_lab_sagging(opening, v_pack, key_run=0.0):
    """The same with the pack's sag, 2S2P on 12 AWG, and key_run metres more of it in the positive lead.

    A boost draws more amps as its input falls. Returns None when no voltage satisfies both: the feed collapses.
    """
    r = 2 * R_CELL / 2 + R_BOARD + (2 * LEN['ACT (Salsa)'] + key_run) * AWG['12 AWG']
    b = v_pack - r * FINS * FIN_STALL_A[1]
    d = b * b - 4 * r * opening * LAB_OPEN_W / BOOST
    if d < 0:
        return None
    v = (b + d ** 0.5) / 2
    return act_lab(opening, v), v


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
    print()
    print("With the lab's 24 V, 80 W solenoids through a boost (D-28Dec.1), four fin servos stalled:")
    for n, what in ((1, 'one opening '), (2, 'both opening')):
        go, late = (act_lab_sagging(n, v) for v in V_PACK.values())
        print(f'  {what}: {act_lab(n, 7.8):.1f} A at 7.8 V; with the sag '
              f'{go[0]:.1f} A at Go, {late[0]:.1f} A late ({go[1]:.1f} / {late[1]:.1f} V at the servo)')
    print(f'  The lock servo is not counted: {FIN_STALL_A[1]} A more if it stalls at the same moment.')
    print(f"  With Salsa's key on EuRoC's low panel, {KEY_RUN:.0f} m more of 12 AWG:")
    for n, what in ((1, 'one opening '), (2, 'both opening')):
        at = [act_lab_sagging(n, v, KEY_RUN) for v in V_PACK.values()]
        print(f'    {what}: ' + ', '.join(f'{x[1]:.1f} V at {x[0]:.0f} A {k}' if x else f'the feed collapses {k}'
                                          for k, x in zip(V_PACK, at)) + ' (the SER0064 needs 5.0 V)')
