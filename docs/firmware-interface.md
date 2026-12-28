# Firmware interface

**2 November 2026, amended 18 and 22 November.** The hardware interface for Ogma 2's two firmware images: every
pin by function, the sequences that touch hardware, and the budgets. It replaces
the [7 September handoff](archive/firmware-handoff-2026-09-07.md), which
described the 8 September CAD and had three layers of later changes stacked on
top. Where this page and [decisions.md](../decisions.md) disagree, the decisions
win; the [capture specification](architecture/schematic-capture-spec.md) has the
circuit detail. No target firmware exists yet. Anav owns the firmware.

**Decided 1 December 2026, in the sheets since 2 December:** channel 3 is a plain third channel on the recovery arm, so
the staging latch, its gate and their pins go: `NEW_FLIGHT_CLEAR_REQUEST` (PD7), `STAGE_INHIBIT_LATCHED` (PE0)
and `STAGING_ARM_SENSE` (PD6) (D-1Dec.10). Two CAN "peer heard" LEDs on PE3 (pad 2) and PC1 (pad 16; PE8 until D-4Dec.2)
(D-1Dec.6). The external port's input `EXT_IO2` is on its own flight pin, PC0 (pad 15); from Churro it is the TCA9535's INT, low until the port at 0x20 is read (D-16Dec.4), and I²C4 (PB8 / PB9) is `EXT_SCL` / `EXT_SDA` (D-1Dec.3). Comms PC2 (`CC_BAT_VALID`) is freed; comms reads only the VBUS divider on PA1 (D-1Dec.3, D-1Dec.9).
`FLIGHT_COMMS_EN` is pulled up, so comms stays on through a flight reset: drive it open-drain, low to shed
or retry (D-1Dec.2); its pull-up is on `FLIGHT_3V3` for now (open row). USB carries data only (D-1Dec.9).

## What changed since the 7 September handoff

