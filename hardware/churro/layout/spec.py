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
    1: {'J601': (-1.87, 10.41, 90), 'J604': (10.08, 10.41, 90), 'R501': (5.575, 15.238, 0),      # Nano-Fit, D-31Dec.2
        'U501': (2.875, 18.938, 0), 'C501': (6.975, 17.638, 0)},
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
# "1. Défaut"), 1 mm text, 0.15 mm line (D-4Dec.10). Their meaning is Burrito's to set. Each sits level with its
# LED's upper pad (the silkscreen pass, 15 Dec: lower down, W and A sat on the LED gate vias).
LED_LABELS = {'D501': 'G', 'D502': 'W', 'D503': 'A'}
# Bench test points (Seán, 15 Dec: "1. oui", Fable's default), 1.0 mm pads; on the top since 15 Dec ("Mets les points
# de touches sur le « front »"), numbered TP1 to TP8 as on Burrito ("3. Les autres numéroter"), each number beside its
# pad ('left', 'right', 'above' or 'below'; 'up' reads upwards on the right) and the list on the back. SYS sits in each
# charger block's SYS pour on L1, which joins it; EXT_3V3, SCL and SDA, in J605's pin order, in a column in the gap
# west of charger 2, each fed by an L1 stub from a via on its L4 trunk line, its number clear of charger 2's pads and
# R505's via; 5V and GND as a pair under charger 1, 5V on a via in the pad to the L4 VBUS_5V pour,
# GND on one to the L2 plane. ref: (x, y, label, side[, gap]); a gap counts from the pad's centre to the label's box.
_TPX = 22.1                                     # the I2C column's x; its trunk lines run at x 20.6, 21.0 and 21.4 on L4
TP_TEMPLATE = {
    **{f'TP{k}': (13.1 + FLOOR[k]['block_left'] - FLOOR[1]['block_left'],
                  26.5 + FLOOR[k]['block_top'] - FLOOR[1]['block_top'], f'TP{k}', 'left') for k in (1, 2, 3)},
    'TP4': (15.2, 37.3, 'TP4', 'left'),
    **{f'TP{k}': (_TPX, 18.8 + 2.2 * (k - 5), f'TP{k}', 'right') for k in (5, 6, 7)},
    'TP8': (17.4, 37.3, 'TP8', 'right'),
}
# Two plated M3 holes (Seán, 15 Dec, on the render: "Tu peux mettre les trous ici"; D-15Dec.3, replacing D-14Dec.3):
# top right beside J603 and bottom left, each where its 5.5 mm GND ring (an ISO 14580 M3 head) stays out of the
# 4 mm rail bands and clear of every part and track. Board-only footprints, on GND.
MOUNTING_HOLES = {'H1': (53.0, 6.5), 'H2': (7.0, 42.6)}
WASHER = 4.0                     # D-4Dec.13, 3: outer-layer signal copper, courtyards and silk keep out of this radius
# Connector silkscreen (Seán, 15 Dec: "2. oui", Fable's default): each connector's name, 1 mm, and a filled triangle
# pointing at pin 1. Offsets from pin 1's pad centre, board mm; a label's edge sits there ('left': text ends at it,
# 'right': text starts at it, 'centre'). AV's and AV OUT's names sit under their own pins, in the row above R501 that
# the Nano-Fits leave free (D-31Dec.2); ACT's and CATS's right of their charge legs (C504 takes the left of J602's
# pins, and the legs cross the space beside them).
CONNECTOR_SILK = {
    'J601': dict(text='AV', at=(3.75, 2.3), side='centre', mark=(-1.35, 0.0), point='right'),
    'J602': dict(text='ACT', at=(6.69, 3.0), side='right', mark=(-1.25, 0.0), point='right'),
    'J603': dict(text='CATS', at=(6.69, 3.0), side='right', mark=(-1.25, 0.0), point='right'),
    'J604': dict(text='AV OUT', at=(-1.2, 2.3), side='centre', mark=(-1.35, 0.0), point='right'),
    'J401': dict(text='5V IN', at=(1.0, -4.0), side='right', mark=(1.25, 0.0), point='left'),
    'J605': dict(text='I2C', at=(6.125, -1.7), side='centre', mark=(0.0, -1.35), point='down'),
}
# J605's name sits over its unused pins 5 and 6 (the silkscreen pass, 15 Dec: over pins 2 and 3 it sat on their vias).
# Footprint silk (the silkscreen pass): each line keeps 0.3 mm inside the board edge (standing rules, 1 Dec list, 3), so
# the connectors' outlines stop short of the edge their faces sit on; where two parts' lines come closer than 0.15 mm
# (KiCad's silk clearance), the later reference's line goes (the charger dividers' R n01 and R n04, side by side).
SILK_EDGE, SILK_GAP = 0.3, 0.15
BOARD_TEXT = dict(text='CHURRO\nR1.0', left=49.8, y=16.5, size=1.0)  # Burrito's form, "BURRITO R1.0", in two lines
# Waves under the board's name (Seán, 15 Dec: "Pourrais-tu dessiner sur la carte? Des ondes?"): three sine waves, one
# per charge channel, a third of a period apart like three phases. Name and waves sit in the free strip right of U503,
# under CATS (x 49.75 to 55.5); H2 took their first place, bottom left. Board mm; 0.15 mm line (D-4Dec.10).
BOARD_WAVES = dict(left=50.0, periods=2.5, wavelength=2.0, amplitude=0.4, rows=(19.1, 20.3, 21.5), width=0.15,
                   step=0.05)
# The back's silkscreen, in Burrito's form (Seán, 15 Dec: "remplisse la sérigraphie comme sur Burrito ... et ajoutes un
# « legend » et texte graphique comme CHURRO et au « back »", and "Oui exactement !" to the list): the name in TeX Gyre
# Heros Bold over its subtitle, IF FOUND, HOUSTON, the ULAS HiPR logo, the test point legend, the parts list, a churro
# drawn here, and waves over the rest. Laid out by layout/art_back.py; the font and logo are Burrito's
# (hardware/burrito/layout/art). The parts are the schematic's (D-14Dec.9, D-14Dec.11, D-14Dec.12).
BACK_ART = dict(
    name='CHURRO',
    lines=['OGMA 2 POWER BOARD   R1.0   2026-12', 'ULAS HiPR'],
    found=['IF FOUND IN A FIELD, IT IS OURS:', 'ULAS HiPR, UNIVERSITY OF LIMERICK'],
    houston='HOUSTON, WE HAVE A CHURRO',
    churro=(8.98, 22.34),            # D-27Dec.1: the rocket's centre seen from below, where the first drawing was
    # D-21Dec.4, the ink's centre seen from below: right of the parts list, under U101's thermal pad on the back
    line=dict(text=['In Claude', 'we trust'], h=1.3, stroke=0.2, pitch=2.08, at=(50.6, 36.22)),
    specs=['CHARGE  3x BQ25886, 2S boost', 'MONITOR  3x INA237, ADS1115', 'STATUS  TCA9535, 3 LEDs',
           'INPUT  5 V, 5 A fuse, SMBJ6.0A', 'PCB  4 LAYERS, 1.6 mm, 60 x 48 mm'],
    title_font='fonts/texgyreheros-bold.otf', logo='ulas-hipr-logo.png',
    over_vias=True)                  # D-16Dec.1: the back's art crosses the filled, capped vias, as on Burrito
# The STAT and PG pull-ups beside the TCA9535's pins (15 Dec, for routing stage 3; they carry no distance row, NO_ROW):
# each 0402 level with its pin, signal pad (2) towards it, in two staggered columns so the second column's traces pass
# between the first's parts. ref: (U505 pin, x offset of the resistor's centre from the pin's centre), at 0 degrees.
PULLUP_TEMPLATE = {'R506': (4, -1.9575), 'R507': (5, -3.9075), 'R508': (6, -1.9575), 'R509': (7, -3.9075),
                   'R510': (8, -1.9575), 'R511': (9, -3.9075)}

