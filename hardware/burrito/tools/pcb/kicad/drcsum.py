"""Summarise a kicad-cli DRC json: counts by type, details for the ones that matter.  python3 drcsum.py REPORT.json [type,type]"""
import json, sys, collections
d = json.load(open(sys.argv[1])); show = sys.argv[2].split(',') if len(sys.argv) > 2 else []
c = collections.Counter(v['type'] for v in d['violations'])
print(dict(c.most_common()), '| unconnected', len(d['unconnected_items']))
for v in d['violations']:
    if v['type'] in show:
        print(' ', v['type'], '|', v['description'][:90], '|', ' / '.join(f"{it['description'][:70]} @({it['pos']['x']:.2f},{it['pos']['y']:.2f})" for it in v['items']))
if 'unconnected' in show:
    for v in d['unconnected_items']:
        print('  UNC |', ' / '.join(f"{it['description'][:70]} @({it['pos']['x']:.2f},{it['pos']['y']:.2f})" for it in v['items']))