| Change | Decision | What firmware does differently |
| --- | --- | --- |
| Two images: flight and comms; comms is an H563RIT6 (LQFP64) | D-6.12, D1 | Same core and build flags; comms pins from the 64-pad map |
| Sensors have no power enables; each has a 47 Ω supply link | D-6.6, D-2Nov.3 | Recover by clocking SCL and soft reset; park a dead sensor's pins |
| No one-shots or permit gates; a low side per channel again | D-6.2, D-2Nov.1 | Firmware bounds every pulse; fires in a four-step sequence; runs the pad self-tests |
| Staging latch and its own arm | D-7.1, D-7.2; removed by D-1Dec.10 | Nothing: channel 3 is a plain third channel on the one arm |
| Power hold | D-6.3, D-2Nov.4, D-2Nov.18 | Assert at launch detect; re-assert within 50 ms of a reset in flight; release at LANDED or the time cap |
| Magnetometer on I²C3 | D-2Nov.11 | 100 Hz, logged, non-essential |
| Recording from launch detect | D-6.9 | Low-rate pad log, RAM pre-trigger, full rate from launch detect |
| Pad datum, ground-test mode, pad telemetry | D-2Nov.10, D-24Nov.18 | See [Recovery logic](architecture/10-recovery-logic.md); ground-test mode is stored and stays until the configurator ends it, shown by G1 |
| No deployment below 100 m | D-2Nov.13 | Gate the drogue and main, primary and backup, on 100 m above the pad datum |
| What CAN carries | D-2Nov.9 | Permissions, mode, slow state, health and stale-safe commands only |
| The umbilical only charges | D-14Dec.7 | Report whether it is in; every pack feeds its load either way (Monitoring, below) |
| CAN bus 2 to the active board; pins moved | D-5Nov.3 | FDCAN2 on PA10 / PB5; one standby for both buses (PD15 since D-22Nov.25); channel 2's low side and the recovery arm sense moved |
| Authority over the active board | D-5Nov.2 | Send Safe, Active or Abort at a fixed 10–20 Hz with a counter; Active only after the dormancy |
| Main altitude limit at EuRoC | D-18Nov.5 | Readback checks the main altitude is at most 450 m above the pad |
| No servos; freed pins; sounder at arming | D-19Nov.2–D-19Nov.4 | No servo timers or enable; a timing strobe, a reset memory read at boot step 1, three spare pads as inputs with pull-downs (pins since D-22Nov.25 below); the sounder beeps continuity and state at arming |
| Board temperatures | B-30 (LV-0510) | Log the flight MCU die, one IMU and one barometer temperature at 1 Hz on the pad (in pad telemetry) and 10 Hz in flight; pad telemetry warns above [60] °C |
| Charge state | D-21Nov.2, C-15 | Read each charger's state over I²C4: charging, done, temperature hold, fault. Cross-check against the pack-voltage trend. Burrito controls nothing in the charge path |
| Pack voltages | C-17, C-23, D-14Dec.11 | The AV, actuator and CATS packs, each with its current and temperature; pad telemetry shows each, with the umbilical in or out |
| No flashing on the rail | D-21Nov.4 | USB service at the av-bay only |
| IREC radio behaviour | B-27 (proposed) | Transmit off by default; on once the recovery arm closes on the pad, or by a flag set over USB; channel set over USB |
| Checkpoint first at launch detect; missed-launch catch in PAD | D-19Nov.1 | **Must, before first flight.** Write the in-flight checkpoint before anything else at launch detect. In PAD with an arm closed, run the missed-launch catch (proposed: 50 m above the datum for 2 s) into the armed row. A pad pressure transient can't make it fire the main |
| Pins re-allocated for the placement | D-22Nov.25 | 36 flight pins and 12 comms pins moved; three spare pads moved and renamed. See [Pin changes](#pin-changes-d-22nov25) |

## Pin changes (D-22Nov.25)

Pins moved on 22 November so each sits nearer what it connects to on the placed board, and to clear four reset-state faults: `CHURRO_RETURN_EN` on PA15, whose reset pull-up switched Foinse's aux rail on at every power-up until firmware ran, and three outputs on pins the ROM bootloader drives (PA9, PA11, PA12). Seán agreed the swaps; capture step 19 made them. The tables below are as captured; the pin maps in [libraries/inputs](../hardware/burrito/libraries/inputs) are the record.

**Flight MCU (U201)**

| Signal | Was | Now | Function on the new pin | Why |
| --- | --- | --- | --- | --- |
| `ADC_FLIGHT_3V3` | PA1 (24) | PC4 (33) | ADC1_INP4 (was ADC1_INP1) | nearer what it connects to |
| `ADC_PYRO2_CONTINUITY` | PC4 (33) | PA1 (24) | ADC1_INP1 (was ADC1_INP4) | nearer what it connects to |
| `ADC_PYRO3_CONTINUITY` | PC5 (34) | PA0 (23) | ADC1_INP0 (was ADC1_INP8) | nearer what it connects to |
| `ADC_VEHICLE_VBAT` | PA0 (23) | PC5 (34) | ADC1_INP8 (was ADC1_INP0) | nearer what it connects to |
| `BRANCH_FAULT_N` | PD5 (86) | PE5 (4) | GPIO, EXTI5 | nearer what it connects to |
| `BUZZER_DRIVE` | PD6 (87) | PD5 (86) | GPIO | nearer what it connects to |
| `CAN_POWER_EN` | PB1 (36) | PD10 (57) | GPIO | nearer what it connects to |
| `CAN_STB` | PE10 (41) | PD15 (62) | GPIO | nearer what it connects to |
| `COMMS_RESET_REQUEST` | PB4 (90) | PB2 (37) | GPIO | nearer what it connects to |
| `FC_POWER_HOLD` | PE5 (4) | PE14 (45) | GPIO | nearer what it connects to |
| `FLIGHT_COMMS_EN` | PA12 (71) | PB0 (35) | GPIO | the ROM bootloader drives PA12 as USB D+ |
| `FLIGHT_STATUS_LED1` | PD7 (88) | PB12 (51) | GPIO | nearer what it connects to |
| `CHURRO_RETURN_EN` | PA15 (77) | PE12 (43) | GPIO | PA15's reset pull-up held U7001 and U7002 on until firmware ran |
| `HG_INT1` | PE4 (3) | PB4 (90) | GPIO, EXTI4 | nearer what it connects to |
| `MAG_INT` | PE6 (5) | PD3 (84) | GPIO, EXTI3 | nearer what it connects to |
| `NEW_FLIGHT_CLEAR_REQUEST` | PD15 (62) | PD7 (88) | GPIO | nearer what it connects to |
| `NOR_CLK` | PB2 (37) | PA3 (26) | OCTOSPI1_CLK (AF3) (was OCTOSPI1_CLK AF9) | nearer what it connects to |
| `NOR_RESET_REQUEST` | PD3 (84) | PE6 (5) | GPIO | nearer what it connects to |
| `PYRO1_LS_SELECT` | PA9 (68) | PD4 (85) | GPIO | the ROM bootloader drives PA9 as USART1 TX |
| `PYRO2_FIRE` | PE9 (40) | PE15 (46) | GPIO | nearer what it connects to |
| `PYRO2_LS_SELECT` | PC8 (65) | PB1 (36) | GPIO | PC8 carries trace data (TRACED1) |
| `PYRO3_FIRE` | PE12 (43) | PE9 (40) | GPIO | PE12 sits beside the recovery arm sense on PE13 |
| `PYRO3_LS_SELECT` | PD14 (61) | PC6 (63) | GPIO | PD14 sits beside the new-flight request on PD15 |
| `RESET_MEMORY` | PA3 (26) | PA4 (29) | GPIO | nearer what it connects to |
| `STAGE_INHIBIT_LATCHED` | PE14 (45) | PE0 (97) | GPIO | nearer what it connects to |
| `STAGING_ARM_SENSE` | PE15 (46) | PD6 (87) | GPIO | nearer what it connects to |
| `ST_DRDY` | PE0 (97) | PC7 (64) | GPIO, EXTI7 | nearer what it connects to |
| `ST_NCS` | PA4 (29) | PD14 (61) | GPIO | nearer what it connects to |
| `SUPERVISOR_WDI` | PD4 (85) | PE4 (3) | GPIO | nearer what it connects to |
| `TDK_DRDY` | PE3 (2) | PA15 (77) | GPIO, EXTI15 | nearer what it connects to |
| `TDK_NCS` | PB12 (51) | PC8 (65) | GPIO | nearer what it connects to |
| `TP_PA11` (was `TP_PD10`) | PD10 (57) | PA11 (70) | GPIO | a spare pad, renamed: the bootloader may drive this pin |
| `TP_PA12` (was `TP_PC6`) | PC6 (63) | PA12 (71) | GPIO | a spare pad, renamed: the bootloader may drive this pin |
| `TP_PA9` (was `TP_PC7`) | PC7 (64) | PA9 (68) | GPIO | a spare pad, renamed: the bootloader may drive this pin |
| `TP_STROBE` | PB0 (35) | PE10 (41) | GPIO | nearer what it connects to |

**Comms MCU (U401)**

| Signal | Was | Now | Function on the new pin | Why |
| --- | --- | --- | --- | --- |
| `CC_BAT_VALID` | PA2 (16) | PC2 (10) | GPIO | nearer what it connects to |
| `CC_BRANCH_FAULT_N` | PB5 (57) | PC1 (9) | GPIO, EXTI1 | nearer what it connects to |
| `CC_COMMS_TO_FLIGHT` | PC10 (51) | PB10 (29) | USART3_TX (AF7) | nearer what it connects to |
| `COMMS_STATUS_LED` | PB4 (56) | PC0 (8) | GPIO | nearer what it connects to |
| `GNSS_RESET_N` | PC5 (25) | PA3 (17) | GPIO | nearer what it connects to |
| `GNSS_RX` | PA10 (43) | PB15 (36) | USART1_RX (AF4) (was USART1_RX AF7) | nearer what it connects to |
| `LORA_BUSY` | PC1 (9) | PA4 (20) | GPIO | nearer what it connects to |
| `LORA_DIO1` | PC2 (10) | PB0 (26) | GPIO, EXTI0 | nearer what it connects to |
| `LORA_NCS` | PA4 (20) | PB12 (33) | GPIO | nearer what it connects to |
| `LORA_RESET_N` | PC0 (8) | PB2 (28) | GPIO | nearer what it connects to |
| `USB_VBUS_PRESENT` | PB2 (28) | PA1 (15) | GPIO | nearer what it connects to |

Now unused (no-connect, set to analog): PA2 (16), PA10 (43), PC10 (51), PB4 (56), PB5 (57).

PA15 and PB4 come out of reset as JTDI and NJTRST with internal pull-ups (DS14258 table 14, note 7). Set them to GPIO inputs before reading `TDK_DRDY` and `HG_INT1`; both lines are driven by their sensors, so the pull-ups do no harm. PA9, PA11 and PA12 now carry only the spare pads: in the bootloader they may be driven, and nothing else is there.

## Pin changes (D-23Nov.25)

Take 2 of the fire logic, 23 Nov: U201's fire-logic pins re-dealt so the runs to the output stage don't cross. The
fire pins can't face the output stage (the top row's one port-E pin, PE0, sits beside VCAP), so channel 3's low side
does. Six nets on the flight MCU; the comms MCU doesn't change.