# Every top-side part pinned where the routed board has it (Seán, 15 Dec, "3. Oui"; first U504 alone, whose TS inputs
# reach only the series resistors placed after the greedy pass): pinned.py, read from the board at 27b564c.
import importlib.util as _ilu                                                            # noqa: E402
from pathlib import Path as _Path                                                        # noqa: E402
_pin = _ilu.spec_from_file_location('pinned', _Path(__file__).with_name('pinned.py'))
_pinned = _ilu.module_from_spec(_pin)
_pin.loader.exec_module(_pinned)
PINNED = dict(_pinned.PINNED)
# The cold read's new parts (16 Dec 2026): R521, the one pull-down for U505's seven unused inputs, left of pin 11 with its
# pad 1 towards the pin; C602, the AV pack's damping footprint (DNP, D-16Dec.7), in the PACK_AV pour under J601, the
# one free spot on the AV pack's node, its + pad towards R501.
PINNED.update({'R521': (14.2, 46.425, 180), 'C602': (7.0, 15.25, 180)})
# The TS series resistors (Seán, 15 Dec, "1. oui"), placed after the greedy pass so no other part moves: R518 (AV)
# upright in the gap west of U504, its pad 2 level with pin 4; R519 (ACT) and R520 (CATS) flat in the pocket above
# U504, between J604's and J602's pins, each where its line passes. ref: (centre x, y, the side pad 1 (TS) faces).
TS_SERIES_TEMPLATE = {'R518': (19.3, 14.8531, 'top'), 'R519': (22.11, 12.5, 'right'), 'R520': (23.69, 11.4, 'left')}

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
    *[dict(rule='part_to_pins', part=f'R5{18 + k}', ic='U504', pin=4 + k, mm=5.0,
           src='the TS series resistor near its input, so the 100k node stays short (Seán, 15 Dec, "1. oui"); 5 mm [J]')
      for k in range(3)],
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
    dict(rule='part_to_pins', part='F401', ic='Q401', mm=12.0,
         src='the fuse on the line after Q401, nothing branching between them; was F401 to J401, 5 mm, until Q401 '
             'came between them (D-19Dec.1); 12 mm [J]'),
    dict(rule='part_to_pins', part='Q401', ic='J401', pin=1, mm=10.0,
         src='the reverse-polarity FET on the line from the connector, before anything else sees it (D-19Dec.1); 10 mm [J]'),
    dict(rule='part_to_pins', part='R401', ic='Q401', pin=4, mm=2.0, src='the gate pull-down at the gate; 2 mm [J]'),
    dict(rule='part_to_pins', part='C401', ic='D401', mm=10.0, src='bulk by the TVS against the cable; 10 mm [J]'),
    dict(rule='part_to_pins', part='C601', ic='J605', pin=1, mm=3.0, src='bulk where Burrito\'s 3.3 V arrives; 3 mm [J]'),
    dict(rule='part_to_pins', part='C602', ic='J601', pin=1, mm=5.0,
         src='the AV pack\'s damping at its connector, against the lead\'s inductance (D-16Dec.7); 5 mm [J]'),
]
# Parts with no distance row, and why (Seán, 14 Dec: the pull-ups carry none; LEDs and MOSFETs are not passives
# serving a chip's pin): R506-R511 (STAT and PG pull-ups, slow DC).
NO_ROW = ('R506', 'R507', 'R508', 'R509', 'R510', 'R511', 'R521')    # R521: the unused inputs' pull-down, DC

# ---------------------------------------------------------------------------------------------------------------
# Hard copper, routing stage 1 (Seán, 15 Dec 2026: "2. Oui" to routing band by band, the hard copper first; the
# reservations of docs/briefs/churro-layout-plan.md section 2). Board mm, y down. Drawn by hard_copper.py.
# Zones: dict(zone=net, layer, prio, poly); tracks: dict(net, layer, w, path); vias: dict(net, via, d, drill).
# Zones fill under the project's rules (Churro.kicad_dru): 0.1 mm from other nets (JLC pad to track, D-23Nov.17),
# SMD pads joined solid, islands removed. A higher prio fills first; the lower one keeps its clearance from it.
# Widths by IPC-2221 on 1 oz outer copper (JLC 4-layer: 1 oz outer, 0.5 oz inner by default, JLC copper-weight page).
# ---------------------------------------------------------------------------------------------------------------
CHANNEL = {1: 'AV', 2: 'ACT', 3: 'CATS'}
# Each charger block's copper is block 1's, moved by its block's shift (FLOOR), so the three are identical.
BLOCK_SHIFT = {n: (FLOOR[n]['block_left'] - FLOOR[1]['block_left'], FLOOR[n]['block_top'] - FLOOR[1]['block_top'])
               for n in FLOOR}
ROLE_NET = {'SW': '/Charger {ch}/SW', 'SYS': '/Charger {ch}/SYS', 'PMID': '/Charger {ch}/PMID', 'BAT': '/CHG_{ch}',
            'VBUS': '/VBUS_5V', 'GND': 'GND', 'TS': '/TS_{ch}', 'STAT': '/STAT_{ch}', 'PG': '/PG_{ch}',
            **{r: '/Charger {ch}/' + r for r in ('BTST', 'REGN', 'ICHGSET', 'ILIM', 'VSET', 'DPDM')}}
