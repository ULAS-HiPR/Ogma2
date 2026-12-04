"""band3_sN.json result -> final.py's band file.  python3 mkband3.py band3_s1.json INDEX OUT.json"""
import sys, json
R = json.load(open(sys.argv[1]))[int(sys.argv[2])]
poses = {}
for n in R['place']:
    d = json.load(open(f'cm_{n}.json'))
    if n == 'radio': poses[n] = d['variants'][R['radio']][1]
    elif n == 'gnss': poses[n] = d['variants'][R['gnss']][1]
    else: poses[n] = d['best'][1]
json.dump(dict(poses=poses, place=R['place']), open(sys.argv[3], 'w'))
print(R['radio'], R['gnss'], round(R['depth'], 2), round(R['mean'], 2))