| Net | Was | Now | Function | Why |
| --- | --- | --- | --- | --- |
| `PYRO2_FIRE` | PE15 (46) | PE9 (40) | GPIO | its run passes under U201 west of channel 3's |
| `PYRO3_FIRE` | PE9 (40) | PE15 (46) | GPIO | the fire pin nearest U6502 |
| `PYRO3_LS_SELECT` | PC6 (63) | PD4 (85) | GPIO | PD4 faces the output stage |
| `PYRO1_LS_SELECT` | PD4 (85) | PC4 (33) | GPIO | joins channel 2's low side west of the fire pins |
| `ADC_FLIGHT_3V3` | PC4 (33) | PB0 (35) | ADC1_INP9 (was ADC1_INP4) | a low side takes PC4 |
| `FLIGHT_COMMS_EN` | PB0 (35) | PC6 (63) | GPIO | a low side takes PD4 |

## Pin changes (D-4Dec.2)

Routing, 4 Dec: three U201 pins on the top row sit between fire pins and had no way out past `OUTPUT1_LOW`, so their
nets move to free pins. Checked against ST's pin data, DS14258 and AN2606; routed on a copy of the board.

| Net | Was | Now | Function | Firmware |
| --- | --- | --- | --- | --- |
| `ADC_VEHICLE_VBAT` | PC5 (34) | PC2 (17) | ADC1_INP12 (was ADC1_INP8) | channel 8 → 12 |
| `CAN2_PEER_LED` | PE8 (39) | PC1 (16) | GPIO | the ROM bootloader reads PC1 (SPI2 MOSI): the LED is off while it runs |
| `COMMS_RESET_REQUEST` | PB2 (37) | PD7 (88) | GPIO, open drain | PD7 is FT_sh, supplied by VDDIO2 (DS14258 table 13): set PWR IO2SV before driving it (inferred from STM32U5/L5; check RM0481) |

PC5, PB2 and PE8 are now no-connect, set to analog.

## Build target

Both MCUs are STM32H563: Cortex-M33, single-precision FPU, 2 MiB flash,
640 KiB RAM. On the Rev A boards flash is 1 MB each, and comms is an STM32H562RGT6
(D-21Dec.1): build its image for the H562xG (`STM32H562xx`), the flight image for the
H563xG (`STM32H563xx`). The H562 has no Ethernet and no FDCAN2; its pins, RAM and the
rest are the H563's. Build with `-mcpu=cortex-m33 -mfpu=fpv5-sp-d16 -mfloat-abi=hard`.
Start at 128 MHz with legal 64 MHz peripheral kernels; each MCU has its own
16 MHz HSE, flight alone has the 32.768 kHz LSE for its RTC, and HSI48 with CRS
is the candidate USB clock on comms. A compiled clock tree still has to prove
the kernel mux sources, VOS and flash wait states.

## Flight boot order

1. Record the reset cause and supply evidence before any library clears them,
   and read the reset memory on PA4: a pin reset with it low means the watchdog
   fired; with it high, a supply dip; the power-on flag means power-on (D-19Nov.3).
2. Set `PWR_UCPDR.UCPD_DBDIS`. PA9 and PC9 are the UCPD dead-battery pins: until
   this bit is set, a high level on them switches pull-downs onto PB13 / PB14,
   the TDK IMU's SPI clock and data.