_GV = dict(d=0.45, drill=0.2)            # a ground via in a capacitor's ground pad (filled and capped, D-22Nov.29)
CHARGER_COPPER = [
    # TI BQ25886 11.1, in its order. 1: SYS loop. The SYS pour joins pins 15-16, Cn04 and the four 1206s; Cn04's
    # ground returns through its own two vias to L2 and the thermal pad's vias (SW lies between it and PGND).
    dict(zone='SYS', layer='F.Cu', prio=5, poly=[(11.5, 20.9), (14.65, 20.9), (14.65, 25.3), (14.25, 25.3),
         (14.25, 28.45), (13.75, 28.45), (13.75, 30.0), (13.25, 30.0), (13.25, 30.6), (12.35, 30.6), (12.35, 28.45),
         (11.5, 28.45)]),
    # 2: PMID. Pins 21-22 to Cn02 and Cn03, and up to Ln01 through the gap between the two caps' ground pads; the
    # gap is 0.34 mm of copper, so an L3 patch with six vias carries the inductor current alongside it.
    dict(zone='PMID', layer='F.Cu', prio=5, poly=[(6.87, 28.0), (8.4, 28.0), (8.4, 32.25), (10.45, 32.25),
         (10.45, 33.35), (9.95, 33.35), (9.95, 34.1), (6.35, 34.1), (6.35, 32.25), (7.95, 32.25), (7.95, 30.5),
         (6.87, 30.5)]),
    dict(zone='PMID', layer='In2.Cu', prio=5, poly=[(6.4, 28.3), (9.9, 28.3), (9.9, 34.1), (6.4, 34.1)]),
    *[dict(net='PMID', via=v, **_GV) for v in ((7.6, 28.75), (7.6, 29.75), (6.8, 33.5), (7.55, 33.5),
                                                (8.8, 33.4), (9.45, 33.2))],
    # 3: SW. Pins 17-18 to Ln01, under Cn04's ground pad and left of pin 18: as small as the current allows.
    dict(zone='SW', layer='F.Cu', prio=6, poly=[(9.0, 28.0), (10.6, 28.0), (10.6, 29.95), (12.3, 29.95),
         (12.3, 31.35), (10.75, 31.35), (10.75, 30.5), (9.0, 30.5)]),
    # BAT: pins 13-14 up the slot between Cn04 and Cn08 to Cn06 and Cn12, face to face.
    dict(zone='BAT', layer='F.Cu', prio=4, poly=[(13.3, 30.6), (13.3, 30.0), (13.9, 30.0), (13.9, 28.55),
         (14.3, 28.55), (14.3, 27.55), (17.7, 27.55), (17.7, 29.2), (14.35, 29.2), (14.35, 30.6)]),
    # 5: PGND and AGND meet at the thermal pad: pins 19-20 and 3-5 joined to it; Cn02's ground to pins 19-20.
    dict(zone='GND', layer='F.Cu', prio=1, poly=[(8.4, 30.55), (10.45, 30.55), (10.45, 32.3), (8.4, 32.3)]),
    *[dict(net='GND', layer='F.Cu', w=0.25, path=p) for p in (
        [(10.812, 31.595), (11.62, 31.595)], [(10.812, 32.095), (11.62, 32.095)],
        [(12.525, 34.808), (12.525, 34.0)], [(13.025, 34.808), (13.025, 34.0)], [(13.525, 34.808), (13.525, 34.0)])],
    # Each capacitor ground pad has its own vias to the L2 plane (plan section 3).
    *[dict(net='GND', via=v, **_GV) for v in (
        (11.42, 28.88), (11.42, 29.6),                       # Cn04
        (9.25, 21.45), (9.25, 22.35), (9.25, 23.85), (9.25, 24.75),        # Cn10, Cn05
        (16.9, 21.45), (16.9, 22.35), (16.9, 23.85), (16.9, 24.75),        # Cn11, Cn09
        (14.72, 26.3), (15.43, 26.3),                        # Cn06
        (19.955, 27.75), (19.955, 28.65),                    # Cn12
        (8.8, 31.5), (9.53, 31.5),                           # Cn02
        (6.8, 31.6), (7.55, 31.6),                           # Cn03
        (9.375, 36.42))],                                    # Cn01
    # VBUS: pin 23 is boxed in by Cn02 and pin 24, so it leaves through a via beside the pin (0.35/0.2) and meets
    # Cn01 and the L4 bus there; Cn01 takes a via in its pad. Up to 1.22 A per charger (ILIM, D-14Dec.9).
    dict(net='VBUS', layer='F.Cu', w=0.25, path=[(10.812, 33.595), (10.22, 33.595)]),
    # 0.45/0.25, not 0.35/0.2 (cold read, 16 Dec): the whole input current passes this one barrel; C n02's pad, 0.31 mm
    # away, leaves no room for a second via or a wider one
    dict(net='VBUS', via=(10.22, 33.595), d=0.45, drill=0.25),
    dict(net='VBUS', via=(9.375, 34.87), d=0.6, drill=0.3),
    dict(net='VBUS', layer='B.Cu', w=0.6, path=[(9.375, 34.87), (9.375, 34.44), (10.22, 33.595)]),
    dict(net='VBUS', layer='B.Cu', w=1.0, path=[(9.375, 34.87), (10.6, 36.095), (10.6, 37.6)]),
]
# Routing stage 2, the charger block's subcircuits (Seán, 15 Dec: "1. allez !": block 1 alone first, then a stop
# before copying them to blocks 2 and 3; "nothing global", so STAT, PG and TS end at their own via, where the routes
# between blocks start). Same frame as CHARGER_COPPER. Signal vias 0.35/0.2 mm; every 0402 ground pad has its via.
# Corners are 45° with legs of 0.2 mm (0.28 mm diagonals), over the 0.25 mm least jog.
SUB_BLOCKS = (1, 2, 3)       # Seán, 15 Dec: "1. Oui", copied to blocks 2 and 3
_SV = dict(d=0.35, drill=0.2)
CHARGER_SUB = [
    # BTST: pin 12 out and up to Cn08's BTST pad; its SW pad drops through a via to L3 and back up in the SW pour
    # beside pin 18 (SW, BAT and SYS lie between them on L1).
    dict(net='BTST', layer='F.Cu', w=0.25, path=[(14.737, 31.595), (15.214, 31.595), (15.414, 31.395), (15.414, 30.284)]),
    dict(net='SW', via=(14.736, 29.606), **_SV), dict(net='SW', via=(11.0, 30.9), **_SV),
    dict(net='SW', layer='In2.Cu', w=0.25, path=[(11.0, 30.9), (13.442, 30.9), (14.736, 29.606)]),
    # REGN: pin 11 to Cn07, and Cn07 to Rn04 (the TS divider's top) under Cn07's body.
    dict(net='REGN', layer='F.Cu', w=0.25, path=[(14.737, 32.095), (16.11, 32.095)]),
    dict(net='REGN', layer='F.Cu', w=0.2, path=[(16.11, 32.445), (16.675, 32.445), (16.875, 32.645), (16.875, 33.635)]),
    # ICHGSET: pin 10 is boxed in by Cn07, so it drops through a via beside the pin and comes up in Rn02's pad. The
    # three vias beside pins 10, 9 and 7 line up at x 15.36: JLC's 0.19 mm from a hole to Cn07's pad.
    dict(net='ICHGSET', layer='F.Cu', w=0.15, path=[(14.737, 32.595), (15.36, 32.595)]),
    dict(net='ICHGSET', via=(15.36, 32.595), **_SV), dict(net='ICHGSET', via=(15.965, 31.245), **_SV),
    dict(net='ICHGSET', layer='In2.Cu', w=0.15, path=[(15.36, 32.595), (15.36, 31.85), (15.965, 31.245)]),
    # PG: out of pin 9 to its via (on to the TCA9535 between blocks).
    dict(net='PG', layer='F.Cu', w=0.15, path=[(14.737, 33.095), (15.36, 33.095)]),
    dict(net='PG', via=(15.36, 33.095), **_SV),
    # ILIM: pin 8 straight to Rn01.
    dict(net='ILIM', layer='F.Cu', w=0.15, path=[(14.737, 33.595), (15.875, 33.595)]),
    # TS: pin 7 to its via (the pack NTC and the ADS1115 between blocks), which joins Rn04's bottom under Rn01's and
    # Rn04's bodies, and Rn05 below.
    dict(net='TS', layer='F.Cu', w=0.15, path=[(14.737, 34.095), (15.36, 34.095)]),
    dict(net='TS', via=(15.36, 34.095), **_SV),
    dict(net='TS', layer='F.Cu', w=0.15, path=[(15.36, 34.095), (16.675, 34.095), (16.875, 34.295), (16.875, 34.655)]),
    dict(net='TS', layer='F.Cu', w=0.15, path=[(15.36, 34.095), (15.36, 35.545)]),
    # VSET: pin 6 straight down to Rn03.
    dict(net='VSET', layer='F.Cu', w=0.15, path=[(14.025, 34.808), (14.025, 35.945)]),
    # DPDM: D+ (pin 1) to D- (pin 24) on one 45° diagonal across the chip's corner, 1.3 mm (Seán, 15 Dec: "DPDM fil
    # est trop long"; round the corner it was 3.5 mm). It meets both corner pins at 45°, against "enters a pad
    # straight": an exception Seán approved ("1. Oui", 15 Dec).
    dict(net='DPDM', layer='F.Cu', w=0.15, path=[(10.5, 34.195), (11.425, 35.12)]),
    # STAT: out of pin 2 to its via (on to the TCA9535 between blocks).
    dict(net='STAT', layer='F.Cu', w=0.15, path=[(12.025, 34.808), (12.025, 35.9)]),
    dict(net='STAT', via=(12.025, 35.9), **_SV),
    # Ground vias in the ground pads of Rn01, Rn02, Rn03, Rn05 and Cn07.
    *[dict(net='GND', via=v, **_GV) for v in ((15.875, 34.655), (16.985, 31.245), (12.765, 35.945), (16.485, 35.545),
                                               (17.66, 32.445))],
]
# Routing stage 3 (a), between blocks (D-15Dec.1; Seán, 15 Dec, "2. Cet ordre"): STAT and PG from each charger's via
# to the TCA9535 and its pull-up. On L1 each pull-up's signal pad runs straight to its pin; on L3 each charger's two
# signals come in to a via in that pad, the AV pair round each other east of the pull-ups, the ACT and CATS pairs down
# and west under the TCA9535 in pin order, so nothing crosses. Corners have 0.2 mm legs.
_YP = {k: 41.875 + 0.65 * (k - 4) for k in range(4, 10)}          # U505 pins 4-9, centre at x 16.2075
_XA, _XB = 14.76, 12.81                                            # signal pads of the two pull-up columns
# TS (stage 3 a; the series resistors added 15 Dec). Each pack NTC's line joins its connector's pin 3, its charger's
# TS pin and pad 1 of its 100k series resistor; pad 2 feeds the ADS1115 input. The runs between blocks are on L4, the
# far layer, DC lines kept off the chargers' switching areas: AV down the gap west of charger 2, ACT down the gap east
# of it, CATS down the right of charger 3. Each line's taps are a pad or a via. AV: R518 stands in the gap west of
# U504, a via in its pad 1 joins J601's line and charger 1's, its pad 2 runs straight to pin 4. ACT: pin 5's via
# climbs west of U504 on L3 to R519 in the pocket above the chip, between J604's and J602's pins, and pad 1's via runs
# on L3 to J602's pin 3. CATS: pin 6 leaves under the body to a via, north on L4 to R520 beside R519, and pad 1's via
# joins the L4 line to J603's pin 3. Nothing runs between U504 and U502 (x 26.1 to 26.8), the I2C gap for stage (c).
_TP4, _TP5, _TP6 = (20.9555, 15.3631), (20.9555, 15.8631), (25.3555, 15.8631)      # U504 pins 4, 5, 6
_TV5, _TV6 = (19.85, 15.8631), (24.2, 15.8631)
_TJ1, _TJ2, _TJ3 = (11.25, 10.41), (27.76, 12.068), (42.36, 12.068)               # J601, J602, J603 pin 3
_TR = {'AV': ((19.3, 14.3431), (19.3, 15.3631)), 'ACT': ((22.62, 12.5), (21.6, 12.5)),
       'CATS': ((23.18, 11.4), (24.2, 11.4))}                                     # R518-R520: pad 1 (TS), pad 2 (ADC)
