#!/bin/bash
# finalize.sh IN OUT : neck wide tracks at small pads, rename short base nets to the pads' hierarchical names, then check
set -e; cd "$(dirname "$0")"
IN=$1; OUT=$2
python3 necks.py "$IN" "$OUT.n.kicad_pcb"
sed -e 's|(net "POWER_HOLD_RC")|(net "/01-power/POWER_HOLD_RC")|g' \
    -e 's|(net "TP_STROBE_PAD")|(net "/02a-flight-support/TP_STROBE_PAD")|g' \
    -e 's|(net "CAN_REF")|(net "/05-can/CAN_REF")|g' \
    -e 's|(net "CAN2_REF")|(net "/05-can/CAN2_REF")|g' \
    -e 's|(net "RECOVERY_ARM_FEED")|(net "/06a-arm-boundary/RECOVERY_ARM_FEED")|g' "$OUT.n.kicad_pcb" > "$OUT"
python3 fcheck.py pk_all2.kicad_pcb "$OUT" 2>/dev/null | head -3 || true
python3 openlist.py "$OUT"
python3 junctions.py "$OUT" 8 | head -3
