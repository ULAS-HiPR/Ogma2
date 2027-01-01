# Access panel brief

**Status, 19 November 2026, amended 20 and 21 November and 28 December: requirements for the access-panel subproject.**
Decided items cite their decision; the rest is proposed.

One panel, low on the vehicle and opposite the rail, reachable from the ground
without a ladder: everything the pad crew touches (EuRoC LV-0260–0280, 0310,
0540–0550).

## What it holds

| Item | Requirement |
| --- | --- |
| The pyro arm switch, one for all three channels (D-1Dec.10) | Maintained, rated above its fuse at 8.4 V DC, operable from outside the airframe. Proposed: a screw or key switch, not a toggle, so vibration can't move it. Burrito reports its arm sense |
| Its plug at Burrito (J6101) | Molex Mini-Fit Jr. 2-circuit (39281023 header, D-21Nov.12). It mates neither the PROP or ACT connectors, the enable loop nor J101's Nano-Fit; confirm with real housings |
| The active board's arm key | In series in the ACT feed, after the actuator pack's 25 A fuse, not through Churro (D-14Dec.10). It carries at least 25 A (D-28Dec.1). At EuRoC that current runs down to the panel and back, which costs Salsa about a volt or more: open in [decisions.md](../../decisions.md) (28 December) |
| The CATS Vega's switch, and its cell if batteries must be reachable | EuRoC LV-0310, 0470 |
| Burrito's enable loop (J103) | Micro-Fit 3.0, two circuits (43650-0215, D-22Nov.18). Churro has none (D-14Dec.8, D-14Dec.10) |
| The umbilical | Two contacts, 5 V at up to 3 A, for charging only (D-14Dec.7, D-16Dec.5). At the skin, a pull-away that releases at Go (proposed: a magnetic breakaway or a lanyard-pulled power connector); on Churro it lands on J401, a two-way Micro-Fit. Part chosen with the vehicle owner once who pulls it is known |
| USB-C service | On the EuRoC rocket, not on the panel: the ports stay in the av-bay (D-1Jan.1). On Ériú, Burrito's alone, through an extension (D-24Nov.18). Nothing is flashed on the rail (D-21Nov.4) |
| Cornstar's screw switch (IREC) | Not on our panel: it sits at the nose with its own access hole, and Cornstar has no wires to Ogma |
| The COTS GPS tracker's switch (IREC) | Switched and powered on its own (IREC DTEG 4.2.3), unless the CATS Vega counts as the tracker |
| Labels | On every switch, plug and port. Burrito's two SMA antenna plugs are identical: label or key them in the av-bay |

## Rules

- Keyed, shrouded, positive-lock connectors; the skin pull-away is the one
  release by design.
- Every harness: a cavity-numbered drawing, wire and contact, retention, strain
  relief, and a tug test (LV-0490). The panel is low and the av-bay sits above
  the tanks, and Jay wants no raceways, so the panel runs go through the tank
  downcomer, 15 mm inside (D-31Dec.4): PTFE wire (LV-0500), with a connector at
  every joint they cross.
- The arm switches carry pyro energy (D-6.1). All-fire is checked at minimum
  battery through the real panel loop (D-21Nov.5).
- The packs stay inside and charge through the umbilical (D-20Nov.1); no battery hatch.
- The sounder beeps continuity and state at arming (D-19Nov.4), so the crew hears
  go or no-go at the panel.

## Open

Switch and plug parts; the panel's position and height; the downcomer route and
harness length; how the umbilical is pulled.
