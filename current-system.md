# Ogma 2 current system

Updated 28 December 2026. Decisions live in [decisions.md](decisions.md); this
file states what is true now. Burrito's schematic is captured from the
[capture specification](docs/architecture/schematic-capture-spec.md) (21 November;
[status](hardware/burrito/schematic-status.md)), with the 1–4 December decisions in its sheets.
Its board is placed island by island at 60 × 126.95 mm (D-3Dec.5) and routed one subcircuit
at a time (D-4Dec.7): KiCad 10 DRC 0 errors and 0 unconnected on 9 December, ERC 0 errors
on 7 December, on `main`. The Rev A order (five boards, JLC Standard PCBA) is set up but not
placed: the boards carry stocked alternates of five parts (D-9Dec.2–5, D-21Dec.1,
[alternates](hardware/burrito/alternates.md)) and through-hole CAN connectors (D-9Dec.6); JLC
places 402 parts per board and 10 are fitted by hand (D-9Dec.7, D-10Dec.1). Churro Rev A is captured, placed and
routed (60 × 48 mm, four layers) and its fab set is exported, not ordered (D-17Dec.1–3, D-21Dec.2). No firmware or flight release exists.

## The system

Ogma 2 is HiPR's workhorse flight computer. It owns two boards:

| Board | Name | Job |
| --- | --- | --- |
| Croí2 | Burrito | Flight computer: sensing, estimation, mission state, recording, three pyro outputs on one arm, CAN; separate comms processor for GNSS, radio and USB |
| Foinse2 | Churro | MCU-less power board: three identical 2S charge channels (AV, actuator, CATS Vega) and their monitoring; PROP and ACT leave the actuator pack through their own fuses in the harness, not through Churro; the umbilical only charges (D-14Dec.5–D-14Dec.10) |

Fajita, the propulsion controller, is ours too since 20 November, as its own
project (D-20Nov.2); it governs itself. The two e-regs, one a tank, are their own
boards beside the valves (D-21Nov.10) and share one CAN line to Fajita
(D-31Dec.3). The active board, Salsa, runs roll
control and the grid fins in a closed loop, on its
own CAN bus from Burrito, powered from the 2S actuator pack's ACT feed, fused at
the pack and through its own key, not through Churro (D-2Nov.8, D-5Nov.3, D-14Dec.10); at IREC it also drives Ériú's nose canards (D-21Nov.7). It is
designed with the build group from 19 November. The CATS Vega is the
independent COTS recovery set (D-18Nov.2). The groundstation and payloads are
external. Start with the [system tour](docs/architecture/system-tour.md).

## Rules that constrain the design

- Two processors (D-6.12): flight and comms. They separate timing from
  communications; they are not redundant. The flight MCU must complete the
  mission with the comms MCU held in reset.
- Only the flight MCU commands the pyro outputs. Radio, USB and CAN cannot.
- Pyro energy leaves before the Croí eFuse U101, at a tap after Q101, through
  its own fuse F6101 (D-6.1, D-2Nov.5). The servo branch is gone (D-19Nov.2). An
  output fault can't pull down logic power. Pyro energy then passes one external
  physical arm switch, J6101, for all three channels (D-1Dec.10).
- Three pyro channels are a core requirement (D-7.1; its servos went in D-19Nov.2). Each
  channel has a current-limited TPS1H100 high side (≈2.0 A) and a CSD17318 low
  side, driven from different GPIO ports (D-2Nov.1). One channel is energised at a time: one fire
  slot in firmware, since all three share F6101 (D-2Dec.2).
  Channels 1 and 2 are recovery; channel 3 is a third channel on the same arm,
  with no latch (D-1Dec.10). No channel ignites a motor: a staged vehicle brings
  a staging arm and latch back in a new revision.
- Recovery has two independent chains: Burrito's channels 1 and 2 on the AV
  pack through Churro, and the CATS Vega, COTS, on its own pack, with its own
  e-match for each event wired directly (D-18Nov.2; LV-0240, 0250).
