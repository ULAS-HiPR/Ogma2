#!/bin/bash
# rback.sh BOARD9 OUT.png [width]: the back as seen from below: B.Silk over the exposed copper and the outline
B=$1; O=$2; Wd=${3:-1000}; n=$(basename $B .kicad_pcb)
kc pcb export svg --layers "B.Silkscreen,B.Mask,Edge.Cuts" --mirror --page-size-mode 2 --exclude-drawing-sheet --mode-single -o /rend/art/$n.back.svg /rend/art/$n.kicad_pcb >/dev/null 2>&1
rsvg-convert -w $Wd -b white /home/claude/render/art/$n.back.svg -o $O
