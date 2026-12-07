#!/bin/bash
# run3c.sh START OUT : D-7Dec.9, the T joins in (e)'s scope moved onto their pads, from the board at bed12f0.
set -e; cd "$(dirname "$0")"; S=$(realpath "$1"); O=$(realpath -m "$2"); D=$(mktemp -d)
python3 gstub.py "$S" "$D/g.kicad_pcb"
python3 tees.py "$D/g.kicad_pcb" "$D/t0.json"
python3 tfix.py "$D/g.kicad_pcb" "$D/t1.kicad_pcb" "$D/t0.json"
python3 tfix2.py "$D/t1.kicad_pcb" "$D/t2.kicad_pcb"
python3 nofill.py "$D/t2.kicad_pcb" "$O"
python3 tees.py "$O" "$D/t3.json" | tail -1
(cd .. && python3 weird.py "$O" "$D/h.json" | tail -1 && python3 dpcheck.py "$O" | tail -1 && python3 conncmp.py "$S" "$O" | tail -2)
