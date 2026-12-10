"""k10edit.py: small text edits to Burrito.kicad_pcb that keep it in KiCad 10 format.

KiCad 9's pcbnew can read the board only through conv9.py and can't write KiCad 10, so the Rev A re-route
(D-10Dec.1) edits the file as text and checks each step on a KiCad 9 copy (refill, DRC, bridge_scan.py).
Pad and text angles in a .kicad_pcb are absolute, so rotating a footprint adds the same angle to each of them.
"""
import math
import re
import uuid

NS = uuid.UUID('3b0f1c8e-5a52-4d0e-9b6c-10dec2026a01')


def uid(tag):
    return str(uuid.uuid5(NS, tag))


class Board:
    def __init__(self, path):
        self.path = path
        self.s = open(path).read()

    def save(self):
        open(self.path, 'w').write(self.s)

    # footprints
    def fp_span(self, ref):
        i = self.s.find(f'(property "Reference" "{ref}"')
        if i < 0:
            raise KeyError(ref)
        j = self.s.rfind('\n\t(footprint ', 0, i)
        k = self.s.find('\n\t)', i) + 3
        return j, k

    def fp(self, ref):
        j, k = self.fp_span(ref)
        return self.s[j:k]

    def set_fp(self, ref, block):
        j, k = self.fp_span(ref)
        self.s = self.s[:j] + block + self.s[k:]

    def fp_at(self, ref):
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', self.fp(ref))
        return float(m.group(1)), float(m.group(2)), float(m.group(3) or 0)

    def move(self, ref, dx, dy):
        b = self.fp(ref)
        m = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)((?: [-\d.]+)?)\)', b)
        x, y = float(m.group(1)) + dx, float(m.group(2)) + dy
        b = b[:m.start()] + f'\n\t\t(at {x:.4f} {y:.4f}{m.group(3)})' + b[m.end():]
        self.set_fp(ref, b)

    def rotate(self, ref, deg):
        """Rotate a footprint about its origin; every absolute angle inside goes round with it."""
        b = self.fp(ref)
        head = re.search(r'\n\t\t\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', b)

        def turn(m):
            a = (float(m.group(3) or 0) + deg + 180) % 360 - 180
            return f'(at {m.group(1)} {m.group(2)} {0 if abs(a) < 1e-9 else a:g})'
        body = b[head.end():]
        body = re.sub(r'\(at ([-\d.]+) ([-\d.]+)(?: ([-\d.]+))?\)', turn, body)
        a0 = (float(head.group(3) or 0) + deg + 180) % 360 - 180
        b = b[:head.start()] + f'\n\t\t(at {head.group(1)} {head.group(2)} {a0:g})' + body
        self.set_fp(ref, b)

    def set_pad_net(self, ref, pad, net):
        b = self.fp(ref)
        i = b.find(f'(pad "{pad}" ')
        j = b.find('(net "', i)
        k = b.find('")', j) + 2
        b = b[:j] + f'(net "{net}")' + b[k:]
        self.set_fp(ref, b)

    def pad_xy(self, ref, pad):
        x0, y0, a = self.fp_at(ref)
        b = self.fp(ref)
        i = b.find(f'(pad "{pad}" ')
        m = re.search(r'\(at ([-\d.]+) ([-\d.]+)', b[i:])
        px, py = float(m.group(1)), float(m.group(2))
        t = math.radians(a)
        return (round(x0 + px * math.cos(t) + py * math.sin(t), 4),
                round(y0 - px * math.sin(t) + py * math.cos(t), 4))

    # tracks and vias
    def items(self, kind):
        out = []
        for m in re.finditer(r'\n\t\(%s\n.*?\n\t\)' % kind, self.s, re.S):
            b = m.group(0)
            d = {'span': (m.start(), m.end()), 'net': re.search(r'\(net "([^"]*)"\)', b).group(1),
                 'uuid': re.search(r'\(uuid "([^"]+)"\)', b).group(1)}
            if kind == 'segment':
                d['a'] = tuple(map(float, re.search(r'\(start ([-\d.]+) ([-\d.]+)\)', b).groups()))
                d['b'] = tuple(map(float, re.search(r'\(end ([-\d.]+) ([-\d.]+)\)', b).groups()))
                d['w'] = float(re.search(r'\(width ([\d.]+)\)', b).group(1))
                d['layer'] = re.search(r'\(layer "([^"]+)"\)', b).group(1)
            else:
                d['at'] = tuple(map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', b).groups()))
                d['size'] = float(re.search(r'\(size ([\d.]+)\)', b).group(1))
            out.append(d)
        return out

    def delete(self, uuids):
        uuids = set(uuids)
        n = 0
        for kind in ('segment', 'via'):
            for it in sorted(self.items(kind), key=lambda d: -d['span'][0]):
                if it['uuid'] in uuids:
                    a, b = it['span']
                    self.s = self.s[:a] + self.s[b:]
                    n += 1
        assert n == len(uuids), (n, len(uuids))

    def _insert(self, text):
        i = self.s.find('\n\t(segment')
        self.s = self.s[:i] + text + self.s[i:]

    def track(self, pts, width, layer, net, tag):
        t = ''
        for n, (a, b) in enumerate(zip(pts, pts[1:])):
            t += (f'\n\t(segment\n\t\t(start {a[0]:.4f} {a[1]:.4f})\n\t\t(end {b[0]:.4f} {b[1]:.4f})\n'
                  f'\t\t(width {width})\n\t\t(layer "{layer}")\n\t\t(net "{net}")\n\t\t(uuid "{uid(f"{tag}/{n}")}")\n\t)')
        self._insert(t)

    def via(self, xy, net, tag, size=0.6, drill=0.3, layers=('F.Cu', 'B.Cu')):
        self._insert(f'\n\t(via\n\t\t(at {xy[0]:.4f} {xy[1]:.4f})\n\t\t(size {size})\n\t\t(drill {drill})\n'
                     f'\t\t(layers "{layers[0]}" "{layers[1]}")\n\t\t(net "{net}")\n\t\t(uuid "{uid(tag)}")\n\t)')

    def near(self, xy, r=0.05, net=None):
        """Segments with an end, and vias, within r of xy."""
        out = []
        for d in self.items('segment'):
            if (net is None or d['net'] == net) and min(math.dist(d['a'], xy), math.dist(d['b'], xy)) < r:
                out.append(d)
        for d in self.items('via'):
            if (net is None or d['net'] == net) and math.dist(d['at'], xy) < r:
                out.append(d)
        return out

    def move_via(self, old, new, net):
        hit = [d for d in self.items('via') if d['net'] == net and math.dist(d['at'], old) < 0.002]
        assert len(hit) == 1, (net, old, len(hit))
        a, e = hit[0]['span']
        blk = re.sub(r'\(at [-\d.]+ [-\d.]+\)', f'(at {new[0]:.4f} {new[1]:.4f})', self.s[a:e], count=1)
        self.s = self.s[:a] + blk + self.s[e:]

    def set_width(self, uuid_, w):
        hit = [d for d in self.items('segment') if d['uuid'] == uuid_]
        assert len(hit) == 1
        a, e = hit[0]['span']
        blk = re.sub(r'\(width [\d.]+\)', f'(width {w})', self.s[a:e], count=1)
        self.s = self.s[:a] + blk + self.s[e:]
