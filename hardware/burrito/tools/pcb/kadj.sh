#!/bin/bash
# kadj.sh BOARD NAME : KiCad 9 copy of a scratch board, then KiCad's own direct connections -> ${RENDER:-/home/claude/render}/adj/NAME.json
python3 "$(dirname "$0")/kicad/conv9.py" "$1" "${RENDER:-/home/claude/render}/adj/$2.kicad_pcb" > /dev/null && chroot "${KROOT:-/home/claude/kroot}" python3 /rend/adj/kadj.py "/rend/adj/$2.kicad_pcb" "/rend/adj/$2.json" > /dev/null && echo "${RENDER:-/home/claude/render}/adj/$2.json"
