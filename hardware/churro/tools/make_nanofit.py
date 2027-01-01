"""Molex Nano-Fit right-angle headers for J601 (105313-1104) and J604 (105313-1102): footprints and stand-in models.

Source: Molex drawing SD-105313-100 rev J1, "Header of Nano-Fit, S/R, R/A" (1053131104_sd.pdf), its numbers read as
text on 31 Dec 2026, not its pictures:
  - pins: holes D1.20 +/-0.05, 2.50 mm pitch, tails 3.20 mm;
  - two holes D1.60 +0.05/-0 for the solder clips (PS-105300-100 lists 105313 with solder clips), 7.18 mm in front of
    the pin row;
  - body 8.46 mm long, front face 10.38 mm from the pin row, latch 1.46 mm further out; 3.78 mm high, 6.64 with the
    latch, so the latch is on top; latch 5.20 mm wide; body width A 5.94 (2 circuits) and 10.94 (4);
  - the table's C: 3.14 (2 circuits) and 8.14 (4).
KiCad's own footprints for the family (Connector_Molex:Molex_Nano-Fit_105313-xx02 and -xx04, from the same drawing)
give the arrangement: pin 1 at the origin, the row along +y, the mating face toward +x, and the clip holes level with
the first and last pin, 2.50 and 7.50 mm apart. C reads as the spacing of those holes instead, 0.32 mm further out on
each side: on the vertical part's drawing (SD-105311-100 rev H1, seen 31 Dec 2026) C is the distance between the clip
holes. This drawing's own picture hasn't been seen, so each clip hole is a slot 0.32 mm longer than it is wide, which
takes the clip in either place.

Pin 1 is on the same side as on Burrito's J101 (105311-1102): seen from the mating face with the latch up, both
footprints number the same way, so a straight lead joins pin 1 to pin 1. SD-105311-100 shows circuit 1 on the right in
that view, and the same plug (105307) mates with both headers.

Pads: the pins' as KiCad's (2.2 x 1.7 mm); the clips' with a 0.3 mm ring and no net, as on J101.
Models: plain bodies to the drawing's outline, no wells or keys. Unverified; for room, not for fit.

Run: python3 hardware/churro/tools/make_nanofit.py            (the footprints; then save them once with pcbnew)
     python3 hardware/churro/tools/make_nanofit.py --models   (the models too; needs pip install cadquery-ocp)
"""
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / 'libraries'
P = 2.50                                      # pitch
REAR, FRONT, LATCH_TIP = 1.92, 10.38, 11.84   # from the pin row toward the mating face
SIDE = 1.72                                   # body beyond the first and last pin
BODY_H, TOP_H, STANDOFF = 3.78, 6.64, 0.30    # heights above the board
LATCH_W = 5.20
TAIL = 3.20
CLIP_X = 7.18
PIN_PAD, PIN_DRILL = (2.2, 1.7), 1.20
CLIP_DRILL, CLIP_RING, CLIP_PLAY = 1.65, 0.30, 0.32
SILK, CRT = 0.11, 0.50
PARTS = {'105313-1102': 2, '105313-1104': 4}
MODEL = 'Connector_Molex.3dshapes/Molex_Nano-Fit_105313-{n}_1x{k:02d}_P2.50mm_Horizontal.step'


def f(v):
    s = f'{v:.4f}'.rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def line(a, b, layer, w):
    return (f'  (fp_line\n    (start {f(a[0])} {f(a[1])})\n    (end {f(b[0])} {f(b[1])})\n'
            f'    (stroke\n      (width {w})\n      (type solid))\n    (layer "{layer}"))\n')


def loop(pts, layer, w):
    return ''.join(line(a, b, layer, w) for a, b in zip(pts, pts[1:] + pts[:1]))