3. Keep every output in its safe state: fire and low-side pins low, limited branches off.
   They are pulled down externally, so they're already safe at reset.
4. Read the checkpoint. If it's valid and says in flight, drive `FC_POWER_HOLD`
   high within 50 ms of reset, then restore phase, launch time and the frozen
   datum.
5. Start essential acquisition and the earned watchdog heartbeat. Nothing waits
   for a NOR scan, GNSS, CAN or USB.
6. Bring up CAN (PD10) and the external port (PE12) one at a time; NOR is on
   `FLIGHT_3V3` and the comms branch is on by default.

## Flight MCU pins

STM32H563VIT6, LQFP100; the Rev A boards carry the pin-identical STM32H563VGT6 (D-9Dec.4: build for the H563xG target, 1 MB of flash) (as captured: [flight map](../hardware/burrito/libraries/inputs/flight-pinout.csv)). Pads in brackets. Every output below is off at reset
and power-off: pulled down externally, or open drain and released. Pins not
listed are supplies, ground, VCAP or unused.

**Outputs and arming**

| Signal | Pin | Direction | Notes |
| --- | --- | --- | --- |
| `PYRO1_FIRE` | PE7 (38) | Out | Channel 1 high side, straight to U6304 IN |
| `PYRO2_FIRE` | PE9 (40) | Out | Channel 2 high side, U6404 IN |
| `PYRO3_FIRE` | PE15 (46) | Out | Channel 3 high side, straight to U6504 IN (D-1Dec.10) |
| `PYRO1_LS_SELECT` | PC4 (33) | Out | Channel 1 low side Q6301 |
| `PYRO2_LS_SELECT` | PB1 (36) | Out | Channel 2 low side Q6401 |
| `PYRO3_LS_SELECT` | PD4 (85) | Out | Channel 3 low side Q6501 |
| `RECOVERY_ARM_SENSE` | PE13 (44) | In | High = armed energy present, all three channels |

PD6 (87) and PE0 (97) are no-connect since D-1Dec.10; PD7 (88) is `COMMS_RESET_REQUEST` since D-4Dec.2.

**Power and branches**

| Signal | Pin | Direction | Notes |
| --- | --- | --- | --- |
| `FC_POWER_HOLD` | PE14 (45) | Out | Holds Burrito's battery enable on in flight (Churro no longer uses it, D-14Dec.8) |
| `CAN_POWER_EN` | PD10 (57) | Out | CAN local limiter |
| `CHURRO_RETURN_EN` | PE12 (43) | Out | U7001, the external port's `EXT_3V3` on J102 (Churro's monitoring or an I²C sensor) |
| `TP_STROBE` | PE10 (41) | Out | Timing strobe: toggle at loop start, at reset recovery and at each firing step (D-19Nov.3) |

| `FLIGHT_COMMS_EN` | PC6 (63) | Out | Pull low to shed or retry the comms branch; a divider on `4V_PRE` holds it on by default (D-1Dec.2, D-2Dec.1) |
| `COMMS_RESET_REQUEST` | PD7 (88) | Out, open drain | Resets the comms MCU only; VDDIO2 pin: set PWR IO2SV first (D-4Dec.2) |
| `NOR_RESET_REQUEST` | PE6 (5) | Out, open drain | NOR reset |
| `BRANCH_FAULT_N` | PE5 (4) | In, EXTI5 | Wired-OR fault from the local limiters: says something tripped, not which |

**Removed by D-27Nov.2 (decided 1 Dec):** `SERVICE_POWER_EN` (PE8), `NOR_EN` (PE3), `GNSS_EN` and `LORA_EN` (comms PC5, PB1) and the three `ADC_PYROn_CURRENT` inputs (PC0–PC2) no longer exist. NOR sits straight on `FLIGHT_3V3`; CAN and the external port sit behind their own limiters; GNSS and radio sit on `COMMS_3V3` with no gate, so a restart is a comms MCU reset. Several of those pins carry other nets since D-1Dec and D-4Dec.2 (the map has each).

**Sensors and storage**

| Device | Bus and pins | Data-ready | Start setting |
| --- | --- | --- | --- |
| LSM6DSV32X (D-21Nov.16) | SPI1: PA5 SCK, PA6 MISO, PA7 MOSI (AF5); PD14 NCS | PC7 (EXTI7) | 4 MHz; 960 Hz, ±16 g, ±4000°/s |
| ICM-42688-P | SPI2: PB13 SCK, PB14 MISO, PB15 MOSI (AF5); PC8 NCS | PA15 (EXTI15) | 4 MHz; 1 kHz, ±16 g, ±2000°/s |
| ADXL375 | SPI3: PC10 SCK, PC11 MISO, PC12 MOSI (AF6); PD2 NCS | PB4 (EXTI4) | 2 MHz, mode 3; 800 Hz, ±200 g |
| BMP580 (D-8Dec.3) | I²C1: PB6 SCL, PB7 SDA (AF4) | — | 400 kHz; 50 Hz; address 0x46 (SDO to GND); INT unconnected, so INT_CONFIG int_en = 1, int_od = 0 |
| MS5607 | I²C2: PB10 SCL, PB3 SDA (AF4) | — | 400 kHz; OSR4096, 50 Hz; address 0x77 (PS high, CSB to GND) |
| MMC5983MA | I²C3: PA8 SCL, PC9 SDA (AF4), address 0x30 | PD3 (EXTI3), optional | 400 kHz; BW = 01 (100 Hz, 0.6 mG) |
| MX66L2G45G NOR (Rev A boards: W25Q01JVSFIQ, 1 Gbit as two 512 Mbit dies, die select C2h, D-9Dec.2) | OCTOSPI1 quad: PA3 CLK (AF3), PE11 NCS (AF6), PD11 / PD12 / PE2 / PD13 IO0–3 (AF9) | — | 16 MHz to start |

