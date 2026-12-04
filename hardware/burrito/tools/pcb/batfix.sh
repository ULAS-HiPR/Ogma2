#!/bin/bash
# batfix.sh IN OUT : U101 pins 3/4 each escape to their own via (GATE above, DRV below), then route both
set -e; cd "$(dirname "$0")"
IN=$1; OUT=$2
timeout 1500 python3 rr.py "$IN" "$OUT.r.kicad_pcb" pk_all2.kicad_pcb bat --keep FIRE,PYRO_RAIL,RF50,FIRE_LOGIC --keep-nets TP_STROBE \
  --rip-nets BAT_BLOCK_DRV --rip-base BAT_BLOCK_DRV \
  --dog "BAT_BLOCK_GATE:U101.3:@24.1,119.325/24.0,119.2~0.15;BAT_BLOCK_DRV:U101.4:@24.95,119.72/24.0,119.72/23.85,119.85~0.15" \
  --prio "BAT_BLOCK_GATE,BAT_BLOCK_DRV" --chain --keepfail --detour 3 --maxexp 2000000 | grep -E "dogbone|ok|joined|FAIL|DET|failed"
python3 prune.py "$OUT.r.kicad_pcb" "$OUT.p.kicad_pcb" BAT_BLOCK_GATE,BAT_BLOCK_DRV
python3 fixloss.py "$IN" "$OUT.p.kicad_pcb" "$OUT" | tail -2
