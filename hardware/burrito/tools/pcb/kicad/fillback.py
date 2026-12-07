"""Copy zone fills from a pcbnew-9-filled copy back into the KiCad 10 board, zone by zone (matched by uuid), so the
committed board carries fills that match its copper. KiCad 10 refills the same way (B); this only saves a stale view.
python3 fillback.py BOARD10 FILLED9 OUT"""
import re, sys
b10, f9, out = sys.argv[1:4]
s, t = open(b10).read(), open(f9).read()
Z = r'\n\t\(zone\n.*?\n\t\)'
def fills(z): return re.findall(r'\n\t\t\(filled_polygon\n.*?\n\t\t\)', z, re.S)
def uid(z): return re.search(r'\n\t\t\(uuid "([^"]+)"\)', z).group(1)
new = {uid(z.group(0)): fills(z.group(0)) for z in re.finditer(Z, t, re.S) if '(keepout' not in z.group(0)}
n = 0
def sub(m):
    global n
    z = m.group(0)
    if '(keepout' in z: return z
    u = uid(z)
    if u not in new: return z
    z = re.sub(r'\n\t\t\(filled_polygon\n.*?\n\t\t\)', '', z, flags=re.S)
    k = z.rstrip().rfind('\n\t)'); n += 1
    return z[:k] + ''.join(new[u]) + z[k:]
s = re.sub(Z, sub, s, flags=re.S)
open(out, 'w').write(s); print('zones refilled', n, 'of', len(new))
