"""apply_swaps.py : D-8Dec.3. Write the same-footprint swaps into Burrito's schematic symbols and PCB
footprints, and mark the parts fitted by hand after delivery (Assembly field), so jlc_files.py leaves them
out of JLC's BOM and position file while our own BOM keeps them. No footprint, pad or net changes.
Run from hardware/burrito; the board and sheets stay in KiCad 10 format. Idempotent.
"""
import glob, re, uuid

TXU = {'Value': 'TXU0202QDCURQ1', 'MPN': 'TXU0202QDCURQ1', 'LCSC': 'C7372013',
       'Library_Check': 'D-8Dec.3: TXU0202-Q1 pin table, DCU: 1 B2, 2 GND, 3 VCCA, 4 A2Y, 5 A1, 6 OE, 7 VCCB, '
                        '8 B1Y, same as TXU0202 Table 6-1 and the pads (checked 8 Dec)'}
ESD = {'Value': 'ESD2CANFD24DBZRQ1', 'MPN': 'ESD2CANFD24DBZRQ1', 'LCSC': 'C20345392',
       'Library_Check': 'D-8Dec.3: ESD2CANFD24-Q1 DBZ: IO 1/2, GND 3, as ESD2CAN24 (checked 8 Dec). '
                        'Stock DBZ land-pattern final audit open.'}
R47 = {'MPN': 'RC2010FK-074K7L', 'Manufacturer': 'YAGEO', 'LCSC': 'C513572'}
SWAPS = {
    'U4301': TXU, 'D501': ESD, 'D502': ESD, 'R1012': R47, 'R1013': R47,
    'U1002': {'Value': 'LM4040BIM3-3.0/NOPB', 'MPN': 'LM4040BIM3-3.0/NOPB', 'Manufacturer': 'Texas Instruments',
              'LCSC': 'C139380'},
    'U3403': {'Value': 'BMP580', 'MPN': 'BMP580', 'LCSC': 'C22391138',
              'Library_Check': 'D-8Dec.3: BST-BMP580-DS004-02 rev 1.2, figures 18 and 25, section 8.2: land = '
                               'outline, pads 0.25 x 0.275 mm, centres +-0.7625 mm, 0.5 mm pitch, pin 1 corner '
                               'and pin order as Ogma2:BMP390 (drawn from BST-BMP390-DS002). Pin functions '
                               'identical (table 28). I2C 0x46 (SDO to GND).'},
    'C1403': {'Value': '1000u 10V polymer', 'MPN': 'SVZ1AM102FBRE00RAXXX', 'Manufacturer': 'AISHI',
              'LCSC': 'C2939794',
              'Implementation_Note': 'Flight hold-up only. AISHI VZ series, polymer, 1000 uF 10 V, 15 mOhm, '
                                     'phi 8 x 11.5 mm (11.8 max); not AEC-Q200. Replaces Nichicon '
                                     'PCW0J102MCO1GS, which JLC does not stock (D-8Dec.3). Terminals (AiSHi VZ '
                                     'data, phi 8: A = B 8.3, C 9.0, P 3.1, W 0.7-1.1) sit inside the '
                                     'CP_Elec_8x10 lands (gap 3.0, span 10.0, width 2.5). 3D model scaled to '
                                     '11.5 mm.'},
}
HAND = ('U7101', 'U3604', 'J102', 'U4302', 'U2302', 'U1301', 'BZ9001', 'J501', 'J502', 'J101', 'U4606',
        # D-9Dec.1: short at JLC on 9 Dec, bought from DigiKey or Mouser and fitted by hand
        'U201', 'U401', 'U6304', 'U6404', 'U6504', 'Q101', 'C1403')
want = {r: dict(v) for r, v in SWAPS.items()}
for r in HAND:
    want.setdefault(r, {})['Assembly'] = 'Hand-fit after delivery (D-8Dec.3)'

SCH_PROP = '''		(property "{k}" "{v}"
			(at {at})
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)'''
PCB_PROP = '''		(property "{k}" "{v}"
			(at 0 0 0)
			(layer "F.Fab")
			(hide yes)
			(uuid "{u}")
			(effects
				(font
					(size 1.27 1.27)
					(thickness 0.15)
				)
			)
		)'''


def set_prop(block, k, v, new):
    m = re.search(r'(\n\t\t\(property "%s" ")([^"]*)(")' % re.escape(k), block)
    if m:
        return block[:m.start(2)] + v + block[m.end(2):]
    i = block.rfind('\n\t\t(property ')
    j = block.index('\n\t\t)', i) + 4
    return block[:j] + '\n' + new(k, v) + block[j:]


done = set()
for f in sorted(glob.glob('*.kicad_sch')):
    s = open(f).read()
    out, last = [], 0
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id .*?\n\t\)', s, re.S):
        b = m.group(0)
        r = re.search(r'\(property "Reference" "([^"]+)"', b)
        if not r or r.group(1) not in want:
            continue
        at = re.search(r'\n\t\t\(at ([^)]*)\)', b).group(1)
        nb = b
        for k, v in want[r.group(1)].items():
            nb = set_prop(nb, k, v, lambda k, v: SCH_PROP.format(k=k, v=v, at=at))
        done.add(r.group(1))
        if nb != b:
            out.append(s[last:m.start()] + nb); last = m.end()
    if out:
        open(f, 'w').write(''.join(out) + s[last:])

p = 'Burrito.kicad_pcb'
s = open(p).read()
out, last, onboard = [], 0, set()
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n.*?\n\t\)', s, re.S):
    b = m.group(0); ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    if ref not in want:
        continue
    nb = b
    for k, v in want[ref].items():
        nb = set_prop(nb, k, v, lambda k, v: PCB_PROP.format(k=k, v=v, u=uuid.uuid4()))
    if ref == 'C1403':        # 11.5 mm can on the 8 x 10 model: scale height only
        nb = re.sub(r'(CP_Elec_8x10\.step"\n\t\t\t\(offset\n\t\t\t\t\(xyz [^)]*\)\n\t\t\t\)\n\t\t\t\(scale\n\t\t\t\t\(xyz )'
                    r'[^)]*\)', r'\g<1>1 1 1.15)', nb)
    onboard.add(ref)
    if nb != b:
        out.append(s[last:m.start()] + nb); last = m.end()
open(p, 'w').write(''.join(out) + s[last:])
print('schematic refs', len(done), 'board refs', len(onboard), 'of', len(want),
      'missing', sorted(set(want) - done), sorted(set(want) - onboard))