Check every AF number against ST DS14258 when the clock tree is built.

**Links, monitoring, status**

| Function | Pins | Notes |
| --- | --- | --- |
| Inter-MCU UART | USART3: PD8 TX, PD9 RX (AF7) | 2 Mbaud 8N1 through the TXU0202 boundary |
| CAN bus 1, to Fajita | FDCAN1: PD1 TX, PD0 RX (AF9); PD15 standby, shared with bus 2 | Classical CAN, 500 kbit/s; TCAN3413 |
| CAN bus 2, to the active board | FDCAN2: PA10 TX, PB5 RX (AF9, checked against ST's open pin data on 21 Nov); PD15 standby, shared | Classical CAN, 500 kbit/s; second TCAN3413 (D-5Nov.3) |
| Spare test pads | PA9, PA11, PA12 (`TP_PA9`, `TP_PA11`, `TP_PA12`) | Inputs with pull-downs. The ROM bootloader drives these pins, so they carry a pad and nothing else (D-19Nov.3, D-22Nov.25). PA9 may run USART1 TX as firmware's debug log on TP4 (D-10Dec.3) |
| Monitor bus | I²C4: PB8 SCL, PB9 SDA (AF6) | 100 kHz; INA228 0x40 (Croí; INA237 on the Rev A boards, D-9Dec.5), Churro: INA237 0x41 (AV), 0x44 (actuator), 0x45 (CATS); ADS1115 0x48; TCA9535 0x20 (charger status, LEDs) (D-14Dec.11, D-14Dec.12) |
| Watchdog | PE4 `SUPERVISOR_WDI` | One falling edge per earned heartbeat, only on essential progress (the TPS3430 counts falling edges only). Off while the flight debug cable is plugged in (J2301 pin 6 strapped to pin 1 through 1 kΩ drives SET0 high, D-10Dec.1) |
| Readiness lamp | PB12 | Low or reset = red, high = green |
| Sounder | PD5 through Q9001 | Magnetic transducer, PUI SMT-1028-T-2-R (D-21Nov.20): drive a 2.83 kHz square wave, its rated frequency; ground only, silent in flight |
| Debug | PA13 SWDIO, PA14 SWCLK; BOOT0 pulled down | Service only |
| Spare | None since D-5Nov.3 | PC13 stays quiet (LSE erratum) |

**Analog**

| Signal | Pin | Channel |
| --- | --- | --- |
| Battery after the eFuse and shunt (÷5.42) | PC2 (17) | ADC1_INP12 (D-4Dec.2) |
| `FLIGHT_3V3` | PB0 (35) | ADC1_INP9 |
| Armed rail (`RECOVERY_ARMED_VBAT`, ÷5.42) / reset memory `RESET_MEMORY` | PA2 (25) / PA4 (29) | ADC1_INP14 / digital input, read at boot (D-19Nov.3) |
| Continuity, channels 1–3 | PC3 / PA1 / PA0 (18, 24, 23) | ADC1_INP13 / INP1 / INP0 |

Use calibrated VREFINT for absolute voltages; the ADC reference is the flight
rail itself. The continuity inputs have no filter capacitor and a source of
about 8 kΩ, so give them a long sampling time (start at 47.5 cycles and check it
against the reference manual's source-impedance table); the rail dividers have
10 nF at their scaled node.

## Comms MCU pins

STM32H563RIT6, LQFP64; the Rev A boards carry the STM32H562RGT6 on the same pads (D-21Dec.1) ([64-pad map](architecture/proposed-comms-pinout.csv); as captured: [comms map](../hardware/burrito/libraries/inputs/comms-pinout.csv)).

| Function | Pins |
| --- | --- |
| Inter-MCU UART | USART3: PB10 TX, PC11 RX (AF7) |
| GNSS (MAX-M10S) | USART1: PA9 TX (AF7), PB15 RX (AF4); PA0 PPS (TIM2_CH1); PA3 reset (open drain). PC5 is no-connect (`GNSS_EN` removed, D-27Nov.2) |
| Radio (Wio-LR2021) | SPI1: PA5 SCK, PA6 MISO, PA7 MOSI (AF5), PB12 NSS; PB2 reset, PA4 BUSY, PB0 IRQ (DIO5, EXTI0). PB1 is no-connect (`LORA_EN` removed, D-27Nov.2). PC3 / PC4 unused, held low |
| USB | PA11 DM, PA12 DP; PA1 VBUS sense |
| Source status | PC1 `CC_BRANCH_FAULT_N` has only R9004's pull-up since U4303 went (D-1Dec.3), so it always reads no fault (Rev A review B-5). PC2 is no-connect. PA2, PA10, PC10, PB4 and PB5 unused since D-22Nov.25 |
| Status and debug | PC0 amber lamp; PA13 / PA14 SWD; PB3 SWO |

Comms has no path to flight reset, the arms or any output, and never gets one.
Set `UCPD_DBDIS` here too.

## Pyro outputs

**Fire one channel:**

1. Low side on (`PYROn_LS_SELECT` high).
2. High side on (`PYROn_FIRE` high) for the configured pulse.
3. High side off.
4. Low side off.

Wait about 1 ms between steps to start with; set the gaps on the bench. Step 4 still breaks the circuit
if the high side is stuck on. A stuck high side shows before firing, in the after-arming check below
(D-1Dec.11): the current sense that used to show it after step 3 went with D-27Nov.2, and after a fire the
bridge is usually open, so a reading then proves nothing. Every pulse is bounded by the per-flight configuration;
nothing in hardware shortens it now.

**One channel energised at a time (D-2Dec.2).** There is one fire slot: a channel starts only after the previous
channel's step 4 and a gap (50–100 ms to start with). This is an invariant of the fire sequence, not a
preference: all three channels share F6101 (4 A) on the one arm since D-1Dec.10, and each high side limits at about
2.0 A. Two at once is 4 A, the fuse's rating; three is 6 A, 150%, for which Littelfuse gives no opening time.
Staggering also halves the battery sag during a fire. A firmware bug that fires all three for a short pulse
stays below the fuse's melting I²t (3.15 A²s at 8 ms: 6 A for 50 ms is 1.8 A²s); a long one may not.

**Before arming (arms open):** for each channel, read continuity with both
switches open (expect the mid-level reading), close the low side alone (expect
≈0), reopen it (expect the mid-level reading again). While one low side is
closed, the other channels' readings must not move; if one drops too, its low
side is bridged or shorted to the one under test. A bridge from a neighbouring
pad shows only while that neighbour is high, so run the check with every
neighbour live (D-22Nov.25, D-23Nov.25, D-4Dec.2): channel 1's low side (PC4) sits between
the LSM6DSV32X's SPI data out (PA7) and PC5 (unused since D-4Dec.2),
channel 2's (PB1) between the 3.3 V reading (PB0, analog) and PB2 (unused since
D-4Dec.2), channel 3's (PD4) between the magnetometer's data-ready (PD3) and
the sounder (PD5). So: sensors streaming, sounder on, and the 3.3 V reading
taken.
An igniter that reads open makes that channel's check inconclusive; report it.

**After arming:** a return node above its disarmed reading, anywhere up to the
armed rail, means that channel's high side conducts: leaking or shorted. Never
close its low side; report it. A partial leak counts: closing the low side
removes the return resistors and lets the leak current rise. Set the margin on
the bench. Never run the low-side self-test with an arm closed.

Two things move that reading without any leak, so the margin has to cover
them. With the arm open, part of the test current runs back through each
TPS1H100's body diode into the unpowered armed rail (once R6310 / R6410 are
fitted), so the disarmed reading sits about 5% low: ≈0.25 V at the ADC instead
of ≈0.27 V with the 3.9 kΩ legs (D-2Nov.14). With the arm closed, the
switch's off-state output leakage runs into the test network. DIAG_EN is on GND
on all three TPS1H100s (D-1Dec.11), so the open-load check is off and TI gives
0.5 µA at 25 °C and 5 µA at 125 °C: a few millivolts at the ADC at most. TI's
−50 µA open-load figure at 125 °C (I_ol,off) doesn't say whether it applies with
DIAG_EN low (Rev A review C5, `docs/reviews/2026-12-09-burrito-revA/`).
Compare the armed reading with the armed
level measured on the bench across temperature, not only with the disarmed one.

