# System tour

Updated 9 December 2026.

Start here. Ogma2 is HiPR's workhorse flight computer: two boards we own,
**Burrito** (Croí2) and **Churro** (Foinse2), talking to **Fajita**, the
engine controller, ours too but its own project (D-20Nov.2). Burrito is
captured and laid out (60 × 126.95 mm, routed, DRC clean, 9 December; Rev A order set up); Churro's
CAD is the 8 September draft. Nothing is built or flown. What's settled is in
[decisions](../../decisions.md).

## The vehicle

```mermaid
flowchart TB
  AV["2S Li-ion avionics pack"] --> C["Churro / Foinse2
battery protection + monitoring
no MCU"]
  PROP["6S propulsion pack"] --> C
  UM["Ground umbilical
on the rail, pulled at Go"] --> C
  C -->|"protected 2S · J101"| B["Burrito / Croí2
flight computer"]
  C -->|"protected 6S · Micro-Fit"| F["Fajita
engine control, redlines, abort"]
  B <-->|"CAN bus 1 · 500 kbit/s"| F
  B -.->|"J102 · 3.3 V, I²C,
fault, power hold"| C
  B <-->|"sub-GHz radio"| G["Ground station"]
  A["External GNSS antenna"] --> B
  U["USB-C laptop"] <-->|"service and logs"| B
  B --> O["3 pyro outputs
behind one physical arm switch"]
  I["CATS Vega: independent COTS recovery
own cell, switch and e-matches"]
  N["Active board: RCS, grid fins
ACT feed via its arm key, own IMU and magnetometer"]
  B <-->|"CAN bus 2 · Safe / Active / Abort"| N
```

The dashed J102 line powers and reads Churro's monitors and carries its fault
and power-hold lines (D-27Nov.3); it never controls Churro's protection. The two packs keep separate positives and share ground. On
the rail the umbilical feeds them through per-source ideal diodes, and a charger
per pack tops each one up (D-21Nov.2); pulling it hands each feed to its pack
(D-2Nov.7).
Standalone, Burrito takes its own 2S pack on J101 instead of Churro: one or the
other, never both (D-27Nov.3). USB carries data only; it powers nothing
(D-1Dec.9). The active board follows the
D-2Nov.8 rules on its own CAN bus (D-5Nov.3), powered through Churro's ACT
branch (D-21Nov.1); it
is designed with the build group from 19 November. The CATS Vega is the COTS
recovery set (D-18Nov.2).

## The boards

| Board | Job | State |
| --- | --- | --- |
| **Burrito / Croí2** | Sensing, estimation, flight state, recording, three pyro outputs, a magnetometer, CAN; a comms processor for GNSS, radio and USB | 40 sheets, 446 footprints; 60 × 126.95 mm, six layers, routed; KiCad 10 DRC 0 errors (8 Dec) |
| **Churro / Foinse2** | Protected AV, PROP and ACT feeds from the packs or the rail umbilical; charges every pack; current, voltage and temperature (D-21Nov.1, D-21Nov.2) | The 8 September draft: 12 sheets, 113 parts, unrouted, 60 × 80 mm; the decided Churro is not drawn yet |
| **Fajita** | Engine-side sensing, valves, permissives, redlines, abort, its own recording | Ours since 20 November, as its own project (D-20Nov.2); this repository sets only the boundary |

Burrito and Churro sit side by side on the sled. Churro's AV feed reaches
Burrito on J101, the same lead as a pack, and its monitoring on J102, a 6-pin
JST GH (D-27Nov.3). Separate supports take the load.

## Inside Burrito

```mermaid
flowchart LR
  subgraph FLIGHT["Flight MCU · H563VIT6"]
    direction TB
    FS["Sensors: 2 IMUs, high-g, 2 barometers"]
    FM["Magnetometer, non-essential"]
    FN["256 MiB NOR recorder"]
    FO["3 pyro outputs"]
    FC["CAN to Fajita"]
    FS ~~~ FM ~~~ FN ~~~ FO ~~~ FC
  end
  subgraph COMMS["Comms MCU · H563RIT6"]
    direction TB
    CG["GNSS"]
    CR["LoRa radio"]
    CU["USB service"]
    CG ~~~ CR ~~~ CU
  end
  FLIGHT <-->|"UART 2 Mbaud"| COMMS
```

| Block | Parts | Why |
| --- | --- | --- |
| Flight processor | STM32H563VIT6 (STM32H563VGT6, 1 MB of flash, on the Rev A boards, D-9Dec.4) | Owns deadlines and every vehicle action; runs with comms held in reset |
| Comms processor | STM32H563RIT6 (D1; STM32H562RGT6 on the Rev A boards, D-21Dec.1) | Keeps GNSS, radio and USB off the flight schedule (two processors decided, D-6.12) |
| Sensors | LSM6DSV32X + ICM-42688-P, ADXL375 (±200 g), BMP580 + MS5607 | Independent buses; 47 Ω supply links so one dead short can't pull down the flight rail |
| Magnetometer | MMC5983MA on its own I²C bus, top end of the board | Heading and roll reference for roll control and the grid fins; never gates flight decisions (D-2Nov.11) |
| Recording | 256 MiB NOR, flight-owned (128 MiB on the Rev A boards, D-9Dec.2) | Evidence survives losing the radio |
| GNSS | MAX-M10S, external passive antenna | Position and time when valid; 80 km / 4 g / 500 m/s limits |
| Radio and service | Wio-LR2021 on SMA; USB-C on comms | Telemetry and ground service; ground link not yet tested |
| Supervision | TPS3808 supervisors, TPS3430 watchdog, internal RTC | Reset evidence; not a redundant computer |

