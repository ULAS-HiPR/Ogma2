# Ogma, Foinse and propulsion boundary

**Status, 6 October 2026, amended 2, 18 and 20 November and 28 December (Churro Rev A):
controlling contract.** Decided changes are in
[decisions.md](../decisions.md) and the
[capture specification](../docs/architecture/schematic-capture-spec.md). The LTS copy
in `lts-controls/interfaces/` points
here; if the two differ, this file wins.

Authority: [current system](../current-system.md). This file sets the boundary
between Ogma 2, Foinse 2 and the liquid-propulsion controller so each can be
developed without merging their jobs. Controlled interface definitions and
tested hardware override it where they conflict.

## Background

- Foinse 2 has no MCU and no firmware image. Its source and protection circuits
  can still depend on supplies; the
  [power review](../docs/archive/reliability-design-review.md#51-mcu-less-foinse-startup)
  and the [EX-02 power contract](power-contract.md) cover those without adding a
  processor.
- Seán accepted keeping the protected auxiliary return, on condition that source
  protection runs on its own and fault containment is demonstrated.
- The [7 September acceptance](../docs/archive/architecture-acceptance-2026-09-07.md)
  chose the Croí and Foinse parts and connectors. That changes no system's
  authority and doesn't edit the LTS project.
- Current sensing (7 September, [revision](../docs/archive/sensing-indication-time-review-2026-09-07.md)):
  Croí owns the protected AV discharge shunt and INA228 0x40, standalone too;
  Churro (Foinse) carries INA237 0x41 (AV), 0x44 (actuator), 0x45 (CATS); ADS1115 0x48; TCA9535 0x20, all only read by Croí
  (D-22Nov.4, D-22Nov.5, D-14Dec.11, D-14Dec.12); the propulsion INA228 and the second ADS1115 are
  gone (D-14Dec.10). `CHURRO_RETURN_EN` must
  also enable Croí-local monitoring when Foinse isn't there. No duplicate Foinse
  AV shunt; Croí logic takeoffs come after its shunt. Pyro and servo energy leave
  before U101 through their own fuses and bypass it (D-6.1); per-channel current
  comes from the TPS1H100 sense. USB, charging and propulsion are outside the
  measured path. Monitoring never enables autonomous protection. Power authority
  is unchanged.

## Who owns what

| System | Owns | Doesn't own |
| --- | --- | --- |
| Ogma 2 | Vehicle mission state, high-level engine requests, bounded propulsion summaries, recovery, staged-flight energetic authority | Engine redlines, main-engine actuation, GSE, propulsion power distribution |
| Propulsion controller | Engine-critical acquisition, local state and redlines, main-engine valves, ignition, local abort, local full-rate evidence | General GSE sequencing, research-only stand DAQ, vehicle recovery |
| Foinse 2 | Vehicle packs and power distribution: on-board charging through the rail umbilical (D-20Nov.1, D-14Dec.7), the AV feed to Ogma, and the fused feeds to Fajita and the active board, which leave the actuator pack in the harness (D-14Dec.10) | Flight state, propulsion state, redlines, command decisions |

The propulsion controller is a self-governing peer. It must carry out its own
defined safe response while Ogma is in reset, CAN is missing or corrupt, and the
operator UI is disconnected.

## Logic interface

- One linear two-node CAN link between Ogma and propulsion, terminated at both
  ends.
- GSE, the stand host and the remote operator computer never join that
  production bus.
- CAN carries versioned, bounded requests, plus propulsion state, health,
  counters, validity and selected summaries. Ogma's rule for every node
  (D-2Nov.9): permissions and mode; slow state that stays valid through Ogma's
  worst-case 550 ms restart; health; and commands the receiver drops to safe
  when they go stale. No sensor streams or control loops at loop rate.
- The closed-loop actuator node (roll control, grid fins) is the active board,
  on its own CAN bus from Ogma (D-5Nov.3), powered from the actuator pack's ACT feed
  (D-14Dec.10). It never joins this link, so this link stays two-node.
- Full-rate engine data stays in propulsion-local storage or goes over a bounded
  test-only path.
- Croí: 500 kbit/s Classical CAN, TCAN3413DRBR, fixed 120 Ω end termination,
  pin 1 CAN H, pin 2 CAN L, pin 3 reference. No power pin. Connector: Ogma
  moves J501 from JST GH to Harwin Gecko (D-18Nov.4), so Fajita's end
  has to match, which is ours to design in since D-20Nov.2.
- Croí's two transceivers share one standby line (PD15, D-22Nov.25) and one supply limiter
  (D-5Nov.3): one fault there quiets this link and bus 2 together. Propulsion's
  safe response to a missing link covers it.
- Exact messages and installed cable and bonding evidence still need doing
  together.
- An open propulsion return must not push actuator current through the CAN
  reference. Burrito puts a series part in each reference to limit it
  (D-21Nov.11, B-39); Fajita may also isolate its CAN.
- Once implementation starts, Ogma and propulsion firmware both use one
  machine-readable, versioned message contract.

Before a real Ogma exists, an LTS host-controlled adapter may sit in Ogma's
second-node position. It comes out when Ogma goes in. It doesn't make a
production third node and doesn't bridge the vehicle bus to GSE.

## LTS implementation and recording

- The 4 September LTS baseline puts propulsion and GSE on one controller PCB
  with one primary MCU.
- CAN A keeps the production Ogma / propulsion contract. A separate, unbridged
  CAN B takes GSE requests from a second host adapter.
- Both partitions share the primary MCU's reset and power fault boundary.
  Neither survives a whole-MCU reset because of its software role.
- The LTS controller streams a bounded combined full-rate copy over local USB-C
  to a Linux stand PC, which owns the complete LTS run record. The board keeps
  only a bounded incident package from before and after an event. Exact reset and
  power-loss retention are open.
- None of this changes the flight propulsion local-recording direction or Ogma's
  full-rate flight evidence requirements.
- The LTS PCB doesn't have to fly unchanged. What carries over is proven
  circuits, software, interfaces and tests; later vehicle hardware is qualified
  against its own needs. No flight depends on the stand PC.
- Losing the whole LTS operator path must trigger automatic safing, and
  continuing Ubuntu or CAN heartbeats must not defeat that. A locally expiring
  operator permission is an LTS proposal; its contract and real-Ogma test
  integration still need joint review. It doesn't impose an operator-presence
  requirement on flight.

## Power interface

- Each feed is named, fused at its pack and has a paired return: AV through Foinse,
  PROP and ACT straight from the actuator pack (D-14Dec.10, D-14Dec.14).
- Ogma makes and supervises its own internal rails from its defined input.
- The propulsion controller makes and supervises its own logic and sensor rails
  from its electronics feed, which stays on when the valves' key is out (D-1Jan.2).
- Ogma's logic rail never powers propulsion logic, sensors or actuators.
- Foinse may take only the bounded, protected low-power return accepted in the
  current architecture. It is not a general Ogma power bus.
- Foinse's feeds and chargers must start and keep working without
  that return and without Ogma software. On Rev A they do: the AV feed is a shunt, and
  the chargers are set by resistors (D-14Dec.9, D-14Dec.14).
- Croí takes one protected 2S feed, provisional 6 A aggregate, through J101
  (Molex Nano-Fit 1053111102, VBAT / return), the same connector a bench battery
  uses. D-27Nov.3 (decided 1 Dec); replaces the Samtec MPS/MPT-08 pair. Monitoring and
  control cross on J102, a 6-pin JST GH (positive latch):

  | Pin | Signal |
  | --- | --- |
  | 1 | `EXT_3V3` (protected auxiliary 3.3 V, U7001) |
  | 2 / 3 | SCL / SDA |
  | 4 | GND |
  | 5 | `EXT_IO2`: Churro's TCA9535 INT, low when a charger status changed; read 0x20 (pin 5 since D-1Dec.5; D-16Dec.4) |
  | 6 | `EXT_IO1`: power hold to Churro (D-6.3; pin 6 since D-1Dec.5) |

  J102's one GND pin isn't rated for the full 6 A return if J101's opens (accepted,
  D-27Nov.3). No charger or propulsion current goes through Croí.
