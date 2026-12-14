# Burrito CAD

`Burrito.step`: the board with every part's 3D model (D-7Dec.8), exported from the committed `Burrito.kicad_pcb`
with `kicad-cli pcb export step --subst-models` (KiCad 9.0.8, on a KiCad 9 copy of the board made by
`tools/pcb/kicad/conv9.py`). Board origin as KiCad's page origin; board-local mm are KiCad x − 103.75, y − 50.
Re-export whenever the board changes: from KiCad 10 on a Mac, File → Export → STEP, or the same `kicad-cli` line.

Exported 8 December 2026 after the D-8Dec.3 part swaps: same copper and placement as the 7 December export; U3403
is the BMP580 (same stand-in model) and C1403 the 11.5 mm AISHI can (the 8 × 10 model scaled to 11.5 mm in z).
The tallest parts are the vertical SMA jacks J4501 and J4601 (17.6 mm), then J101 (10.5 mm) and C1403.

The README's renders (`docs/assets/burrito-top.png`, `burrito-bottom.png`, 9 December 2026: the through-hole Gecko
footprints and the pin-1 marks) came from a KiCad 9 copy, zones refilled (`tools/pcb/kicad/fill.py`), with
`kicad-cli pcb render --side top|bottom -w 1100 -h 2300 --zoom 0.92 --quality high`, every pixel that isn't fully
opaque (the floor shadow) made transparent, cropped to the board and scaled to 700 px wide. The copper view
(`docs/assets/burrito-kicad.jpg`) is `kicad-cli pcb export svg --mode-single` of B.Cu, In4–In1, F.Cu, F.Silkscreen
and Edge.Cuts on the unfilled copy, page size the board, rasterised on KiCad's background (#001023) and cropped to
the board, 700 × 1481 px like the renders. The full-resolution copies the README links to
(`docs/assets/burrito-top-full.png`, `burrito-bottom-full.png`, `burrito-copper-full.png`, about 64 px/mm) are the
same with `-w 4400 -h 9200` for the renders and the plot rasterised 4272 px wide, cropped to the board, not scaled.
From KiCad 10, the same lines on `Burrito.kicad_pcb`. `Burrito.step` above is still the 8 December export.

`Burrito-envelope.step` (14 December 2026): a stand-in for the av-bay CAD (Rose, Alex, Jay). The board outline and
its six M3 holes, and only the ten parts that stick out kept as real shapes: J101, J102, J103, J501, J502, J4401,
J4501, J4601, J6101 and J6601. Exported from the 10 December board with `kicad-cli pcb export step --subst-models
--no-dnp --component-filter "<those ten>" --user-origin 103.75x176.95mm` (KiCad 9.0.8), so the origin is the board
corner at J101's end, +Y towards J6601 and +Z out of the parts side. Each Gecko (J501, J502) then gets an
approximate M2 × 5 mm stud and a 4 mm nut on the back, drawn with OpenCascade, since its model is the SMT variant's
and has no studs. Behind the board: pins to 2.4 mm, studs and nuts to 3.45 mm. In front, the parts left out reach
11.5 mm (C1403's can); the SMA tops are at 17.7 mm before the cable. Re-export when the board or a connector changes.