Two processors on one board still share the battery, buck, ground and PCB.
Independent backup recovery is a separate vehicle job.

## Power

```mermaid
flowchart LR
  BAT["2S pack
or umbilical via Churro"] --> Q["Q101"] --> TAP(("ENERGY_TAP"))
  TAP --> E["U101 eFuse
auto-retry"] --> BUCK["4.0 V buck"] --> LDO["2 LDOs
flight · comms"]
  TAP --> PF["F6101 pyro fuse"] --> ARM["J6101 arm"] --> PY["Channels 1, 2, 3
high + low side"]
  EN["J103 enable"] -.-> E
  HOLD["Firmware hold
in flight, ≈1 s RC"] -.-> E
```

Logic goes through U101, a 4.0 V buck and two LDOs (D-27Nov.2): flight, which
also feeds NOR, CAN and the external port, the last two behind their own
limiters, and comms (GNSS, radio), so a comms fault can't take the recorder.
Pyro energy leaves before U101 through its own fuse, F6101, so a shorted
igniter can't switch the computer off. One channel fires at a time
(D-2Dec.2). In flight, firmware holds the enable on, and an RC
carries it through a restart; the eFuses restart after an over-current instead
of latching off; the flight MCU's backup memory has its own hold-up. Detail in
[02 Power](02-power.md).

Churro protects the raw packs and charges them through the umbilical
(D-21Nov.2); it doesn't regulate: Fajita and Salsa convert at the load
(D-21Nov.1). AV's continuous ceiling is 3 A (D2); PROP and ACT are rated at the
Churro review. On the rail it runs the vehicle from
the umbilical. Its protection works without Burrito; its monitoring doesn't.

## Switching on and arming

| Action | Connector | What it does | What it doesn't |
| --- | --- | --- | --- |
| Switch on | J103 enable loop | Turns on Burrito's battery entry | Disarm anything; isolate the pack |
| Arm | J6101 external switch | Connects energy to all three pyro channels (D-1Dec.10) | Switch the computer on |
| On the rail | Ground umbilical at Churro | Powers the vehicle and charges the packs (D-20Nov.1, D-21Nov.2); pulling it switches to the packs | Work before Churro Rev A: the umbilical entry and chargers are decided (D-22Nov.4–7), not drawn |
| In flight | Firmware hold | Keeps the computer on if J103's wire breaks, through a restart | Override a pulled battery |

J6101 is a Mini-Fit Jr. 39281023 to an external maintained switch
(D-21Nov.12); the switch isn't chosen yet, and for EuRoC it must be reachable
from the ground with the rocket on the rail. Arm state and continuity come over
USB and 1 Hz pad telemetry; no lamp shows them.
[09 Connectors](09-connectors-arming.md).

## What changed from the 8 September CAD

| Topic | 8 September CAD | Burrito now |
| --- | --- | --- |
| Comms MCU | H563VIT6, 100 pins | H563RIT6, 64 pins (D1) |
| Rails | Three 3.3 V domains | Two at 3.352 V, flight and comms (D-27Nov.2); comms restartable from flight |
| Servos | Three channels | None (D-19Nov.2): the active board runs the loops |
| Outputs | Three channels with one-shots, gates, high and low sides; no energy source | Three channels, each a TPS1H100 high side (≈2.0 A) and a CSD17318 low side on another GPIO port. One fuse and one arm for all three, no latch (D-1Dec.10). No one-shots or permit gates |
| Power path | Outputs after U101; latch-off eFuses; enable open = off | Energy tapped after Q101, before U101; auto-retry; firmware hold with a ≈1 s RC; VBAT hold-up |
| Sensors | Per-sensor switches and isolators | 47 Ω link per sensor; a magnetometer on I²C3 |
| Recording | Earlier format | 15 data pages + footer per sector; full rate from launch detect |
| Battery entries | Both provisions; J101 footprint missing | J101 takes the pack or Churro (D-27Nov.3); Nano-Fit footprint drawn (capture step 15) |
| Churro | Pack feeds only | Umbilical entry with four ideal-diode stages and damping; AV pack readout; an ACT branch beside PROP from one 6S actuator pack; a charger per pack (D-21Nov.1–D-21Nov.3, D-22Nov.4–7); not drawn yet |
| CAN | 500 kbit/s Classical, two nodes | Unchanged for Rev A; what it may carry is now a rule (D-2Nov.9) |

No target firmware exists yet; the 12 host checkpoint tests are a model, not
firmware. A full 256 MiB download over the inter-MCU UART takes at least
22.4 minutes. Pins and sequences for firmware:
[firmware interface](../firmware-interface.md).

