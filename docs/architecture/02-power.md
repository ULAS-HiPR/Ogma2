# 02 Power

Updated 8 December 2026, with D-27Nov.2, D-1Dec.2, D-1Dec.5, D-1Dec.9, D-1Dec.10 and D-2Dec.1 (all in the sheets
and on the board).

One 2S Li-ion pack (21700 cells by default, [D-2Nov.6](../../decisions.md))
feeds two things: the logic chain and the pyro outputs (no servos, D-19Nov.2). Logic goes
through the Croí eFuse U101, a 4.0 V buck and two LDO domains (D-27Nov.2). Pyro
energy leaves before U101 through its own fuse, so an output fault can't pull
down the flight computer (D-6.1). On the rail, Churro feeds Burrito from the
ground umbilical instead of the pack (D-2Nov.7), on the same J101 lead
(D-27Nov.3); Burrito sees the same input either way. USB powers nothing
(D-1Dec.9).

## Battery to everything

Solid lines carry power; dashed lines are enables.

```mermaid
flowchart TB
  BAT["2S pack · 8.4 V full
J101: the pack or Churro's AV lead"] --> Q["Q101 reverse blocking"]
  Q --> TAP(("ENERGY_TAP"))
  subgraph LOGIC["Logic power"]
    direction TB
    U101["U101 TPS26630 eFuse
≈6.0 A · auto-retry"] --> SH["R7101 5 mΩ shunt
INA228 0x40 (Rev A: INA237)"]
    SH --> BUCK["U1301 TPSM63603
4.0 V buck"]
    BUCK --> DOM["Two LDO domains
see next diagram"]
  end
  subgraph ENERGY["Output energy, outside U101"]
    direction TB
    F61["F6101 pyro fuse"] --> ARM["J6101 arm"] --> PY["3 × TPS1H100 ≈2.0 A
pyro channels 1–3"]
  end
  TAP --> U101
  TAP --> F61
  J103["J103 enable loop
open = off"] -.-> U101
  HOLD["PE14 FC_POWER_HOLD
launch detect to LANDED
RC carries it ≈1 s"] -.-> U101
  HOLD -.-> CHU["Churro AV eFuse U1001
via J102 pin 6, EXT_IO1"]
```

- **Thresholds (U101):** start 6.63 V, stop 6.20 V, over-voltage 8.99 V, all
  nominal. Tolerance and sag set the real range; 2S doesn't promise a 6 V start.
- **J103** is the FC battery enable. Open means off, but upstream circuits stay
  live. It is not a disarm. C1006 on the enable is 4.7 µF, which rides J103's
  loop through chatter before launch detect (D-1Dec.5).
- **Enable hold (D-6.3, D-2Nov.4, D-2Nov.18):** after launch detect, PE14 holds
  `BAT_SHDN_N` and, over J102 pin 6 (`EXT_IO1`), Churro's AV enable high, so a broken
  enable wire or plug can't switch the computer off in flight. An RC (330 Ω,
  470 µF, with the hold line's 1 MΩ pull-down) keeps both above 2 V for about 1 s after
  PE14 lets go (≥0.75 s worst case), longer than Burrito's worst-case 550 ms
  restart; firmware re-asserts within 50 ms of a reset when the checkpoint says
  in flight. Released at LANDED plus a delay, or at a maximum flight time.
- **Auto-retry (D-6.3):** U101 and Churro U1001 restart after an over-current
  instead of latching off for the rest of the flight.
- **Energy tap (D-6.1, D-2Nov.5):** after Q101, confirmed, with 100 nF and 10 µF
  at Q101's drain (D-2Nov.15). When U101 shuts down it turns Q101 off too, but
  Q101's body diode still feeds the tap (one diode drop) and still blocks a
  reversed pack. The servo regeneration case went with the servos
  (D-19Nov.2); the rest of this bullet is kept as history. Churro-fed, Churro's ideal diodes block that path
  (D-2Nov.7), so the logic load (under 150 mA in pad mode) and the servo bulk
  absorb it: back-drive test at 8.4 V and the lowest logic load, against the
  TPS2121 trip and U101's 8.99 V over-voltage. The trips stay as drawn until
  that test; if the bus reaches them, fit the DNP bulk on `SERVO_VBAT` or raise
  them. No clamp: it would have only 2% to work in (D-2Nov.17).