- The fuse at each pack's end protects its lead. Foinse has no eFuse; its 5 V input has
  a reverse block, a fuse and a TVS (D-14Dec.11, D-14Dec.14, D-19Dec.1). Its INA237s,
  ADS1115 and TCA9535 are bounded monitoring, never needed for boot or protection.
- The actuator pack is 2S, 6.0–8.4 V (D-14Dec.5). In the harness, each through its own
  fuse at the pack: the valve servos' wire (25 A slow, then a key on the access panel),
  a small one each for Fajita and the two e-regs (D-1Jan.2), and ACT to the active board
  (25 A, then its arm key; D-14Dec.13). The valve servos run straight off it. Jay (20 Nov,
  said): about nine valve servos, three per bank, angle sensors on all but the
  main fuel valves, no propulsion solenoids. Each valve's unpowered state, and the
  vent's, are still to define (ECU-06, LV-0190).
- On the rail, the ground umbilical carries 5 V and only charges. Every pack feeds its
  own load all the time, so pulling the umbilical switches nothing over (D-14Dec.7).
- Charging is on board: one standalone charger per pack, temperature-gated
  (D-14Dec.9, D-16Dec.3). There is no charge/arm
  interlock; fault analysis and a bench test show no charger fault makes a
  firing path (D-20Nov.1, D-21Nov.2). Independent recovery keeps its own pack
  and path; its charge lead is protected so no Foinse fault can drain or short
  that pack (C-23).
