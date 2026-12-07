"""KiCad 10 board -> KiCad 9 board that pcbnew 9 loads: numbered nets, setup and footprint tokens 9 lacks stripped,
property names quoted, zone fills dropped (pcbnew 9 won't load KiCad 10's saved fills; fill.py refills).
python3 conv9.py IN10 OUT9"""
import re, sys, subprocess
src, dst = sys.argv[1], sys.argv[2]
subprocess.run(['python3', __import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'to9.py'), src, dst + '.tmp'], check=True, capture_output=True)
s = open(dst + '.tmp').read()
i = s.index('(kicad_pcb') + len('(kicad_pcb'); items = []; depth = 0; start = None; inq = False; esc = False
for j in range(i, len(s)):
    c = s[j]
    if inq:
        if esc: esc = False
        elif c == '\\': esc = True
        elif c == '"': inq = False
        continue
    if c == '"': inq = True
    elif c == '(':
        if depth == 0: start = j
        depth += 1
    elif c == ')':
        if depth == 0: break
        depth -= 1
        if depth == 0: items.append(s[start:j + 1])
def kind(x): return x[1:].split(None, 1)[0].rstrip(')')
def strip(sx, tok):
    out = sx; pos = 0
    while True:
        i = out.find('(' + tok, pos)
        if i < 0: return out
        if out[i + 1 + len(tok)] not in ' \n\t)': pos = i + 1; continue
        d = 0
        for j in range(i, len(out)):
            if out[j] == '(': d += 1
            elif out[j] == ')':
                d -= 1
                if d == 0: break
        out = out[:i] + out[j + 1:]
out = []
for x in items:
    k = kind(x)
    if k == 'setup':
        for t in ('tenting', 'covering', 'plugging', 'capping', 'filling'): x = strip(x, t)
    if k == 'footprint':
        for t in ('duplicate_pad_numbers_are_jumpers', 'tenting', 'units'): x = strip(x, t)
        x = re.sub(r'\(property ([a-z_]+) "', r'(property "\1" "', x)
    if k == 'zone': x = re.sub(r'\n(\t+)\(filled_polygon\n.*?\n\1\)', '', x, flags=re.S)
    out.append(x)
open(dst, 'w').write('(kicad_pcb\n\t' + '\n\t'.join(out) + '\n)\n')
import os; os.remove(dst + '.tmp')
print('items', len(out))