_TA = {k: f'/Monitor/TS_{k}_ADC' for k in _TR}
TS_COPPER = [
    dict(net=_TA['AV'], layer='F.Cu', w=0.15, path=[_TR['AV'][1], _TP4]),
    dict(net='/TS_AV', via=_TR['AV'][0], **_SV),
    dict(net='/TS_AV', layer='B.Cu', w=0.15, path=[_TJ1, (_TJ1[0] + _TR['AV'][0][1] - _TJ1[1], _TR['AV'][0][1]),
                                                   _TR['AV'][0]]),
    dict(net='/TS_AV', layer='B.Cu', w=0.15, path=[_TR['AV'][0], (19.3, 33.895), (19.1, 34.095), (15.36, 34.095)]),
    dict(net=_TA['ACT'], layer='F.Cu', w=0.15, path=[_TP5, _TV5]),
    *[dict(net=_TA['ACT'], via=v, **_SV) for v in (_TV5, _TR['ACT'][1])],
    dict(net=_TA['ACT'], layer='In2.Cu', w=0.15, path=[_TV5, (19.85, 13.2), (20.05, 13.0), (21.1, 13.0), _TR['ACT'][1]]),
    dict(net='/TS_ACT', via=_TR['ACT'][0], **_SV),
    dict(net='/TS_ACT', layer='In2.Cu', w=0.15, path=[_TR['ACT'][0], (_TJ2[0] - 0.432, 12.5), _TJ2]),
    dict(net='/TS_ACT', layer='B.Cu', w=0.15, path=[_TJ2, (_TJ2[0] + 1.082, 13.15), (35.4, 13.15), (35.6, 13.35),
         (35.6, 30.795), (35.4, 30.995), (32.52, 30.995)]),
    dict(net=_TA['CATS'], layer='F.Cu', w=0.15, path=[_TP6, _TV6]),
    *[dict(net=_TA['CATS'], via=v, **_SV) for v in (_TV6, _TR['CATS'][1])],
    dict(net=_TA['CATS'], layer='B.Cu', w=0.15, path=[_TV6, _TR['CATS'][1]]),
    dict(net='/TS_CATS', via=_TR['CATS'][0], **_SV),
    dict(net='/TS_CATS', layer='B.Cu', w=0.15, path=[_TR['CATS'][0], (23.18, 10.768), (23.38, 10.568),
                                                     (_TJ3[0] - 1.5, 10.568), _TJ3]),
    dict(net='/TS_CATS', layer='B.Cu', w=0.15, path=[_TJ3, (_TJ3[0] + 1.082, 13.15), (50.0, 13.15), (50.2, 13.35),
         (50.2, 30.795), (50.0, 30.995), (47.12, 30.995)]),
]
# Kelvin lines (stage 3 b; TI INA237 10.1: IN+ and IN- Kelvin to the shunt), L1, 0.15 mm, no current. AV: R501 lies
# across the strip above U501; each line leaves its pad's inner edge at the middle, and the pair turns down under
# the shunt's body, IN+ into the top of pin 10, IN- east of pin 10 into pin 9. ACT and CATS: the shunt stands beside
# the chip, PACK pad level with pin 10, so IN+ is one straight run; IN- leaves pin 8 between the shunt's pads and
# drops into the CHG pad's inner edge. VBUS (pin 8) and IN- (pin 9) are one net, joined by a bar at the chip; on ACT
# and CATS the line lands on pin 8, as pin 9 is level with the PACK pad's edge, and the bar carries only VBUS's
# input current, microamps.
KELVIN_COPPER = [
    dict(net='/PACK_AV', layer='F.Cu', w=0.15, path=[(10.733, 15.248), (12.995, 15.248), (13.195, 15.448),
         (13.195, 17.938)]),
    dict(net='/CHG_AV', layer='F.Cu', w=0.15, path=[(16.657, 15.248), (14.33, 15.248), (14.13, 15.448), (14.13, 18.238),
         (13.93, 18.438), (13.195, 18.438)]),
    dict(net='/CHG_AV', layer='F.Cu', w=0.15, path=[(13.195, 18.438), (13.195, 18.938)]),
    *[c for d, ch in ((0.0, 'ACT'), (14.6, 'CATS')) for c in (
        dict(net=f'/PACK_{ch}', layer='F.Cu', w=0.15, path=[(31.89 + d, 14.088), (33.5 + d, 14.088)]),
        dict(net=f'/CHG_{ch}', layer='F.Cu', w=0.15, path=[(31.89 + d, 15.088), (33.69 + d, 15.088), (33.89 + d, 15.288),
             (33.89 + d, 15.6)]),
        dict(net=f'/CHG_{ch}', layer='F.Cu', w=0.15, path=[(31.89 + d, 14.588), (31.89 + d, 15.088)]))],
]
# EXT_3V3, SDA and SCL (stage 3 c), 0.15 mm. J605 brings all three from Burrito. At the bottom, J605 feeds U505
# (TCA9535), C601, the test points and, through C505, the STAT and PG pull-ups (their 3V3 pads join on L1 down the
# left column and on L4 down the right one, as the left column's signal lines cross the right). J605's pins run 3V3,
# SCL, SDA and U505's run 3V3, SDA, SCL, so SDA and SCL reach U505's vias on L4. The trunk climbs on L3 from vias at
# U505's pins, crosses the L4 5 V band, and climbs the gap west of charger 2 on L4, to three vias that tee it into L3
# lines running west to U501 (and C501) and east to U502 and U503 (and C502, C503). U504's SCL and SDA come off U502's
# vias on L4, as U504 orders them SCL, SDA top down and U502 SDA, SCL. On L1, C504 feeds U504's VDD with no via between
# (TI ADS1115 11.1) and takes U502's A1 strap; each INA237's VS pin joins its address strap under its body.
_IV, _IS, _IC = '/EXT_3V3', '/SDA', '/SCL'
I2C_COPPER = [
    # Bottom: J605, U505, C601, C505.
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(25.875, 43.05), (25.875, 41.625), (25.0, 40.75), (24.05, 40.75),
         (23.85, 40.55), (23.85, 39.8)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(21.933, 39.925), (23.85, 39.925)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(21.933, 38.905), (21.933, 39.925)]),
    dict(net=_IC, layer='F.Cu', w=0.15, path=[(27.125, 43.05), (27.125, 41.85)]),
    dict(net=_IS, layer='F.Cu', w=0.15, path=[(28.375, 43.05), (28.375, 41.35)]),
    dict(net=_IS, layer='F.Cu', w=0.15, path=[(21.933, 40.575), (23.05, 40.575)]),
    dict(net=_IC, layer='F.Cu', w=0.15, path=[(21.933, 41.225), (23.05, 41.225)]),
    *[dict(net=n, via=v, **_SV) for n, v in (
        (_IC, (27.125, 41.85)), (_IS, (28.375, 41.35)),
        (_IV, (23.05, 39.925)), (_IS, (23.05, 40.575)), (_IC, (23.05, 41.225)))],
    dict(net=_IS, layer='B.Cu', w=0.15, path=[(28.375, 41.35), (23.825, 41.35), (23.05, 40.575)]),
    dict(net=_IC, layer='B.Cu', w=0.15, path=[(27.125, 41.85), (23.675, 41.85), (23.05, 41.225)]),
    # The pull-ups' 3V3 pads.
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(21.933, 38.905), (13.94, 38.905), (13.74, 39.105), (13.74, 41.875)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(13.74, 41.875), (11.99, 41.875), (11.79, 42.075), (11.79, 42.525)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(11.79, 42.525), (11.79, 43.825), (11.79, 45.125)]),
    *[dict(net=_IV, via=(13.74, y), **_SV) for y in (41.875, 43.175, 44.475)],
    dict(net=_IV, layer='B.Cu', w=0.15, path=[(13.74, 41.875), (13.74, 43.175), (13.74, 44.475)]),
    # Trunk: L3 off U505's vias, L4 up the gap west of charger 2.
    dict(net=_IV, layer='In2.Cu', w=0.15, path=[(23.05, 39.925), (23.4, 39.925), (23.6, 39.725), (23.6, 39.4),
         (20.6, 36.4)]),
    dict(net=_IS, layer='In2.Cu', w=0.15, path=[(23.05, 40.575), (23.8, 40.575), (24.0, 40.375), (24.0, 39.0),
         (21.0, 36.0)]),
    dict(net=_IC, layer='In2.Cu', w=0.15, path=[(23.05, 41.225), (24.2, 41.225), (24.4, 41.025), (24.4, 38.6),
         (21.4, 35.6)]),
    *[dict(net=n, via=v, **_SV) for n, v in (
        (_IV, (20.6, 36.4)), (_IS, (21.0, 36.0)), (_IC, (21.4, 35.6)),
        (_IV, (20.6, 17.4)), (_IS, (21.0, 16.5)), (_IC, (21.4, 16.95)))],
    dict(net=_IV, layer='B.Cu', w=0.15, path=[(20.6, 36.4), (20.6, 17.4)]),
    dict(net=_IS, layer='B.Cu', w=0.15, path=[(21.0, 36.0), (21.0, 16.5)]),
    dict(net=_IC, layer='B.Cu', w=0.15, path=[(21.4, 35.6), (21.4, 16.95)]),
    # West, on L3: U501's SDA and SCL by vias beside its pins, C501 by a via in its pad.
    dict(net=_IS, layer='In2.Cu', w=0.15, path=[(21.0, 16.5), (11.4, 16.5), (11.2, 16.7), (11.2, 19.238),
         (11.0, 19.438), (7.6, 19.438)]),
    dict(net=_IC, layer='In2.Cu', w=0.15, path=[(21.4, 16.95), (11.7, 16.95), (11.5, 17.15), (11.5, 19.738),
         (11.3, 19.938), (7.6, 19.938)]),
    dict(net=_IV, layer='In2.Cu', w=0.15, path=[(20.6, 17.4), (14.815, 17.4), (14.615, 17.6)]),
    *[dict(net=n, via=v, **_SV) for n, v in ((_IS, (7.6, 19.438)), (_IC, (7.6, 19.938)), (_IV, (14.615, 17.6)))],
    dict(net=_IS, layer='F.Cu', w=0.15, path=[(8.795, 19.438), (7.6, 19.438)]),
    dict(net=_IC, layer='F.Cu', w=0.15, path=[(8.795, 19.938), (7.6, 19.938)]),
    # East, on L3: U502, then U503, by vias in their pads; C502 and C503 by vias in theirs.
    dict(net=_IS, layer='In2.Cu', w=0.15, path=[(21.0, 16.5), (25.5, 16.5), (26.412, 15.588), (27.25, 15.588),
         (41.85, 15.588)]),
    dict(net=_IC, layer='In2.Cu', w=0.15, path=[(21.4, 16.95), (25.686, 16.95), (26.548, 16.088), (27.25, 16.088),
         (41.85, 16.088)]),
    dict(net=_IV, layer='In2.Cu', w=0.15, path=[(20.6, 17.4), (31.71, 17.4), (31.91, 17.2)]),
    dict(net=_IV, layer='In2.Cu', w=0.15, path=[(31.91, 17.2), (32.56, 17.85), (45.86, 17.85), (46.51, 17.2)]),
    *[dict(net=n, via=v, **_SV) for n, v in (
        (_IS, (27.25, 15.588)), (_IC, (27.25, 16.088)), (_IS, (41.85, 15.588)), (_IC, (41.85, 16.088)),
        (_IS, (25.6, 14.363)), (_IC, (25.6, 13.863)), (_IV, (31.91, 17.2)), (_IV, (46.51, 17.2)))],
    # U504 off U502, on L4: SDA straight, SCL round SDA's vias to the east.
    dict(net=_IS, layer='B.Cu', w=0.15, path=[(27.25, 15.588), (26.825, 15.588), (25.6, 14.363)]),
    dict(net=_IC, layer='B.Cu', w=0.15, path=[(27.25, 16.088), (27.7, 16.088), (27.9, 15.888), (27.9, 13.763),
         (27.7, 13.563), (25.9, 13.563), (25.6, 13.863)]),
    # 3V3 on L1 at the chips.
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(14.615, 17.638), (14.615, 19.738), (14.415, 19.938), (13.195, 19.938)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(13.195, 19.938), (11.47, 19.938), (9.97, 18.438), (8.795, 18.438)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(25.606, 12.843), (24.6, 12.843), (24.4, 13.043), (24.4, 14.663),
         (24.6, 14.863), (25.356, 14.863)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(27.49, 14.088), (27.49, 13.8), (26.533, 12.843), (25.606, 12.843)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(27.49, 14.088), (29.0, 14.088), (31.0, 16.088), (31.91, 16.088)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(31.91, 16.088), (31.91, 17.188)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(42.09, 14.088), (42.09, 14.588)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(42.09, 14.588), (43.765, 14.588), (45.265, 16.088), (46.51, 16.088)]),
    dict(net=_IV, layer='F.Cu', w=0.15, path=[(46.51, 16.088), (46.51, 17.188)]),
]
# LEDs (stage 3 d), 0.15 mm. Gates: U505 pins 15, 14 and 13 drop by vias beside them to L3, run east under J605
# below the STAT and PG lines, and come up by a via in each gap between the LEDs to the FET's gate on L1, where each
# gate's pull-down already sits. Anodes: a via in each anode resistor's LED pad (moved off the pad's centre to clear
# TS_ACT on L4 and each other), L3 down the gap east of charger 2 between D401's ground vias, a via west of each LED,
# and L1 into the anode. Drains go straight down to the cathodes. R512 and R513 take CHG_ACT from C212.
_LG, _LW, _LA = '/Monitor/LED_G_', '/Monitor/LED_W_', '/Monitor/LED_A_'
LED_COPPER = [
    *[dict(net=n + 'GATE', layer='F.Cu', w=0.15, path=[(21.933, y), (23.05, y)]) for n, y in (
        (_LA, 45.775), (_LW, 46.425), (_LG, 47.075))],
    *[dict(net=n + 'GATE', via=v, **_SV) for n, v in (
        (_LA, (23.05, 45.775)), (_LW, (23.05, 46.425)), (_LG, (23.05, 47.075)),
        (_LA, (45.75, 45.775)), (_LW, (41.7, 46.425)), (_LG, (38.3, 47.075)))],
    *[dict(net=n + 'GATE', layer='In2.Cu', w=0.15, path=[(23.05, y), (x, y)]) for n, x, y in (
        (_LA, 45.75, 45.775), (_LW, 41.7, 46.425), (_LG, 38.3, 47.075))],
    dict(net=_LG + 'GATE', layer='F.Cu', w=0.15, path=[(38.3, 47.075), (38.3, 42.193), (38.1, 41.993), (37.64, 41.993)]),
    dict(net=_LW + 'GATE', layer='F.Cu', w=0.15, path=[(41.7, 46.425), (41.7, 42.193), (41.5, 41.993), (41.05, 41.993)]),
    dict(net=_LA + 'GATE', layer='F.Cu', w=0.15, path=[(45.75, 45.775), (45.75, 44.682), (45.55, 44.482), (44.96, 44.482)]),
    # Pull-down to gate, pad centre to pad centre (Fable's review, Seán "2. Oui", 15 Dec).
    dict(net=_LG + 'GATE', layer='F.Cu', w=0.15, path=[(37.38, 40.493), (37.38, 40.912), (37.64, 41.172),
         (37.64, 41.993)]),                                                                    # R515 - Q501
    dict(net=_LW + 'GATE', layer='F.Cu', w=0.15, path=[(40.8, 40.502), (40.8, 40.873), (41.05, 41.123),
         (41.05, 41.993)]),                                                                    # R516 - Q502
    dict(net=_LA + 'GATE', layer='F.Cu', w=0.15, path=[(44.46, 41.993), (44.46, 43.6), (44.96, 44.1),
         (44.96, 44.482)]),                                                                    # Q503 - R517
    *[dict(net=n + 'K', layer='F.Cu', w=0.15, path=[(x, 43.868), (x, 45.562)]) for n, x in (
        (_LG, 36.69), (_LW, 40.1), (_LA, 43.51))],
    dict(net='/CHG_ACT', layer='F.Cu', w=0.15, path=[(35.41, 27.095), (35.41, 25.295), (35.21, 25.095), (34.16, 25.095)]),
    dict(net='/CHG_ACT', layer='F.Cu', w=0.15, path=[(36.485, 28.52), (36.485, 27.68), (35.9, 27.095), (35.41, 27.095)]),
    *[dict(net=n + 'A', via=v, **_SV) for n, v in (
        (_LA, (36.0, 23.095)), (_LW, (36.85, 27.095)), (_LG, (36.4, 30.17)),
        (_LA, (42.3, 44.0)), (_LW, (38.9, 44.0)), (_LG, (35.5, 44.0)))],
    dict(net=_LA + 'A', layer='In2.Cu', w=0.15, path=[(36.0, 23.095), (37.5, 23.095), (37.7, 23.295), (37.7, 35.4),
         (38.0, 35.7), (38.0, 39.7), (42.3, 44.0)]),
    dict(net=_LW + 'A', layer='In2.Cu', w=0.15, path=[(36.85, 27.095), (36.85, 41.95), (38.9, 44.0)]),
    dict(net=_LG + 'A', layer='In2.Cu', w=0.15, path=[(36.4, 30.17), (36.4, 43.1), (35.5, 44.0)]),
    *[dict(net=n + 'A', layer='F.Cu', w=0.15, path=[(x, 44.0), (x, 46.937), (x + 0.2, 47.137), (xl, 47.137)])
      for n, x, xl in ((_LG, 35.5, 36.69), (_LW, 38.9, 40.1), (_LA, 42.3, 43.51))],
]
# The VBUS divider (stage 3 e), 0.15 mm: its top, R504, sits at charger 2's VBUS capacitor C201 and takes 5 V from
# its pad; its bottom, R505, sits at U504's pin 7. The half-voltage node runs on L4 from a via in R504's pad, up the
# gap west of charger 2 east of the I2C trunk, to a via under R505, and on L1 round the inside of pin 6 to pin 7.
_VH = '/Monitor/VBUS_HALF'
DIVIDER_COPPER = [
    dict(net='/VBUS_5V', layer='F.Cu', w=0.15, path=[(25.31, 31.825), (26.535, 31.825)]),
    dict(net=_VH, via=(24.29, 31.825), **_SV),
    dict(net=_VH, layer='B.Cu', w=0.15, path=[(24.29, 31.825), (23.2, 30.735), (23.2, 19.496), (24.846, 17.85)]),
    dict(net=_VH, via=(24.846, 17.85), **_SV),
    dict(net=_VH, layer='F.Cu', w=0.15, path=[(24.846, 17.85), (24.846, 17.113)]),
    dict(net=_VH, layer='F.Cu', w=0.15, path=[(24.846, 17.113), (23.95, 17.113), (23.75, 16.913), (23.75, 15.563),
         (23.95, 15.363), (25.356, 15.363)]),
]
# The last ground pads (stage 3 f): each reaches the L2 plane by its own 0.45 mm via, in the pad where the pad takes
# one and nothing on L3 or L4 passes over it, else beside it (D-22Nov.29). Each INA237's GND pin joins its VS
# capacitor's ground pad, which carries the via, so the bypass loop closes on L1; R505's ground pad joins C210's.
_G = 'GND'
GND_COPPER = [
    # In the 0.3 mm pads of U504's GND pins and U502's A0 strap the via is 0.35 mm, as the I2C pins' (Fable's review,
    # Seán "1. Oui", 15 Dec: 0.45 mm left 0.125 mm to the neighbouring pads for nothing).
    *[dict(net=_G, via=v, **_SV) for v in ((20.7, 13.863), (20.7, 14.863), (27.25, 14.588))],
    *[dict(net=_G, via=v, **_GV) for v in (
        (7.6, 17.938), (12.0, 19.438), (15.575, 18.25), (25.606, 11.883), (32.87, 17.188), (47.47, 17.188), (15.05, 40.575), (23.05, 41.875), (15.05, 47.075),
        (21.3, 38.3), (25.4, 39.6), (29.625, 41.95), (35.74, 41.6), (39.15, 41.6), (42.56, 41.6), (38.4, 41.1),
        (40.8, 39.482), (44.96, 46.3))],
    dict(net=_G, layer='F.Cu', w=0.15, path=[(8.795, 17.938), (7.6, 17.938)]),                 # U501 A1
    dict(net=_G, layer='F.Cu', w=0.15, path=[(13.195, 19.438), (12.0, 19.438)]),               # U501 GND, under the body
    dict(net=_G, layer='F.Cu', w=0.15, path=[(15.575, 17.638), (15.575, 18.25)]),              # C501
    dict(net=_G, layer='F.Cu', w=0.15, path=[(31.89, 15.588), (32.67, 15.588), (32.87, 15.788), (32.87, 17.188)]),
    dict(net=_G, layer='F.Cu', w=0.15, path=[(46.49, 15.588), (47.27, 15.588), (47.47, 15.788), (47.47, 17.188)]),
    dict(net=_G, layer='F.Cu', w=0.15, path=[(25.865, 17.113), (26.21, 17.113), (26.41, 17.313), (26.41, 18.795)]),
    dict(net=_G, layer='F.Cu', w=0.15, path=[(16.207, 40.575), (16.207, 41.225)]),             # U505 A1 - A2
    dict(net=_G, layer='F.Cu', w=0.15, path=[(16.207, 40.575), (15.05, 40.575)]),
    dict(net=_G, layer='F.Cu', w=0.15, path=[(21.933, 41.875), (23.05, 41.875)]),              # U505 A0
    dict(net=_G, layer='F.Cu', w=0.15, path=[(16.207, 47.075), (15.05, 47.075)]),              # U505 GND
    dict(net=_G, layer='F.Cu', w=0.15, path=[(21.933, 37.945), (21.655, 37.945), (21.3, 38.3)]),  # C505
    dict(net=_G, layer='F.Cu', w=0.15, path=[(29.625, 43.05), (29.625, 41.95)]),               # J605 pin 4
    dict(net=_G, layer='F.Cu', w=0.15, path=[(38.4, 40.493), (38.4, 41.1)]),                   # R515
    dict(net=_G, layer='F.Cu', w=0.15, path=[(44.96, 45.502), (44.96, 46.3)]),                 # R517
]
BETWEEN_COPPER = [
    *[dict(net=n, layer='F.Cu', w=0.15, path=[(x, _YP[k]), (16.2075, _YP[k])]) for k, n, x in (
        (4, '/STAT_AV', _XA), (5, '/PG_AV', _XB), (6, '/STAT_ACT', _XA), (7, '/PG_ACT', _XB), (8, '/STAT_CATS', _XA),
        (9, '/PG_CATS', _XB))],
    *[dict(net=n, via=(x, _YP[k]), **_SV) for k, n, x in (
        (4, '/STAT_AV', _XA), (5, '/PG_AV', _XB), (6, '/STAT_ACT', _XA), (7, '/PG_ACT', _XB), (8, '/STAT_CATS', _XA),
        (9, '/PG_CATS', _XB))],
    dict(net='/STAT_AV', layer='In2.Cu', w=0.15, path=[(12.025, 35.9), (12.025, 39.3), (12.225, 39.5), (16.3, 39.5),
         (16.5, 39.7), (16.5, _YP[4] - 0.2), (16.3, _YP[4]), (_XA, _YP[4])]),
    dict(net='/PG_AV', layer='In2.Cu', w=0.15, path=[(15.36, 33.095), (14.6, 33.855), (14.6, 38.8), (14.8, 39.0),
         (16.8, 39.0), (17.0, 39.2), (17.0, _YP[5] - 0.2), (16.8, _YP[5]), (_XB, _YP[5])]),
    dict(net='/STAT_ACT', layer='In2.Cu', w=0.15, path=[(29.185, 32.8), (29.185, _YP[6] - 0.2), (28.985, _YP[6]),
         (_XA, _YP[6])]),
    dict(net='/PG_ACT', layer='In2.Cu', w=0.15, path=[(32.52, 29.995), (32.2, 29.995), (31.5, 30.695),
         (31.5, _YP[7] - 0.2), (31.3, _YP[7]), (_XB, _YP[7])]),
    dict(net='/STAT_CATS', layer='In2.Cu', w=0.15, path=[(43.785, 32.8), (43.785, _YP[8] - 0.2), (43.585, _YP[8]),
         (_XA, _YP[8])]),
    # Each PG leaves west of its block's via column, between the thermal vias and C401's ground vias, so the TS via
    # below it can leave east (stage 3 a, TS).
    dict(net='/PG_CATS', layer='In2.Cu', w=0.15, path=[(47.12, 29.995), (46.8, 29.995), (46.6, 30.195),
         (46.6, _YP[9] - 0.2), (46.4, _YP[9]), (_XB, _YP[9])]),
    *TS_COPPER,
    *KELVIN_COPPER,
    *I2C_COPPER,
    *LED_COPPER,
    *DIVIDER_COPPER,
    *GND_COPPER,
]
# Channel copper, board mm, full net names. AV: the pours both ways from R501 (D-14Dec.14), about 6 A (U101 on
# Burrito). J601's and J604's pins stand in one row (D-31Dec.2), so each pour leaves its pin whole and runs under the
# others to R501, nowhere narrower than 2.6 mm (measured on the filled zones), which IPC-2221 puts near 13 C at 6 A.
# The BAT tap from the CHG_AV node to C112 carries charge current only. ACT and CATS: the charge legs, 0.6 A, 0.4 mm
# [J, plan].
CHANNEL_COPPER = [
    dict(zone='/PACK_AV', layer='F.Cu', prio=5, poly=[(4.0, 8.9), (7.7, 8.9), (7.7, 11.7), (11.45, 11.7),
         (11.45, 17.05), (4.0, 17.05)]),
    dict(zone='/CHG_AV', layer='F.Cu', prio=5, poly=[(14.8, 8.9), (19.6, 8.9), (19.6, 12.0), (18.6, 13.0),
         (18.6, 17.05), (15.95, 17.05), (15.95, 13.3), (14.8, 12.15)]),
    dict(net='/CHG_AV', layer='F.Cu', w=0.4, path=[(17.0, 16.6), (17.0, 17.3), (17.9, 18.2), (17.9, 25.35),
         (17.35, 25.9), (17.35, 28.0)]),
    *[dict(net=f'/PACK_{c}', layer='F.Cu', w=0.4, path=[(27.76 + d, 9.068), (27.76 + d, 10.068), (28.26 + d, 10.568),
           (32.39 + d, 10.568), (33.89 + d, 12.068), (33.89 + d, 14.076)]) for c, d in (('ACT', 0.0), ('CATS', 14.6))],
    dict(net='/CHG_ACT', layer='F.Cu', w=0.4, path=[(34.3, 16.1), (34.3, 16.66), (35.03, 17.39), (35.03, 22.795),
         (34.73, 23.095), (34.16, 23.095)]),
    dict(net='/CHG_ACT', layer='F.Cu', w=0.4, path=[(34.16, 23.095), (34.16, 25.095)]),         # R514 to C212
    dict(net='/CHG_CATS', layer='F.Cu', w=0.4, path=[(48.9, 16.1), (48.9, 16.66), (49.63, 17.39), (49.63, 23.3),
         (49.14, 23.79), (49.14, 25.095)]),
]
# The 5 V input (plan section 2: 3 x 1.22 A, 3.7 A at most). J401 to F401 on L1; F401's output feeds D401, C301 and
# six vias to the L4 bus, 1.5 mm wide (2.44 A) to C401 and charger 2, then 1.0 mm (1.22 A) to charger 1.
# Q401, the reverse-polarity P-MOSFET (D-19Dec.1), sits in the free corner north-east of J401, inside the right rail
# band's edge: J401 pin 1 reaches its drain pad on L4, through six vias in the pad; its source pins feed L1 down the
# gap between F401 and J401's pins to F401 pin 1, where the old J401-to-F401 pour was. R401 holds the gate at ground.
INPUT_COPPER = [
    dict(zone='/Input/VIN_PROT', layer='F.Cu', prio=5, poly=[(49.35, 31.7), (53.15, 31.7), (53.15, 34.6),
         (48.8, 34.6), (48.8, 40.85), (42.0, 40.85), (42.0, 38.45), (45.9, 38.45), (45.9, 33.4), (46.1, 33.4), (46.1, 32.9),
         (49.35, 32.9)]),
    dict(zone='/Input/VIN_RAW', layer='B.Cu', prio=5, poly=[(51.3, 29.3), (55.6, 29.3), (55.6, 40.2), (48.8, 40.2),
         (48.8, 37.6), (51.3, 37.6)]),
    *[dict(net='/Input/VIN_RAW', via=(x, y), d=0.6, drill=0.3) for x in (51.85, 52.6, 53.35) for y in (30.05, 30.85)],
    dict(net='/Input/VIN_GATE', layer='F.Cu', w=0.2, path=[(53.59, 32.435), (55.1, 32.435)]),
    dict(net='GND', layer='F.Cu', w=0.25, path=[(55.1, 31.415), (55.1, 30.7)]),
    dict(net='GND', via=(55.1, 30.7), **_GV),
    dict(zone='/VBUS_5V', layer='F.Cu', prio=5, poly=[(36.75, 31.45), (41.65, 31.45), (41.65, 32.35), (39.25, 32.35),
         (39.25, 33.9), (45.42, 33.9), (45.42, 35.8), (36.75, 35.8)]),
    *[dict(net='/VBUS_5V', via=(x, y), d=0.6, drill=0.3) for x in (39.8, 40.6, 41.4) for y in (34.45, 35.25)],
    dict(zone='/VBUS_5V', layer='B.Cu', prio=5, poly=[(27.26, 34.25), (42.86, 34.25), (42.86, 35.75), (29.2, 35.75),
         (29.2, 37.85), (10.1, 37.85), (10.1, 36.85), (25.9, 36.85), (25.9, 35.75), (27.26, 35.75)]),
    *[dict(net='/VBUS_5V', via=(x, 37.075), d=0.6, drill=0.3) for x in (26.6, 27.55, 28.5)],          # C401 pad 1
    *[dict(net='GND', via=(x, 37.075), d=0.6, drill=0.3) for x in (32.0, 32.95, 33.9)],               # C401 pad 2
    *[dict(net='GND', via=(x, y), d=0.6, drill=0.3) for x in (37.4, 38.6) for y in (36.6, 37.6)],     # D401 pad 2
]
# L2 is one unbroken GND plane (plan section 2); no copper in the rail bands (D-14Dec.1).
PLANES = [dict(zone='GND', layer='In1.Cu', prio=0, poly=[(RAIL_BAND, 0.0), (W - RAIL_BAND, 0.0),
               (W - RAIL_BAND, H), (RAIL_BAND, H)])]
