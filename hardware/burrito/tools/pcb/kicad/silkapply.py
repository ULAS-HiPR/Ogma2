"""silkapply.py IN OUT OPS.json : apply silkfix.py's edits to a board file (KiCad 9 or 10: the items are found by uuid,
and fp_ coordinates are in the footprint's own frame, rotated by its orientation)."""
import sys, re, json, math, uuid
IN, OUT, OPS = sys.argv[1:4]
t = open(IN).read(); ops = json.load(open(OPS))['ops']
fps = {}
for m in re.finditer(r'\n\t\(footprint "[^"]*"\n.*?\n\t\)', t, re.S):
    blk = m.group(0)
    for u in re.findall(r'\(uuid "([^"]+)"\)', blk): fps[u] = blk
def fmt(v): return ('%.6f' % v).rstrip('0').rstrip('.')
def shift_xy(s, dx, dy, keys=('xy', 'at', 'center', 'end', 'start', 'mid')):
    def f(m):
        return f'({m.group(1)} {fmt(float(m.group(2)) + dx)} {fmt(float(m.group(3)) + dy)}{m.group(4)}'
    return re.sub(r'\((' + '|'.join(keys) + r') ([\d.\-]+) ([\d.\-]+)((?: [\d.\-]+)?\))', f, s)
done = 0
for op in ops:
    u = op['id']
    if op.get('board'):
        m = re.search(r'\n\t\(gr_text "(?:[^"\\]|\\.)*"\n(?:(?!\n\t\)).)*?\(uuid "' + u + r'"\).*?\n\t\)', t, re.S)
        blk = m.group(0); new = re.sub(r'\(at ([\d.\-]+) ([\d.\-]+)', lambda q: f'(at {fmt(float(q.group(1)) + op["dx"])} {fmt(float(q.group(2)) + op["dy"])}', blk, count=1)
        t = t.replace(blk, new, 1); done += 1; continue
    fpb = fps[u]
    th = math.radians(float((re.search(r'\n\t\t\(at [\d.\-]+ [\d.\-]+(?: ([\d.\-]+))?\)', fpb).group(1) or 0)))
    # the item's block inside the footprint: from its opening line to the matching close at the same indent
    im = None
    for mm in re.finditer(r'\n\t\t\((fp_\w+|property)\b.*?\n\t\t\)', fpb, re.S):
        if f'(uuid "{u}")' in mm.group(0): im = mm; break
    blk = im.group(0)
    if op['op'] == 'scale':                         # a pin-1 mark made smaller about its own centre
        f = op['f']
        if im.group(1) == 'fp_circle':
            c = [float(v) for v in re.search(r'\(center ([\d.\-]+) ([\d.\-]+)\)', blk).groups()]
            new = re.sub(r'\(end ([\d.\-]+) ([\d.\-]+)\)', lambda q: f'(end {fmt(c[0] + f * (float(q.group(1)) - c[0]))} {fmt(c[1] + f * (float(q.group(2)) - c[1]))})', blk)
        else:
            pts = [(float(a), float(c)) for a, c in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', blk)]
            mx, my = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
            new = re.sub(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', lambda q: f'(xy {fmt(mx + f * (float(q.group(1)) - mx))} {fmt(my + f * (float(q.group(2)) - my))})', blk)
    elif op['op'] == 'resize':
        new = re.sub(r'\(size [\d.]+ [\d.]+\)', f'(size {fmt(op["size"][0])} {fmt(op["size"][1])})', blk, count=1)
    elif op['op'] == 'move':
        dx, dy = op['dx'], op['dy']
        lx, ly = dx * math.cos(th) - dy * math.sin(th), dx * math.sin(th) + dy * math.cos(th)
        if im.group(1) in ('fp_text', 'property'):
            new = re.sub(r'\(at ([\d.\-]+) ([\d.\-]+)', lambda q: f'(at {fmt(float(q.group(1)) + lx)} {fmt(float(q.group(2)) + ly)}', blk, count=1)
        else:
            new = shift_xy(blk, lx, ly, ('xy', 'center', 'end', 'start', 'mid'))
    else:                                           # trim: the line's pieces, or nothing
        lay = re.search(r'\(layer "[^"]+"\)', blk).group(0)
        new = ''.join(f'\n\t\t(fp_line\n\t\t\t(start {fmt(a[0])} {fmt(a[1])})\n\t\t\t(end {fmt(c[0])} {fmt(c[1])})\n\t\t\t(stroke\n\t\t\t\t(width {fmt(op["width"])})\n\t\t\t\t(type solid)\n\t\t\t)\n\t\t\t{lay}\n\t\t\t(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, u + str(k))}")\n\t\t)'
                      for k, (a, c) in enumerate(op['pieces']))
    nfp = fpb.replace(blk, new, 1)
    t = t.replace(fpb, nfp, 1)
    for k in [k for k, v in fps.items() if v == fpb]: fps[k] = nfp
    done += 1
open(OUT, 'w').write(t)
print('applied', done, 'of', len(ops))