def rect(x0, y0, x1, y1, layer, w):
    return loop([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, w)


def text(head, at, layer):
    return (f'  {head}\n    (at {f(at[0])} {f(at[1])} 0)\n    (layer "{layer}")\n    (effects\n      (font\n'
            '        (size 1 1)\n        (thickness 0.15))))\n')


def pad(num, shape, at, size, drill, extra=''):
    return (f'  (pad "{num}" thru_hole {shape}\n    (at {f(at[0])} {f(at[1])})\n    (size {f(size[0])} {f(size[1])})\n'
            f'    (drill {drill})\n    (layers "*.Cu" "*.Mask")\n    (remove_unused_layers no){extra})\n')


def clips(n):
    """The two clip slots: (centre y, hole width, hole length)."""
    b = (n - 1) * P
    return [(-CLIP_PLAY / 2, CLIP_DRILL, CLIP_DRILL + CLIP_PLAY), (b + CLIP_PLAY / 2, CLIP_DRILL, CLIP_DRILL + CLIP_PLAY)]


def footprint(name, n):
    b = (n - 1) * P
    y0, y1, mid = -SIDE, b + SIDE, b / 2
    out = [f'(footprint "{name}"\n  (version 20241229)\n  (generator "make_nanofit.py")\n  (layer "F.Cu")\n',
           f'  (descr "Molex Nano-Fit {name}: right-angle header, single row, {n} circuits, 2.50 mm, solder clips; numbers '
           'from Molex drawing SD-105313-100 rev J1, arrangement as KiCad\'s Molex_Nano-Fit_105313-xx footprints; the clip '
           'slots take either reading of the clip spacing (tools/make_nanofit.py)")\n',
           '  (tags "connector Molex Nano-Fit right angle clip 105313")\n',
           text('(property "Reference" "REF**"', (6.15, y0 - 1.2), 'F.SilkS'),
           text(f'(property "Value" "{name}"', (6.15, y1 + 1.2), 'F.Fab'),
           '  (attr through_hole)\n']
    out.append(rect(REAR, y0, FRONT, y1, 'F.Fab', 0.1))                                   # body
    out.append(rect(REAR, mid - LATCH_W / 2, LATCH_TIP, mid + LATCH_W / 2, 'F.Fab', 0.1))  # latch
    out.append(line((-0.3, -1.53), (0.3, -1.53), 'F.Fab', 0.1))                            # pin 1
    out.append(line((0.3, -1.53), (0, -1.11), 'F.Fab', 0.1))
    out.append(line((0, -1.11), (-0.3, -1.53), 'F.Fab', 0.1))
    out.append(rect(REAR - SILK, y0 - SILK, FRONT + SILK, y1 + SILK, 'F.SilkS', 0.12))
    half = PIN_PAD[1] / 2 + CRT
    out.append(loop([(FRONT + CRT, y0 - CRT), (FRONT + CRT, y1 + CRT), (REAR - CRT, y1 + CRT), (REAR - CRT, b + half),
                     (-PIN_PAD[0] / 2 - CRT, b + half), (-PIN_PAD[0] / 2 - CRT, -half), (REAR - CRT, -half),
                     (REAR - CRT, y0 - CRT)], 'F.CrtYd', 0.05))
    out.append(text('(fp_text user "${REFERENCE}"', (6.15, mid), 'F.Fab'))
    for k in range(n):
        shape = 'roundrect' if k == 0 else 'oval'
        out.append(pad(k + 1, shape, (0, k * P), PIN_PAD, f(PIN_DRILL),
                       '\n    (roundrect_rratio 0.147059)' if k == 0 else ''))
    for y, w, length in clips(n):
        out.append(pad('MP', 'oval', (CLIP_X, y), (w + 2 * CLIP_RING, length + 2 * CLIP_RING), f'oval {f(w)} {f(length)}'))
    out.append('  (embedded_fonts no)\n')
    out.append(f'  (model "${{KIPRJMOD}}/libraries/3d/{MODEL.format(n=name[-4:], k=n)}"\n    (offset\n      (xyz 0 0 0))\n'
               '    (scale\n      (xyz 1 1 1))\n    (rotate\n      (xyz 0 0 0))))\n')
    return ''.join(out)


def model(n, path):
    """Body, latch, tails and clips as plain solids; KiCad's model frame (y up, the board's top at z 0)."""
    from OCP.BRep import BRep_Builder
    from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
    from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
    from OCP.STEPControl import STEPControl_AsIs, STEPControl_Writer
    from OCP.TopoDS import TopoDS_Compound
    b = (n - 1) * P
    whole, bb = TopoDS_Compound(), BRep_Builder()
    bb.MakeCompound(whole)

    def box(x0, y0, z0, x1, y1, z1):
        bb.Add(whole, BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), gp_Pnt(x1, y1, z1)).Shape())
    box(REAR, -b - SIDE, STANDOFF, FRONT, SIDE, BODY_H)
    box(REAR, -b / 2 - LATCH_W / 2, BODY_H, LATCH_TIP, -b / 2 + LATCH_W / 2, TOP_H)
    axis = (STANDOFF + BODY_H) / 2
    for k in range(n):
        y, h = -k * P, 0.32                                          # 0.64 mm square wire, assumed
        box(-h, y - h, -TAIL, h, y + h, axis + h)
        box(h, y - h, axis - h, REAR, y + h, axis + h)
    for y, _w, _l in clips(n):
        bb.Add(whole, BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(CLIP_X, -y, -2.4), gp_Dir(0, 0, 1)), 0.6, 2.4 + STANDOFF).Shape())
    w = STEPControl_Writer()
    w.Transfer(whole, STEPControl_AsIs)
    path.parent.mkdir(parents=True, exist_ok=True)
    assert int(w.Write(str(path))) == 1


if __name__ == '__main__':
    for name, n in PARTS.items():
        (LIB / 'Ogma2.pretty' / f'{name}.kicad_mod').write_text(footprint(name, n))
        print('wrote', f'Ogma2.pretty/{name}.kicad_mod')
        if '--models' in sys.argv:
            out = LIB / '3d' / MODEL.format(n=name[-4:], k=n)
            model(n, out)
            print('wrote', out.relative_to(LIB))
