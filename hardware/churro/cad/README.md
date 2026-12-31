# Churro CAD

`Churro.step`: the board with every fitted part's 3D model, exported 16 December 2026 from the committed
`Churro.kicad_pcb` (the cold read's fixes, 4abe2b2) with `kicad-cli pcb export step --subst-models --no-dnp
--user-origin 100x148mm` (KiCad 9.0.8), run in `hardware/churro` so the `${KIPRJMOD}/libraries/3d` models resolve.
C602, the DNP polymer footprint (D-16Dec.7), is left out.

`Churro-envelope.step`: a stand-in for the av-bay CAD (Rose, Alex, Jay), like Burrito's. The board outline and its
two M3 holes (D-15Dec.3), and only the seven parts that stand up kept as real shapes: the Micro-Fit headers J601,
J604, J602 and J603 on one long edge, J401 and the JST GH J605 on the other, and C401, the 6.3 × 7.7 mm
electrolytic can. Same command with `--component-filter "J401,J601,J602,J603,J604,J605,C401"`.

Both files share one frame: the origin is the board corner by H2, +X along the J401 and J605 edge towards J401, +Y
towards J601 to J604, +Z out of the parts side. The board is 60 mm in X by 48 mm in Y; the rail bands, X 0 to 4 and
56 to 60 mm, are bare (D-14Dec.1). The holes are Ø3.2 mm at (7.0, 5.4) for H2 and (53.0, 41.5) for H1; H1 takes no
washer (D-16Dec.2). KiCad's board body is the dielectric stack only, z 0 to 1.495 mm, and the parts sit at z 1.586;
the finished board is 1.6 mm nominal (JLC7628).

Heights, read back from the files with OpenCascade:

| What | Top (z, mm) | Above the parts face (mm) |
| --- | --- | --- |
| Micro-Fit headers J601 to J604, J401 | 10.42 | 8.83 |
| C401 | 9.29 | 7.70 |
| J605 | 5.83 | 4.25 |
| Tallest part left out (F401) | 4.28 | 2.69 |

Behind the board, the Micro-Fit pins and pegs reach z −1.53; nothing else is on the back. No part passes the
outline: the Micro-Fit mating faces sit 0.11 mm inside the long edges, J605's 0.63 mm. The plugs (Molex 430250400
and 430250200, JST GHR-06V-S) and their cables are in neither file; they mate from outside the long edges.

**Out of date since 31 December (D-31Dec.2):** J601 and J604 are Nano-Fits now, 6.64 mm high instead of 8.83, their latches
1.4 mm past the long edge. Q401 (D-19Dec.1) is missing too. Both files are exported again before the order.

Re-export whenever the board or a connector changes: the same lines from `hardware/churro`, or from KiCad 10 on a
Mac, File → Export → STEP with a user-defined origin of 100 × 148 mm.
