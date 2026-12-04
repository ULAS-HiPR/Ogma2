"""Append island copper (L1 tracks, through vias) and KiCad groups to the board text."""
import re, uuid
from isl import OX, OY
from writer import fmt

def uid(tag): return str(uuid.uuid5(uuid.NAMESPACE_URL, 'burrito-band/' + tag))

def add(s, tracks, vias, groups, tag):
    """tracks: [(net, (x0,y0), (x1,y1), w)], vias: [(net, (x,y), dia, drill)] in board-local mm;
    groups: {name: [refs]}. Returns new text and the uuids added (so a rerun can strip them)."""
    items, ids = [], []
    for i, (n, a, b, w) in enumerate(tracks):
        if abs(a[0] - b[0]) < 1e-4 and abs(a[1] - b[1]) < 1e-4: continue
        u = uid(f'{tag}/t{i}'); ids.append(u)
        items.append(f'\t(segment\n\t\t(start {fmt(a[0] + OX)} {fmt(a[1] + OY)})\n\t\t(end {fmt(b[0] + OX)} {fmt(b[1] + OY)})\n'
                     f'\t\t(width {fmt(w)})\n\t\t(layer "F.Cu")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
    for i, (n, p, d, dr) in enumerate(vias):
        u = uid(f'{tag}/v{i}'); ids.append(u)
        items.append(f'\t(via\n\t\t(at {fmt(p[0] + OX)} {fmt(p[1] + OY)})\n\t\t(size {fmt(d)})\n\t\t(drill {fmt(dr)})\n'
                     f'\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "{n}")\n\t\t(uuid "{u}")\n\t)')
    fpu = {}
    for m in re.finditer(r'\n\t\(footprint "[^"]+"\n(.*?)\n\t\)', s, re.S):
        t = m.group(1); r = re.search(r'\(property "Reference" "([^"]*)"', t).group(1)
        u = re.search(r'^\t\t\(uuid "([^"]+)"\)', t, re.M)
        if u: fpu[r] = u.group(1)
    for name, refs in groups.items():
        u = uid(f'{tag}/g/{name}'); ids.append(u)
        mem = ' '.join(f'"{fpu[r]}"' for r in refs if r in fpu)
        items.append(f'\t(group "{name}"\n\t\t(uuid "{u}")\n\t\t(members {mem})\n\t)')
    k = s.rstrip().rfind(')')
    return s[:k] + '\n'.join(items) + '\n' + s[k:], ids
