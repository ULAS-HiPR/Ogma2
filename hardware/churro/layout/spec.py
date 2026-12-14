"""Churro's layout spec: the rows of docs/briefs/churro-layout-plan.md, in Burrito's format (tools/layout/engine).

Every distance is [J] (engineering judgement, approved by Seán 14 Dec) unless marked [R]. The chips' layout
sections are cited in LAYOUT_REFS (D-24Nov.4 rule 6); every passive that serves a chip has its own row naming the
pin it serves (D-24Nov.1); a power passive's row names the pins of both its pads (D-14Dec.15). The rows are in
placement order, scarce room by consequence (D-24Nov.4 rule 5): on each charger TI 11.1's first SYS capacitor, first
PMID capacitor and inductor, then the second SYS and PMID capacitors, then the rest.
"""
NAME = 'Churro'
W = 60.0                       # D-10Dec.2
H = 60.0                       # working length until placement sets it (D-4Dec.6: no free space)
ORIGIN = (100.0, 100.0)
RAIL_BAND = 4.0                # D-14Dec.1: bare board along both short edges for the rails
COPPER_LAYERS = 4              # Seán, 14 Dec (D-14Dec.14)

LAYOUT_REFS = {
    **{f'U{n}01': 'TI BQ25886 data sheet 11.1, in order: 1 SYS capacitor closest to SYS and GND; 2 PMID capacitor '
                  'closest to PMID and PGND; 3 inductor terminal to SW, SW copper small; 4 decoupling next to the IC, '
                  'same side; 5 AGND and PGND meet at the thermal pad; 6 thermal vias under the IC; pin table: VBUS '
                  '1 uF as close as possible, BAT 10 uF closely, REGN 4.7 uF, BTST 47 nF SW to BTST' for n in (1, 2, 3)},
    **{f'U50{n}': 'TI INA237 data sheet 10.1 and 9: IN+ and IN- Kelvin to the shunt; VS bypass 0.1 uF as close as '
                  'possible to the supply and ground pins' for n in (1, 2, 3)},
    'U504': 'TI ADS1115 data sheet 11.1 and 10.2: VDD bypass at least 0.1 uF, as close as possible, same layer, no via '
            'between it and the device',
    'U505': 'TI TCA9535 data sheet 7.4.1: bypass capacitors as close to the TCA9535 as possible',
}

_BQ = 'TI BQ25886 11.1'
NEAR = []
for n in (1, 2, 3):
    u = f'U{n}01'
    NEAR += [
        dict(rule='pads_to_pins', part=f'C{n}04', ic=u, pads={1: (15, 16), 2: (19, 20)}, mm=1.5,
             src=f'{_BQ} item 1: the SYS-GND loop, the tight spot; 1.5 mm each pad [J]; D-14Dec.15'),
        dict(rule='pads_to_pins', part=f'C{n}02', ic=u, pads={1: (21, 22), 2: (19, 20)}, mm=1.5,
             src=f'{_BQ} item 2: PMID and PGND; 1.5 mm each pad [J]; D-14Dec.15'),
        dict(rule='part_to_pins', part=f'L{n}01', ic=u, pin=(17, 18), mm=1.5,
             src=f'{_BQ} item 3: the inductor terminal at SW, SW copper small; 1.5 mm [J]. Widened to 2 mm and back '
                 f'once the rows were placed by consequence (Seán, 14 Dec)'),
        dict(rule='pads_to_pins', part=f'C{n}05', ic=u, pads={1: (15, 16)}, mm=3.0,
             src=f'{_BQ} item 1: second SYS capacitor, scarce room by consequence (D-24Nov.4 rule 5); 3 mm [J]'),
        dict(rule='pads_to_pins', part=f'C{n}05', ic=u, pads={2: (19, 20)}, mm=4.0,
             src=f'{_BQ} item 1, "or GND plane": the ground pad beside C{n}04, as on TI\'s EVM (figure 35), with its '
                 f'own via to the L2 plane; 4 mm (Seán, 14 Dec) [J]'),
        dict(rule='pads_to_pins', part=f'C{n}03', ic=u, pads={1: (21, 22), 2: (19, 20)}, mm=3.0,
             src=f'{_BQ} item 2: second PMID capacitor, optional in TI\'s figure 20 and stacked beyond the first in '
                 f'figure 35; 3 mm each pad, as C{n}05 (Seán, 14 Dec) [J]'),
        dict(rule='pads_to_pins', part=f'C{n}08', ic=u, pads={1: (12,)}, mm=1.5,
             src=f'{_BQ} pin table: BTST 47 nF, SW to BTST; the BTST pad at its pin, 1.5 mm [J]'),
        dict(rule='pads_to_pins', part=f'C{n}08', ic=u, pads={2: (17, 18)}, mm=2.5,
             src=f'{_BQ} pin table: the SW pad, 2.5 mm: BTST (pin 12) and SW (pins 17, 18) sit at opposite ends of the '
                 f'SYS side, 2.8 mm apart, so one 0402 cannot be 1.5 mm from both (Fable, approved 14 Dec) [J]'),
        dict(rule='part_to_pins', part=f'C{n}01', ic=u, pin=23, mm=1.5, src=f'{_BQ} pin table: VBUS 1 uF; 1.5 mm [J]'),
        dict(rule='part_to_pins', part=f'C{n}07', ic=u, pin=11, mm=1.5, src=f'{_BQ} item 4: REGN 4.7 uF; 1.5 mm [J]'),
        dict(rule='part_to_pins', part=f'C{n}06', ic=u, pin=(13, 14), mm=2.0, src=f'{_BQ} pin table: BAT 10 uF; 2 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}01', ic=u, pin=8, mm=3.0, src='ILIM sets the input limit; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}02', ic=u, pin=10, mm=3.0, src='ICHGSET sets the charge current; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}03', ic=u, pin=6, mm=3.0, src='VSET selects 8.4 V; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}05', ic=u, pin=7, mm=3.0,
             src='the TS divider bottom at its pin (D-24Nov.4 rule 4); 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}04', ic=u, pin=(7, 11), mm=3.0,
             src='the TS divider top, from REGN to TS; 3 mm [J]'),
    ]
