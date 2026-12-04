"""Draw a band3 result: island courtyards, via sites, RF segments.  python3 b3prev.py RESULTS.json INDEX OUT.png"""
import sys, json
sys.path.insert(0, '.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
import band3 as B
R = json.load(open(sys.argv[1]))[int(sys.argv[2])]
fig, ax = plt.subplots(figsize=(10, 6))
cols = {'radio': '#c33', 'gnss': '#36c', 'usb': '#393', 'mcu': '#963', 'reset': '#939', 'uart': '#399', 'rreq': '#666'}
for n, (rr, X, Y) in R['place'].items():
    poses = json.load(open(f'cm_{n}.json'))
    pz = poses['variants'][R[n]][1] if n in ('radio', 'gnss') else poses['best'][1]
    I = B.mk(n, pz)
    for which, a in (('crt', 0.35), ('alw', 0.12)):
        g = I.at(rr, X, Y, which)
        if g is None: continue
        for gg in ([g] if g.geom_type == 'Polygon' else g.geoms):
            ax.add_patch(MP(list(gg.exterior.coords), closed=True, fc=cols[n], alpha=a, ec=cols[n], lw=0.5))
    b = I.at(rr, X, Y, 'crt').bounds; ax.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, n, ha='center', fontsize=8)
    for m, (x, y) in I.pads_at(rr, X, Y):
        if m in B.RFN: ax.plot(x, y, 'r*', ms=6)
        if m in B.USBN: ax.plot(x, y, 'g^', ms=4)
        if m in B.XTAL: ax.plot(x, y, 'ks', ms=3)
ax.add_patch(MP([(0, B.TOP), (60, B.TOP), (60, B.TOP + R['depth']), (0, B.TOP + R['depth'])], closed=True, fill=False, ec='k'))
ax.set_xlim(-1, 61); ax.set_ylim(B.BOT, B.TOP - 1); ax.set_aspect('equal'); ax.grid(lw=0.2)
ax.set_title(f"radio {R['radio']} gnss {R['gnss']} depth {R['depth']:.2f} mean {R['mean']:.2f}", fontsize=9)
fig.savefig(sys.argv[3], dpi=130, bbox_inches='tight')
