"""merge_art.py ART9 BOARD10 OUT10 : the back art (board-level B.SilkS items) and MK1 from the KiCad 9 board the art
pass wrote, into the KiCad 10 board (whose own B.SilkS art is dropped first)."""
import sys, re
A9, B10, OUT = sys.argv[1:4]
a, t = open(A9).read(), open(B10).read()
grab = lambda s: [m.group(0) for m in re.finditer(r'\n\t\(gr_(?:line|circle|text|poly|arc|rect)\b.*?\n\t\)', s, re.S) if '(layer "B.SilkS")' in m.group(0)]
old = grab(t)
for o in old: t = t.replace(o, '', 1)
art = grab(a)
fp9 = re.search(r'\n\t\(footprint "Ogma2:MARK_AXES"\n.*?\n\t\)', a, re.S).group(0)
fp10 = re.search(r'\n\t\(footprint "Ogma2:MARK_AXES"\n.*?\n\t\)', t, re.S).group(0)
# keep the KiCad 10 block's header and properties, take placement, layer and graphics from the art pass
at9 = re.search(r'\n\t\t\(at [^\n]*\)', fp9).group(0)
new = re.sub(r'\n\t\t\(layer "F.Cu"\)', '\n\t\t(layer "B.Cu")', fp10, count=1)
new = re.sub(r'\n\t\t\(at [^\n]*\)', at9, new, count=1)
new = re.sub(r'\(descr "[^"]*"\)', re.search(r'\(descr "[^"]*"\)', fp9).group(0), new, count=1)
new = new.replace('(layer "F.Fab")', '(layer "B.Fab")')
new = re.sub(r'(\(property "[^"]*" "[^"]*"\n(?:.*?\n)*?\t\t\t\(effects\n\t\t\t\t\(font\n(?:.*?\n)*?\t\t\t\t\))(\n\t\t\t\))', r'\1\n\t\t\t\t(justify mirror)\2', new)
gfx9 = ''.join(m.group(0) for m in re.finditer(r'\n\t\t\((?:fp_line|fp_circle|fp_rect|fp_text|fp_poly|fp_arc)\b.*?\n\t\t\)', fp9, re.S))
new = re.sub(r'\n\t\t\((?:fp_line|fp_circle|fp_rect|fp_text|fp_poly|fp_arc)\b.*?\n\t\t\)', '', new, flags=re.S)
k = new.index('\n\t\t(embedded_fonts') if '\n\t\t(embedded_fonts' in new else new.rindex('\n\t)')
new = new[:k] + gfx9 + new[k:]
t = t.replace(fp10, new)
k = t.rstrip().rfind(')')
t = t[:k] + ''.join(art) + '\n' + t[k:]
open(OUT, 'w').write(t)
print('dropped', len(old), 'art items', len(art), '| MK1', at9.strip())
