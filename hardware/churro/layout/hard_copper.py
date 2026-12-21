"""Churro routing, the copper in spec.py (run with KiCad 9's Python and pcbnew): stage 1 the hard copper, stage 2
the charger blocks' subcircuits.

    python3 hard_copper.py PLACED.kicad_pcb OUT.kicad_pcb [ENGINE]
    python3 hard_copper.py --fill OUT.kicad_pcb     (the fill step alone; the first form runs it)

Draws spec.CHARGER_COPPER once per charger block (block 1's copper moved by spec.BLOCK_SHIFT, its roles named for
the block's channel), spec.CHARGER_SUB on the blocks in spec.SUB_BLOCKS, then spec.CHANNEL_COPPER,
spec.BETWEEN_COPPER, spec.INPUT_COPPER, spec.TEST_COPPER, spec.PLANES and spec.RULE_AREAS, onto the placed board;
writes spec.STACKUP into the board's setup; fills every zone with KiCad's own filler under the project's rules (the .kicad_pro and .kicad_dru beside OUT) and
saves. What isn't in the spec isn't drawn. Prints what it drew and each zone's filled area, so a zone the
clearances cut off shows as zero.
"""
import importlib.util
import subprocess
import sys
from pathlib import Path

import pcbnew as K
from shapely.geometry import LineString

HERE = Path(__file__).resolve().parent
if sys.argv[1] == '--fill':             # the second step: fill OUT's zones under OUT's own project rules
    b = K.LoadBoard(sys.argv[2])
    K.ZONE_FILLER(b).Fill(b.Zones())
    zero = [z.GetZoneName() for z in b.Zones() if not z.GetIsRuleArea()
            and sum(z.GetFilledPolysList(l).Area() for l in z.GetLayerSet().Seq()) / 1e12 < 0.05]
    clr = K.ToMM(b.GetDesignSettings().m_NetSettings.GetDefaultNetclass().GetClearance())
    print(f'zones filled: {sum(1 for z in b.Zones() if not z.GetIsRuleArea())}; empty: {zero or "none"}; '
          f'Default clearance {clr} mm')
    K.SaveBoard(sys.argv[2], b)
    sys.exit(0)
SRC, OUT = sys.argv[1], sys.argv[2]
ENGINE = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE.parents[2] / 'tools' / 'layout'
sys.path.insert(0, str(ENGINE))
from engine.copper import add_track      # noqa: E402  (Burrito's track writer)

s = importlib.util.spec_from_file_location('spec', HERE / 'spec.py')
spec = importlib.util.module_from_spec(s)
s.loader.exec_module(spec)
MM = K.FromMM
OX, OY = spec.ORIGIN
LAYER = {'F.Cu': K.F_Cu, 'In1.Cu': K.In1_Cu, 'In2.Cu': K.In2_Cu, 'B.Cu': K.B_Cu}

b = K.LoadBoard(SRC)
assert not list(b.GetTracks()) and not list(b.Zones()), 'expects the placed board, with no copper yet'
NETS = {str(n): item for n, item in b.GetNetsByName().items()}


def net(name):
    assert name in NETS, f'no net {name!r}'
    return NETS[name]


def outline(z, poly):
    o = z.Outline()
    o.NewOutline()
    for x, y in poly:
        o.Append(MM(x + OX), MM(y + OY))


