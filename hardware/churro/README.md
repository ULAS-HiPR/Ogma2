# Churro

Churro is Ogma2's power board, Rev A, 31 December 2026: no MCU, 60 × 48 mm, four layers on JLC7628. It charges
the three 2S packs (AV, actuator and the CATS Vega's) from the umbilical's 5 V, and Burrito reads all of it over
I²C. Captured, placed and routed; not yet ordered, built or tested, so not a flight release.

![Churro, front](../../docs/assets/churro-top.png) ![Churro, back](../../docs/assets/churro-bottom.png)

## What Churro does

| Function | Parts |
| --- | --- |
| 5 V input from the umbilical, reverse-blocked, fused and clamped (D-14Dec.11, D-16Dec.5, D-19Dec.1) | J401 (Micro-Fit, 2 circuits), Q401 Si7129DN P-MOSFET with R401 at its gate, F401 5 A fast fuse, D401 SMBJ6.0A, C401 100 µF |
| One boost charger per 2S pack, set by resistors, no I²C (D-14Dec.9): 1.01 A input limit each (D-16Dec.5), charging only between 0 and 60 °C (D-16Dec.3) | U101 AV, U201 actuator, U301 CATS (BQ25886), L101–L301 |
| Pack leads: pack +, GND, thermistor, GND | J601 AV (Nano-Fit, 4 circuits, D-31Dec.2), J602 actuator, J603 CATS (Micro-Fit, 4 circuits) |
| Burrito's supply: the AV pack through the shunt R501, with no fuse on Churro (D-14Dec.14) | J604 (Nano-Fit, 2 circuits, D-31Dec.2) to Burrito's J101, the same plug at both ends |
| Monitoring on Burrito's I²C4 (IR-1) | INA237 U501 0x41 (AV), U502 0x44 (actuator), U503 0x45 (CATS); ADS1115 U504 0x48 (the three TS nodes and the 5 V bus, D-15Dec.2); TCA9535 U505 0x20 (each charger's STAT and PG) |
| The link to Burrito: 3V3, SCL, SDA, GND and the TCA9535's INT (read 0x20, D-16Dec.4); pin 6 unused | J605 (JST GH, 6 circuits) to Burrito's J102, pin for pin |
| Three status LEDs that Burrito writes, lit from the actuator pack (D-14Dec.12) | D501 green, D502 white, D503 amber, Q501–Q503 |
| A polymer capacitor, fitted only if a hot plug of a full AV pack rings past 11 V (D-16Dec.7) | C602 (DNP) |

The board slides into the av-bay rails on 4 mm of bare PCB along both short edges, with every connector horizontal
on a long edge (D-14Dec.1), and has two plated M3 holes with GND rings (D-15Dec.3, D-16Dec.2). The back carries
its name, the test point legend and the parts list (D-16Dec.1).

## Files

- Schematic: [Churro.kicad_sch](Churro.kicad_sch) places [c01-charger](c01-charger.kicad_sch) three times,
  [c02-input](c02-input.kicad_sch), [c03-monitor](c03-monitor.kicad_sch) and
  [c04-connectors](c04-connectors.kicad_sch). Each sheet is built by `tools/build_*_sheet.py`: regenerate, don't
  hand-edit. Every part's LCSC number, MPN and maker come from [tools/bom_fields.py](tools/bom_fields.py) alone
  (D-17Dec.1).
- PCB: [Churro.kicad_pcb](Churro.kicad_pcb), built in KiCad 9.0.8 by the scripts in [layout](layout/):
  `place_board.py` places the parts, `hard_copper.py` draws the copper, `art_back.py` the back art. Placement and
  copper are data in `layout/spec.py` and `layout/pinned.py`; `silkcheck.py` checks the silkscreen.
- Fab: [output/fab-2026-12-17](output/fab-2026-12-17/): Gerbers, drills, the position file, DRC, JLC's BOM and
  CPL from `tools/jlc_files.py`, and the pin-1 check from `tools/pin1_check.py`. The order's settings are in
  [jlc-order.md](jlc-order.md).
