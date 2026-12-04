"""Merge routing runs that branched from boards: each pair (FROM, TO) contributes TO's copper changes against FROM
(segments and vias removed and added, zones added). Applied in order onto BASE.
python3 merge.py BASE OUT FROM1:TO1 FROM2:TO2 ..."""
import sys, re
BASE, OUT = sys.argv[1], sys.argv[2]
pat = r'\n\t\((?:segment|via|zone)\n.*?\n\t\)'
def blocks(t): return [m.group(0) for m in re.finditer(pat, t, re.S)]
s = open(BASE).read()
for pair in sys.argv[3:]:
    a, b = pair.split(':'); ta, tb = open(a).read(), open(b).read()
    A, Bb = set(blocks(ta)), set(blocks(tb))
    rem = A - Bb; add = [x for x in blocks(tb) if x not in A]
    have = set(blocks(s)); nrem = 0
    for x in rem:
        if x in have: s = s.replace(x, '', 1); nrem += 1
    k = s.rstrip().rfind(')'); s = s[:k] + ''.join(add) + '\n' + s[k:]
    print(f'{pair}: removed {nrem}/{len(rem)}, added {len(add)}')
open(OUT, 'w').write(s)