**Continuity reading:** the return node reaches the ADC divided by 5.86 (the
22.1 + 22.1 / 10 kΩ divider with R6714 / R6724 / R6734's 100 kΩ in parallel
while U6901 is on); the rail dividers are ÷5.42. Classify each reading as
present (mid-level), zero, or high side leaking (above the disarmed reading, up
to the armed rail), and send both the class and the raw value. Zero means an
open igniter or harness when the low side is commanded open, and a working low
side when it's commanded closed; zero with the low side open on a channel that
read present before can also mean a shorted low side. The test current comes
from `FLIGHT_3V3` (the services rail merged into it, D-27Nov.2), which is on whenever the flight MCU is.

No staging latch since D-1Dec.10: channel 3 fires like channels 1 and 2, one
channel at a time (D-2Dec.2), and no channel ignites a motor.

## Power hold

- Drive `FC_POWER_HOLD` high at launch detect, never earlier. On the pad, J103
  must still switch Burrito off.
- Release it by driving PE14 low (not high-Z), at LANDED plus the configured
  delay, or at the configured maximum flight time, whichever comes first. The
  maximum flight time counts from the checkpoint's launch time, so a reset loop
  can't restart it (D-1Dec.5).
- After any reset, if the checkpoint says in flight, drive it high within 50 ms.
  The RC keeps the enables on for about 1 s (≥0.75 s worst case, D-2Nov.18),
  longer than the worst-case 550 ms restart.
- In flight, write PE14 high again every essential-loop cycle, so a stray port-E
  write can't drop it for longer than one cycle.
- Never in ground-test mode.

## Sensors

- No sensor has a power enable. Recover a hung I²C bus by clocking SCL; recover
  a sensor with its soft-reset command. Bound the retries.
- A sensor you give up on is **dead for the session**: park its pins. Drive its
  SPI SCK, MOSI and NCS low or set them to analog; set its I²C pins to analog.
  Otherwise the MCU can feed a dead or shorted sensor through the 22 Ω damping.
- Each sensor keeps its own timestamp, axis transform, validity and clipping
  flag. Rates are allocations, not measurements.
- The magnetometer is non-essential: it never earns the watchdog heartbeat and
  never gates the estimator or a flight event. Run its SET/RESET as the data
  sheet describes, log every sample at 100 Hz, and mark it unavailable on any
  fault. Its calibration comes from the assembled bay.

## Recording, telemetry and service

- Pad: low-rate log. Keep ≈1 s of full-rate samples (or ≈10 s decimated) in a
  RAM ring and commit it at launch detect; full rate from launch detect to LANDED
  plus a tail. Erase ahead only before launch detect (D-6.9).
