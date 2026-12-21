#!/bin/sh
# Burrito's fab set in one command, with KiCad 10's own command line (21 Dec 2026). KiCad closed, from hardware/burrito:
#     sh tools/export_fab.sh
# Refills every zone and saves the board, runs DRC, and stops there if there is one error or one unconnected item.
# Differences between schematic and board are listed but don't stop it. Then writes output/fab-<today>: Gerbers and
# drills (zipped, as JLC takes them), the position file, DRC, and JLC's BOM, CPL and hand-fit list.
# KCLI and OUT can be set from outside.
set -e
KCLI=${KCLI:-/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli}
OUT=${OUT:-output/fab-$(date +%F)}
case "$("$KCLI" version)" in 10.*) REFILL="--refill-zones --save-board" ;; *) [ -n "$REFILL" ] || { echo "needs KiCad 10"; exit 1; } ;; esac
[ "$REFILL" = none ] && REFILL=
rm -rf "$OUT/g"; mkdir -p "$OUT/g"
"$KCLI" pcb drc $REFILL --severity-all --schematic-parity --format json -o "$OUT/drc.json" Burrito.kicad_pcb
python3 - "$OUT/drc.json" <<'PY'
import collections, json, sys
d = json.load(open(sys.argv[1]))
par = d.get('schematic_parity', [])
n = collections.Counter((v['severity'], v['type']) for v in d['violations'] + par)
print('DRC:', '; '.join('%d %s %s' % (c, s, t) for (s, t), c in sorted(n.items())) or 'nothing', '| unconnected', len(d['unconnected_items']))
show = lambda tag, vs: [print('  ' + tag, v['description'], '|', ' || '.join(i['description'] for i in v['items'])) for v in vs[:12]]
bad = [v for v in d['violations'] if v['severity'] == 'error']
show('ERROR', bad)
show('PARITY, look before ordering:', par)
sys.exit('stopped: fix these first, nothing exported' if bad or d['unconnected_items'] else 0)
PY
"$KCLI" pcb export gerbers --layers F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts \
    -o "$OUT/g/" Burrito.kicad_pcb > /dev/null
"$KCLI" pcb export drill --format excellon --excellon-separate-th -o "$OUT/g/" Burrito.kicad_pcb > /dev/null
"$KCLI" pcb export pos --side front --format csv --units mm -o "$OUT/Burrito-pos.csv" Burrito.kicad_pcb > /dev/null
rm -f "$OUT/Burrito-R1.0-gerbers.zip"
(cd "$OUT/g" && zip -q ../Burrito-R1.0-gerbers.zip ./*)
rm -rf "$OUT/g"
python3 tools/jlc/jlc_files.py "$OUT"
echo "fab set in $OUT"
