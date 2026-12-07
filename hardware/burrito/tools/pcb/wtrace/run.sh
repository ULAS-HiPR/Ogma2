#!/bin/bash
# run.sh START OUT : the 7 Dec weird-trace pass (W1-W16) then L4 GND stitching, from the committed board's start form.
# START is start.kicad_pcb as setup.sh makes it from the board at b41f1fd plus the Mac's KiCad 10 resave; BASEFILL is
# a board whose zones carry fills (L4's GND fill and the outer power pours: the stitcher keeps out of other nets' pours).
set -e; cd "$(dirname "$0")"; S=$(realpath "$1"); O=$(realpath -m "$2"); D=$(mktemp -d); BASEFILL=$(realpath "${3:-$1}")
python3 fix1.py "$S" "$D/s1.kicad_pcb" "$D/c1.json"
python3 fix2.py "$D/s1.kicad_pcb" "$D/s2.kicad_pcb" "$D/c2.json"
(cd .. && python3 weird.py "$D/s2.kicad_pcb" "$D/h2.json" > /dev/null)
python3 tidy.py "$D/s2.kicad_pcb" "$D/s3.kicad_pcb" "$D/h2.json" "USB_CONN_D+,USB_CONN_D-,USB_D+,USB_D-,CAN+,CAN-,CAN2+,CAN2-"
python3 fix3.py "$D/s3.kicad_pcb" "$D/s4.kicad_pcb" "$D/c3.json"
python3 stitch.py "$D/s4.kicad_pcb" "$O" "$BASEFILL" 4.5
(cd .. && python3 weird.py "$O" "$D/h5.json" && python3 dpcheck.py "$O" | tail -1 && python3 conncmp.py "$S" "$O" | tail -2)
