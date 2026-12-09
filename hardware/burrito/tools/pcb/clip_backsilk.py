#!/usr/bin/env python3
"""clip_backsilk.py REF[,REF...] : cut the back art (B.SilkS board lines and dots) clear of the named footprints'
through-hole pads, which now open the mask on the back (D-9Dec.6, J501 and J502). Each line is split where it
passes within RING of a pad's edge and the pieces inside are dropped (pieces under 0.1 mm go too); a dot that comes
within RING goes. Run from hardware/burrito; edits Burrito.kicad_pcb in place and prints what it changed."""
import math, re, sys, uuid
sys.path.insert(0, 'tools/capture')
from sexpr import parse, children, first

RING = 0.2           # board silk clearance 0.15 mm plus 0.05 mm of mask expansion
REFS = set(sys.argv[1].split(','))
B = 'Burrito.kicad_pcb'
s = open(B).read()
t = parse(s)
holes = []
for fp in children(t, 'footprint'):
    ref = next((p[2] for p in children(fp, 'property') if p[1] == 'Reference'), '')
    if ref not in REFS:
        continue
    at = first(fp, 'at'); fx, fy = float(at[1]), float(at[2])
    assert len(at) < 4 or float(at[3]) == 0, 'rotated footprint: not handled'
    for pad in children(fp, 'pad'):
        if pad[2] != 'thru_hole' or pad[1] in ('MP', ''):
            continue
        pat = first(pad, 'at'); r = float(first(pad, 'size')[1]) / 2
        holes.append((fx + float(pat[1]), fy + float(pat[2]), r))


def keep_intervals(a, b, w):
    (x1, y1), (x2, y2) = a, b
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    cut = []
    for cx, cy, r in holes:
        R = r + RING + w / 2
        # solve |a + t d - c| = R
        fx, fy = x1 - cx, y1 - cy
        A = dx * dx + dy * dy; Bq = 2 * (fx * dx + fy * dy); C = fx * fx + fy * fy - R * R
        if A == 0:
            if C < 0: cut.append((0, 1))
            continue
        disc = Bq * Bq - 4 * A * C
        if disc <= 0:
            continue
        r1, r2 = (-Bq - math.sqrt(disc)) / (2 * A), (-Bq + math.sqrt(disc)) / (2 * A)
        lo, hi = max(0, r1), min(1, r2)
        if lo < hi:
            cut.append((lo, hi))
    if not cut:
        return None
    cut.sort(); keep, pos = [], 0.0
    for lo, hi in cut:
        if lo > pos: keep.append((pos, lo))
        pos = max(pos, hi)
    if pos < 1: keep.append((pos, 1))
    return [(p, q) for p, q in keep if (q - p) * L >= 0.1]


BLOCK = re.compile(r'\n\t\((gr_line|gr_circle)\n(.*?)\n\t\)', re.S)
out, last, cut_lines, dropped, dots = [], 0, 0, 0, 0
for m in BLOCK.finditer(s):
    body = m.group(2)
    if '(layer "B.SilkS")' not in body:
        continue
    if m.group(1) == 'gr_circle':
        c = re.search(r'\(center ([-\d.]+) ([-\d.]+)\)', body); e = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', body)
        x1, y1, x2, y2 = float(c.group(1)), float(c.group(2)), float(e.group(1)), float(e.group(2))
        rad = math.hypot(x2 - x1, y2 - y1)
        if any(math.hypot(x1 - cx, y1 - cy) < r + RING + rad + 0.05 for cx, cy, r in holes):
            out.append(s[last:m.start()]); last = m.end(); dots += 1
        continue
    a = re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', body); b = re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', body)
    x1, y1, x2, y2 = float(a.group(1)), float(a.group(2)), float(b.group(1)), float(b.group(2))
    w = float(re.search(r'\(width ([\d.]+)\)', body).group(1))
    keep = keep_intervals((x1, y1), (x2, y2), w)
    if keep is None:
        continue
    stroke = re.search(r'\t\t\(stroke\n.*?\n\t\t\)\n', body + '\n', re.S).group(0)
    rep = ''
    for p_, q_ in keep:
        pa = (x1 + (x2 - x1) * p_, y1 + (y2 - y1) * p_); pb = (x1 + (x2 - x1) * q_, y1 + (y2 - y1) * q_)
        rep += ('\n\t(gr_line\n\t\t(start %.6f %.6f)\n\t\t(end %.6f %.6f)\n%s\t\t(layer "B.SilkS")\n\t\t(uuid "%s")\n\t)'
                % (pa[0], pa[1], pb[0], pb[1], stroke, uuid.uuid4()))
    out.append(s[last:m.start()] + rep); last = m.end()
    cut_lines += 1; dropped += (not keep)
out.append(s[last:])
open(B, 'w').write(''.join(out))
print('%d pads; %d back-art lines cut (%d removed whole), %d dots removed' % (len(holes), cut_lines, dropped, dots))
