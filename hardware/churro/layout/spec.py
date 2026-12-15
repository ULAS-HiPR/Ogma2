"""Churro's layout spec: the rows of docs/briefs/churro-layout-plan.md, in Burrito's format (tools/layout/engine).

Every distance is [J] (engineering judgement, approved by Seán 14 Dec) unless marked [R]. The chips' layout
sections are cited in LAYOUT_REFS (D-24Nov.4 rule 6); every passive that serves a chip has its own row naming the
pin it serves (D-24Nov.1); a power passive's row names the pins of both its pads (D-14Dec.15). The rows are in
placement order, scarce room by consequence (D-24Nov.4 rule 5): on each charger TI 11.1's first SYS capacitor, first
PMID capacitor and inductor, then the second SYS and PMID capacitors, the chip's small parts, and the bulk SYS and
BAT capacitors last.
"""
NAME = 'Churro'
W = 60.0                       # D-10Dec.2
H = 48.0                       # set by placement, 15 Dec: J401's depth and the bottom band (D-4Dec.6)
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

# Each charger block's parts relative to its BQ25886, by suffix (C04 is C104, C204, C304): x, y in mm, rotation in
# degrees. Written by hand after TI's layout example (SLUSD88A figure 35) once the block placer failed with the
# 1206s (Seán, 15 Dec, "3. Oui"): PMID capacitors stacked above, the inductor above the SW corner, the 0805 SYS
# capacitor upright on the SYS side, the bulk SYS capacitors in two face-to-face pairs to its right, BAT below-right,
# the small parts on the bottom and left. Placed and checked by template_block.py.
CHARGER_TEMPLATE = {
    'C04': (3.6, -0.4, 90),
    'L01': (3.6, -4.1, 270),
    'C02': (0.4, -3.6, 0),
    'C03': (0.3, -5.6, 0),
    'C01': (-2.8, -3.4, 180),
    'C08': (2.9, 2.3, 45),
    'C07': (0.4, 4.1, 270),
    'C06': (5.6, 2.3, 0),
    'C12': (4.65, 5.7, 270),
    'R01': (-1.3, 3.1, 180),
    'R02': (1.6, 3.7, 270),
    'R03': (-3.1, 0.5, 90),
    'R05': (-2.7, 3.2, 270),
    'R04': (-1.3, 4.1, 180),
    'C05': (8.55, -2.05, 90),
    'C09': (8.55, 2.65, 270),
    'C10': (10.95, -2.05, 90),
    'C11': (10.95, 2.65, 270),
}

# Each channel strip as place_strip.py placed it (15 Dec), relative to its pack connector's pin 1, the board edge at
# y = 0 and the strip running inward: 0 misses in 3 distances each.
STRIP_TEMPLATE = {
    1: {'J601': (0.0, 9.068, 0), 'J604': (11.17, 9.068, 0), 'R501': (5.575, 15.238, 0), 'U501': (2.875, 18.938, 0),
        'C501': (6.975, 17.638, 0)},
    **{n: {f'J60{n}': (0.0, 9.068, 0), f'R50{n}': (6.13, 14.988, -90), f'U50{n}': (1.93, 15.088, 0),
           f'C50{n}': (4.63, 17.188, 0)} for n in (2, 3)},
}

# The floor plan (Seán, 15 Dec, "1. Oui"): three channel columns along the top long edge, AV, actuator and CATS from
# the left, each its strip at the edge and its charger block below it turned 90 degrees, so the block's BAT side faces
# the strip's shunt; the 5 V input, the monitoring and the LEDs along the bottom long edge. Per channel: the strip's
# pin-1 x, and the block's left x and top y, in board mm from the top-left corner; the rail bands keep x 0-4 and
# 56-60 bare (D-14Dec.1).
FLOOR = {1: dict(strip_x=8.12, block_left=6.2, block_top=20.75),
         2: dict(strip_x=27.76, block_left=23.36, block_top=17.65),
         3: dict(strip_x=42.36, block_left=37.96, block_top=17.65)}
BLOCK_TURN = 90        # the charger template turned this many degrees on the board

# The bottom band, by hand once the greedy placer kept giving the TCA9535's place by J605 to the input capacitor
# (15 Dec): x in board mm, the distance up from the bottom edge, rotation. J401 under the CATS column, J605 in the
# middle with the LED block on its right (place_board.py) and the TCA9535 on its left. The rest of the band, the
# input chain first, is placed greedily round them.
BAND_TEMPLATE = {
    'J401': (50.0, 9.07, 180),
    'J605': (29.0, 3.1, 0),                # face 0.6 mm in, so its mounting pads keep 0.4 mm from the edge
    'U505': (19.07, 4.5, 0),
}
LENGTH = 48.0
# Silkscreen names that stay (D-14Dec.16 hides the rest): each LED's colour beside it (D-4Dec.11; Seán, 15 Dec,
# "1. Défaut"), 1 mm text, 0.15 mm line (D-4Dec.10). Their meaning is Burrito's to set.
LED_LABELS = {'D501': 'G', 'D502': 'W', 'D503': 'A'}