RULE_AREAS = [dict(name='Rail band, left (D-14Dec.1)', poly=[(0.0, 0.0), (RAIL_BAND, 0.0), (RAIL_BAND, H), (0.0, H)]),
              dict(name='Rail band, right (D-14Dec.1)', poly=[(W - RAIL_BAND, 0.0), (W, 0.0), (W, H), (W - RAIL_BAND, H)])]
# The stack-up: JLC's four-layer 1.6 mm "JLC7628" (JLC's PCB Stackup help page: prepreg 7628 0.2 mm, core 1.065 mm,
# prepreg 0.2 mm; copper per JLC's impedance calculator guide: outer 1 oz, 1.6 mil finished; inner 0.5 oz, 15.2 um).
# Nothing on Churro is impedance-controlled, so the dielectric constants stay KiCad's defaults (Fable's review, Seán
# "3. Oui", 15 Dec). On it L3 sits 0.2 mm from L4 and 1.065 mm from the L2 plane.
STACKUP = [('F.Cu', 'copper', 0.041, None), ('dielectric 1', 'prepreg', 0.2, '7628'),
           ('In1.Cu', 'copper', 0.0152, None), ('dielectric 2', 'core', 1.065, 'FR4'),
           ('In2.Cu', 'copper', 0.0152, None), ('dielectric 3', 'prepreg', 0.2, '7628'),
           ('B.Cu', 'copper', 0.041, None)]
