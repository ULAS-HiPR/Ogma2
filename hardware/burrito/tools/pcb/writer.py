"""Write absolute poses (board-local x, y, KiCad rotation) into the board text: footprint origin, pad angles,
footprint zones. Text angles are left as they are (they stay readable)."""
import re, math
from isl import OX, OY

def fmt(v):
    v = round(v, 4)
    return ('%d' % v) if v == int(v) else ('%.4f' % v).rstrip('0').rstrip('.')
def norm(a):
    a = a % 360
    return 0.0 if min(abs(a), abs(a - 360)) < 1e-6 else a

def apply(s, poses):
    out, last, n = [], 0, 0
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n(.*?)\n\t\)', s, re.S):
        t = m.group(0); ref = re.search(r'\(property "Reference" "([^"]*)"', t).group(1)
        if ref not in poses: continue
        x, y, r = poses[ref]
        at = re.search(r'^\t\t\(at ([\d.\-]+) ([\d.\-]+)( [\d.\-]+)?\)', t, re.M)
        ox, oy, orot = float(at.group(1)) - OX, float(at.group(2)) - OY, float(at.group(3) or 0)
        r = norm(r); dr = norm(r - orot); rr = r if r <= 180 else r - 360
        t = t[:at.start()] + f'\t\t(at {fmt(x + OX)} {fmt(y + OY)}' + (f' {fmt(rr)})' if rr else ')') + t[at.end():]
        if dr:
            def padat(pm):
                ang = norm((float(pm.group(3)) if pm.group(3) else 0) + dr)
                return f'{pm.group(1)}(at {pm.group(2)}' + (f' {fmt(ang)})' if ang else ')')
            t = re.sub(r'(\(pad "[^"]*" \w+ \w+\s*)\(at ([\d.\-]+ [\d.\-]+)(?: ([\d.\-]+))?\)', padat, t)
        # footprint zones are in board coordinates: carry them with the footprint
        th0, th1 = math.radians(orot), math.radians(r)
        def zxy(zm):
            ax, ay = float(zm.group(1)) - OX - ox, float(zm.group(2)) - OY - oy
            c0, s0 = math.cos(th0), math.sin(th0)
            lx, ly = ax * c0 - ay * s0, ax * s0 + ay * c0          # board offset -> footprint frame
            c1, s1 = math.cos(th1), math.sin(th1)
            bx, by = lx * c1 + ly * s1, -lx * s1 + ly * c1
            return f'(xy {fmt(x + bx + OX)} {fmt(y + by + OY)})'
        t = re.sub(r'\n\t\t\(zone\n.*?\n\t\t\)', lambda zm: re.sub(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', zxy, zm.group(0)), t, flags=re.S)
        out += [s[last:m.start()], t]; last = m.end(); n += 1
    out.append(s[last:])
    return ''.join(out), n
