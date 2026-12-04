"""band2s result -> final.py band file.  python3 mkband2.py RESULTS.json INDEX OUT.json"""
import sys, json
R = json.load(open(sys.argv[1]))[int(sys.argv[2])]
poses = {n: json.load(open(f'fl_{n}.json'))['best'][1] for n in R['place']}
json.dump(dict(poses=poses, place=R['place']), open(sys.argv[3], 'w'))
print(R['yb'], R['core_x'], R['order'])