for n in (1, 2, 3):
    NEAR += [
        dict(rule='part_to_pins', part=f'C50{n}', ic=f'U50{n}', pin=6, mm=2.0, src='TI INA237 10.1: VS bypass; 2 mm [J]'),
        dict(rule='part_to_pins', part=f'R50{n}', ic=f'U50{n}', pin=(9, 10), mm=5.0,
             src='TI INA237 10.1: the shunt Kelvin to IN+ and IN-; 5 mm [J]'),
    ]
NEAR += [
    dict(rule='part_to_pins', part='C504', ic='U504', pin=8, mm=2.0, src='TI ADS1115 11.1: VDD bypass, no via between; 2 mm [J]'),
    dict(rule='part_to_pins', part='R505', ic='U504', pin=7, mm=3.0, src='the divider bottom at AIN3 (D-24Nov.4 rule 4); 3 mm [J]'),
    dict(rule='part_to_pins', part='R504', ic='C401', mm=5.0,
         src='the divider top at the VBUS_5V rail, measured to its bulk capacitor (D-24Nov.4 rule 4); 5 mm [J]'),
    dict(rule='part_to_pins', part='C505', ic='U505', pin=24, mm=2.0, src='TI TCA9535 7.4.1: VCC bypass; 2 mm [J]'),
    *[dict(rule='part_to_pins', part=f'R51{k}', ic='C206', mm=5.0,
           src='LED current leaves the actuator pack through its resistor, at the pack copper (D-24Nov.4 rule 4); 5 mm [J]')
      for k in (2, 3, 4)],
    *[dict(rule='part_to_pins', part=f'R51{k}', ic=f'Q50{k - 4}', pin=1, mm=2.0,
           src='gate pull-down at the gate, so an open line holds the LED off; 2 mm [J]') for k in (5, 6, 7)],
    dict(rule='part_to_pins', part='D401', ic='J401', mm=5.0, src='the TVS where the bus enters; 5 mm [J]'),
    dict(rule='part_to_pins', part='F401', ic='J401', mm=5.0, src='the fuse on the line from the connector; 5 mm [J]'),
    dict(rule='part_to_pins', part='C401', ic='D401', mm=10.0, src='bulk by the TVS against the cable; 10 mm [J]'),
    dict(rule='part_to_pins', part='C601', ic='J605', pin=1, mm=3.0, src='bulk where Burrito\'s 3.3 V arrives; 3 mm [J]'),
]
# Parts with no distance row, and why (Seán, 14 Dec: the pull-ups carry none; LEDs and MOSFETs are not passives
# serving a chip's pin): R506-R511 (STAT and PG pull-ups, slow DC).
NO_ROW = ('R506', 'R507', 'R508', 'R509', 'R510', 'R511')