## Connectors

Manufacturer photos and renders, not our hardware. Part numbers and cavity
drawings govern the harness.

| Visual | Selected part and use |
| --- | --- |
| ![Molex Nano-Fit 1053111102](https://www.molex.com/content/dam/molex/molex-dot-com/products/manual/en-us/images/105/105311/1053111102_hires.jpg?wid=480&hei=327) | **Nano-Fit, 2.5 mm, two contacts.** Burrito J101 standalone 2S and Churro J101 AV pack. Board **1053111102**, mate **1053071202**. Footprint drawn on Burrito (capture step 15); missing on Churro. [Molex](https://www.molex.com/en-us/products/part-detail/1053111102) |
| ![JST GH connector family](https://www.jst-mfg.com/product/images/pict/GH.jpg) | **JST GH, 1.25 mm.** Six-contact **BM06B-GHS-TBT**: Burrito J102, the external port: 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 fault from Churro, 6 power hold to Churro (D-27Nov.3, D-1Dec.5); it replaced the Samtec MPT/MPS-08 pair. Two-contact **BM02B-GHS-TBT(LF)(SN)** / **GHR-02V-S**: Churro J103/J104 source enables in the 8 September draft (Burrito's J103 is a Micro-Fit 3.0 43650-0215 since D-22Nov.18; Churro's follow unless Seán says otherwise). CAN J501 and J502 are Harwin Gecko-SL **G125-MS10605M2P** (D-18Nov.4, capture step 5). Four-contact **BM04B-GHS-TBT(LF)(SN)** / **GHR-04V-S**: Churro J601 probes. [JST family and exact variants](https://www.jst-mfg.com/product/index.php?series=105) |
| ![Molex Micro-Fit 430451000 ten-contact header](https://www.molex.com/content/dam/molex/molex-dot-com/products/manual/en-us/images/430/43045/0430451000_hires.jpg?wid=480&hei=327) | **Micro-Fit 3.0.** Photo: the ten-contact **430451000**, the family's look (Burrito's J6602 was removed, D-19Nov.2). Exact variants in use: J6601 six-contact **430450600 / 430250600**, three-pyro output harness; Churro J201 four-contact **430450400 / 430250400**, PROP input; J701 two-contact **430450200 / 430250200**, protected PROP output. The pyro arm J6101 (Mini-Fit Jr. 39281023) must not mate this two-contact part. [Ten-contact part](https://www.molex.com/en-us/products/part-detail/430451000) |
| ![GCT USB4105 render](https://cdn.gct.co/products/USB/USB4105/USB4105_0_3D-Render.png) | **GCT USB4105-GF-A**, USB-C USB 2.0 service socket, Burrito J4401. Data only; it powers nothing (D-1Dec.9). Footprint matches the library since capture steps 11 and 11c. [GCT](https://gct.co/connector/usb4105) |
| ![Amphenol 132134 SMA jack](https://s3.us-west-2.amazonaws.com/catsy.582/132134.jpg) | **Amphenol 132134**, vertical through-hole, 50 Ω standard SMA jack. Burrito J4501 GNSS and J4601 radio. Passive GNSS baseline; identical sockets need distinct retained leads. [Amphenol](https://www.amphenolrf.com/en-us/part/132134/662/) |
| ![Tag-Connect TC2030-CTX-NL programming cable](https://www.tag-connect.com/wp-content/uploads/2018/03/tc2030-ctx-nl-programming-cable-380x253.jpg) | **TC2030-NL-FP** six-pad/locating-hole patterns at J2301/J4201, separate MCU debug. No mounted header. Shown **TC2030-CTX-NL** cable connects six spring contacts to Cortex ten-contact debug. [Tag-Connect](https://www.tag-connect.com/product/tc2030-ctx-nl-6-pin-no-legs-cable-with-10-pin-micro-connector-for-cortex-processors) |

Same family isn't a safety key: Churro's two-contact enable plugs and the two
SMA sockets can be swapped, and the pyro arm J6101 must not mate with Churro's
J701 or the enable loops (D-19Nov.5). Churro's umbilical connector J801 is chosen with the
vehicle owner. Harnesses need cavity-numbered drawings, wire-matched contacts
and strain relief. [Connector inventory](09-connectors-arming.md) ·
[assembly notes](justifications/interfaces-and-installation.md).

## What's next

1. Anav reviews the recovery logic and his pyro-channel circuit.
2. Answer the open rows in [decisions.md](../../decisions.md): EuRoC access for
   packs and arm switches, the RF window, LV-0690, the external pyro board, the
   umbilical, igniters, arm-switch parts, the CATS Vega's buyer.
3. The active board, from its requirements, with the build group.
4. Burrito: review and merge the routed board, then the footprint, rating and
   assembly review before order (G1) and the order (D-1Dec.8). Churro: its
   scope and date, then capture from the [specification](schematic-capture-spec.md).
5. First board on inert loads, per [11 Verification](11-verification.md);
   firmware bring-up; radio range test.
