# 09 Connectors, enable and arm

Updated 8 December 2026: one arm, J6101, for all three channels; J6102 and F6102 went with D-1Dec.10, and J102's
pins 5 and 6 swapped (D-1Dec.5). Both are in the sheets and on the board.

Separate operator actions: **switch the computer on** (J103 enable) and **arm**
(J6101, all three pyro channels). A powered computer or a
green lamp never means the outputs are armed, and an open enable never means
they're safe.

```mermaid
flowchart TB
  A["J103 · FC battery enable
open = off"] --> B["U101 battery entry on"]
  B --> C["Computer powered"]
  HOLD["PE14 FC_POWER_HOLD
after launch detect"] -.->|"keeps U101 on"| B
  C --> D["Firmware readiness
red / green lamp"]
  E["J6101 · arm"] --> F["Energy at channels 1 / 2 / 3"]
  F --> S["U6103 → PE13
over USB and telemetry"]
```

## FC battery enable (J103)

| Item | Definition |
| --- | --- |
| Connector | Molex Micro-Fit 3.0 43650-0215, single row, two circuits, vertical through-hole (D-22Nov.18, capture step 14); wire-matched crimps |
| Contacts | 1 `BAT_SWITCH_3V`, 2 `BAT_SHDN_N` |
| Closed | Battery entry on |
| Open or unplugged | Battery entry commanded off; upstream circuits stay live |
| With USB | Nothing: USB carries data only and powers nothing (D-1Dec.9) |
| Churro-fed | The same loop: J103 switches Burrito, and Churro has no enable (D-14Dec.8) |
| In flight | Firmware holds the enable on from launch detect until after LANDED (D-6.3) |