def zone(name, layer, prio, poly, tag):
    z = K.ZONE(b)
    z.SetLayer(LAYER[layer])
    z.SetNet(net(name))
    z.SetZoneName(tag)
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(0.1))
    z.SetMinThickness(MM(0.2))
    z.SetIslandRemovalMode(K.ISLAND_REMOVAL_MODE_ALWAYS)
    z.SetPadConnection(K.ZONE_CONNECTION_THT_THERMAL if layer == 'In1.Cu' else K.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(MM(0.3))
    z.SetThermalReliefSpokeWidth(MM(0.5))
    z.SetCornerSmoothingType(K.ZONE_SETTINGS.SMOOTHING_CHAMFER)
    z.SetCornerRadius(MM(0.2))
    outline(z, poly)
    b.Add(z)
    return z


def draw(items, shift=(0.0, 0.0), role=None, tag=''):
    dx, dy = shift
    mv = lambda p: (p[0] + dx, p[1] + dy)
    n = {'zones': 0, 'tracks': 0, 'vias': 0}
    for it in items:
        name = role(it.get('zone', it.get('net'))) if role else it.get('zone', it.get('net'))
        if 'zone' in it:
            zone(name, it['layer'], it['prio'], [mv(p) for p in it['poly']], f'{tag}{name} {it["layer"]}')
            n['zones'] += 1
        elif 'via' in it:
            v = K.PCB_VIA(b)
            x, y = mv(it['via'])
            v.SetPosition(K.VECTOR2I(MM(x + OX), MM(y + OY)))
            v.SetWidth(MM(it['d'])); v.SetDrill(MM(it['drill'])); v.SetViaType(K.VIATYPE_THROUGH)
            v.SetNet(net(name)); v.SetLocked(True)
            b.Add(v)
            n['vias'] += 1
        else:
            add_track(b, spec.ORIGIN, LineString([mv(p) for p in it['path']]), it['w'], net(name), LAYER[it['layer']])
            n['tracks'] += len(it['path']) - 1
    return n


for k, ch in spec.CHANNEL.items():
    r = draw(spec.CHARGER_COPPER, spec.BLOCK_SHIFT[k], lambda role: spec.ROLE_NET[role].format(ch=ch), f'U{k}01 ')
    print(f'charger block {k} ({ch}):', r)
for k in spec.SUB_BLOCKS:
    ch = spec.CHANNEL[k]
    r = draw(spec.CHARGER_SUB, spec.BLOCK_SHIFT[k], lambda role: spec.ROLE_NET[role].format(ch=ch), f'U{k}01 ')
    print(f'charger block {k} ({ch}) subcircuits:', r)
print('channels:', draw(spec.CHANNEL_COPPER))
print('between blocks:', draw(spec.BETWEEN_COPPER))
print('input:', draw(spec.INPUT_COPPER))
print('test points:', draw(spec.TEST_COPPER))
print('cold read fixes:', draw(spec.FIX_COPPER))
print('thermal vias:', draw(spec.THERMAL_VIAS))
print('planes:', draw(spec.PLANES, tag='plane '))
for ra in spec.RULE_AREAS:
    z = K.ZONE(b)
    z.SetIsRuleArea(True); z.SetZoneName(ra['name'])
    only = ra.get('tracks_only', False)          # a keep-out for tracks and pours alone lets vias and pads through
    z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(not only); z.SetDoNotAllowCopperPour(True)
    z.SetDoNotAllowPads(not only); z.SetDoNotAllowFootprints(False)
    ls = K.LSET()
    for l in (LAYER[n] for n in ra.get('layers', LAYER)):
        ls.AddLayer(l)
    z.SetLayerSet(ls)
    outline(z, ra['poly'])
    b.Add(z)
print('rule areas:', len(spec.RULE_AREAS))
for ref in spec.SOLID_PADS:
    for p in b.FindFootprintByReference(ref).Pads():
        if p.GetNetname() == 'GND':
            p.SetLocalZoneConnection(K.ZONE_CONNECTION_FULL)

K.SaveBoard(OUT, b)
# The stack-up (spec.STACKUP), written into the board's setup as KiCad 9 writes it; masks and silk keep KiCad's
# defaults. Finish ENIG, as Burrito's (D-9Dec.7), so the Gerber job file states it (review C2, 17 Dec).
_side = lambda s: [f'\t\t\t(layer "{s}.SilkS"\n\t\t\t\t(type "{"Top" if s == "F" else "Bottom"} Silk Screen")\n\t\t\t)',
                   f'\t\t\t(layer "{s}.Paste"\n\t\t\t\t(type "{"Top" if s == "F" else "Bottom"} Solder Paste")\n\t\t\t)',
                   f'\t\t\t(layer "{s}.Mask"\n\t\t\t\t(type "{"Top" if s == "F" else "Bottom"} Solder Mask")\n'
                   f'\t\t\t\t(thickness 0.01)\n\t\t\t)']
_mid = []
for name, kind, t, mat in spec.STACKUP:
    extra = f'\n\t\t\t\t(material "{mat}")\n\t\t\t\t(epsilon_r 4.5)\n\t\t\t\t(loss_tangent 0.02)' if mat else ''
    _mid.append(f'\t\t\t(layer "{name}"\n\t\t\t\t(type "{kind}")\n\t\t\t\t(thickness {t}){extra}\n\t\t\t)')
_stack = '\t\t(stackup\n' + '\n'.join(_side('F') + _mid + _side('B')[::-1]) + \
         '\n\t\t\t(copper_finish "ENIG")\n\t\t\t(dielectric_constraints no)\n\t\t)\n'
_txt = Path(OUT).read_text()
assert '(stackup' not in _txt and _txt.count('\n\t(setup\n') == 1
Path(OUT).write_text(_txt.replace('\n\t(setup\n', '\n\t(setup\n' + _stack, 1))
print('stack-up:', ', '.join(f'{n} {t}' for n, _, t, _m in spec.STACKUP))
# The fill runs in a fresh process: pcbnew keeps the first project it loaded for the whole process, so a fill here
# would use the placed board's old rules (found 15 Dec: every pour kept 0.2 mm, not the project's 0.1 mm).
r = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--fill', OUT], capture_output=True, text=True)
print(r.stdout.strip()) if r.returncode == 0 else sys.exit(r.stderr)
