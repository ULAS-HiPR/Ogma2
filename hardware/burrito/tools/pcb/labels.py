"""Silk labels for the indicator LEDs, as pseudo-parts the island solver can place: a text box (1.0 mm text, 0.15 mm
line) with 0.15 mm all round, and a pull to its LED through a pinpoint pad on a net of its own."""
from shapely.geometry import Point, box
from isl import Part
TEXT = {'D9301': 'PWR', 'D9001': 'READY', 'D9101': 'NOT RDY', 'D9201': 'COMMS', 'D503': 'CAN1', 'D504': 'CAN2'}
H, TH, M = 1.0, 0.15, 0.15
def size(text): return len(text) * 0.92 * H + TH, H + TH
def add_labels(P):
    for led, text in TEXT.items():
        if led not in P: continue
        w, h = size(text); net = 'LBL_' + led
        q = Part(); q.fp = 'LABEL'; q.ref = net; q.value = text; q.sheet = 'silk'; q.span = None
        q.x = q.y = q.rot = 0.0; q.dnp = False
        q.pads = [dict(name='1', typ='smd', net=net, g=Point(0, 0).buffer(0.01, 4), drill=0)]
        q.crt = box(-w / 2 - M, -h / 2 - M, w / 2 + M, h / 2 + M)
        P[net] = q
        if not any(pd['net'] == net for pd in P[led].pads):
            P[led].pads.append(dict(name='L', typ='smd', net=net, g=Point(0, 0).buffer(0.01, 4), drill=0))
    # J102's pin names (0.8 mm text, right-justified, one line per pin), fixed inboard of its pins
    q = Part(); q.fp = 'LABEL'; q.ref = 'LBL_J102'; q.value = 'J102 pins'; q.sheet = 'silk'; q.span = None
    q.x = q.y = q.rot = 0.0; q.dnp = False; q.pads = []
    q.crt = box(-2.4 - M, -3.75 - M, M, 3.75 + M)
    P['LBL_J102'] = q
    return TEXT
J102_LABEL_POSE = (-3.0, 0.03, 0.0)          # in the external-port island's frame (J102 at its origin, turned -90)