- Before arming, firmware checks each low side against continuity; after
  arming, a high side that reads as leaking is never fired. The continuity legs
  are 3.9 kΩ, safe for any igniter with a no-fire current of 25 mA or more
  (D-2Nov.14).
- Burrito has no servos (D-19Nov.2): a one-off move uses a pyro channel or the
  payload's own electronics. A
  closed-loop actuator has its own processor and fast sensor (the active board
  adds its own magnetometer, D-5Nov.1), goes to neutral through a path that
  survives hung firmware, acts only on a fresh Active from Burrito (D-5Nov.2),
  and takes its actuator power from the 2S actuator pack's ACT feed, fused at
  the pack, through its own arm key, never from Burrito or Churro (D-2Nov.8,
  D-14Dec.10). Unpowered, its surfaces sit
  neutral by mechanical centring (D-21Nov.7).
- After launch detect, firmware holds Croí's battery enable on. An RC keeps it on for
  about 1 s (≥0.75 s worst case) if firmware lets go;
  after any reset in flight firmware re-asserts it within 50 ms; it releases at
  LANDED plus a delay or at a maximum flight time counted from the checkpoint's
  launch time (D-6.3, D-2Nov.4, D-2Nov.18, D-1Dec.5). U101 auto-retries; Churro's
  U1001 and then its fuse were removed (D-14Dec.8, D-14Dec.14): the pack-end fuse in the harness protects the AV lead. Before launch detect, 4.7 µF on the enable rides J103's loop through
  chatter (D-1Dec.5).
- After an in-flight flight-MCU reset, recovery resumes only through the
  [recovery logic](docs/architecture/10-recovery-logic.md).
- CAN is external and linear: two buses of two nodes each, 500 kbit/s Classical
  for Rev A. Bus 1 links Burrito and Fajita (FDCAN1); bus 2 links Burrito and the
  active board (FDCAN2), which Fajita never sees. Both transceivers share one
  standby line and one supply limiter (D-5Nov.3). CAN carries permissions and
  mode, slow state that survives Burrito's worst-case 550 ms restart, health, and
  commands the receiver drops to safe when stale; never a loop at loop rate
  (D-2Nov.9). On bus 2 Burrito sends Safe, Active or Abort with a counter at
  10–20 Hz, and stale means Safe (D-5Nov.2). Connectors are Harwin Gecko
  (D-18Nov.4).
- Foinse owns source entry and protection; Ogma is not a power distributor. Every
  pack is 2S (D-14Dec.5): AV, actuator and the CATS Vega's. The packs stay in the
  vehicle and charge through the umbilical (D-20Nov.1, D-14Dec.6); the umbilical
  carries the charge pair only, and each pack feeds its load all the time, held up
  by its charger on the rail (D-14Dec.7). Churro is three identical charge
  channels. PROP and ACT leave the actuator pack through fuses in the harness, not
  through Churro (D-14Dec.10), and the servos run straight off 2S
  ([14 Dec pass](docs/briefs/churro-2s-pass.md)). ACT goes to Salsa through its key.
  PROP is four feeds (D-1Jan.2): the valve servos' wire, through a key on the access
  panel, and a small one each for Fajita and the two e-regs. The Vega's pack is
  charged at its own lead, never through the Vega (LV-0430). The Vega takes 7–24 V
  (CATS manual §5.1.1), so its 2S1P P45B is usable from 8.4 V down to 7.0 V only:
  it flies fully charged.
- Battery, CAN, pyro and servo use keyed, locking board connectors. Bare-wire
  terminals live only on detachable development adapters.
- J101 takes one source: the pack or Churro (D-27Nov.3). USB carries data only; it
  powers nothing on Burrito (D-1Dec.9).
- Every extra component, processor, connector or mode needs a named function,
  failure boundary and test ([11 Verification](docs/architecture/11-verification.md)).

## Power path