It carries control current, not board current. Unplugging the battery always
powers down, even if firmware is holding the enable.
[Contract](../../interfaces/power-contract.md#source-enable-j103).

## Pyro arm (J6101)

| Item | Decision |
| --- | --- |
| Connector | Molex Mini-Fit Jr. 39281023, 2-way, rated above F6101, to an external maintained switch (D-21Nov.12). It must not mate the PROP or ACT connectors, Churro's Micro-Fits or the enable loop, so a crossed harness can't put another feed on the pyro rail (D-19Nov.5, D-14Dec.10) |
| Path | `ENERGY_TAP` → F6101 → J6101 → `RECOVERY_ARMED_VBAT` → channels 1, 2 and 3 (D-1Dec.10) |
| Open or unplugged | No energy at the output switches, whatever firmware does |
| Servos | None on Burrito (D-19Nov.2) |
| Indication | Arm sense U6103 → PE13 (D-5Nov.3), over USB and the 1 Hz pad telemetry (D-2Nov.10); no lamp |
| Switch part | Open: maintained, rated above F6101 at 8.4 V DC, operable from outside the airframe |
| Where they go | EuRoC: on the airframe, reachable from the ground with the rocket on the rail, no ladders or stools, on the side away from the rail (LV-0260–0280, 0540–0550). The av-bay sits above the tanks, so the switches may need to sit low with a harness up to Burrito; open with Jay. The active board's arm key (D-18Nov.1) and the CATS Vega's switch and cell (D-18Nov.2) go with them |

The output harness J6601 is not an arm connector: 1/2/3 high sides, 4/5/6
igniter returns, each switched to ground by its own low
side (D-2Nov.1). Links R6310 / R6410 / R6510 stay DNP until the igniter and
continuity values close.

## Inventory

| Ref | Part | Job | Status |
| --- | --- | --- | --- |
| J101 | Molex Nano-Fit 1053111102 | The 2S pack or Churro's AV feed (D-27Nov.3) | Footprint drawn from the Molex drawing (capture step 15) |
| J102 | JST GH BM06B-GHS-TBT (D-27Nov.3; was Samtec MPT-08) | External port: Churro or an I²C sensor | 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 `EXT_IO2` (Churro's TCA9535 INT, D-16Dec.4), 6 `EXT_IO1` (hold), in D-1Dec.5's order. Churro's battery feed is on J101 |
| J103 | Molex Micro-Fit 3.0 43650-0215 (D-22Nov.18; was JST GH) | FC battery enable | Drawn (capture step 14) |
| J6101 | Molex Mini-Fit Jr. 39281023 (D-21Nov.12) | Arm switch, all three channels | Connector drawn; the switch part open |
| J6102 | Removed | Was the staging arm | D-1Dec.10 |
| J6601 | Micro-Fit 430450600 | Pyro outputs | 1/2/3 high sides, 4/5/6 switched returns |
| J6602 | Removed | Was three servos | D-19Nov.2 |
| J501 | Harwin Gecko-SL G125-MV10605M2P, 2 × 3, through-hole with 5 mm M2 board studs and nuts (was the SMT G125-MS10605M2P until D-9Dec.6; JST GH before that) | CAN bus 1 H / L / reference, to Fajita | No power contact; pins 4–6 spare (capture step 5); Fajita's end has to match (D-18Nov.4) |
| J502 | Harwin Gecko-SL G125-MV10605M2P, as J501 (D-9Dec.6) | CAN bus 2 H / L / reference, to the active board | No power contact (D-5Nov.3, D-18Nov.4) |
| J4401 | GCT USB4105-GF-A | USB-C service, data only (D-1Dec.9) | Library footprint is KiCad's GCT USB4105 pad for pad (capture steps 11, 11c); a plug left in for flight is held by a clamp on the sled (D-1Dec.13) |
| J4501 / J4601 | Amphenol 132134 SMA | GNSS / radio | Identical; can be swapped |
| J2301 / J4201 | TC2030-NL-FP | Flight / comms debug | Development only |

Churro Rev A adds J401 (the umbilical's 5 V), J601–J603 (the three packs), J604 (the lead to
Burrito's J101) and J605 (to J102); see [08](08-foinse-can.md#power-and-monitoring). PROP and
ACT connect Fajita and Salsa to the actuator pack in the harness (D-14Dec.10).
The umbilical's pull-away at the skin is chosen with the vehicle owner and falls under the same
EuRoC access rule as the arm switches.

## Mix-ups to design out

- **Two batteries:** J101 takes one source, the pack or Churro's lead; J102
  carries no battery since D-27Nov.3.
- **The wrong power plug (D-31Dec.2):** on paper, each feed's plug has one socket. Avionics battery: Nano-Fit, four-way,
  J601. Lead to Burrito: Nano-Fit, two-way, J604 to J101, the same at both ends. Umbilical's 5 V: Micro-Fit, two-way in
  two rows, J401. Pyro outputs: Micro-Fit, six-way, J6601. On/off loop: Micro-Fit, two-way in one row, J103. Arm switch:
  Mini-Fit Jr., J6101. Two pairs are left:
  - The actuator's and the CATS Vega's packs (Micro-Fit, four-way, J602 and J603) can be swapped: both still charge
    safely, but their readings swap.
  - The umbilical's plug and J103. 5 V there lands on Burrito's on/off lines: straight on U1002, a 3.0 V reference,
    one way round, and on `BAT_SHDN_N`, which switches Burrito on, the other way round. Molex doesn't list them as
    mates. J103's keys aren't known, so it was compared on a model with guessed ones: the plug stops at the mouth, or
    halfway in, 0.8 mm past the tips of the pins, where only a guessed latch stops it. Nobody has tried. Try it on the
    first boards, before the umbilical's first plug-in (open since D-22Nov.18).
- **The on/off loop's plug (J103's):** with some of those keys it would go into J602, J603 or J6601, and join two
  contacts there. With the umbilical in, that can short a charger's output in J602 or J603. Burrito stays off, because
  J103 is empty, so it shows.
- **J101 vs J102 leads:** never in one bundle (D-26Dec.1). If they chafe
  together, the pack's 8.4 V can reach `FLIGHT_3V3` and destroy U7001.
- **Servo vs output harness:** moot since D-19Nov.2; J6602 is gone.
- **GNSS vs radio SMA:** identical; radio transmit into the GNSS input may
  damage it. Use a different connector type or gender for GNSS, or retained,
  labelled leads.
- **Enable loop vs arm:** Croí J103 is a 2-contact enable
  loop (a Micro-Fit 3.0, D-22Nov.18); J6101 must
  stay physically distinct from it and from the PROP and ACT connectors.
- **PROP vs ACT:** the valve servos' wire and ACT both carry the actuator pack, each through
  its own key (D-1Jan.2), so the two plugs shouldn't fit each other's board (proposed,
  shared circuit 02). On Fajita and the e-regs the valves' plug shouldn't fit the
  electronics' socket either, or the key cuts nothing (proposed).

For every external harness, release the mating part, cavity-numbered drawing,
wire and contact, retention, strain relief and mounting together. Include
ground-return faults and USB-attached cases in the installed review.

## Capture

Burrito's connectors are captured and on the board: J101 from the
[Nano-Fit drawing](justifications/interfaces-and-installation.md#source-variants-and-harness-construction)
(capture step 15), J6101 and F6101 per the [capture delta](schematic-capture-spec.md#burrito-changes).
Churro's are on its Rev A board ([README](../../hardware/churro/README.md)).

Sources: [netlist](../../hardware/burrito/output/full-netlist.xml) ·
[connector revision](../archive/connector-servo-readiness-revision-2026-09-07.md#connectors) ·
[meeting extraction](../archive/architecture/2026-09-18-meeting-change-ledger.md) ·
[outputs](03-energetic-outputs.md)
