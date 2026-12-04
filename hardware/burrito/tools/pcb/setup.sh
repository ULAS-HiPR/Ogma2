#!/bin/bash
# setup.sh : make a clean clone ready to rerun these scripts.
#   pk_all2.kicad_pcb  the BASE every rip-up, tidy and check compares against: the placement-stage copper, which is
#                      the board at commit e8ee75b (its 898 tracks and vias match the scratch BASE exactly)
#   start.kicad_pcb    the board as committed, with the five nets finalize.sh renames back under their short names,
#                      the form every script here reads and writes
#   $RENDER/drc, $RENDER/adj  work folders the KiCad 9 chroot sees as /rend; fill.py and kadj.py run in there
# KiCad: kicad-cli and pcbnew 9.0.8 in a minimal Ubuntu 26.04 root at $KROOT (as tools/capture/README.md), with
# $RENDER bound at $KROOT/rend:  mount --bind "$RENDER" "$KROOT/rend"; mount -t proc proc "$KROOT/proc"; mount --bind /dev "$KROOT/dev"
set -e; cd "$(dirname "$0")"
RENDER=${RENDER:-/home/claude/render}; KROOT=${KROOT:-/home/claude/kroot}
git show e8ee75b:hardware/burrito/Burrito.kicad_pcb > pk_all2.kicad_pcb
sed -e 's|(net "/01-power/POWER_HOLD_RC")|(net "POWER_HOLD_RC")|g' \
    -e 's|(net "/02a-flight-support/TP_STROBE_PAD")|(net "TP_STROBE_PAD")|g' \
    -e 's|(net "/05-can/CAN_REF")|(net "CAN_REF")|g' \
    -e 's|(net "/05-can/CAN2_REF")|(net "CAN2_REF")|g' \
    -e 's|(net "/06a-arm-boundary/RECOVERY_ARM_FEED")|(net "RECOVERY_ARM_FEED")|g' ../../Burrito.kicad_pcb > start.kicad_pcb
mkdir -p "$RENDER/drc" "$RENDER/adj"; cp kicad/fill.py "$RENDER/drc/"; cp kicad/kadj.py "$RENDER/adj/"
echo "ready: pk_all2.kicad_pcb (BASE), start.kicad_pcb; KiCad chroot at $KROOT with $RENDER at /rend"