2S source on J101 (the pack or Churro) → Q101 reverse blocking → `ENERGY_TAP`
(100 nF + 10 µF, D-2Nov.15), where the pyro feed branches off → U101 eFuse
(≈6.0 A, auto-retry) → 5 mΩ shunt → TPSM63603 4.0 V buck (no USB mux since
D-1Dec.9) → two TPS7A91 domains at 3.352 V (D-27Nov.2): flight, behind the
LM73100 held core and its 1000 µF (about 1.1 ms at 400 mA, to be measured), and
comms, behind the U1501 limiter. The comms branch is on by default, enabled from a
divider on `4V_PRE` so it stays up with `FLIGHT_3V3` dead; the flight MCU pulls it low to shed or retry
(D-1Dec.2, D-2Dec.1). NOR, CAN and the external port's
3.3 V run from FLIGHT_3V3, the last two behind their own limiters; GNSS and the
radio run from COMMS_3V3. Flight VBAT has its own Schottky and 100 µF (D-6.4). Sensors run from
FLIGHT_3V3 through 47 Ω links (D-6.6, D-2Nov.3); the magnetometer through 22 Ω.
The flight-core input enables whenever the buck is up (D-6.5).

The avionics pack is 2S Li-ion in metal-can cylindrical cells, 21700 by default;
no LiPo. It alone covers ≥6 h on the rail plus the flight (D-2Nov.6). Pad-mode
target ≤150 mA, to be measured.

J103 is the FC battery enable: open means off, upstream circuits stay live. It
is not an arm and not physical isolation. It is a Molex Micro-Fit 3.0 header,
single row, two circuits (43650-0215, D-22Nov.18). Nothing on Churro switches PROP (D-14Dec.10); AV is
switched by Burrito's own enable loop (D-14Dec.8). Charging is on board, through the
umbilical: a 5 V charge bus and one standalone BQ25886 boost charger per 2S pack, set
by resistors, with the pack and its load on the charger's BAT pin (D-14Dec.9,
[14 Dec pass](docs/briefs/churro-2s-pass.md)). The chargers hold full packs on the
rail; they do not balance them. Each charger's input limit is 1.01 A, so the three draw 3.0 A of
the 5 A fuse (D-16Dec.5); each stops charging below 0 °C and above 60 °C by its own TS window
(D-16Dec.3). The input is protected by a fuse and a TVS (D-14Dec.11). Three status LEDs (green, white, amber) sit on the TCA9535, the one
thing Burrito writes on Churro (D-14Dec.12). Fins and valves use the DFRobot SER0064
(5–8.4 V) straight off 2S. At the pack, the valves' wire is fused at 25 A, slow
(D-1Jan.2), and ACT at 25 A (D-14Dec.13).
ACT's connector on Salsa carries 40 A, because the lab's solenoids take 80 W each to open (D-28Dec.1).

## Parts (8 Sep CAD, with decided changes)