# So L4 keeps tracks and pours out from under each charger's L3 SW link (block 1's coordinates, moved per block).
_SW_KEEP = [(10.5, 29.1), (15.24, 29.1), (15.24, 31.4), (10.5, 31.4)]
RULE_AREAS += [dict(name=f'No L4 track or pour under charger {k}\'s L3 SW link', layers=('B.Cu',), tracks_only=True,
                    poly=[(x + BLOCK_SHIFT[k][0], y + BLOCK_SHIFT[k][1]) for x, y in _SW_KEEP]) for k in CHANNEL]
SOLID_PADS = ('U101', 'U201', 'U301', 'J601', 'J604', 'J401')
# J601, J604 and J401's GND pins join the L2 plane solid, not by thermal spokes (cold read, 16 Dec): Burrito's return,
# about 6 A, and the 5 V bus's pass through them, and no outer-layer GND copper reaches them.
# The test points' copper (TP_TEMPLATE): TP4 and TP8 by a via in the pad; TP5 to TP7 by a via on their L4 trunk line
# and an L1 stub to the pad. TP1 to TP3 sit in their SYS pours.
TEST_COPPER = [dict(net='/VBUS_5V', via=TP_TEMPLATE['TP4'][:2], **_SV),
               dict(net='GND', via=TP_TEMPLATE['TP8'][:2], **_GV),
               *[e for k, (net, tx) in {5: (_IV, 20.6), 6: (_IC, 21.4), 7: (_IS, 21.0)}.items()
                 for e in (dict(net=net, via=(tx, TP_TEMPLATE[f'TP{k}'][1]), **_SV),
                           dict(net=net, layer='F.Cu', w=0.15, path=[(tx, TP_TEMPLATE[f'TP{k}'][1]),
                                                                      TP_TEMPLATE[f'TP{k}'][:2]]))]]
    # the chargers' thermal pads join the L2 plane solid (TI 11.1 item 6)

