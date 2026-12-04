#!/bin/bash
# tidy.sh IN TAG : KiCad-checked tidy of a routed board -> TAG.t3.kicad_pcb
#   cleanup2 (spare copper out, both partitions kept) -> nearfix (near misses joined) -> trimfix (dangling ends cut back)
set -e; cd "$(dirname "$0")"; IN=$1; T=$2; A=${RENDER:-/home/claude/render}/adj
./kadj.sh "$IN" "$T.0" > /dev/null
python3 cleanup2.py "$IN" "$T.t1.kicad_pcb" pk_all2.kicad_pcb "$A/$T.0.json" | tail -1
./kadj.sh "$T.t1.kicad_pcb" "$T.1" > /dev/null
python3 nearfix.py "$T.t1.kicad_pcb" "$A/$T.1.json" "$T.t2.kicad_pcb" | tail -1
./kadj.sh "$T.t2.kicad_pcb" "$T.2" > /dev/null
python3 trimfix.py "$T.t2.kicad_pcb" "$A/$T.2.json" "$T.t3.kicad_pcb" | tail -1
./kadj.sh "$T.t3.kicad_pcb" "$T.3" > /dev/null
W=$(python3 kpart.py "$A/$T.2.json" "$A/$T.3.json" | sed -n 's/^worse: \[\(.*\)\]/\1/p' | tr -d "' ")
if [ -n "$W" ]; then python3 netrevert.py "$T.t3.kicad_pcb" "$T.t2.kicad_pcb" "$T.t3.kicad_pcb" "$W"; ./kadj.sh "$T.t3.kicad_pcb" "$T.3" > /dev/null; fi
echo "KiCad partition IN -> OUT:"; python3 kpart.py "$A/$T.0.json" "$A/$T.3.json"
python3 -c "
import json; d=json.load(open('$A/$T.3.json')); print('dangling tracks', sorted(v['net'] for v in d.values() if v.get('dangling')))"
python3 fcheck.py pk_all2.kicad_pcb "$T.t3.kicad_pcb" 2>&1 | grep -v joined | tail -1
python3 dupvia.py "$T.t3.kicad_pcb" | head -2