- 3D: [cad](cad/): the whole board as STEP, and an envelope for the av-bay CAD.
- Libraries: every symbol, footprint and model is local, in [libraries](libraries/), with its
  [manifest](libraries/board-library-manifest.json).

## Checks, 31 December 2026

ERC 0. DRC: no errors, schematic parity clean, 0 unconnected; eight accepted `lib_footprint_mismatch` warnings.
112 distances in 96 rows (each passive to its pin), 0 misses. Silkscreen: 828 items, 0 misses. Run again after
J601 and J604 became Nano-Fits (D-31Dec.2); no other part, track or via moved. All BOM lines were in
JLC's own stock on 21 December (D-17Dec.1, D-21Dec.2), and the two new ones in the parts list of 22 December (381 and
35 pieces); the JLC BOM has 34 lines (two pairs that shared a part merged, review C5; Q401 added, D-19Dec.1; the two
Nano-Fits, D-31Dec.2). Two rules from the adversarial review are in [Churro.kicad_dru](Churro.kicad_dru):
outer pours clear through-hole pins by 0.3 mm (7 pin-to-pour pairs within 1 mm, all at least 0.3 mm; the review's six
were 0.104–0.134 mm), and unplated holes clear all copper by 0.25 mm (3 pairs within 1 mm, all at least 0.25 mm; the
In1 plane was 0.19 mm from five pegs). Passing these is not hardware qualification.

## Open

- The Micro-Fits' circuit 1 is settled (1 January, review C7): every pin and the peg of J401, J602 and J603 are where
  Molex's drawing has them (SD-43045-001 rev H, *PCB layout: component side*). Looking into the socket with the latch up,
  circuit 1 is at the bottom right. On J401, with one column, it's the bottom one.
- J601's and J604's clip holes stay slots. Molex's table gives C as 3.14 and 8.14 mm, KiCad's footprint has 2.50 and 7.50,
  and the slots take either. On the vertical part's drawing (SD-105311-100 rev H1) C is the distance between the two clip
  holes, so Molex's is the likelier. Their circuit 1 is settled (31 Dec): the same plug fits both headers, and that drawing
  shows circuit 1 on the right, looking into the header with the latch up, as on ours.
- The fab set, the STEP files and the pictures above still show Micro-Fits at J601 and J604. All are made again before
  the order, with the last silkscreen pass.
- JLC's placement preview, part by part, at order: [jlc-order.md](jlc-order.md).
- The AV pack's fuse at the pack end (Jay): it must open before J601's and J604's contacts, R501 or the CHG_AV pour, so
  it is sized against the Nano-Fit's rating on 20 AWG wire, 7.5 A at four circuits and 8 A at two (Molex PS-105300-100)
  (review A-6).

## Bench, on the first board

- Every umbilical and pack lead checked for polarity on a meter before its first plug-in (review A-1, A-5).
- The umbilical alone, with no AV pack: the AV charger feeds Burrito at its charge current, about 0.6 A, and
  Burrito browns out above that. On the rail the AV pack is always in (review A-4).
- TS readings with Burrito off and on, each pack at a known temperature. Per board and channel: REGN on a meter
  and the ADS1115's gain at each TS input, for firmware's calibration (review B-3; firmware interface,
  Monitoring).
- A cold pack, its TS input above 3.3 V, must not move the other channels' readings (review B-2).
- The hot-plug ring (D-16Dec.7), and a known current through each shunt for the INA237 gains.
- The GND pins of J401, J601 and J604 join the planes solid: check JLC's hand-soldered fillets on arrival and
  rework with preheat (review C6).

`full-checks.json`, `board-checks.json`, `native-identity-checks.json`, `placement-report.json`,
`installation-change-record.md` and [history](history/) describe the 8 September Foinse2 draft, kept as history.
