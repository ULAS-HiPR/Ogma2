# 08 Churro and the vehicle CAN link

> **Decided 27 Nov–1 Dec:** the Samtec pair is gone. Churro feeds Burrito through J101 (Nano-Fit, VBAT / GND), and J102 is a 6-pin JST GH: 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 `EXT_IO2` (fault), 6 `EXT_IO1` (hold) (D-27Nov.3, D-1Dec.5). The TXU0304 boundaries in front of the CAN transceivers went (D-1Dec.3), and each CAN connector has a "peer heard" LED (D-1Dec.6); all of it is on Burrito's board (8 Dec). The drawings below show the J101 and J102 leads; Churro's own circuits are still the pre-review ones.

**21 November:** Churro gains an ACT branch for Salsa beside PROP, both from one
6S actuator pack (D-21Nov.1); a charger per pack (D-21Nov.2); and damping on
each umbilical pair (D-21Nov.3). The circuits below predate them; the Churro
power review redraws them.

Churro (Foinse2) is a power board with no MCU: independently protected
feeds, AV and PROP (and now ACT), each fed by its pack or, on the rail, by the ground
umbilical; plus propulsion current, voltage and temperature monitoring that
Burrito powers and reads. The CAN link to Fajita stays two-node Classical CAN
at 500 kbit/s for Rev A.

## Power and monitoring

```mermaid
flowchart TB
  AV["2S avionics pack · J101"] --> DA1["ideal diode"]
  UM["Ground umbilical · J801
AV 8.4 V · PROP set at review"] --> DA2["ideal diode"]
  UM --> DP2["ideal diode"]
  DA1 --> AP["U1001 TPS26630 + CSD18540
≈6 A · auto-retry (D-6.3)"]
  DA2 --> AP
  AP --> J["AV lead
to Burrito J101"]
  PR["6S propulsion pack · J201"] --> DP1["ideal diode"]
  DP1 --> PP["U2001 TPS26630 + CSD18540
≈2.98 A · latch-off"]
  DP2 --> PP
  PP --> P["J701 · paired PROP power
Fajita converts locally"]
  X["J102 lead from Burrito
6-pin GH"] -->|"EXT_3V3"| M["INA228 0x41 · ADS1115 0x48"]
  M <-->|"I²C via TCA4307"| X
  X -.->|"pin 6 EXT_IO1 power hold"| AP
  EAV["J103 AV enable loop"] -.-> AP
  EPR["J104 PROP enable loop"] -.-> PP
```

- The AV and PROP positives never join; the grounds are common.
- **Rail power (D-2Nov.7).** On the rail the umbilical carries the load. When it
  pulls away at Go, each feed switches to its pack with no dropout. Each source
  has its own ideal diode (LM74700-Q1 class), ORed ahead of U1001 / U2001, so the
  enables and protection work the same on either source and that path can't
  charge a pack (charging: D-20Nov.1, below). The AV umbilical sits at 8.4 V at Churro, below every
  over-voltage trip; PROP's is set at the Churro review (D-21Nov.1). Whichever
  source is higher carries the load, so a pack fresher than the umbilical feeds
  the vehicle until it drops to the umbilical's voltage. Fuse and TVS at the
  umbilical connector. The diodes would also stop servo regeneration from Burrito (none since D-19Nov.2)
  reaching a pack, so Burrito's bulk and logic load absorb it (D-2Nov.5).
- **Which source is live.** Churro's AV divider moves to the pack side of its
  diode, so the ADS1115 reads the pack while Burrito's INA228 reads the bus.
  Bus well above pack means the umbilical is carrying it; the threshold is set
  on the bench. The pack voltage is a go/no-go item before the umbilical is
  pulled: while the umbilical carries the load, nothing else shows a missing or
  flat pack. PROP's divider (R6111) moves to the pack side at the Churro review
  (C-22), so a missing or flat actuator pack shows while the umbilical carries
  the load.
- Each protection circuit starts from its own pack. J102's `EXT_3V3` and I²C only
  feed monitoring, so if Burrito or J102 is gone, protection still works and the
  readings go unknown.
- In flight Burrito holds the AV enable on over J102 pin 6, `EXT_IO1` (D-6.3,
  D-27Nov.3). PROP is
  not held: that's the propulsion owner's call, as is U2001's latch-off.
- Burrito's INA228 (0x40) measures logic current; pyro current isn't measured
  since 06c went (D-27Nov.2). Addresses 0x40, 0x41 and 0x48 don't clash.
  Monitoring is on flight I²C4 (PB8/PB9, `EXT_SCL` / `EXT_SDA`) at 100 kHz.