- **USB** carries data only and powers nothing: the TPS2121 mux U1101, the
  bootstrap supply U1102 and its logic, and the USB limiter U4401 went with
  D-1Dec.9. Service over USB needs the board powered from J101.

## Regulated domains

```mermaid
flowchart TB
  K["4V_PRE · U1301"] --> H["U1401 LM73100
on whenever 4V_PRE is up"]
  H --> HI["CORE_HELD_4V
C1403 1000 µF · ≈1.1 ms at 400 mA"]
  HI --> F["U1701 TPS7A91
FLIGHT_3V3 · 3.352 V"]
  F --> FM["Flight MCU, supervisors
5 sensors direct"]
  F --> VB["Schottky + 100 µF
flight VBAT (D-6.4)"]
  K -.->|"R1205 / R1211 divider"| CL["U1501 limit · 351–449 mA
FLIGHT_COMMS_EN, on by default"]
  K --> CL
  CL --> C["U1801 TPS7A91
COMMS_3V3 · 3.352 V"]
  C --> CM["Comms MCU, USB"]
  F --> SV["Local limits:
U501 → CAN
U7001 → J102 external port
NOR and sounder direct"]
  C --> GR["GNSS and radio direct,
no gates"]
```

Two domains, so a comms-regulator fault can't also take recording and CAN
([FF-01](../../interfaces/flight-fault-contract.md)). Both still share the battery, buck, ground
and PCB; they are not independent computers. A current limiter is not
over-voltage protection: a shorted regulator pass element needs its own check.
D-27Nov.2 (decided 1 Dec) removed the third domain: the services LDO (U1901)
and limiter (U1601) are gone, `3V3_OPTIONAL` and `NOR_3V3` are now `FLIGHT_3V3`, and GNSS and radio sit straight on
`COMMS_3V3`. Measure the load on `FLIGHT_3V3` against the LM73100's 5.5 A and C1403's hold-up (PWR-01) on the first
PCBA.

The comms branch is on by default: `FLIGHT_COMMS_EN` comes from a divider on `4V_PRE` (R1205 100 kΩ over R1211
220 kΩ, about 2.75 V) straight to U1501, so comms stays up with `FLIGHT_3V3` dead; the flight MCU pulls it low to
shed or retry the branch (D-1Dec.2, D-2Dec.1).

| Case | Survives | Lost |
| --- | --- | --- |
| Comms MCU, branch or regulator fault | Flight, sensors, NOR, CAN, monitoring | GNSS, radio, USB |
| CAN or external-port limiter trips | Flight, sensors, NOR, comms | That branch only; the flight MCU restarts it |
| Flight MCU reset | Comms; committed records | Fresh flight state; flight-owned enables return to off |
| Battery cut at J101 under ≈0.2 ms (calculated 22 Dec; was "supply dip under ≈1 ms") | Everything | Nothing |
| Longer battery cut | The checkpoint in backup RAM, for seconds | Both MCUs restart: flight reset released ≈50 ms after the contact closes; GNSS cold start ([battery path](../reviews/2026-12-22-battery-path.md)) |
| Source, buck or ground failure | Only independently powered systems | Everything on the board |

## What capture changed

| Item | Change |
| --- | --- |
| Comms limiter | U1501 before U1801; R1504 = 66.5 kΩ 1% |
| Services limiter | Removed (D-27Nov.2); was U1601 / R1604 / `SERVICE_POWER_EN` (PE8) |
| LDO set points | R1701/R1801 = 32 kΩ 0.1% over 10 kΩ 0.1%: 3.360 V on both (R1901 removed with U1901, D-27Nov.2) |
| Core enable | Remove U1203; U1401 EN/UVLO from a divider on 4V_PRE (D-6.5) |
| USB limit | U4402 removed at capture; U4401 and the mux U1101 went with D-1Dec.9 |
| Comms branch enable | `FLIGHT_COMMS_EN` from the `4V_PRE` divider straight to U1501 (D-1Dec.2, D-2Dec.1); `COMMS_BRANCH_EN`'s selection logic is gone |
| Buck input | U1301 on `VBAT_PROTECTED`, no mux (D-1Dec.9) |
| Hold-up | C1403 = Nichicon PCW0J102MCO1GS, 1000 µF / 6.3 V (the AISHI SVZ of D-8Dec.3 went with D-9Dec.2) |
| U101, U1001 | MODE to GND (auto-retry) |
| Enable bypass | C1006 4.7 µF (D-1Dec.5) |
| Enable hold | 330 Ω + 470 µF ≥6.3 V, `FC_POWER_HOLD` (PE14) pull-down 1 MΩ: SHDN above 2 V for about 1 s (≥0.75 s worst case) with both 22.1 kΩ pull-downs (D-2Nov.4, D-2Nov.18) |
| Energy tap | 100 nF + 10 µF ≥16 V at Q101's drain (D-2Nov.15) |
| Pyro fuse | F6101 for all three channels; F6102 went with D-1Dec.10 |

