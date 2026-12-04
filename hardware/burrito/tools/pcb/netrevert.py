"""Put the named nets' tracks and vias back as they are in FROM.  python3 netrevert.py BOARD FROM OUT NET,NET"""
import sys, re
B, F, OUTF, NETS = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4].split(','))
RX = re.compile(r'\n\t\((?:segment|via)\n(.*?)\n\t\)', re.S)
s = open(B).read(); f = open(F).read()
def net(b): return re.search(r'\(net "([^"]*)"\)', b).group(1)
for m in list(RX.finditer(s)):
    if net(m.group(1)) in NETS: s = s.replace(m.group(0), '', 1)
add = ''.join(m.group(0) for m in RX.finditer(f) if net(m.group(1)) in NETS)
k = s.rstrip().rfind(')'); open(OUTF, 'w').write(s[:k] + add + '\n' + s[k:]); print('reverted', ','.join(sorted(NETS)))
