"""Plant one violation per custom rule of spec.DRU on a copy of Burrito's board and read KiCad's DRC (stage C step 2,
the handoff: "Plant one violation per custom rule and see DRC report it").

    python3 tools/layout/rules_check.py [SCRATCH_DIR]

Each test adds copper to a fresh copy of hardware/burrito/Burrito.kicad_pcb, with the project's rules, and passes when
DRC's errors name the rule expected (or, for a test expecting none, when there are none). Board-local mm.
"""
import json, shutil, subprocess, os, sys
from pathlib import Path
import pcbnew as K
SRC = str(Path(__file__).resolve().parents[2] / 'hardware' / 'burrito' / 'Burrito')
OX, OY = 100.0, 50.0
V = lambda x, y: K.VECTOR2I(K.FromMM(OX + x), K.FromMM(OY + y))
def track(b, net, layer, a, c, w=0.15):
    t = K.PCB_TRACK(b); t.SetStart(V(*a)); t.SetEnd(V(*c)); t.SetWidth(K.FromMM(w)); t.SetLayer(layer); t.SetNet(b.FindNet(net)); b.Add(t)
def via(b, net, x, y):
    v = K.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetWidth(K.FromMM(0.6)); v.SetDrill(K.FromMM(0.3)); v.SetNet(b.FindNet(net)); b.Add(v)
tests = [
 ('track on L2', lambda b: track(b, 'NOR_EN', K.In1_Cu, (20, 100), (24, 100)), "L2 is an unbroken GND plane"),
 ('track on L4', lambda b: track(b, 'NOR_EN', K.In3_Cu, (20, 100), (24, 100)), "L4 is an unbroken GND plane"),
 ('fire logic 0.3 mm from another net on L3, outside U201', lambda b: (track(b, 'PYRO1_FIRE', K.In2_Cu, (20, 100), (24, 100)), track(b, 'NOR_EN', K.In2_Cu, (20, 100.45), (24, 100.45))), "Fire copper keeps 0.5 mm"),
 ('fire logic 0.25 mm from another net under U201', lambda b: (track(b, 'PYRO1_FIRE', K.F_Cu, (42, 52), (42, 56)), track(b, 'NOR_EN', K.F_Cu, (42.4, 52), (42.4, 56))), None),
 ('fire logic 0.15 mm from another net under U201', lambda b: (track(b, 'PYRO1_FIRE', K.F_Cu, (42, 52), (42, 56)), track(b, 'NOR_EN', K.F_Cu, (42.3, 52), (42.3, 56))), "Fire logic keeps 0.2 mm inside"),
 # under U201 and across its bottom edge (y 63.74), clear of the fire logic drawn on L3 since 23 Nov and of GNSS_TX's
 # drawn runs (24 Nov: a planted track touching one took its net, and DRC saw nothing)
 ('fire logic crossing the courtyard edge, 0.25 mm from another net', lambda b: (track(b, 'PYRO1_FIRE', K.In2_Cu, (46, 60), (46, 66)), track(b, 'NOR_EN', K.In2_Cu, (46.4, 60), (46.4, 66))), "Fire copper keeps 0.5 mm"),
 ('RF via', lambda b: via(b, 'GNSS_RF', 20, 120), 'RF lines take no via'),
 # D-24Nov.8: other nets keep 1 mm from the RF lines, ground apart; beside the LoRa line's run below D4601 (x 12.9), clear
 # of the fence via at y 10.4 (a track touching a via is saved on the via's net)
 ('a signal 0.5 mm from the LoRa line', lambda b: track(b, 'NOR_EN', K.F_Cu, (13.646, 9.3), (13.646, 9.9)), "RF lines keep 1 mm"),
 ('ground 0.5 mm from the LoRa line', lambda b: track(b, 'GND', K.F_Cu, (13.646, 9.3), (13.646, 9.9)), None),
 # D-23Nov.13: U6304's escape area is its courtyard (outline at x 29.755) and 0.2 mm; fire logic keeps 0.2 mm inside it
 ('fire logic 0.25 mm from another net on L3, 0.1 mm past U6304\'s courtyard (inside its margin)', lambda b: (track(b, 'PYRO1_FIRE', K.In2_Cu, (29.65, 22), (29.65, 24)), track(b, 'NOR_EN', K.In2_Cu, (30.05, 22), (30.05, 24))), None),
 ('fire logic 0.25 mm from another net on L3, 0.3 mm past U6304\'s courtyard (past its margin)', lambda b: (track(b, 'PYRO1_FIRE', K.In2_Cu, (29.4, 22), (29.4, 24)), track(b, 'NOR_EN', K.In2_Cu, (29.8, 22), (29.8, 24))), "Fire copper keeps 0.5 mm"),
]
res = {}
d = sys.argv[1] if len(sys.argv) > 1 else '/tmp/rules-check'
for name, fn, expect in tests:
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for ext in ('kicad_pro', 'kicad_dru'):
        shutil.copy(f'{SRC}.{ext}', f'{d}/t.{ext}')
    b = K.LoadBoard(f'{SRC}.kicad_pcb'); fn(b); K.SaveBoard(f'{d}/t.kicad_pcb', b)
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-error', '-o', f'{d}/t.json', f'{d}/t.kicad_pcb'], capture_output=True)
    v = json.load(open(f'{d}/t.json'))['violations']
    descs = sorted({x['description'][:120] for x in v if 'library' not in x['description']})
    ok = (not descs) if expect is None else any(expect in x for x in descs)
    res[name] = {'expected': expect or 'no error', 'errors': descs, 'pass': ok}
print(json.dumps(res, indent=1))
sys.exit(0 if all(r['pass'] for r in res.values()) else 1)
