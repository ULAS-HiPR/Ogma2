"""Drop copper that TRIAL added (vs IN) for the given nets (e.g. dogbones of nets that then failed).
python3 strip_new.py IN TRIAL OUT NET,NET"""
import sys, re
IN, TR, OUT, NETS = sys.argv[1], sys.argv[2], sys.argv[3], set(sys.argv[4].split(','))
RX = re.compile(r'\n\t\((?:segment|via)\n.*?\n\t\)', re.S)
old = set(m.group(0) for m in RX.finditer(open(IN).read())); t = open(TR).read(); k = 0
for m in list(RX.finditer(t)):
    b = m.group(0); n = re.search(r'\(net "([^"]*)"\)', b).group(1)
    if n in NETS and b not in old: t = t.replace(b, '', 1); k += 1
open(OUT, 'w').write(t); print('dropped', k)
