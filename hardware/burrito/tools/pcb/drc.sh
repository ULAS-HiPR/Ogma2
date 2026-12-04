#!/bin/bash
# drc.sh BOARD TAG : finalize (necks + hierarchical names) -> KiCad 9 copy -> fill zones -> kicad-cli DRC -> summary
set -e; cd "$(dirname "$0")"; command -v kc > /dev/null || kc() { chroot "${KROOT:-/home/claude/kroot}" env HOME=/root kicad-cli "$@"; }; B=$1; T=$2; D=${RENDER:-/home/claude/render}/drc
bash finalize.sh "$B" "$D/$T.final.kicad_pcb" > "$D/$T.final.log" 2>&1 || true
python3 kicad/conv9.py "$D/$T.final.kicad_pcb" "$D/${T}0.kicad_pcb" > /dev/null
for e in pro dru; do cp "../../Burrito.kicad_$e" "$D/${T}0.kicad_$e"; done; [ -n "$DRU" ] && cp "$DRU" "$D/${T}0.kicad_dru"
chroot "${KROOT:-/home/claude/kroot}" python3 /rend/drc/fill.py "/rend/drc/${T}0.kicad_pcb" "/rend/drc/$T.kicad_pcb" > /dev/null
cp ../../Burrito.kicad_pro "$D/$T.kicad_pro"; cp "${DRU:-../../Burrito.kicad_dru}" "$D/$T.kicad_dru"
kc pcb drc --format json --severity-all -o "/rend/drc/$T.json" "/rend/drc/$T.kicad_pcb" > /dev/null 2>&1 || true
python3 kicad/drcsum.py "$D/$T.json" "${3:-}"
