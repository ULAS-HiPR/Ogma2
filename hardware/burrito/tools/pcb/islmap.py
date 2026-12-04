"""Current island membership of every band (test points under their new numbers)."""
import json
TPM = json.load(open('tp_map.json'))['map']
def ren(r): return TPM.get(r, r) if r.startswith('TP') else r
def islands(files=('band2_final.json', 'band3_final.json', 'band4_final.json', 'band5_s13.json')):
    out = {}
    for f in files:
        d = json.load(open(f))
        for n, refs in d['poses'].items(): out[n] = [ren(r) for r in refs]
    return out