- One commit = 15 data pages plus a footer per 4 KiB sector; accept only a valid
  CRC, length, epoch and sequence; drop torn tails.
- Pad telemetry at 1 Hz from arming to launch detect: the arm sense,
  continuity per channel (class and raw), AV pack voltage,
  bus voltage, umbilical in or out, phase, faults and configuration identity. The same
  frame goes to USB.
- At arming, the sounder beeps continuity and state, ground only and silent in
  flight, so the crew at the panel hears go or no-go (D-19Nov.4).
- Ground-test mode: a flag in the stored configuration, set and ended only by
  the configurator over USB, shown in readback; it survives resets and power
  cycles (D-24Nov.18). Launch declared over USB; barometric logic alone;
  recovery channels only; no power hold; a checkpoint written in ground-test
  mode never reads as in flight; every use logged. G1: the readiness lamp never
  goes green, the sounder plays a test pattern at arming, and every pad frame
  and readback carries MODE: TEST.
- The running firmware's USB writes settings and reads logs only: no
  firmware-write or bootloader-jump command (D-24Nov.18). Flashing needs the
  av-bay open: SWD, or the comms ROM bootloader with BOOT0 held high at TP11.
- USB service: bounded 4 KiB chunks with credits; never blocks acquisition; a
  timed-out flight reply is unknown, never the last value.

Event rules: [Recovery logic](architecture/10-recovery-logic.md). Format:
[Recording and service](architecture/justifications/recording-and-service.md).

## Links

- **Inter-MCU UART:** 2 Mbaud 8N1; frames ≤512-byte payload with length, type,
  version, sequence, epoch and CRC. Routine telemetry ≤20 kB/s; comms
  diagnostics ≤1 KiB/s. Comms is an untrusted producer even when its CRC passes.
  An 8 Mbaud disarmed service mode is a later target.
- **CAN (D-2Nov.9):** carries permissions and mode, slow state that stays valid
  through a 550 ms restart, health, and commands the receiver drops to safe when
  stale. No sensor streams, no loops at loop rate. Classical 500 kbit/s for
  Rev A on both buses. Bus 1's message contract is written with Fajita's
  owner. Bus 2 carries one authority message to the active board at a fixed
  10–20 Hz with a counter: Safe (the default), Active (only after the
  field-adjustable boost dormancy, at least 1500 m AGL without flight history)
  or Abort (neutral until power-cycled on the ground); the board treats stale or
  missing as Safe (D-5Nov.2). Slow flight state may ride alongside; the board's
  health comes back and is logged. Frame layout, counter width, rate and stale
  timeout are still to set.

## Monitoring

Rewritten for Churro Rev A on 17 Dec 2026, after the adversarial review (B-4, B-5; Seán: "7. Oui"). The
monitor bus is I²C4 at 100 kHz, shared by U7101 and everything on Churro through J102 (IR-1, D-14Dec.12).

- **U7101 on Burrito** (0x40; an INA237 on the Rev A boards, D-9Dec.5): 5 mΩ shunt; ADCRANGE = 0;
  CURRENT_LSB 200 µA (±6.55 A; U101 limits at about 6 A); `SHUNT_CAL` = 819 (TI SBOSA20A eq. 1: 819.2 × 10⁶ ×
  CURRENT_LSB × R_SHUNT). 16-bit, no ENERGY or CHARGE registers: integrate POWER (W = 0.2 × CURRENT_LSB ×
  POWER) in firmware. Its bus voltage is `BAT_EFUSE_IN`. Current at 100 Hz. A later build that fits the INA228
  instead takes the same driver with 20-bit values sign-extended and `SHUNT_CAL` = 6554 at a 100 µA LSB.
- **Churro's INA237s** (D-14Dec.10, D-15Dec.2). IN+ is the pack side and VBUS the charger side of each shunt,
  so current out of the pack reads positive, charge current negative, and the bus voltage is the pack less the
  shunt's drop. All three: ADCRANGE = 0 (the ADC clips at ±163.84 mV), continuous shunt and bus conversions,
  averaging 16.

  | Channel | Address | Shunt | CURRENT_LSB | Register range | `SHUNT_CAL` | What flows | Rate |
  | --- | --- | --- | --- | --- | --- | --- | --- |
  | AV | 0x41 | R501, 5 mΩ | 500 µA | ±16.4 A | 2048 | Burrito's whole load through J604, pyro and servo pulses included, less the charge current | 100 Hz |
  | Actuator | 0x44 | R502, 50 mΩ | 100 µA | ±3.28 A | 4096 | the actuator pack's charge current only (PROP and ACT leave the pack in the harness) | 2 Hz |
  | CATS | 0x45 | R503, 50 mΩ | 100 µA | ±3.28 A | 4096 | the CATS pack's charge current only | 2 Hz |

  The AV LSB is at least 400 µA so a pyro or servo pulse doesn't wrap the register (review B-5).
- **TCA9535** (0x20 on Churro, D-14Dec.12, D-16Dec.4): read the two input ports; write only the three LED
  outputs and never the other pins (IR-7). Bits: P00 and P01 the AV charger's STAT and PG, P02 and P03 the
  actuator's, P04 and P05 the CATS charger's; P10, P11 and P12 the green, white and amber LEDs, lit when high.
  INT on J102 pin 5 (`EXT_IO2`) goes low when an input changes and releases when Burrito reads the input ports.
