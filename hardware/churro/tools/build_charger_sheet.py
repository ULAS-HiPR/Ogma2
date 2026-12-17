"""Build c01-charger.kicad_sch: one BQ25886 charge channel for Churro (D-14Dec.9, D-14Dec.11).

The same sheet is placed three times (AV, actuator, CATS). Values come from the TI BQ25886 data sheet and
docs/briefs/churro-capture-spec.md section 3. Every pin gets a label at its connection point, so the nets are
explicit and the drawing is regenerated, never hand-edited.
Run: python3 hardware/churro/tools/build_charger_sheet.py
"""
import re, uuid
from pathlib import Path
from bom_fields import fields as bom_fields

HERE = Path(__file__).resolve().parent.parent
LIB = HERE / 'libraries'
NS = uuid.UUID('6f1c2c6e-0b8e-4c43-9a51-churro000001'.replace('churro', 'c0ffee'))


def uid(*parts):
    return str(uuid.uuid5(NS, '/'.join(parts)))


def block(text, name):
    i = text.find(f'(symbol "{name}"')
    d = 0
    for j in range(i, len(text)):
        if text[j] == '(':
            d += 1
        elif text[j] == ')':
            d -= 1
            if d == 0:
                return text[i:j + 1]
    raise KeyError(name)


LIBS = {n: (LIB / f'{n}.kicad_sym').read_text() for n in ('Device', 'Ogma2', 'power', 'Connector_Generic', 'Transistor_FET', 'Connector')}


def lib_symbol(lib_id):
    lib, name = lib_id.split(':')
    b = block(LIBS[lib], name)
    return b.replace(f'(symbol "{name}"', f'(symbol "{lib_id}"', 1)


def pins(lib_id):
    lib, name = lib_id.split(':')
    out = {}
    for m in re.finditer(r'\(pin \w+ \w+\s+\(at ([-\d.]+) ([-\d.]+) (\d+)\)(?:(?!\(pin ).)*?\(number "([^"]+)"', block(LIBS[lib], name), re.S):
        out[m.group(4)] = (float(m.group(1)), float(m.group(2)), (int(m.group(3)) + 180) % 360)
    return out


