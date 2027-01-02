# 08 Churro and the vehicle CAN link

Updated 28 December 2026 for Churro Rev A. The design this chapter described before, with a 6S pack, two protected
branches and an umbilical that fed the loads, was replaced on 14 December (D-14Dec.5, D-14Dec.7, D-14Dec.10); it stays
in this file's git history.

Churro (Foinse2) is a power board with no MCU. It charges the three 2S packs from the
umbilical's 5 V, passes the AV pack to Burrito through a shunt, and carries the monitors
Burrito powers and reads. [Its README](../../hardware/churro/README.md) lists the parts,
files, checks and bench tests. The CAN link to Fajita stays two-node Classical CAN at
500 kbit/s for Rev A.

## Power and monitoring

Thick lines feed a load all the time. Thin lines only charge, on the rail.

```mermaid
flowchart TB
  UM["Ground umbilical
5 V, pulled at Go"] --> IN["J401 · reverse block
5 A fuse · TVS"]
  IN --> U1["U101
charger"]
  IN --> U2["U201
charger"]
  IN --> U3["U301
charger"]
  U1 -->|"J601"| AV["AV pack
2S"]
  U2 -->|"J602"| ACT["Actuator pack
2S"]
  U3 -->|"J603"| CP["CATS Vega's pack
2S"]
  AV ==>|"Churro's shunt
and J604"| B["Burrito
J101"]
  ACT ==>|"valve servos
25 A slow fuse, key"| F["Fajita's and the
e-regs' valves"]
  ACT -->|"a small fuse each"| E["Fajita and the
two e-regs"]
  ACT ==>|"ACT
25 A fuse, arm key"| S["Salsa"]
  CP ==> V["CATS Vega"]
```

- **Every pack feeds its own load all the time (D-14Dec.7).** The umbilical only
  charges, so pulling it at Go stops the charging and switches nothing over.
- **PROP and ACT don't pass through Churro (D-14Dec.10).** They leave the 2S actuator
  pack through time-delay fuses at the pack, in the harness. PROP is four feeds
  (D-1Jan.2): the valve servos' wire, 25 A and then a key on the access panel, and a
  small one each for Fajita and the two e-regs, which stays on. ACT goes to Salsa through
  Salsa's arm key, 25 A (D-14Dec.13), and its connector carries 40 A (D-28Dec.1).
  Nothing on Churro switches any of them. A small fused lead brings that pack to
  Churro for its charger and its voltage reading. The servos run straight off 2S, with
  no converter at the load (D-14Dec.5).
- **The AV path has no fuse or eFuse on Churro (D-14Dec.14).** The fuse at the pack end
  protects the lead; Burrito's own U101 protects Burrito, and its J103 loop switches it.
- **Charging (D-14Dec.9).** One standalone BQ25886 per pack, set by resistors, with no
  I²C. Each takes at most 1.01 A, so the three draw 3.0 A of the 5 A fuse (D-16Dec.5),
  and each stops below 0 °C and above 60 °C (D-16Dec.3). They hold full packs on the
  rail; they don't balance them. The CATS Vega's pack is charged at its own lead, never
  through the Vega (D-14Dec.6, LV-0430).
- **Monitoring needs Burrito; power doesn't.** `EXT_3V3` on J102 powers an INA237 per
  pack, an ADS1115 (the three pack temperatures and the 5 V bus) and a TCA9535 (each
  charger's status, and three LEDs that Burrito writes, D-14Dec.12). If Burrito or J102
  is gone, the packs still charge and feed their loads, and the readings go unknown.
- Burrito's own monitor (0x40) measures logic current; pyro current isn't measured
  since 06c went (D-27Nov.2). The bus is flight I²C4 (PB8/PB9, `EXT_SCL` / `EXT_SDA`)
  at 100 kHz; the addresses don't clash (IR-1).
- No MCU, CAN endpoint or converter. Churro keeps the interface rules in its
  [requirements](../requirements/churro.md), so no Churro change reaches Burrito (B-36).

Burrito's side: J101 (Nano-Fit) takes VBAT and GND, the same lead as a pack. J102 (6-pin
JST GH) is 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 `EXT_IO2` (the TCA9535's INT, D-16Dec.4)
and 6 `EXT_IO1` (the power hold, which Churro no longer uses, D-14Dec.8) (D-27Nov.3,
D-1Dec.5); an I²C sensor can plug in instead of Churro. The CAN reference must never
become the actuators' return: Burrito puts a series part in each reference (D-21Nov.11,
B-39).

| Block | Parts | Still to decide or measure |
| --- | --- | --- |
| Umbilical input | J401 Micro-Fit 430450200; Q401 Si7129DN against a reversed supply (D-19Dec.1); F401 5 A; D401 SMBJ6.0A; C401 100 µF | The pull-away at the skin (vehicle owner); the ground supply |
| Chargers | U101 AV, U201 actuator, U301 CATS, all BQ25886 | Pack current with the bus shorted; a 6 h hold with Burrito's load |
| Pack leads | J601 AV, Nano-Fit 1053131104 (D-31Dec.2); J602 actuator and J603 CATS, Micro-Fit 430450400. All three: pack +, GND, thermistor, GND | The fuse at each pack's end (Jay) |
| Burrito's supply | R501, 5 mΩ; J604 Nano-Fit 1053131102, to Burrito's J101, the same plug at both ends (D-31Dec.2) | The hot-plug ring; C602 is fitted only if it passes 11 V (D-16Dec.7) |
| Monitors | INA237 0x41 (AV), 0x44 (actuator), 0x45 (CATS); ADS1115 0x48; TCA9535 0x20 | Gains and temperatures, calibrated per board |
| Link to Burrito | J605 JST GH, six contacts, to J102 pin for pin | — |

| Situation | What's true |
| --- | --- |
| Burrito or J102 absent | The packs charge and feed their loads; no monitoring |
| I²C stuck or a sensor reset | Readings unknown or stale; power unaffected |
| Umbilical out | Charging has stopped; every pack keeps feeding its load |
| `EXT_IO2` low | A charger's status changed, which isn't always a fault: read 0x20 (D-16Dec.4) |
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
own loop, own ACT feed"]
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
layout and stale timeout, the longest real harness, and return-path checks.

## Capture

Churro Rev A is captured, placed and routed (17 December), from
[its own capture specification](../briefs/churro-capture-spec.md); its files and checks
are in [its README](../../hardware/churro/README.md). Burrito's CAN circuits are on its
board.

Sources: [the 14 December pass](../briefs/churro-2s-pass.md) ·
[ADS1115](https://www.ti.com/lit/ds/symlink/ads1115.pdf) ·
[TCAN3413](https://www.ti.com/product/TCAN3413) ·
[Foinse research](../archive/architecture/implementation-reference/08-foinse-can.md) ·
[FD study](../archive/architecture/2026-09-18-review-investigations.md#4-can-fd-and-servo-investigation) ·
[vehicle boundary](../../interfaces/ogma-foinse-propulsion-boundary.md)
