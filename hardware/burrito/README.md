# Burrito (Croí2)

9 December 2026. Schematic captured from the [capture specification](../../docs/architecture/schematic-capture-spec.md)
(D-21Nov.9, 21 November); board placed and routed (3–8 December); the Rev A order set up on 9 December (D-9Dec.7),
not yet placed. Not a flight release.

Open [Burrito.kicad_pro](Burrito.kicad_pro), then its schematic and PCB from that project.
Reopen old editors without saving stale in-memory drawings over these files.

40 sheets under the root. Each circuit explains what it does and
what it connects to. Follow the root index, then trace the local wires. Labels
identify connections between sheets. The capture steps, their checks and what is
still owed are in [schematic-status.md](schematic-status.md).

The PCB is updated from this schematic: 446 footprints, 60 × 126.95 mm on six plated M3 holes, six layers
(JLC06161H-3313), placed island by island (D-3Dec.5) and routed one subcircuit at a time (D-4Dec.7) under the
layout rules in [standing-rules.md](../../standing-rules.md). KiCad 10.0.7 DRC: 0 errors, 0 unconnected (9 December);
the rules are written for KiCad 10's floors (D-7Dec.10). Refill zones in KiCad 10 (B) after any copper change. The
copper scripts are in [tools/pcb](tools/pcb/README.md); the 3D model is [cad/Burrito.step](cad/README.md).
[board-checks.json](board-checks.json), [native-identity-checks.json](native-identity-checks.json)
and [placement-report.json](placement-report.json) describe the 8 September PCB and are history.

- [Current engineering status](schematic-status.md).
- [Schematic checks](full-checks.json): netlist parity, the as-captured pin maps
  ([flight](libraries/inputs/flight-pinout.csv), [comms](libraries/inputs/comms-pinout.csv))
  and the capture safety assertions, from [tools/check_schematic_full.py](tools/check_schematic_full.py).
- [Local library inventory](libraries/board-library-manifest.json).
- [JLC stock](jlc-stock.md): what JLC places, what is fitted by hand and where it comes from.
- [Rev A alternates](alternates.md) (D-9Dec.4–6) and the order files in [output/fab-2026-12-08](output/fab-2026-12-08):
  Gerbers and drill, KiCad's DRC report, JLC's BOM and CPL, and the hand-fit list.
- [Architecture reading pack](../../docs/architecture/README.md).
- [8 September exports and pin maps](history/baseline-2026-09-08/), and the
  [earlier README](history/pre-readable-2026-09-08/README.md), preserved as history.

ERC (KiCad 10, 7 December): 0 errors, 25 warnings: 22 for the symbol library `Ogma2_Readable_Core` not found at
its library-table path, 3 PWR_FLAG pin conflicts (U3104 pins 2/3, U3403 pin 5). J101 is drawn from Molex's drawing
(capture step 15). J6101 is the one arm connector, a Mini-Fit Jr. 39281023 (D-21Nov.12, D-1Dec.10); J6102 is gone.
Energy links R6310 / R6410 / R6510 stay DNP. Do not connect initiators.
