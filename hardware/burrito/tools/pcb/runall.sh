cd "$(dirname "$0")"
for p in "$@"; do timeout 900 python3 fire2.py ../../Burrito.kicad_pcb f_$p.kicad_pcb plan_$p.json > f_$p.log 2>&1; timeout 600 python3 fcheck.py ../../Burrito.kicad_pcb f_$p.kicad_pcb > f_$p.chk 2>&1; done