| Block | Selection |
| --- | --- |
| MCUs | STM32H563VIT6 flight; STM32H563RIT6 comms (D1; fitted at capture step 7). The Rev A boards carry the pin-identical STM32H563VGT6 for flight (D-9Dec.4) and the STM32H562RGT6 for comms (D-21Dec.1: the same die and pins without Ethernet and FDCAN2), 1 MB of flash each. Pins: the maps in `hardware/burrito/libraries/inputs`, re-allocated for the placement (D-22Nov.25): no off-by-default output on a pin pulled up from reset or driven by the ROM bootloader, no fire or arm net on a bootloader pin, no fire-chain pin beside another or a supply |
| Low-g IMUs | ST LSM6DSV32XTR (D-21Nov.16), TDK ICM-42688-P |
| High-g | ADI ADXL375BCCZ, ±200 g nominal |
| Pressure | Bosch BMP580 (D-8Dec.3; 300–1250 hPa: blind above about 9.2 km), TE MS560702BA03-50, separate buses |
| Magnetometer | MEMSIC MMC5983MA on I²C3, 100 Hz, non-essential (D-2Nov.11) |
| Recording | MX66L2G45GMI00, 256 MiB NOR; the Rev A boards carry the 128 MiB W25Q01JVSFIQ on the same footprint, as no 2 Gbit part could be bought (D-9Dec.2) |
| Radio | Wio-LR2021 (Seeed 100058045), vertical SMA; the C&T RF adhesive blade, SMA male, 868/915 MHz (D-14Dec.18) |
| GNSS | MAX-M10S-00B, external passive antenna via SMA (Taoglas TFX125.B, no U.FL in the path, D-14Dec.18); 80 km / 4 g / 500 m/s limits |
| Supervision | TPS3808 supervisors, TPS3430 earned-heartbeat watchdog |
| Current | Croí INA228 0x40 (logic path; the Rev A boards carry the INA237 at 0x40, D-9Dec.5); Churro: three INA237s, one per pack, 0x41 (AV), 0x44 (actuator), 0x45 (CATS); ADS1115 0x48 (the three TS nodes, D-15Dec.2); charger status and status LEDs on TCA9535 0x20 (D-14Dec.11, D-14Dec.12). The PROP INA228 and ACT INA237 went with D-14Dec.10 |
| Outputs | Per channel a TPS1H100 high side and a CSD17318 low side, three channels on the one recovery arm (D-1Dec.10); a stuck high side shows on the continuity reading (D-1Dec.11); no servo outputs (D-19Nov.2) |
| Churro power | 5 V umbilical input: a series P-MOSFET against a reversed supply (D-19Dec.1), fuse, TVS (6.0 V stand-off) and bulk (D-14Dec.11); three BQ25886 charge channels (D-14Dec.9), each with an 0805 at the SYS and BAT pins and 22 µF 1206s behind, four on SYS and one on BAT (D-14Dec.19). The ideal-diode stages and both LM5069s are gone (D-14Dec.5, D-14Dec.7, D-14Dec.10) |
| CAN | Two TCAN3413 transceivers wired straight to the flight MCU (D-1Dec.3: their logic pins are high impedance unpowered): bus 1 on FDCAN1 (PD1 / PD0), bus 2 on FDCAN2 (PA10 TX, PB5 RX); one standby line on PD15 and the PD10 CAN limiter for both (D-5Nov.3, D-22Nov.25) |
| Indication | Red/green readiness, comms amber, hardware power LED, magnetic sounder, PUI SMT-1028-T-2-R at 2.83 kHz (D-21Nov.20); a "peer heard" LED at each CAN connector (D-1Dec.6) |

## Interfaces

