#!/bin/bash
# tdkfix.sh IN OUT : open a lane under U3204 pin 13 (R3205 -0.35, R3208 +0.35), escape TDK_SCK_DAMP to a via below, reroute what moved
set -e; cd "$(dirname "$0")"
IN=$1; OUT=$2
python3 nudge.py "$IN" "$OUT.n.kicad_pcb" R3205:-0.35,0 R3208:0.35,0
timeout 1500 python3 rr.py "$OUT.n.kicad_pcb" "$OUT.r.kicad_pcb" pk_all2.kicad_pcb tdk --keep FIRE,PYRO_RAIL,RF50,FIRE_LOGIC --keep-nets TP_STROBE \
  --cut "ST_SCK@14.6,23.2,16.0,24.3" --dog "TDK_SCK_DAMP:U3204.13:@15.31,23.6~0.15" \
  --prio "TDK_SCK_DAMP,TDK_MOSI_DAMP,TDK_MOSI,TDK_NCS,ST_SCK" --more "TDK_MOSI_DAMP,TDK_MOSI,TDK_NCS" --chain --keepfail --planes --detour 3 --maxexp 1500000 | grep -E "dogbone|ok|joined|FAIL|DET|failed|plane"
python3 prune.py "$OUT.r.kicad_pcb" "$OUT.p.kicad_pcb" TDK_SCK_DAMP,TDK_MOSI_DAMP,TDK_MOSI,TDK_NCS,ST_SCK
python3 fixloss.py "$IN" "$OUT.p.kicad_pcb" "$OUT" | tail -2
