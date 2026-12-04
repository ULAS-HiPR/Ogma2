"""Rename Croi2 to Burrito: hardware/croi2 -> hardware/burrito, Croi2.* -> Burrito.*, the KiCad project name in the
sheets, and every path, file name and code name that points at them. History (project-log.md, docs/archive, the
board's history folder) and generated outputs keep their text."""
import subprocess, re, pathlib, json
R = pathlib.Path('.')
def git(*a): return subprocess.run(['git', *a], check=True, capture_output=True, text=True).stdout
git('mv', 'hardware/croi2', 'hardware/burrito')
for f in git('ls-files', 'hardware/burrito').split():
    p = pathlib.Path(f)
    if 'history/' in f: continue
    if p.name.startswith('Croi2.') or p.name.startswith('Croi2-'):
        git('mv', f, str(p.with_name(p.name.replace('Croi2', 'Burrito', 1))))
SKIP = re.compile(r'^(project-log\.md|docs/archive/|hardware/burrito/history/|hardware/burrito/output/.*\.(xml|json)$|hardware/burrito/temp-freerouting\.dsn$)')
changed = {}
for f in git('ls-files').split():
    if SKIP.search(f): continue
    p = R / f
    try: t = p.read_text()
    except Exception: continue
    if 'croi2' not in t.lower(): continue
    o = t
    if f.endswith(('.py', '.kicad_pro', '.kicad_prl', '.kicad_dru')):
        t = t.replace('Croi2', 'Burrito').replace('croi2', 'burrito')
    elif f.endswith('.kicad_sch'):
        t = t.replace('(project "Croi2"', '(project "Burrito"').replace('(title "Croi2', '(title "Burrito')
    else:                                                   # prose: paths and file names only
        t = t.replace('hardware/croi2', 'hardware/burrito')
        t = re.sub(r'(?<![\w-])croi2/', 'burrito/', t)
        t = re.sub(r'Croi2(\.kicad_\w+|-readable\.pdf|-schematic-review\.pdf)', r'Burrito\1', t)
    if t != o: p.write_text(t); changed[f] = sum(1 for a, b in zip(o.splitlines(), t.splitlines()) if a != b)
print(len(changed), 'files edited'); print(json.dumps(changed)[:1500])