# (ref, lib_id, value, footprint, x, y, {pin: net}, extra fields)
GND = 'GND'
X6S = {'Note': 'about 9.8 uF at 8.4 V (Murata curve, ME11 of the same series)'}
PARTS = [
    ('U1', 'Ogma2:BQ25886RGER', 'BQ25886RGER', 'Ogma2:BQ25886RGER', 120.65, 101.6,
     {'23': 'VBUS', '21': 'PMID', '22': 'PMID', '24': 'DPDM', '1': 'DPDM', '8': 'ILIM', '10': 'ICHGSET',
      '6': 'VSET', '3': GND, '5': GND, '7': 'TS', '17': 'SW', '18': 'SW', '12': 'BTST', '11': 'REGN',
      '15': 'SYS', '16': 'SYS', '13': 'BAT', '14': 'BAT', '2': 'STAT', '9': 'PG', '4': GND, '19': GND,
      '20': GND, '25': GND}, {}),
    ('L1', 'Device:L', '1u Isat>=2.5A', 'Ogma2:L_Murata_DFE252012F', 152.4, 63.5, {'1': 'PMID', '2': 'SW'},
     {'Note': 'PMID to SW, the boost inductor (TI SLUSD88A figure 20). Isat 4.7 A, Itemp 3.3 A (Murata). Land: Murata\'s recommended pattern, 0.8 x 2.0 mm lands 1.2 mm apart (D-17Dec.2)'}),
    ('C1', 'Device:C', '1u 25V X7R', 'Capacitor_SMD:C_0603_1608Metric', 50.8, 63.5, {'1': 'VBUS', '2': GND}, {}),
    ('C2', 'Device:C', '22u 25V X5R', 'Capacitor_SMD:C_0805_2012Metric', 76.2, 63.5, {'1': 'PMID', '2': GND}, {}),
    ('C3', 'Device:C', '22u 25V X5R', 'Capacitor_SMD:C_0805_2012Metric', 101.6, 63.5, {'1': 'PMID', '2': GND}, {}),
    # SYS and BAT: TI asks 2 x 22 uF on SYS and 10 uF on BAT after derating (SLUSD88A pin table; 44 uF minimum,
    # 9.2.2.3). At 8.4 V Murata's curves give 5.7 uF for the 0805 and 9.8 uF for the 1206 X6S. An 0805 at the pins
    # closes the fast loop, as on TI's EVM, with the 1206s behind it (Seán, 15 Dec): SYS 0805 + 4 x 1206 = 44.9 uF,
    # BAT 0805 + 1206 = 15.5 uF (D-14Dec.19).
    ('C4', 'Device:C', '22u 25V X5R', 'Capacitor_SMD:C_0805_2012Metric', 203.2, 63.5, {'1': 'SYS', '2': GND}, {}),
    ('C6', 'Device:C', '22u 25V X5R', 'Capacitor_SMD:C_0805_2012Metric', 254.0, 63.5, {'1': 'BAT', '2': GND}, {}),
    *[(f'C{k}', 'Device:C', '22u 25V X6S', 'Capacitor_SMD:C_1206_3216Metric', x, 63.5, {'1': 'SYS', '2': GND}, X6S)
      for k, x in ((5, 228.6), (9, 279.4), (10, 304.8), (11, 330.2))],
    ('C12', 'Device:C', '22u 25V X6S', 'Capacitor_SMD:C_1206_3216Metric', 355.6, 63.5, {'1': 'BAT', '2': GND}, X6S),
    ('C7', 'Device:C', '4.7u 10V X7R', 'Capacitor_SMD:C_0603_1608Metric', 203.2, 139.7, {'1': 'REGN', '2': GND}, {}),
    ('C8', 'Device:C', '47n 25V X7R', 'Capacitor_SMD:C_0402_1005Metric', 177.8, 63.5, {'1': 'BTST', '2': 'SW'}, {}),
    ('R1', 'Device:R', '1.10k 1%', 'Resistor_SMD:R_0402_1005Metric', 50.8, 139.7, {'1': 'ILIM', '2': GND},
     {'Note': 'IINMAX = 1110 / R = 1.01 A; three channels 3.0 A, 61 % of F401 (D-16Dec.5)'}),
    ('R2', 'Device:R', '2.26k 1%', 'Resistor_SMD:R_0402_1005Metric', 76.2, 139.7, {'1': 'ICHGSET', '2': GND},
     {'Note': 'ICHG = R / 3810 = 0.59 A'}),
    ('R3', 'Device:R', '1M', 'Resistor_SMD:R_0402_1005Metric', 101.6, 139.7, {'1': 'VSET', '2': GND},
     {'Note': '> 150 k selects 8.4 V'}),
    ('R4', 'Device:R', '5.23k 1%', 'Resistor_SMD:R_0402_1005Metric', 228.6, 139.7, {'1': 'REGN', '2': 'TS'},
     {'Note': 'RT1, TI value for 103AT, 0-60 C'}),
    ('R5', 'Device:R', '30.1k 1%', 'Resistor_SMD:R_0402_1005Metric', 254.0, 139.7, {'1': 'TS', '2': GND},
     {'Note': 'RT2. TI window: no charge below 0 C or above 60 C, 8.0 V above 45 C; the P45B charges 0 to 60 C (D-16Dec.3)'}),
    # Bench test points, 1.0 mm pads on the front (D-15Dec.3): SYS here; VBUS_5V on the input sheet; EXT_3V3,
    # SCL, SDA and GND on the connector sheet. BAT and the pack ends are probed at the connector pins.
    ('TP1', 'Connector:TestPoint', 'SYS', 'TestPoint:TestPoint_Pad_D1.0mm', 381.0, 63.5, {'1': 'SYS'},
     {'Note': 'Boost output, a test point on the front (D-15Dec.3)'}),
]
HIER = {'VBUS': 'input', 'BAT': 'bidirectional', 'TS': 'passive', 'STAT': 'output', 'PG': 'output'}


