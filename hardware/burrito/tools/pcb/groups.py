"""KiCad groups in a board: name -> member refs (footprints only)."""
import re
def groups(s):
    fpu = {}
    for m in re.finditer(r'\n\t\(footprint "[^"]+"\n(.*?)\n\t\)', s, re.S):
        t = m.group(1); r = re.search(r'\(property "Reference" "([^"]*)"', t).group(1)
        u = re.search(r'^\t\t\(uuid "([^"]+)"\)', t, re.M)
        if u: fpu[u.group(1)] = r
    out = {}
    for m in re.finditer(r'\n\t\(group "([^"]*)"\n\t\t\(uuid "[^"]+"\)\n\t\t\(members ([^)]*)\)', s):
        out[m.group(1)] = [fpu[u] for u in re.findall(r'"([^"]+)"', m.group(2)) if u in fpu]
    return out
if __name__ == '__main__':
    import sys; sys.path.insert(0, '.')
    from isl import load
    s, P = load(sys.argv[1]); G = groups(s); seen = set()
    for n, rs in G.items(): print(f'{n:24s} {len(rs):3d} {" ".join(sorted(rs))}'); seen |= set(rs)
    on = [r for r, p in P.items() if 0 <= p.x <= 60 and 0 <= p.y <= 127]
    print('on board', len(on), 'grouped', len(seen & set(on)), 'ungrouped:', sorted(set(on) - seen))