# The cold read's copper (16 Dec 2026), drawn after the test points. INT (D-16Dec.4): from U505 pin 1 under the chip's
# body on L1, a via, L4 under the I2C lines' end, a via, L1 into J605 pin 5's end (routed by a grid search, then
# rounded to the pads). The unused inputs: a bar on the inner ends of pins 16 to 20, under the body to pin 10's inner end,
# a bar to pin 11, and from pin 11's outer end to R521; R521's ground by its own via. C602's ground: a via in its pad.
_IO2, _UN = '/EXT_IO2', '/Monitor/TCA_UNUSED'
FIX_COPPER = [
    dict(net=_IO2, layer='F.Cu', w=0.15, path=[(16.2075, 39.925), (20.85, 39.925)]),
    dict(net=_IO2, via=(20.85, 39.925), **_SV),
    dict(net=_IO2, layer='B.Cu', w=0.15, path=[(20.85, 39.925), (22.43, 39.925), (22.88, 39.475), (24.63, 39.475), (26.105, 40.95)]),
    dict(net=_IO2, via=(26.105, 40.95), **_SV),
    dict(net=_IO2, layer='F.Cu', w=0.15, path=[(26.105, 40.95), (29.25, 40.95), (30.875, 42.575), (30.875, 43.05)]),
    dict(net=_UN, layer='F.Cu', w=0.15, path=[(21.28, 42.525), (21.28, 45.125)]),
    dict(net=_UN, layer='F.Cu', w=0.15, path=[(21.28, 45.125), (20.63, 45.775), (16.86, 45.775), (16.86, 46.425)]),
    dict(net=_UN, layer='F.Cu', w=0.15, path=[(14.71, 46.425), (16.2075, 46.425)]),
    dict(net='GND', layer='F.Cu', w=0.15, path=[(13.69, 46.425), (12.95, 46.425)]),
    dict(net='GND', via=(12.95, 46.425), **_GV),
    dict(net='GND', via=(5.4625, 15.25), **_GV),
]

# D-17Dec.3: each charger's nine thermal vias are board vias, no longer holes in the footprint, so that JLC fills and
# caps them (JLC: "the via finish option does not apply to pads"). Same places as the old holes: a 1.1 mm grid on the
# exposed pad, GND, joining the L2 plane solid.
THERMAL_VIAS = [dict(net='GND', via=(round(x + dx, 4), round(y + dy, 4)), **_GV)
                for x, y in (PINNED[f'U{k}01'][:2] for k in CHANNEL) for dx in (-1.1, 0, 1.1) for dy in (-1.1, 0, 1.1)]