- The two e-regs are their own boards, on one CAN line they share to Fajita
  (D-31Dec.3), and never join this link. Fajita protects against overpressure
  independently of them (D-21Nov.10).

## EuRoC items on the propulsion side

From EuRoC SRD Issue 1.1 (traced 18 November). Fajita's owner answers and
evidences these with propulsion (D-20Nov.2); listed here because each
touches this boundary. None is decided.

- **Actuator pack (LV-0300, 0310, 0320):** no LiPo; Li-ion only in metal-can
  cylindrical cells (Appendix C). It is 2S Li-ion (D-14Dec.5), charged in place through
  the umbilical (D-20Nov.1), and must be good for 6 h on the rail with whatever Fajita
  and the active board draw there.
- **Valve power disconnect (Appendix E1, a "should"):** a manual, ground-level
  disconnect (pull-plug or key) in the valves' hot line, not the return. It's a
  switch with a key on the access panel, in the valve servos' wire only (D-1Jan.2).
  The e-regs' four vents aren't on it. What the panel has to provide is on
  [Fajita's page](https://github.com/ULAS-HiPR/fajita/blob/main/interfaces/valve-power-disconnect.md#what-the-access-panel-has-to-provide).
- **Remote vent after an abort (LV-0190):** once the umbilical is pulled at Go,
  which path carries the command: Fajita's own link, or Ogma's radio relayed over
  this link (firmware, not hardware).
- **Igniter arming (LV-0030):** armable and disarmable only with nobody within
  15 m, so remotely.
- **Loading (LV-0110, 0130, 0150):** pressurise only after the loading lines are
  off; a hand-operated emergency release on any remote loading mechanism; loading
  done within 90 minutes.
- **Hold-down (LV-1020):** released only once thrust is enough for stable flight.
- **Launch control (SE-0010–0030):** electronically operated, with at least
  750 m of reliable command range; one-fault tolerant, with a removable
  interlock in series with the launch switch, kept by the arming crew; momentary
  dead-man ignition switches.

## Boundary tests

To be done; none has run.

- Comms MCU held in reset, with no loss of flight function.
- Propulsion controller held in reset or failed short, without collapsing the
  flight-computer branch.
- CAN removed, corrupt, bus-off and wrongly terminated.
- Stale, replayed and illegal high-level requests.
- Each source branch browned out, interrupted, shorted where safe, and restored.
- Foinse feeding Ogma and charging with the auxiliary return
  absent, then controlled auxiliary-branch faults.
- Ogma's logic rail failing without unsafe propulsion output.
- Full-rate local evidence and first-fault retention through all of the above.
- Swapping production Ogma and the emulator without adding a CAN node.
- Ogma held in reset with propulsion active.
- Umbilical pulled under load: the charging stops, and neither Ogma nor propulsion
  resets.
- Bus 2 faults (the active board unplugged, held in reset or babbling), with
  this link unaffected; then Croí's shared CAN standby stuck, with both links
  quiet and propulsion in its safe response.

Specify retained evidence separately for host loss, MCU reset and total power
loss.

## Change rule

A pull request may clarify this boundary. It must not quietly change Ogma,
Foinse, propulsion, GSE or recovery authority. A real change needs a decision by
the owning project, updated interface and verification definitions, and matching
updates to current-system truth and the project log in every affected
repository.