- No MCU, CAN endpoint or actuator-voltage converter: Fajita and Salsa convert
  at the load (D-21Nov.1). Charging is on board: one standalone charger per pack
  voltage (D-21Nov.2). Churro keeps the interface rules in its requirements, so
  no Churro change reaches Burrito (B-36).

Burrito J101 (Nano-Fit): VBAT, GND, the same lead as a pack. Burrito J102 (6-pin
JST GH): 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 `EXT_IO2` (Churro's TCA9535 INT, D-16Dec.4), 6
`EXT_IO1` (power hold to Churro) (D-27Nov.3, D-1Dec.5); an I²C sensor can plug in
instead of Churro. Each ground contact must carry the full fault return, and
the CAN reference must never become the propulsion power return: Burrito puts a
series part in each reference (D-21Nov.11, B-39).

| Block | Parts | Still to decide or measure |
| --- | --- | --- |
| AV entry | J101 Nano-Fit 1053111102; U1001 + CSD18540 | 3 A continuous ceiling, 5 A source fuse proposed; thermal and energy |
| Umbilical entry (D-2Nov.7) | J801, four ideal-diode stages, fuse and TVS per pair | Connector and pull-away mechanism (vehicle owner); diode heating; switchover transient |
| AV thresholds | Start/stop 6.63/6.20 V, OVP 8.99 V; 3 kΩ ILIM (≈6 A); MODE to GND | Tolerance and sag; 6 A is not a connector or wire rating |
| PROP entry | J201 Micro-Fit 430450400; U2001 + CSD18540 | Was 2 A continuous, for coils; re-rated with ACT at the Churro review (D-21Nov.1) |
| PROP thresholds | Start/stop 19.92/18.63 V, OVP 27.0 V; 6.04 kΩ ILIM (≈2.98 A) | Re-rated for the valve servos and the e-reg at the Churro review (D-21Nov.1) |
| Transients | 22 nF dV/dt; SMBJ12A / SMBJ28A TVS to start | Fuse, TVS and eFuse coordination with real cables |
| Enables | J103 AV, J104 PROP, Harwin Gecko 2-contact (D-19Nov.5; was JST GH), each biased from its own pack | External switch, retention, labelling |
| PROP current | R2011 5 mΩ WSLP2512; INA228 U5001 | Kelvin routing; error over temperature |
| PROP bus voltage | INA228 VBUS after the reverse blocker, before the eFuse | Doesn't prove the output is on |
| Monitor bus | Burrito `EXT_3V3` on J102 → local rails; TCA4307 U3001 | Monitoring can vanish while both feeds stay live |
| Voltages | ADS1115; TMUX1511 U6101 isolates dividers when off; AV 22.1k + 22.1k / 10k on the AV pack (moved from the protected output, D-2Nov.7), PROP 110k + 110k / 10k on the protected output (to the pack side, C-22) | Keep scaled readings separate from INA voltage |
| Temperatures | J601 Gecko 4-contact (D-19Nov.5; was GH): AV probe, GND, PROP probe, GND | Dedicated probes, not charger-biased sensors |
| PROP output | J701 Micro-Fit 430450200 | Harness current; conversion at Fajita |

## Temperature inputs

```mermaid
flowchart TB
  J["J601 · 2 × NTCLE305E4103SB probes"] --- TV["D6201/D6202 SMF33CA
TVS to GND"]
  J --- RS["R6211/R6212 2.2 kΩ 0.1%"]
  RS --- SW["U6202 ADG7421F
fault-protected switch"]
  REF["U6201 REF3325 · 2.5 V"] --> PU["R6003/R6004 10 kΩ 0.1%"]
  SW --- B["Protected bias nodes"]
  PU --> B
  B --> FIL["R6005/R6006 1 kΩ
C6002/C6003 1 µF"]
  FIL --> ADC["ADS1115 AIN0/AIN1"]
```

The TVS is a shunt at the connector. The 10 kΩ bias connects after the
protected switch; the old connector-side pull-up would bypass it. Pin map,
bypass, fault test point and diagnostic windows:
[Churro justification](justifications/churro-monitoring.md#finish-the-two-temperature-inputs).

## Two protection stages in series

Keep both the Churro AV stage and Burrito's U101 so Burrito still runs
standalone. With similar ≈6 A settings and thresholds, which one trips first
isn't proven; Churro's output and interconnect drop appear at Burrito's input,
so Burrito's UVLO can trip with the pack still above its own. Either stage can
cut Burrito's power. Both now auto-retry.

Proposed source fuses: Littelfuse 0287005.PXCN (5 A) in FHAC0001ZXJ holders,
with the [wire and current assembly](justifications/churro-monitoring.md#keep-the-power-companion-small).
Check prospective fault current and time-current coordination; a limited
downstream fault may never clear the source fuse.

| Situation | What's true |
| --- | --- |
| Burrito or J102 absent, packs connected | Protection and enables work; no monitoring |
| I²C stuck or sensor reset | Readings unknown or stale; protection unaffected |
| Fault line high, monitor domain off | Not proof the sources are healthy |
| PROP disabled | Source-side VBUS can still read present |
| Shared return damaged | CAN reference, USB or other returns can carry current |

## Vehicle CAN

Two buses, each a TCAN3413 wired straight to the flight MCU (D-5Nov.3; the TXU0304 boundaries went with D-1Dec.3). Bus 1 to
Fajita on FDCAN1 (PD1 TX, PD0 RX); bus 2 to the active board on FDCAN2 (PA10
TX, PB5 RX). One standby line, PD15, and the PD10 CAN limiter serve both
transceivers, so one fault there quiets both buses; each receiver goes safe
when messages stop.

```mermaid
flowchart TB
  F["Flight MCU
FDCAN1 · FDCAN2"] <-->|"bus 1 TX / RX"| T["U503 TCAN3413"]
  T <--> J["J501 Harwin Gecko-SL
1 H · 2 L · 3 reference"]
  J <--> H["Linear twisted pair
120 Ω at each end"]
  H <--> P["Fajita
own local control"]
  F <-->|"bus 2 TX / RX"| T2["U505 TCAN3413"]
  T2 <--> J2["J502 Harwin Gecko-SL
same pinout"]
  J2 <--> H2["Linear twisted pair
120 Ω at each end"]
  H2 <--> A["Active board
own loop, ACT feed from Churro"]
  S["PD15 standby
PD10 CAN limiter"] -.-> T
  S -.-> T2
```

**What CAN carries (D-2Nov.9):** permissions and mode; slow state that stays
valid through Burrito's worst-case 550 ms restart; health; and commands the
receiver drops to safe when they go stale. No sensor streams or control loops at
loop rate: every node closes its own fast loop with its own sensors.

Rev A: 500 kbit/s Classical CAN; each bus has two nodes, terminated at both
ends. Bus 2 carries Burrito's authority over the active board: Safe, Active or
Abort with a counter at a fixed 10–20 Hz; stale or missing counts as Safe, and
Active is sent only after Burrito's field-adjustable boost dormancy (D-5Nov.2,
LV-0680). Fajita never sees the active board, so its owner doesn't have to
agree to a third node. Connectors are Harwin Gecko (D-18Nov.4). CAN FD (500 kbit/s
arbitration, 2 Mbit/s data, 11-bit IDs) only as a migration agreed with Fajita;
the TCAN3413 supports it, but that doesn't qualify the harness. FD needs both
peers to agree bitrate, IDs, message versions and units, periods and bursts,
command age, reboot epochs, expiry and bus-off recovery. What a peer does on
lost power or link belongs in its own contract.

Earlier comparison for one hypothetical remote actuator: 16 B command and
16 B status at 200 Hz, 8 B health at 20 Hz, 8 B Fajita reservation at 100 Hz,
no bulk traffic: 13.3% load, ≈0.77 ms worst wait before software. Not a
deadline proof; under D-2Nov.9 no node streams commands at that rate anyway.

Next: Fajita's FD support, the message and command-age contract, bus 2's frame
layout and stale timeout, the longest real harness; Churro startup with J102
absent and return-path checks.

## Capture

Capture the source and monitoring changes in the
[capture specification](schematic-capture-spec.md#churro-changes). Draw
the Nano-Fit and ADG7421F footprints from manufacturer drawings. Stored
8 September results: zero ERC, 24 DRC findings, unrouted. Outline, mounting,
copper and connector fit are still to do.

Sources: [netlist](../../hardware/churro/output/full-netlist.xml) ·
[schematic status](../../hardware/churro/schematic-status.md) ·
[earlier circuit rationale](../../hardware/churro/history/pre-readable-2026-09-08/schematic-status.md) ·
[TPS2663](https://www.ti.com/lit/ds/symlink/tps2663.pdf) ·
[INA228](https://www.ti.com/lit/ds/symlink/ina228.pdf) ·
[ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf) ·
[TCAN3413](https://www.ti.com/product/TCAN3413) ·
[Foinse research](../archive/architecture/implementation-reference/08-foinse-can.md) ·
[FD study](../archive/architecture/2026-09-18-review-investigations.md#4-can-fd-and-servo-investigation) ·
[vehicle boundary](../../interfaces/ogma-foinse-propulsion-boundary.md)
