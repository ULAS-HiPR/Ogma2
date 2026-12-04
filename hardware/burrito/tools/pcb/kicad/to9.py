import re, sys
s = open(sys.argv[1]).read()
s = s.replace('(version 20260206)', '(version 20241229)', 1).replace('(generator_version "10.0")', '(generator_version "9.0")', 1)
names = []
for n in re.findall(r'\(net "((?:[^"\\]|\\.)*)"\)', s):
    if n not in names: names.append(n)
num = {n: i + 1 for i, n in enumerate(n for n in names if n != '')}
num[''] = 0
# pads: (net N "name"); tracks/vias: (net N); zones: (net N) (net_name "name")
def blockrepl(m):
    b = m.group(0); kind = m.group(1)
    def r(q):
        n = q.group(1)
        if kind == 'zone': return f'(net {num[n]})\n\t\t(net_name "{n}")'
        if kind in ('segment', 'via', 'arc'): return f'(net {num[n]})'
        return f'(net {num[n]} "{n}")'
    return re.sub(r'\(net "((?:[^"\\]|\\.)*)"\)', r, b)
s = re.sub(r'\n\t\((segment|via|arc|zone)\n.*?\n\t\)', blockrepl, s, flags=re.S)
s = re.sub(r'\(net "((?:[^"\\]|\\.)*)"\)', lambda q: f'(net {num[q.group(1)]} "{q.group(1)}")', s)   # pads and the rest
table = '\n'.join([f'\t(net 0 "")'] + [f'\t(net {i} "{n}")' for n, i in sorted(num.items(), key=lambda kv: kv[1]) if i])
i = s.index('\n\t(footprint')
s = s[:i] + '\n' + table + s[i:]
open(sys.argv[2], 'w').write(s)
print(len(num), 'nets')
