"""pin1_check.py OUTDIR : where pad 1 of every polarised part JLC places lands, for checking JLC's preview.

Adversarial review C1 (17 Dec 2026): the CPL carries KiCad's rotations with no correction for JLC's own
footprints, so a turned charger, monitor or C401 is caught only by looking. This lists each polarised part
JLC places (U, Q, D, a polarised capacitor, an SMD connector), with the CPL rotation, pad 1's position and net,
and which side of the part's centre pad 1 sits on in a top view. Tick each row against JLC's placement preview,
then against the confirmation photos, before paying.

Reads Churro.kicad_pcb and OUTDIR/jlc/Churro-CPL-JLC.csv (run tools/jlc_files.py first); writes
OUTDIR/jlc/Churro-pin1-check.csv. Run from hardware/churro.
"""
import csv, math, os, re, sys

out = sys.argv[1]
s = open('Churro.kicad_pcb').read()
cpl = {r['Designator']: r for r in csv.DictReader(open(os.path.join(out, 'jlc', 'Churro-CPL-JLC.csv')))}


def polarised(ref, fp, pads):
    kind = re.sub(r'\d', '', ref)
    if kind in ('U', 'Q', 'D'):
        return True
    if kind == 'C':
        return fp.startswith('CP_')                        # electrolytic or polymer
    if kind == 'J':
        return not any(p['tht'] for p in pads)             # an SMD connector can go on turned; a Micro-Fit can't
    return False


rows = []
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n.*?\n\t\)', s, re.S):
    b = m.group(0)
    ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    if ref not in cpl:
        continue                                           # hand-fit, DNP or not placed by JLC
    x, y, *r = map(float, re.search(r'\n\t\t\(at ([-\d. ]+)\)', b).group(1).split())
    rot = r[0] if r else 0.0
    pads = []
    for pm in re.finditer(r'\n\t\t\(pad "([^"]*)" (\w+) .*?\n\t\t\)', b, re.S):
        a = re.search(r'\(at ([-\d. ]+)\)', pm.group(0)).group(1).split()
        net = re.search(r'\(net \d+ "([^"]*)"\)|\(net "([^"]*)"\)', pm.group(0))
        pads.append(dict(num=pm.group(1), tht=pm.group(2) == 'thru_hole', px=float(a[0]), py=float(a[1]),
                         net=(net.group(1) or net.group(2)) if net else ''))
    fp = m.group(1).split(':')[-1]
    if not polarised(ref, fp, pads):
        continue
    p1 = [p for p in pads if p['num'] == '1']
    if not p1:
        sys.exit(f'{ref}: no pad 1')
    p1 = p1[0]
    # KiCad: pad offsets are in the footprint's own frame; the footprint turns counter-clockwise on screen (y down)
    t = math.radians(rot)
    ax = x + p1['px'] * math.cos(t) + p1['py'] * math.sin(t)
    ay = y - p1['px'] * math.sin(t) + p1['py'] * math.cos(t)
    dx, dy = ax - x, ay - y
    side = ' '.join(w for w, c in (('left', dx < -0.05), ('right', dx > 0.05), ('upper', dy < -0.05),
                                   ('lower', dy > 0.05)) if c) or 'centre'
    mpn = re.search(r'\(property "MPN" "([^"]*)"', b)
    rows.append([ref, mpn.group(1) if mpn else '', fp, cpl[ref]['Rotation'], f'{x:.3f}', f'{y:.3f}', f'{ax:.3f}',
                 f'{ay:.3f}', side, p1['net'], ''])

key = lambda r: (re.sub(r'\d', '', r[0]), int(re.sub(r'\D', '', r[0])))
rows.sort(key=key)
with open(os.path.join(out, 'jlc', 'Churro-pin1-check.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['Ref', 'MPN', 'Footprint', 'CPL rotation', 'Centre X', 'Centre Y (KiCad, y down)', 'Pad 1 X',
                'Pad 1 Y (KiCad, y down)', 'Pad 1 from centre, top view', 'Pad 1 net', 'Checked in JLC preview'])
    w.writerows(rows)
print(len(rows), 'polarised parts:', ' '.join(r[0] for r in rows))