def fmt(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def prop(k, v, x, y, hide=True):
    h = '\n        (hide yes)' if hide else ''
    return f'''    (property "{k}" "{v}"
      (at {fmt(x)} {fmt(y)} 0)
      (effects
        (font
          (size 1.27 1.27)){h}))\n'''


# The test points are numbered TP1 to TP8 across the sheets, as on Burrito (Seán, 15 Dec: "3. Les autres numéroter"),
# not by sheet like every other part: (instance number, reference in its sheet) -> board reference.
TP_REFS = {(1, 'TP1'): 'TP1', (2, 'TP1'): 'TP2', (3, 'TP1'): 'TP3', (4, 'TP1'): 'TP4',
           (6, 'TP1'): 'TP5', (6, 'TP2'): 'TP6', (6, 'TP3'): 'TP7', (6, 'TP4'): 'TP8'}


def build(root_uuid, sheet_paths, sid='c01', parts=None, hier=None, notes=None, title=None, comment=None):
    """sheet_paths: list of (instance path, reference prefix number), e.g. ('/root/sheet', 1)."""
    PARTS_ = parts or PARTS
    HIER_ = hier if hier is not None else HIER
    used = sorted({p[1] for p in PARTS_})
    out = [f'''(kicad_sch
  (version 20250114)
  (generator eeschema)
  (generator_version "9.0")
  (uuid "{uid(sid)}")
  (paper "A3")
  (title_block
    (title "{title or 'One 2S charge channel (BQ25886), placed three times'}")
    (date "2026-12-14")
    (rev "A-DRAFT")
    (company "HiPR")
    (comment 1 "{comment or 'D-14Dec.9, D-14Dec.11; values in docs/briefs/churro-capture-spec.md section 3'}")
    (comment 2 "Built by tools/build_*_sheet.py; regenerate, do not hand-edit"))
  (lib_symbols
''']
    for u in used:
        out.append('    ' + lib_symbol(u).replace('\n', '\n  ') + '\n')
    out.append('  )\n')
    labels = []
    for ref, lib_id, val, fp, x, y, nets, extra in PARTS_:
        u = uid(sid, ref)
        body = f'''  (symbol
    (lib_id "{lib_id}")
    (at {fmt(x)} {fmt(y)} 0)
    (unit 1)
    (exclude_from_sim no)
    (in_bom {'no' if lib_id == 'Connector:TestPoint' else 'yes'})
    (on_board yes)
    (dnp {'yes' if extra.get('DNP') == 'yes' else 'no'})
    (uuid "{u}")
'''
        dx = 3.81 if lib_id.startswith('Device') else 0
        dy = 0 if lib_id.startswith('Device') else -16.51
        body += prop('Reference', ref, x + dx, y - 1.27 + dy, False) + prop('Value', val, x + dx, y + 1.27 + dy, False)
        body += prop('Footprint', fp, x, y) + prop('Datasheet', '~', x, y)
        assert not {'LCSC', 'MPN', 'Manufacturer'} & set(extra), (ref, 'the part comes from bom_fields.py alone')
        bom = {} if extra.get('DNP') == 'yes' else bom_fields(val, fp)   # JLC's part (D-17Dec.1)
        for k, v in {**bom, **extra}.items():
            if k != 'DNP':
                body += prop(k, v, x, y)
        pp = pins(lib_id)
        for num in pp:
            body += f'    (pin "{num}"\n      (uuid "{uid(sid, ref, "pin", num)}"))\n'
        body += '    (instances\n      (project "Churro"\n'
        for path, n in sheet_paths:
            r = re.sub(r'\d+$', '', ref) + f'{n}{int(re.sub(r"^#?[A-Z]+", "", ref)):02d}'
            r = TP_REFS.get((n, ref), r)
            body += f'        (path "{path}"\n          (reference "{r}")\n          (unit 1))\n'
        body += '      )\n    )\n  )\n'
        out.append(body)
        for num, (px, py, outward) in pp.items():
            net = nets.get(num, 'NC')
            lx, ly = x + px, y - py
            labels.append((net, lx, ly, ref, num, outward))
    seen = set()
    for net, lx, ly, ref, num, rot in labels:
        just = 'right' if rot in (180, 270) else 'left'
        key = (net, round(lx, 2), round(ly, 2))
        if key in seen:
            continue
        seen.add(key)
        if net == 'NC':
            out.append(f'  (no_connect\n    (at {fmt(lx)} {fmt(ly)})\n    (uuid "{uid(sid, "nc", ref, num)}"))\n')
        elif net == GND:
            out.append(f'''  (global_label "GND"
    (shape passive)
    (at {fmt(lx)} {fmt(ly)} {rot})
    (effects
      (font
        (size 1.27 1.27))
      (justify {just}))
    (uuid "{uid(sid, "gl", ref, num)}"))
''')
        elif net in HIER_:
            out.append(f'''  (hierarchical_label "{net}"
    (shape {HIER_[net]})
    (at {fmt(lx)} {fmt(ly)} {rot})
    (effects
      (font
        (size 1.27 1.27))
      (justify {just}))
    (uuid "{uid(sid, "hl", ref, num)}"))
''')
        else:
            out.append(f'''  (label "{net}"
    (at {fmt(lx)} {fmt(ly)} {rot})
    (effects
      (font
        (size 1.27 1.27))
      (justify {just} bottom))
    (uuid "{uid(sid, "l", ref, num)}"))
''')
    notes = notes or ['D+ and D- shorted: BC1.2 reads a dedicated charger, 3 A, so ILIM sets the limit (INFERRED).',
             'CE and OTG to GND: always charging, never driving the bus from the pack.',
             'The pack and its load sit on BAT, never on SYS (D-14Dec.9). SYS carries only its capacitors.',
             'STAT and PG are open drain; their pull-ups sit at the TCA9535.']
    for k, t in enumerate(notes):
        out.append(f'''  (text "{t}"
    (at 25.4 {fmt(175.26 + 5.08 * k)} 0)
    (effects
      (font
        (size 1.8 1.8))
      (justify left top))
    (uuid "{uid(sid, "note", str(k))}"))
''')
    out.append('  (embedded_fonts no)\n)\n')
    return ''.join(out)


if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else uid('root')
    paths = [(f'/{root}/{uid("sheet", str(n))}', n) for n in (1, 2, 3)]
    (HERE / 'c01-charger.kicad_sch').write_text(build(root, paths))
    print('wrote c01-charger.kicad_sch;', len(PARTS), 'parts, instances', [p for p, _ in paths])
