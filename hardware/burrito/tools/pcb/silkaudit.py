"""Front-silk audit: every F.SilkS text on the board (board texts and footprint texts shown on F.SilkS) with its box,
and what each one hits: another text, a pad (0.15 mm), another part's courtyard (hidden under the body), the edge.
python3 silkaudit.py BOARD [AFT] [--png OUT.png]"""
import sys, re, math
sys.path.insert(0, '.')
from shapely.geometry import box, Point, Polygon, LineString
from shapely import affinity
from shapely.ops import unary_union
from shapely.strtree import STRtree
from isl import load, pads_at, crt_at, place_geom, OX, OY

def tsize(text, h):
    lines = text.split('\\n')
    w = max(sum(0.62 * h if c in 'il1.,:;!|' else 0.78 * h if c.islower() or c in ' -' else 0.92 * h for c in ln) for ln in lines)
    return w, h * len(lines) + 0.6 * h * (len(lines) - 1)

def tbox(x, y, ang, text, h, th, just=''):
    w, hh = tsize(text, h)
    x0 = -w / 2 if 'left' not in just and 'right' not in just else (0 if 'left' in just else -w)
    y0 = -hh / 2 if 'top' not in just and 'bottom' not in just else (0 if 'top' in just else -hh)
    if '\\n' in text and 'top' not in just and 'bottom' not in just: y0 = -h / 2 - (hh - h) / 2
    g = box(x0 - th / 2, y0 - th / 2, x0 + w + th / 2, y0 + hh + th / 2)
    return affinity.translate(affinity.rotate(g, -ang, origin=(0, 0)), x, y)

def items(s, P):
    out = []
    # board texts
    for m in re.finditer(r'\n\t\(gr_text "((?:[^"\\]|\\.)*)"\s*\(at ([\d.\-]+) ([\d.\-]+)(?: ([\d.\-]+))?\)(.*?)\n\t\)', s, re.S):
        body = m.group(5)
        if '(layer "F.SilkS")' not in body: continue
        h = float(re.search(r'\(size ([\d.]+)', body).group(1)); th = float((re.search(r"\(thickness ([\d.]+)", body) or re.search("()", "0.15")) and (re.search(r"\(thickness ([\d.]+)", body).group(1) if re.search(r"\(thickness ([\d.]+)", body) else 0.15))
        j = re.search(r'\(justify ([^)]*)\)', body); j = j.group(1) if j else ''
        x, y, a = float(m.group(2)) - OX, float(m.group(3)) - OY, float(m.group(4) or 0)
        out.append(dict(kind='board', owner=None, text=m.group(1), x=x, y=y, ang=a, h=h, th=th, just=j,
                        g=tbox(x, y, a, m.group(1), h, th, j), span=m.span()))
    # footprint texts on F.SilkS
    for r, p in P.items():
        if p.span is None: continue
        t = s[p.span[0]:p.span[1]]
        for m in re.finditer(r'\n\t\t\((property "(Reference|Value)"|fp_text user) "((?:[^"\\]|\\.)*)"\s*\(at ([\d.\-]+) ([\d.\-]+)(?: ([\d.\-]+))?\)(.*?)\n\t\t\)', t, re.S):
            body = m.group(7)
            if '(layer "F.SilkS")' not in body or '(hide yes)' in body: continue
            text = m.group(3)
            if text == '${REFERENCE}': text = p.ref
            h = float(re.search(r'\(size ([\d.]+)', body).group(1)); th = float((re.search(r"\(thickness ([\d.]+)", body) or re.search("()", "0.15")) and (re.search(r"\(thickness ([\d.]+)", body).group(1) if re.search(r"\(thickness ([\d.]+)", body) else 0.15))
            j = re.search(r'\(justify ([^)]*)\)', body); j = j.group(1) if j else ''
            lx, ly, a = float(m.group(4)), float(m.group(5)), float(m.group(6) or 0)
            c = place_geom(Point(lx, ly), p.x, p.y, p.rot)
            out.append(dict(kind=(m.group(2) or 'user').lower(), owner=r, text=text, x=c.x, y=c.y, ang=a, h=h, th=th, just=j,
                            g=tbox(c.x, c.y, a, text, h, th, j), span=(p.span[0] + m.start(), p.span[0] + m.end())))
    return out

