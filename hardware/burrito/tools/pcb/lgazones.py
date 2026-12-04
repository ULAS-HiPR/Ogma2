"""Rule areas on F.Cu for the six LGA sensors (layout brief 3a, ST TN0018): no track, via or pour between the pad rows,
and no pour over the package and its pads (GND reaches the pads by trace).  python3 lgazones.py IN OUT"""
import sys, uuid; sys.path.insert(0, '.')
from shapely.geometry import box
from shapely.ops import unary_union
from isl import load, pads_at, OX, OY
IN, OUT = sys.argv[1:3]; s, P = load(IN)
def zone(name, poly, tracks, vias):
    pts = ' '.join(f'(xy {x + OX:.4f} {y + OY:.4f})' for x, y in list(poly.exterior.coords)[:-1])
    return f'''
	(zone
		(layer "F.Cu")
		(uuid "{uuid.uuid4()}")
		(name "{name}")
		(hatch edge 0.5)
		(connect_pads
			(clearance 0)
		)
		(min_thickness 0.25)
		(keepout
			(tracks {tracks})
			(vias {vias})
			(pads allowed)
			(copperpour not_allowed)
			(footprints allowed)
		)
		(placement
			(enabled no)
			(sheetname "")
		)
		(fill
			(thermal_gap 0.5)
			(thermal_bridge_width 0.5)
		)
		(polygon
			(pts
				{pts}
			)
		)
	)'''
add = ''
for r in ('U3104', 'U3204', 'U3304', 'U3403', 'U3503', 'U3701'):
    p = P[r]; ps = pads_at(p, p.x, p.y, p.rot); cx, cy = unary_union([d['g'] for d in ps]).centroid.coords[0]
    hb = [d['g'].bounds for d in ps if (d['g'].bounds[2] - d['g'].bounds[0]) > (d['g'].bounds[3] - d['g'].bounds[1]) + 1e-3]
    vb = [d['g'].bounds for d in ps if (d['g'].bounds[3] - d['g'].bounds[1]) > (d['g'].bounds[2] - d['g'].bounds[0]) + 1e-3]
    if r == 'U3503':   # two columns of big pads: the strip between them
        L = max(b[2] for b in [d['g'].bounds for d in ps] if b[0] < cx); R = min(b[0] for b in [d['g'].bounds for d in ps] if b[0] > cx)
        T = min(d['g'].bounds[1] for d in ps); Bm = max(d['g'].bounds[3] for d in ps)
    else:
        L = max(b[2] for b in hb if b[2] < cx); R = min(b[0] for b in hb if b[0] > cx)
        T = max(b[3] for b in vb if b[3] < cy); Bm = min(b[1] for b in vb if b[1] > cy)
    inner = box(L, T, R, Bm)
    outer = box(*unary_union([d['g'] for d in ps]).bounds).buffer(0.25, join_style=2)
    add += zone(f'{r} LGA keep-out (TN0018)', inner, 'not_allowed', 'not_allowed')
    add += zone(f'{r} no pour: GND by trace (TN0018)', outer, 'allowed', 'allowed')
    print(r, 'inner', [round(v, 2) for v in inner.bounds], 'no pour', [round(v, 2) for v in outer.bounds])
k = s.rstrip().rfind(')'); open(OUT, 'w').write(s[:k] + add + '\n' + s[k:])
