# Burrito CAD

`Burrito.step`: the board with every part's 3D model (D-7Dec.8), exported from the committed `Burrito.kicad_pcb`
with `kicad-cli pcb export step --subst-models` (KiCad 9.0.8, on a KiCad 9 copy of the board made by
`tools/pcb/kicad/conv9.py`). Board origin as KiCad's page origin; board-local mm are KiCad x − 103.75, y − 50.
Re-export whenever the board changes: from KiCad 10 on a Mac, File → Export → STEP, or the same `kicad-cli` line.

Exported 8 December 2026 after the D-8Dec.3 part swaps: same copper and placement as the 7 December export; U3403
is the BMP580 (same stand-in model) and C1403 the 11.5 mm AISHI can (the 8 × 10 model scaled to 11.5 mm in z).
The tallest parts are the vertical SMA jacks J4501 and J4601 (17.6 mm), then J101 (10.5 mm) and C1403.

The README's renders (`docs/assets/burrito-top.png`, `burrito-bottom.png`, 8 December 2026) came from the same KiCad 9
copy, zones refilled, with `kicad-cli pcb render --side top|bottom -w 1100 -h 2300 --zoom 0.92 --quality high`,
the floor shadow masked out and scaled to 700 px wide. From KiCad 10, the same line on `Burrito.kicad_pcb`.