| Interface | Contract |
| --- | --- |
| Croí ↔ Foinse | J101 takes Churro's AV feed, the same lead as a pack (D-27Nov.3). J102 is a 6-pin JST GH external port (D-27Nov.3, D-1Dec.5): 1 `EXT_3V3`, 2 SCL, 3 SDA, 4 GND, 5 `EXT_IO2` (Churro's TCA9535 INT: read 0x20, D-16Dec.4), 6 `EXT_IO1` (power hold to Churro); an I²C sensor can plug in instead. Was the Samtec MPT/MPS-08 pair. The two leads never share a bundle (D-26Dec.1). |
| Pack or Churro, J101 | Molex Nano-Fit 1053111102; footprint from Molex drawing SD-105311-100 (capture step 15) |
| Pyro arm J6101 | The one arm for all three channels (D-1Dec.10), behind F6101: Molex Mini-Fit Jr. 39281023, 2-way, to an external maintained switch (D-21Nov.12). Must not mate the PROP or ACT harness connectors (no longer on Churro, D-14Dec.10) or the enable loops (D-19Nov.5) |
| Outputs J6601 | Micro-Fit 430450600: 1/2/3 high sides, 4/5/6 returns through each channel's low side |
| Servos J6602 | Removed (D-19Nov.2) |
| CAN J501, bus 1 | Harwin Gecko-SL G125-MV10605M2P, through-hole with 5 mm M2 board studs and nuts (D-18Nov.4, D-9Dec.6; was JST GH): 1 CAN H, 2 CAN L, 3 reference; no power. To Fajita, whose end has to match |
| CAN bus 2 | Harwin Gecko-SL G125-MV10605M2P (J502), same pinout, to the active board; reference set at capture (D-5Nov.3) |
| Umbilical J401 (Churro) | The 5 V charge pair only, on a two-way Micro-Fit 430450200 (D-14Dec.7, D-14Dec.9). The pull-away at the skin and its mechanism with the vehicle owner |
| Packs and Burrito's lead (Churro) | The avionics battery on J601 and the lead to J101 on J604 are Nano-Fit, 1053131104 and 1053131102; the actuator's pack on J602 and the CATS Vega's on J603 are Micro-Fit 430450400 (D-31Dec.2). On paper, no power plug fits another feed's socket on either board, except those two packs' (safe). The umbilical's plug in J103 is still to be tried ([09](docs/architecture/09-connectors-arming.md#mix-ups-to-design-out)) |
| Inter-MCU | Framed UART, 2 Mbaud |
| Service | USB-C (USB4105-GF-A) on comms, data only (D-1Dec.9); on Ériú a USB-C extension takes it to the access panel, its plug clamped to the sled (D-24Nov.18, D-1Dec.13); on the EuRoC rocket it stays in the av-bay (D-1Jan.1). The running firmware's USB writes settings and reads logs only; flashing needs the av-bay open (SWD, or the ROM bootloader with BOOT0 high at TP11), so nothing is flashed on the rail (D-21Nov.4, D-24Nov.18); TC2030 debug pads for both MCUs |

Full contracts: [power](interfaces/power-contract.md), [flight fault](interfaces/flight-fault-contract.md),
[reset and retained state](interfaces/reset-recovery-contract.md),
[Ogma/Foinse/propulsion boundary](interfaces/ogma-foinse-propulsion-boundary.md).
Firmware: [firmware interface](docs/firmware-interface.md).

## 19 November changes (D-19Nov.1–9)

- Vehicle, since 8 November: the grid fins sit below the recovery bay, merged
  with the RCS (two cold-gas solenoids) into one module that one active board
  drives (D-19Nov.6). The 14 October stack above is kept as history.
- Burrito has no servo outputs (D-19Nov.2). The freed pins are test pads: a
  timing strobe on PE10 and a reset memory on PA4 (D-19Nov.3; pins D-22Nov.25).
- No external pyro board (D-19Nov.7). Paired e-matches, if Recovery wants two
  from Burrito, share one channel (D-19Nov.8).
- The sounder beeps continuity and state at arming (D-19Nov.4).
- Power leads are tied to the sled right beside J101, J601 and J604; no pressed,
  glued or repaired contact flies (D-22Dec.1).
- JST GH leaves the vehicle harness for Gecko (D-19Nov.5); Burrito's J103 is a
  Micro-Fit instead, since no 2-contact Gecko exists (D-22Nov.18). Batteries and
  connectors get particular attention: they are where student vehicles fail.
- One USB-C per programmable board; no firmware over CAN (D-19Nov.9). The ports
  stay at the av-bay (D-21Nov.4); on Ériú, Burrito's reaches the access panel by
  an extension (D-24Nov.18, D-1Jan.1).
- Firmware writes the in-flight checkpoint first at launch detect, and PAD
  catches a missed launch (D-19Nov.1).

## Mission envelope

| Item | Workhorse | Kármán overlay |
| --- | --- | --- |
| Missions | 3–9 km; solid, hybrid, liquid | One sortie to ≥100 km and back |
| Endurance | ≥6 h on the rail plus flight (EuRoC); otherwise from measured loads and the vehicle timeline | 8 h powered + 4 h recovery reserve |
| Full-rate recording | Launch detect to LANDED + tail | ≥30 min |
| Service life | Inspected after each flight | 5 years, 25 flights |
| Pressure survival | Ambient to 9 km | Toward 0.01 Pa |

Shared provisional targets: powered −20 to +70 °C; 50 g quasi-static; 200 g
shock target; ≥±2000°/s rotation measurement; closed-bay splash only.
Independent recovery is required on early flights where Ogma has live recovery
authority; for EuRoC the mandatory CATS Vega is that set (D-18Nov.2).

Target vehicles, as said at the 14 October requirements meeting:

- **EuRoC, October 2027.** Liquid, about 6 m long, 7 in (178 mm; James, 22 Oct;
  Aerostructures AER-07, AER-11). Bottom up (Jay, 20 Nov): engine, tanks and
  COPVs, valve bay (e-reg, burst discs, relief valves, vent), grid-fin and RCS
  module, av-bay, recovery, nose and payload. Harness runs through a downcomer
  in the tanks, 15 mm inside (D-31Dec.4), with no raceways; pad-touched items sit in the lowest ≈1.8 m
  (AER-18). The 14 October stack is history. Armed on the pad before filling; nobody within 600 m once anything is
  pressurised; the umbilical charges the packs (D-14Dec.7) until it disconnects remotely at
  Go. EuRoC SRD Issue 1.1: ≥6 h on the rail (LV-0320); no LiPo (0300); a CATS
  Vega in every stage (0430); fully redundant recovery electronics with their own
  power, one set COTS (0240, 0250); switches, connectors and batteries touched
  on the pad reachable from the ground, no ladders, opposite the rail
  (0260–0280, 0310, 0540–0550). Drogue at or near apogee, main at or below
  450 m AGL (0350, 0370; D-18Nov.5). Antennas inside the skin need a 360°
  non-carbon RF window at least two calibres long (0780–0820). Active control
  stays dormant until at least 1500 m AGL without flight history (0680). Open:
  where the packs and arm switches go (the av-bay is above the tanks), how far
  the charges sit from Burrito (Seán, 18 Nov: the recovery bay may be well above
  the av-bay; James to confirm), and whether LV-0690 makes roll control
  redundant.
- **IREC: Ériú.** SRAD solid O motor to 30,000 ft; tubes 156.4 mm outside,
  152.4 mm bore. The recovery bay sits above the av-bay; the nose carries the
  canards and Cornstar. The av-bay's contents must pass a Ø111 opening at the
  RADAX lugs, so they fit Ø109 (Ø104 inside the sheath), and the bay is 321 mm
  between lug faces today (Notion, Ériú av-bay requirements, Rev 1.3, measured
  from the CAD). Flies Burrito, Churro and Salsa without Fajita, as the flight
  test of our core before EuRoC (D-20Nov.3); Salsa drives the nose canards
  (D-21Nov.7). The CATS Vega is primary and the official altitude logger, and
  Burrito fires the redundant chain (D-24Nov.20). The access panel sits on the
  av-bay itself, reached from ESRA's stepladders (D-24Nov.21). IREC 2027 DTEG
  REV P1 (15 Oct 2026) applies. Cornstar, the
  heated payload in the nose, is independent: its own pack, launch detect,
  switch and logging, and no wires to Ogma. The canard servos and their leads
  keep clear of its hot module.

Burrito is 60 × 126.95 mm, single-sided (D-1Dec.1, D-3Dec.5). Churro, the power board, is 60 × 48 mm, four
layers on JLC7628, its length from placement (D-10Dec.2); Salsa and Fajita are 80 mm wide (D-21Nov.6). In Ériú's av-bay (D-14Dec.1) Burrito and the CATS Vega face
outwards on opposite sides, and Churro and Salsa slide into rails inside one printed structure: 4 mm of bare PCB
along both short edges, every connector horizontal on a long edge. Churro also has two plated M3 holes with GND
rings, top right and bottom left, inboard of the rail bands (D-15Dec.3, replacing D-14Dec.3's none); H1, top right,
takes no washer (D-16Dec.2). Its back carries Burrito-style art over its capped vias (D-16Dec.1). The bay fit
(321 mm, D-24Nov.19) is still to check. Burrito's six mounting holes
have GND rings; the sled mounts it on insulating standoffs or washers
(D-22Nov.11, D-1Dec.1).

## Fault and software policy

- Watchdog feeding requires progress of acquisition, estimation and phase policy.
  Comms, bulk recording and the magnetometer never gate it.
- Bound retries; disable persistent optional faults; never reset flight to
  restore telemetry. A sensor given up on has its bus pins parked.
- Record reset cause and supply evidence before initialisation clears them.
- Recording is append-only, checked and replayable; full rate from launch detect
  with a RAM pre-trigger (D-6.9). Telemetry is never the only record.
- The pad datum is tracked on the pad and frozen at launch detect; a reset never
  creates one. Nothing deploys before the barometric altitude has passed 100 m
  above it, or inertial evidence shows flight if both barometers are invalid
  (D-2Nov.13). Pad telemetry at 1 Hz shows arm, continuity, latch and power
  state. A test mode serves the recovery ground tests (D-2Nov.10): set by the
  configurator, it stays through resets and power cycles until the configurator
  ends it; the lamp never goes green, the sounder plays a test pattern at
  arming, and every frame says MODE: TEST, a no-go on the pad checklist
  (D-24Nov.18). On the EuRoC rocket the mode is read over USB before the av-bay
  is closed (D-1Jan.1). The in-flight checkpoint is
  written first at launch detect, and PAD catches a missed launch (D-19Nov.1).
- Initial budgets: 128 MHz, 1 kHz essential loop, 200 Hz estimation/policy,
  30% timing reserve. These are allocations, not measurements.

## State

| Item | State |
| --- | --- |
| Croí CAD | Schematic: 40 sheets, the 1 December decisions in (branch `apply-1dec`, merged) and D-4Dec.2–3 (capture steps 23–24); KiCad 10 ERC 0 errors, 25 warnings (22 the `Ogma2_Readable_Core` library-table path, 3 PWR_FLAG conflicts), 7 Dec. PCB: 447 footprints (R2312 added 10 Dec), 60 × 126.95 mm on six plated M3 holes, six layers on JLC06161H-3313 (D-22Nov.29), placed island by island (D-3Dec.5) and routed one subcircuit at a time (D-4Dec.7) under the layout rules in [standing-rules.md](standing-rules.md) (D-4Dec.13, D-7Dec.1–.5, .9); KiCad 10.0.7 DRC 0 errors, 0 unconnected (9 Dec), with the rules written for KiCad 10 (D-7Dec.10); front-silk pin-1 and cathode marks outside the part bodies (D-9Dec.7). 3D model: [`hardware/burrito/cad/Burrito.step`](hardware/burrito/cad/README.md) (D-7Dec.8). On `main`. Layout history: [project log](project-log.md). |
| Rev A order | Set up 9 Dec, not placed (D-9Dec.7). JLC: five boards, six layers, ENIG, filled and capped vias, Standard PCBA on the top side, stencil openings for the unpopulated pads (the hand-fit pads arrive tinned), parts placement confirmed by JLC, DHL Express DDP. JLC places 402 parts per board in 129 lines; 10 are fitted by hand (BZ9001, C1403, J101, J102, J501, J502, U1301, U2302, U4302, U4606) from Mouser, DigiKey and Seeed. About €1.9k for five complete boards; €2,358 with VAT and delivery for both boards ([basket sheet](docs/orders/2026-12-19-jlc-basket.md)). Files: [output/fab-2026-12-08](hardware/burrito/output/fab-2026-12-08) is out of date (D-17Dec.4, D-21Dec.1, .4, .5); `sh tools/export_fab.sh` makes the new set in KiCad 10; sources: [jlc-stock.md](hardware/burrito/jlc-stock.md). Held for Churro, to go as one JLC order with it; the test stand's PCBs join only if ready within one to two weeks (D-10Dec.4). No order before UL finance approves it (21 Dec); order by about 15 January to ship before China's new year holiday (5–13 February). |
| Churro CAD | Rev A, 31 Dec: five generated sheets, 115 parts (106 placed by JLC, C602 DNP, eight test points), 60 × 48 mm, four layers, routed by script ([layout](hardware/churro/layout/)); ERC 0, DRC 0 errors, parity clean, 0 unconnected (eight accepted library warnings). Every BOM line in JLC's stock on 21 Dec (D-17Dec.1, D-21Dec.2); the adversarial review's fixes in (D-17Dec.5–7, D-19Dec.1); fab set in `hardware/churro/output/fab-2026-12-17`, order lines in [jlc-order.md](hardware/churro/jlc-order.md); STEP and envelope in `hardware/churro/cad` |
| Known CAD gaps | Circuit 1 on Churro's Micro-Fits, against the picture in Molex's drawing (Open, 17 Dec); Churro's fab set, STEP files and pictures predate its Nano-Fits (D-31Dec.2); ten of Burrito's 3D models are drawn stand-ins and two are borrowed, several heights unverified ([list](hardware/burrito/libraries/3d/GENERATED.md)) |
| Firmware | [Firmware interface](docs/firmware-interface.md); build-pipeline brief v0.1.0 (Anav); no target code yet |
| Tests | Host checkpoint model only (12 tests); no hardware tests. Gates and campaigns in [11 Verification](docs/architecture/11-verification.md) |

## Next

1. Burrito: the adversarial review passes, four agents with one lens each
   ([prompts](docs/briefs/burrito-adversarial-review.md); the footprint, rating and assembly
   review before order, G1), ran on 9 Dec: no S1; Fable's pass and Seán's yes put eleven changes into Rev A before the order
   (D-10Dec.1, [brief](docs/briefs/burrito-revA-changes.md): all applied 10 Dec, checked on KiCad 9) ([reports and second check](docs/reviews/2026-12-09-burrito-revA/README.md)).
   Refilled, DRC and exported in KiCad 10 on 10 Dec. Next: `sh tools/export_fab.sh` in KiCad 10 before Christmas (Seán, 21 Dec), then, once UL finance approves, the JLC order (pad 1 of each part checked in the preview against `pin1-check.csv`),
   the hand-fit orders and the flight debug cable (J2301 pin 6 to pin 1 through 1 kΩ). Burrito limits each CAN reference (B-39, D-21Nov.11).
2. Churro: captured, placed and routed (Rev A, 60 × 48 mm); the pre-order pass of 17 Dec checked JLC's stock, the inductor land and the thermal vias (D-17Dec.1–4), and the adversarial review's fixes followed (D-17Dec.5–7), then reverse protection on the umbilical input (D-19Dec.1) and new shunts for R502 and R503 (D-21Dec.2), then Nano-Fits at J601 and J604 (D-31Dec.2), with no bench trial of the plugs (D-31Dec.1). Next: the last silkscreen pass and the fab set again, then the JLC basket with Burrito (D-10Dec.5); ready to order on 20 Dec (Seán's call, D-10Dec.4).
3. Anav: the recovery logic (D-6.11), his pyro-channel circuit against D-2Nov.1,
   and the barometer above 9 km (Open).
4. Jay and James: the sled's fit in Ériú's 321 mm bay (D-24Nov.19) and the panel
   on the av-bay (D-24Nov.21); the sled, with six insulated mounts
   for a 60 mm Burrito (D-1Dec.1), the leads to Churro (J101, J102) and a clamp
   for a USB plug (D-1Dec.13); Jay's OK to reimburse the order (D-1Dec.8); the e-reg's
   readings and PTs (D-21Nov.10); actuator and valve specs, and each
   valve's unpowered state; where the panel, packs, switches, Churro and the CATS Vega
   sit; the run length; how far the charges are from Burrito (the external pyro
   board row); the RF window. LV-0690: Jay reads it as covering only
   independently controlled bodies; the SRD's Section 7 text points the other
   way, so the officials' answer still decides one active board or two.
5. The active board, with the build group from 19 November: its phase table
   and its requirements from Radion and Sim Systems (controls' plan, as
   reported: LQR on the RCS, two solenoids, four fin servos and a lock servo),
   the IREC canards included (D-21Nov.7); its loads, which settle ACT's fuse and
   connector (25 A and 40 A now, D-28Dec.1); what the magnetometer has to deliver.
6. Order (D-1Dec.8): JLC Standard PCBA, five assembled, by card, with the cost for Jay.
   Burrito's is set up (State, above); Churro's follows its capture and layout.
7. First PCBA: functional blocks on inert loads, per
   [11 Verification](docs/architecture/11-verification.md#bench-tests-by-block).

History: [project log](project-log.md) and [archive](docs/archive/README.md).
