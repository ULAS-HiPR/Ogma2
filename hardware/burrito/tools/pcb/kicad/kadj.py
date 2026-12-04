"""Inside the KiCad 9 chroot: KiCad's own direct connections for every track, via and pad.  python3 kadj.py BOARD OUT.json"""
import pcbnew, sys, json
b = pcbnew.LoadBoard(sys.argv[1]); b.BuildConnectivity(); c = b.GetConnectivity()
def pid(p): return f'{p.GetParentFootprint().GetReference()}.{p.GetNumber()}'
out = {}
for t in b.GetTracks():
    u = t.m_Uuid.AsString()
    nb = [x.m_Uuid.AsString() for x in c.GetConnectedTracks(t)] + [pid(p) for p in c.GetConnectedPads(t)]
    d = dict(net=t.GetNetname(), kind='via' if t.Type() == pcbnew.PCB_VIA_T else 'seg', nb=nb)
    if d['kind'] == 'seg':
        try: d['dangling'] = bool(c.TestTrackEndpointDangling(t, False))
        except Exception as e: d['dangling'] = None
    out[u] = d
for fp in b.GetFootprints():
    for p in fp.Pads():
        if not p.GetNetname(): continue
        out[pid(p)] = dict(net=p.GetNetname(), kind='pad', nb=[x.m_Uuid.AsString() for x in c.GetConnectedTracks(p)])
json.dump(out, open(sys.argv[2], 'w'))
print(len(out), 'items')
