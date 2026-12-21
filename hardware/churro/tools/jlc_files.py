"""jlc_files.py OUTDIR : JLC's BOM and placement (CPL) files for Churro, plus the hand-fit list (D-17Dec.1).

Reads Churro.kicad_pcb for each fitted part's value, footprint, LCSC number and Assembly field, and
OUTDIR/Churro-pos.csv from `kicad-cli pcb export pos --side front --format csv --units mm`. Leaves out parts
marked "Hand-fit" (Assembly field), DNP parts and parts excluded from the BOM or position files. Writes
OUTDIR/jlc/Churro-BOM-JLC.csv, Churro-CPL-JLC.csv and Churro-hand-fit.csv. Stops if a placed part has no
LCSC number or no position. Run from hardware/churro. A copy of Burrito's tools/jlc/jlc_files.py.
"""
import csv, os, re, sys
from collections import OrderedDict

out = sys.argv[1]
s = open('Churro.kicad_pcb').read()
parts = {}
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n.*?\n\t\)', s, re.S):
    b = m.group(0)
    prop = dict(re.findall(r'\n\t\t\(property "([^"]+)" "([^"]*)"', b))
    a = re.search(r'\n\t\t\(attr ([^)]*)\)', b)
    attr = a.group(1).split() if a else []
    if 'exclude_from_bom' in attr or 'dnp' in attr:
        continue
    parts[prop['Reference']] = dict(fp=m.group(1).split(':')[-1], value=prop.get('Value', ''),
                                    lcsc=prop.get('LCSC', ''), mpn=prop.get('MPN', ''),
                                    mfr=prop.get('Manufacturer', ''), hand=prop.get('Assembly', ''),
                                    nopos='exclude_from_pos_files' in attr)

hand = sorted((r for r, p in parts.items() if p['hand']), key=lambda r: (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r))))
placed = {r: p for r, p in parts.items() if not p['hand']}
bad = sorted(r for r, p in placed.items() if not p['lcsc'])
if bad:
    sys.exit('placed parts without an LCSC number: %s' % bad)

pos = {}
for row in csv.DictReader(open(os.path.join(out, 'Churro-pos.csv'))):
    pos[row['Ref']] = row
missing = sorted(r for r, p in placed.items() if not p['nopos'] and r not in pos)
if missing:
    sys.exit('placed parts missing from the position file: %s' % missing)
stray = sorted(r for r in pos if r not in placed)       # hand-fit or unknown refs in KiCad's file

def key(r):
    return (re.sub(r'\d', '', r), int(re.sub(r'\D', '', r) or 0))

os.makedirs(os.path.join(out, 'jlc'), exist_ok=True)
# One line per LCSC number, its MPN as the comment, so JLC's check reads the part it orders (adversarial review C5,
# 17 Dec): two values that map to one part share a line. Ogma2's own footprints are named for a part number, so
# the line carries the package instead (the INA237s sit on the INA228's VSSOP-10).
PACKAGE = {'INA228AIDGSR': 'VSSOP-10', 'ADS1115IDGSR': 'VSSOP-10', 'BQ25886RGER': 'VQFN-24 4x4',
           'TCA9535PWR': 'TSSOP-24', 'L_Murata_DFE252012F': '2520 (1008)'}
lines = OrderedDict()
for r in sorted(placed, key=key):
    p = placed[r]
    lines.setdefault(p['lcsc'], dict(mpn=set(), fp=set(), refs=[]))
    lines[p['lcsc']]['mpn'].add(p['mpn'] or p['value']); lines[p['lcsc']]['fp'].add(PACKAGE.get(p['fp'], p['fp']))
    lines[p['lcsc']]['refs'].append(r)
odd = {lc: l for lc, l in lines.items() if len(l['mpn']) > 1 or len(l['fp']) > 1}
if odd:
    sys.exit('one LCSC number with two MPNs or footprints: %s' % odd)
with open(os.path.join(out, 'jlc', 'Churro-BOM-JLC.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for lc, l in lines.items():
        w.writerow([l['mpn'].pop(), ','.join(l['refs']), l['fp'].pop(), lc])
with open(os.path.join(out, 'jlc', 'Churro-CPL-JLC.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    for r in sorted((r for r in placed if r in pos), key=key):
        q = pos[r]
        w.writerow([r, q['PosX'] + 'mm', q['PosY'] + 'mm', 'Top' if q['Side'].lower().startswith('t') else 'Bottom',
                    q['Rot']])
with open(os.path.join(out, 'jlc', 'Churro-hand-fit.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Designator', 'Value', 'MPN', 'Manufacturer', 'Footprint'])
    for r in hand:
        p = parts[r]
        w.writerow([r, p['value'], p['mpn'], p['mfr'], p['fp']])
print('JLC places %d parts in %d lines; %d hand-fit; %d in the CPL; left out of the CPL: %s'
      % (len(placed), len(lines), len(hand), sum(1 for r in placed if r in pos), ' '.join(stray) or 'none'))