- **Decoding a charger** (BQ25886, TI data sheet: both pins open drain, active low):

  | PG | STAT | Means |
  | --- | --- | --- |
  | high | any | no good input: umbilical out, or VBUS outside its window (below UVLO, above 6.2–6.6 V, or failing the poor-source test) |
  | low | low | charging |
  | low | high | charge complete, or charge disabled |
  | low | toggling at 1 Hz | fault, charge suspended: input over-voltage, TS outside 0–60 °C, safety timer, or battery over-voltage |

  Tell the 1 Hz toggle from a change of state by counting STAT edges through INT: two or more in 2 s is a fault.
- **ADS1115** (0x48 on Churro, D-15Dec.2): AIN0, AIN1 and AIN2 read the AV, actuator and CATS TS nodes through
  R518–R520 (1 MΩ each, review A-3/B-1); AIN3 reads `VBUS_HALF`, the 5 V bus through 100 kΩ / 100 kΩ.
  ±4.096 V, 128 SPS, single-shot: the bus at 10 Hz, temperatures at 2 Hz. The second ADS1115 at 0x49 of
  D-22Nov.4 is gone; neither of its jobs is left.
  - The umbilical is in when 2 × AIN3 is above 4.3 V and the chargers' PG is low; trust PG when they disagree.
  - A TS node is a fraction of its charger's REGN (4.7–5.15 V, TI), so temperatures exist only while REGN is up,
    that is with the umbilical in. Each board is calibrated at bring-up, per channel: REGN on a meter, and the
    ADS reading against a meter at the TS node (R518–R520 read about 19 % low against U504's input impedance).
    Then r = V_TS / REGN; R_bottom = 5.23 kΩ × r / (1 − r); R_NTC = 1 / (1 / R_bottom − 1 / 30.1 kΩ);
    T = 1 / (1 / 298.15 K + ln(R_NTC / 10 kΩ) / 3435) − 273.15.
  - At or above 3.3 V on a TS input (a cold pack, about 7–17 °C and below) U504 reads full scale: report "cold",
    not a number. The charger's own 0 °C cut-off (73.25 % of REGN) is above that, so the ADS can't see it.
- **EXT_3V3 stays on while any charger shows PG low** (review B-1): with U504 unpowered, its input clamps pull
  each TS node down through R518–R520 and move the chargers' 0 °C cut-off about 0.5 °C colder. Burrito switched
  off does the same, and the 1 MΩ resistors keep it that small (100 kΩ moved it 5–6 °C).
- Monitoring can vanish (external port off, bus stuck): it degrades evidence, never flight. No retry loop may
  stall the essential loop. Guard I²C4 with time-outs and a nine-clock bus clear.

### Churro at start

Burrito's MCU can reset while EXT_3V3, and so Churro, stays powered, so nothing on Churro is assumed to be at
its power-on value (review B-5). Each time Burrito starts, or turns EXT_3V3 on:

1. Ignore `EXT_IO2` while EXT_3V3 is off and for 10 ms after it comes on: the unpowered TCA9535 can hold it low.
2. TCA9535: write Output Port 1 = 0x00 first, then Configuration Port 1 = 0xF8 (P10–P12 outputs), Configuration
   Port 0 = 0xFF and both Polarity Inversion registers = 0x00. In the other order all three LEDs flash, since
   Output Port 1 starts at 0xFF. Then read both input ports, which releases INT.
3. INA237s: reset through CONFIG, check the manufacturer and device ID registers, write `SHUNT_CAL`, ADC_CONFIG
   and CONFIG from the table, and read them back. A part that doesn't answer is reported missing, not retried
   in a loop.
4. ADS1115: nothing to set; each single-shot conversion carries its own configuration.
5. Decode every charger from PG and STAT as above before lighting any LED.

## Budgets

| Item | Value |
| --- | --- |
| Clock | 128 MHz to start |
| Essential loop | 1 kHz; ≤700 µs of essential work per 1 ms, 30% reserve |
| Estimation and phase policy | 200 Hz |
| Watchdog | Earned 40 ms heartbeat: one falling edge on WDI each time; the edges must fall 10.35–92.7 ms apart (TPS3430, CWD 10 kΩ to VDD, SET0 = SET1 = 0, TI SBVS366); not a toggle, which puts falling edges 80 ms apart; reset 170–230 ms |
| Restart targets | Software reset 100 ms; 400 ms from watchdog assertion; 550 ms from the last earned heartbeat |
| Protected RAM | SRAM2 64 KiB and ECC SRAM3 256 KiB for critical state; SRAM1 for disposable buffers |
| Log staging | 128 KiB in RAM |
| Recording rate | 96,672 B/s plus ≈1,600 B/s for the magnetometer |
| Checkpoints | Two 1 KiB slots in backup SRAM; VBAT held up by 100 µF |
| Download | ≥22.4 min for a full 256 MiB at 2 Mbaud |

These are allocations, not measurements.

## What to build first

1. A non-actuating clock, pin and linker skeleton: reset-cause capture, the
   UCPD setting, SWD recovery, ECC initialisation.
2. The six-sensor timestamped recorder with validity flags, pre-erased NOR and
   interruption recovery. No flight thresholds yet.
3. A bounded comms stub, malformed-frame floods and power-off peer tests; then
   real GNSS, radio and USB behind the same boundary.
4. The checkpoint and reset campaign, with the power hold, and independent
   observation of the hardware inhibits.
5. Pad self-tests and pad telemetry on inert loads.
6. Only then, with that evidence and the first-PCBA inert tests, mission
   recovery software and its own review.

Test campaigns and gates: [11 Verification](architecture/11-verification.md).
Retained-state rules: [reset contract](../interfaces/reset-recovery-contract.md).
