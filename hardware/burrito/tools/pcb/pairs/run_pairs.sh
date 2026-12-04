#!/bin/bash
# run_pairs.sh IN OUT : the four pairs as coupled pairs (Seán, 4 Dec: "Route the 4 diff pairs as coupled pairs").
# IN is the board at 7e7a5d5 with the short net names (setup.sh's start.kicad_pcb then). Run from tools/pcb.
#   CAN2, CAN (bus 1): F.Cu pairs from D50x to J50x, + hops to In3 at the D50x end (the pins cross there)
#   USB_CONN: the connector tie and the In2 hop made non-parallel (he25.json); the ESD part sets the rest
#   USB_D: In3 from U401 to the resistors, F.Cu at both ends
set -e; IN=$1; OUT=$2; T=$(mktemp -d)
python3 pairroute.py pairs/can2.json $IN $T/c2.kicad_pcb | tail -1
python3 pairroute.py pairs/can1.json $T/c2.kicad_pcb $T/c1.kicad_pcb | tail -1
python3 handedit.py $T/c1.kicad_pcb $T/u1.kicad_pcb he25.json
python3 pairroute.py pairs/usb1.json $T/u1.kicad_pcb $T/u2.kicad_pcb | tail -1
python3 pairroute.py pairs/usb2.json $T/u2.kicad_pcb $T/u3.kicad_pcb | tail -1
python3 pairroute.py pairs/usb3.json $T/u3.kicad_pcb $OUT | tail -1
python3 dpcheck.py $OUT
