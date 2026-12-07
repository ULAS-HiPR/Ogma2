# Burrito CAD

`Burrito.step`: the board with every part's 3D model (D-7Dec.8), exported from the committed `Burrito.kicad_pcb`
with `kicad-cli pcb export step --subst-models` (KiCad 9.0.8, on a KiCad 9 copy of the board made by
`tools/pcb/kicad/conv9.py`). Board origin as KiCad's page origin; board-local mm are KiCad x − 103.75, y − 50.
Re-export whenever the board changes: from KiCad 10 on a Mac, File → Export → STEP, or the same `kicad-cli` line.

Exported 7 December 2026 from the board after the weird-trace pass and L4 stitching (`burrito-island-pack`).