def gfx(s, P):
    """Footprint silk graphics, board frame, per owner."""
    out = {}
    for r, p in P.items():
        if p.span is None: continue
        t = s[p.span[0]:p.span[1]]; gs = []
        for m in re.finditer(r'\n\t\t\(fp_(line|rect|poly|circle|arc)\b(.*?)\n\t\t\)', t, re.S):
            k, b = m.group(1), m.group(2)
            if '(layer "F.SilkS")' not in b: continue
            w = float((re.search(r'\(width ([\d.]+)', b) or [0, 0.12])[1]) if re.search(r'\(width ([\d.]+)', b) else 0.12
            if k == 'line' or k == 'arc':
                pts = [(float(a), float(c)) for a, c in re.findall(r'\((?:start|mid|end) ([\d.\-]+) ([\d.\-]+)\)', b)]
                g = LineString(pts).buffer(w / 2)
            elif k == 'rect':
                a = [float(v) for v in re.search(r'\(start ([\d.\-]+) ([\d.\-]+)\)', b).groups()]; e = [float(v) for v in re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b).groups()]
                g = box(min(a[0], e[0]), min(a[1], e[1]), max(a[0], e[0]), max(a[1], e[1])).exterior.buffer(w / 2)
            elif k == 'circle':
                c = [float(v) for v in re.search(r'\(center ([\d.\-]+) ([\d.\-]+)\)', b).groups()]; e = [float(v) for v in re.search(r'\(end ([\d.\-]+) ([\d.\-]+)\)', b).groups()]
                rr = math.hypot(e[0] - c[0], e[1] - c[1]); g = Point(c).buffer(rr + w / 2).difference(Point(c).buffer(max(rr - w / 2, 0)))
            else:
                pts = [(float(a), float(c)) for a, c in re.findall(r'\(xy ([\d.\-]+) ([\d.\-]+)\)', b)]
                g = Polygon(pts).buffer(w / 2) if len(pts) > 2 else None
            if g is not None and not g.is_empty: gs.append(place_geom(g, p.x, p.y, p.rot))
        if gs: out[r] = unary_union(gs)
    return out

def audit(s, P, aft, quiet=False):
    T = items(s, P); G = gfx(s, P)
    pads = [(r, pd['g']) for r, p in P.items() for pd in pads_at(p, p.x, p.y, p.rot)]
    ptree = STRtree([g for _, g in pads])
    crts = {r: crt_at(p, p.x, p.y, p.rot) for r, p in P.items() if p.span is not None and not r.startswith(('H', 'FID', 'MK'))}
    inside = box(0, 0, 60, aft)
    bad = []
    for i, it in enumerate(T):
        g = it['g']; probs = []
        if not g.within(inside): probs.append('off-board')
        for j in ptree.query(g.buffer(0.15)):
            r, pg = pads[j]
            if g.distance(pg) < 0.15: probs.append(f'pad {r}'); break
        for r, cg in crts.items():
            if r == it['owner']: continue
            if g.intersection(cg).area > 0.05 * g.area: probs.append(f'under {r}')
        for k, jt in enumerate(T):
            if k <= i: continue
            if g.intersects(jt['g']): probs.append(f'text "{jt["text"]}" ({jt["owner"] or "board"})')
        for r, gg in G.items():
            if r == it['owner']: continue
            if g.intersects(gg): probs.append(f'silk of {r}')
        it['probs'] = sorted(set(probs))
        if probs: bad.append(it)
    if not quiet:
        for it in T:
            print(f'{it["kind"]:9s} {str(it["owner"]):8s} {it["text"][:24]!r:28s} ({it["x"]:6.2f},{it["y"]:6.2f}) a{it["ang"]:4.0f} h{it["h"]}  {"; ".join(it["probs"])}')
        print(len(T), 'texts,', len(bad), 'with problems')
    return T, G, bad

if __name__ == '__main__':
    s, P = load(sys.argv[1]); aft = float(sys.argv[2]) if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else 126.95
    T, G, bad = audit(s, P, aft)
    if '--png' in sys.argv:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        from matplotlib.patches import Polygon as MP
        out = sys.argv[sys.argv.index('--png') + 1]
        y0, y1 = (float(v) for v in sys.argv[sys.argv.index('--png') + 2:sys.argv.index('--png') + 4]) if len(sys.argv) > sys.argv.index('--png') + 3 else (0, aft)
        def poly(ax, g, **kw):
            for gg in ([g] if g.geom_type == 'Polygon' else getattr(g, 'geoms', [])):
                if gg.geom_type == 'Polygon': ax.add_patch(MP(list(gg.exterior.coords), closed=True, **kw))
        fig, ax = plt.subplots(figsize=(10, 10 * (y1 - y0) / 62 + 0.5))
        ax.add_patch(MP([(0, 0), (60, 0), (60, aft), (0, aft)], closed=True, fc='#1d3b2a', ec='k'))
        for r, p in P.items():
            if p.span is None: continue
            poly(ax, crt_at(p, p.x, p.y, p.rot), fill=False, ec='#6a8', lw=0.3)
            for pd in pads_at(p, p.x, p.y, p.rot): poly(ax, pd['g'], fc='#c9a227', ec='none')
        for r, g in G.items(): poly(ax, g, fc='w', ec='none')
        for it in T:
            col = '#ff5050' if it['probs'] else 'w'
            poly(ax, it['g'], fill=False, ec=col, lw=0.4)
            ax.text(it['x'], it['y'], it['text'].replace('\\n', '\n'), rotation=it['ang'], ha='center', va='center', color=col,
                    fontsize=it['h'] * 72 / 25.4 * 10 / 62 * 1.6, family='DejaVu Sans Mono')
        ax.set_xlim(-1, 61); ax.set_ylim(y1, y0); ax.set_aspect('equal'); ax.axis('off')
        fig.savefig(out, dpi=200, bbox_inches='tight', facecolor='#444'); print(out)
