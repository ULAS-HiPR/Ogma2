"""apply_lcsc.py LCSC.json : write the matched LCSC numbers (and the chosen LEDs' MPN and value) into Burrito's
schematic symbols and PCB footprints, and take the bare test pads and Tag-Connect pads out of the BOM and the
position files. Run from hardware/burrito; the board and sheets stay in KiCad 10 format.
"""
import glob, json, re, sys, uuid

d = json.load(open(sys.argv[1]))
want = {}                                   # ref -> {prop: value}
for v in d.values():
    if not v['lcsc']:
        continue
    for r in v['refs']:
        want.setdefault(r, {})['LCSC'] = v['lcsc']
        if v['how'] == 'chosen':
            want[r]['MPN'] = v['jlc_mpn']
            want[r]['Value'] = v['value'].replace(' - MPN open', '')
PADS = ('TestPoint:TestPoint_Pad_D1.0mm', 'Ogma2:TC2030-NL-FP')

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
        return block[:m.start(2)] + v + block[m.end(2):], 0
    i = block.rfind('\n\t\t(property ')
    j = block.index('\n\t\t)', i) + 4
    return block[:j] + '\n' + new(k, v) + block[j:], 1


done, added, pads = set(), 0, 0
for f in sorted(glob.glob('*.kicad_sch')):
    s = open(f).read()
    out, last = [], 0
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id .*?\n\t\)', s, re.S):
        b = m.group(0)
        r = re.search(r'\(property "Reference" "([^"]+)"', b)
        fp = re.search(r'\(property "Footprint" "([^"]*)"', b)
        if not r:
            continue
        ref = r.group(1)
        at = re.search(r'\n\t\t\(at ([^)]*)\)', b).group(1)
        nb = b
        for k, v in want.get(ref, {}).items():
            nb, a = set_prop(nb, k, v, lambda k, v: SCH_PROP.format(k=k, v=v, at=at)); added += a
            done.add(ref)
        if fp and fp.group(1) in PADS:
            nb = nb.replace('(in_bom yes)', '(in_bom no)').replace('(in_pos_files yes)', '(in_pos_files no)'); pads += 1
        if nb != b:
            out.append(s[last:m.start()] + nb); last = m.end()
    if out:
        open(f, 'w').write(''.join(out) + s[last:])
print('schematic: refs', len(done), 'of', len(want), 'props added', added, 'pad symbols', pads)

p = 'Burrito.kicad_pcb'
s = open(p).read()
out, last, n, pads = [], 0, 0, 0
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n.*?\n\t\)', s, re.S):
    b = m.group(0); ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1); nb = b
    for k, v in want.get(ref, {}).items():
        nb, a = set_prop(nb, k, v, lambda k, v: PCB_PROP.format(k=k, v=v, u=uuid.uuid4())); n += 1
    if m.group(1) in PADS and '\n\t\t(attr ' not in nb:
        nb = nb.replace('\n\t\t(duplicate_pad_numbers_are_jumpers', '\n\t\t(attr exclude_from_pos_files exclude_from_bom)\n\t\t(duplicate_pad_numbers_are_jumpers', 1); pads += 1
    if nb != b:
        out.append(s[last:m.start()] + nb); last = m.end()
open(p, 'w').write(''.join(out) + s[last:])
print('board: props set', n, 'pad footprints excluded', pads, 'missing in schematic', sorted(set(want) - done))