_BQ = 'TI BQ25886 11.1'
NEAR = []
for n in (1, 2, 3):
    u = f'U{n}01'
    NEAR += [
        dict(rule='pads_to_pins', part=f'C{n}04', ic=u, pads={1: (15, 16), 2: (19, 20)}, mm=1.5,
             src=f'{_BQ} item 1: the SYS-GND loop, the tight spot, an 0805 at the pins (D-14Dec.19); 1.5 mm each pad '
                 f'[J]; D-14Dec.15'),
        dict(rule='pads_to_pins', part=f'C{n}02', ic=u, pads={1: (21, 22), 2: (19, 20)}, mm=1.5,
             src=f'{_BQ} item 2: PMID and PGND; 1.5 mm each pad [J]; D-14Dec.15'),
        dict(rule='part_to_pins', part=f'L{n}01', ic=u, pin=(17, 18), mm=1.5,
             src=f'{_BQ} item 3: the inductor terminal at SW, SW copper small; 1.5 mm [J]. Widened to 2 mm and back '
                 f'once the rows were placed by consequence (Seán, 14 Dec)'),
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
        dict(rule='part_to_pins', part=f'C{n}06', ic=u, pin=(13, 14), mm=2.0,
             src=f'{_BQ} pin table: BAT 10 uF after derating; the 0805 at the pins, a 1206 behind (D-14Dec.19); 2 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}01', ic=u, pin=8, mm=3.0, src='ILIM sets the input limit; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}02', ic=u, pin=10, mm=3.0, src='ICHGSET sets the charge current; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}03', ic=u, pin=6, mm=3.0, src='VSET selects 8.4 V; 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}05', ic=u, pin=7, mm=3.0,
             src='the TS divider bottom at its pin (D-24Nov.4 rule 4); 3 mm [J]'),
        dict(rule='part_to_pins', part=f'R{n}04', ic=u, pin=(7, 11), mm=3.0,
             src='the TS divider top, from REGN to TS; 3 mm [J]'),
        # the bulk capacitors (D-14Dec.19; Seán, 15 Dec, "1. Oui", "2.oui" to Fable): four 1206 on SYS behind the 0805
        # at the pins, one 1206 on BAT. Each is measured by its SYS or BAT pad only, within 1 mm of the one it pairs
        # with, so they sit face to face on one pour; each ground pad gets its own via to the plane, checked at the
        # copper stage. Every SYS pad stays within 8 mm of the SYS pins.
        dict(rule='pads_to_pins', part=f'C{n}05', ic=u, pads={1: (15, 16)}, mm=8.0,
             src=f'{_BQ} item 1: the first bulk SYS capacitor; its SYS pad within 8 mm of the SYS pins [J]'),
        *[r for k, prev in ((9, 5), (10, 5), (11, 9)) for r in (
            dict(rule='pads_to_pins', part=f'C{n}{k:02d}', ic=f'C{n}{prev:02d}', pads={1: (1,)}, mm=1.0,
                 src=f'{_BQ} item 1: bulk SYS capacitor, its SYS pad beside C{n}{prev:02d}\'s; 1 mm [J]'),
            dict(rule='pads_to_pins', part=f'C{n}{k:02d}', ic=u, pads={1: (15, 16)}, mm=8.0,
                 src=f'{_BQ} item 1: the bound on the bulk SYS capacitors; SYS pad within 8 mm [J]'))],
        dict(rule='pads_to_pins', part=f'C{n}12', ic=f'C{n}06', pads={1: (1,)}, mm=1.0,
             src=f'{_BQ} pin table: the bulk BAT capacitor, its BAT pad beside C{n}06\'s; 1 mm [J]'),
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
    *[dict(rule='part_to_pins', part=f'Q50{k}', ic=f'D50{k}', pin=1, mm=3.0,
           src='each LED driver beside its LED, its drain at the cathode (Seán, 15 Dec, "2. Oui"); 3 mm [J]')
      for k in (1, 2, 3)],
    dict(rule='part_to_pins', part='U505', ic='J605', pin=(2, 3), mm=6.0,
         src='the TCA9535 by J605, where the I2C arrives (Seán, 15 Dec, "2. Oui"); 6 mm [J]'),
    *[dict(rule='part_to_pins', part=f'R51{k}', ic='C206', mm=5.0,
           src='LED current leaves the actuator pack through its resistor, at the pack copper (D-24Nov.4 rule 4); 5 mm [J]')
      for k in (2, 3, 4)],
    *[dict(rule='part_to_pins', part=f'R51{k}', ic=f'Q50{k - 4}', pin=1, mm=2.0,
           src='gate pull-down at the gate, so an open line holds the LED off; 2 mm [J]') for k in (5, 6, 7)],
    dict(rule='part_to_pins', part='D401', ic='F401', pin=2, mm=5.0,
         src='the TVS where the bus enters, at the fuse\'s output: it sits on VBUS_5V, after F401, so it shares no '
             'net with J401 (the first row named J401 and measured nothing, found 15 Dec); 5 mm [J]'),
    dict(rule='part_to_pins', part='F401', ic='J401', mm=5.0, src='the fuse on the line from the connector; 5 mm [J]'),
    dict(rule='part_to_pins', part='C401', ic='D401', mm=10.0, src='bulk by the TVS against the cable; 10 mm [J]'),
    dict(rule='part_to_pins', part='C601', ic='J605', pin=1, mm=3.0, src='bulk where Burrito\'s 3.3 V arrives; 3 mm [J]'),
]
# Parts with no distance row, and why (Seán, 14 Dec: the pull-ups carry none; LEDs and MOSFETs are not passives
# serving a chip's pin): R506-R511 (STAT and PG pull-ups, slow DC).
NO_ROW = ('R506', 'R507', 'R508', 'R509', 'R510', 'R511')
