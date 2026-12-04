#!/bin/bash
# bands_render.sh BOARD TAG : one three-layer picture per band, new copper strong
cd "$(dirname "$0")"
B=$1; T=$2
python3 rview.py "$B" pk_all2.kicad_pcb "r_${T}_1_pyro.png"   0 0 60 18   "Pyro band (y 0-18)"
python3 rview.py "$B" pk_all2.kicad_pcb "r_${T}_2_flight.png" 0 16 60 44  "Flight band: U201, sensors, NOR (y 16-44)"
python3 rview.py "$B" pk_all2.kicad_pcb "r_${T}_3_comms.png"  0 42 60 66  "Comms band: U401, USB, GNSS, LoRa (y 42-66)"
python3 rview.py "$B" pk_all2.kicad_pcb "r_${T}_4_can.png"    0 64 60 92  "CAN, external port, LEDs (y 64-92)"
python3 rview.py "$B" pk_all2.kicad_pcb "r_${T}_5_power.png"  0 90 60 126.95 "Power band (y 90-127)"
ls -la r_${T}_*.png