Full list: [capture specification](schematic-capture-spec.md#burrito-changes).

## Startup and branch restart

Flight starts; the comms branch comes up by default from its divider. CAN and
the external port start off and are enabled one by one. Flight can cycle the
comms branch by pulling `FLIGHT_COMMS_EN` low.

Branch recovery: switch a limited branch off for 100 ms, restart once, then
leave it off for that power session. The 100 ms is a bench starting point; set it from
measured discharge below the peripherals' reset thresholds. An in-flight restart
must respect the peer-loss contract. Never reset flight to repair a branch.

## Margins

| Quantity | Value (calculated) |
| --- | --- |
| LDO output, nominal / tolerance | 3.352 V / 3.310–3.394 V |
| TPS3808G33 release, upper bound | 3.194 V |
| Static margin / after 50 mV layout allowance | 116 mV / 66 mV |
| Allocation flight (services folded in, D-27Nov.2) / comms | 400 / 300 mA |
| 4 V power / ideal LDO dissipation | 2.8 W / 0.454 W |
| Hold-up of `CORE_HELD_4V` alone, 1000 µF from 4.0 to ≈3.55 V at 400 mA | ≈1.1 ms; it can't bridge a restart of U101 and the buck (≈28 ms) |

Switch drops happen at the LDO inputs; check headroom there. Keep ≥10 µF
effective capacitance at each LDO after derating. Every consumer must tolerate
3.394 V plus measured overshoot. Hold-up does not bridge the 5–10 ms TPS2553
latch delay or a final NOR flush. The buck must ride through a contained
branch fault without resetting flight.

## Local limits

| Branch | Setting | Limit (calculated) | Restart |
| --- | --- | --- | --- |
| CAN U501 | R502 113 kΩ (D-10Dec.1) | 207–270 mA | Flight enable |
| External port U7001 (`EXT_3V3`) | R7004 210 kΩ | 109–152 mA | `CHURRO_RETURN_EN` (PE12) |
| Comms U1501 | R1504 66.5 kΩ | 351–449 mA | On by default; flight pulls it low |

After D-27Nov.2 the NOR has no limiter of its own and the services limiter is gone: a NOR fault is limited
only by the LM73100's 5.5 A and the LDO's own current limit, which is why the flight-rail load and the
EX-01 / EX-03 interruption envelope are measured on the first PCBA.
[Load ledger](justifications/power-domains.md#loads-and-limiter-coordination).

## USB

USB carries data only; it powers nothing on Burrito (D-1Dec.9). A download or
service session runs with the board powered from J101. The earlier USB power
modes went with the mux.

## Battery sizing

Workhorse: 2S Li-ion in metal-can cylindrical cells, 21700 by default; no LiPo
(EuRoC LV-0300, D-2Nov.6). The pack alone must last ≥6 h on the rail (LV-0320)
plus the flight and recovery. At the ≤150 mA pad-mode target that's ≈0.9 Ah for
the six hours, well inside one 21700 per series cell; measure the real pad
current on the first PCBA (D-6.8). The umbilical carries the pad load when it's
plugged in, but it's margin, not the budget. Kármán overlay: 2S 8 Ah reference,
≥30 Wh usable at installed temperature, load and UVLO; 8 h active plus 4 h
recovery needs 29.69 Wh with assumed losses and 0.10 W overhead. The 65%
usable-to-nameplate figure is an assumption. Actuator energy is extra.
[Energy calculation](justifications/power-domains.md#usb-and-endurance).

First PCBA: measure startup, droop, fault recovery, noise, temperature and
energy per mode.
