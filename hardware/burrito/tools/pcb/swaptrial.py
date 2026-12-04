"""Apply U201 pin moves to a copy of the board: NET:NEWPAD,...  The old pad becomes unconnected, the new pad takes
the net.  python3 swaptrial.py IN OUT "NET:PAD,..." """
import sys, re
IN, OUT, MV = sys.argv[1], sys.argv[2], [m.split(':') for m in sys.argv[3].split(',') if m]
s = open(IN).read()
m = re.search(r'\n\t\(footprint "[^"]*"\n(?:(?!\n\t\)).)*?\(property "Reference" "U201"', s, re.S)
st = m.start(); en = s.index('\n\t)', m.end()); blk = s[st:en]
def pad(b, pn):
    i = b.find(f'(pad "{pn}"'); j = b.find('\n\t\t)', i); return i, j
for net, new in MV:
    old = re.search(r'\(pad "(\d+)"(?:(?!\(pad ).)*?\(net "' + re.escape(net) + r'"\)', blk, re.S).group(1)
    i, j = pad(blk, old); p = blk[i:j]; port = re.search(r'\(pinfunction "([A-Z0-9]+)_', p).group(1)
    blk = blk[:i] + p.replace(f'(net "{net}")', f'(net "unconnected-(U201-{port}-Pad{old})")').replace('(pintype "bidirectional")', '(pintype "bidirectional+no_connect")') + blk[j:]
    i, j = pad(blk, new); p = blk[i:j]
    p2 = re.sub(r'\(net "[^"]*"\)', f'(net "{net}")', p).replace('(pintype "bidirectional+no_connect")', '(pintype "bidirectional")')
    blk = blk[:i] + p2 + blk[j:]
    print(f'{net}: pad {old} ({port}) -> pad {new}')
open(OUT, 'w').write(s[:st] + blk + s[en:])
