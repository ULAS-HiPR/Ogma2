# 03 Pyro outputs

**Updated 8 December 2026 · three channels ([D-7.1](../../decisions.md)), each with a
high-side and a low-side switch (D-6.2 amended by D-2Nov.1), all behind one fuse
and one arm (D-1Dec.10). Values wait for the igniters.**

Three pyro channels, all behind the recovery arm. Channels 1 and 2 are recovery;
channel 3 is a plain third channel on the same arm, with no latch (D-1Dec.10).
No channel ignites a motor: a staged vehicle brings a staging arm and latch back
in a new revision. Each igniter sits between two switches: a current-limited
TPS1H100 on the battery side and a CSD17318 FET on the return. It fires only
when the arm is closed and both switches are on. A stuck high side shows on the
continuity reading after arming, and J6601 has no TVS on Rev A (D-1Dec.11). Pyro
sits alone at the forward end of the board (D-1Dec.4).

```mermaid
flowchart TB
  TAP["ENERGY_TAP
after Q101, before U101"] --> F1["F6101 pyro fuse"]
  F1 --> J1["J6101 · arm switch"]
  J1 --> H1["U6304 high side · PE7"]
  J1 --> H2["U6404 high side · PE9"]
  J1 --> H3["U6504 high side · PE15"]
  H1 --> I1["igniter 1"] --> L1["Q6301 low side · PC4"]
  H2 --> I2["igniter 2"] --> L2["Q6401 low side · PB1"]
  H3 --> I3["igniter 3"] --> L3["Q6501 low side · PD4"]
  L1 --> G["GND"]
  L2 --> G
  L3 --> G
```

Logic power never feeds these outputs. A fault on an output can blow F6101 or
trip its switch; it can't pull down U101 or the flight rail. All three share
F6101, so one channel is energised at a time (D-2Dec.2).

06c's output diagnostics (U6701, per-channel current sense to the ADC) went with
D-27Nov.2; the TPS1H100 sense pins (pin 14) are no-connect. The continuity test
(06e / 06f) stays, fed from `FLIGHT_3V3`.

## One channel, with its continuity sense

```mermaid
flowchart TB
  ARM["RECOVERY_ARMED_VBAT"] --> LINK["R6310 link
DNP until values close"] --> HS["U6304 TPS1H100 high side
≈2.0 A · PE7"]
  HS --> HI(("OUTPUT1_HIGH
J6601.1"))
  SVC["FLIGHT_3V3"] -->|"R6911 + R6912
test current"| HI
  HI --> IGN["igniter"] --> LO(("OUTPUT1_LOW
J6601.4"))
  LO --> LS["Q6301 low side · PC4"] --> G["GND"]
  LO -->|"R6913 + R6914"| G
  LO -->|"÷ 5.86 · U6901"| ADC["PC3 continuity ADC"]
```

`FLIGHT_3V3` pushes a small test current through R6911 and R6912 into the
igniter. It comes back through R6913 and R6914 to ground, and the return node is
divided down to the ADC: 22.1 kΩ + 22.1 kΩ over 10 kΩ, with R6714's 100 kΩ
pull-down on the ADC side in parallel while U6901 is on, so ÷5.86, not the ÷5.42
of the rail dividers. Channel 2 uses R692x and PA1; channel 3 uses R693x and
PA0 (pins since D-22Nov.25). With the return grounded (the 6 October design), that node would always
have read 0 V, which is why the low side came back.

| Return node reads | Meaning |
| --- | --- |
| Mid-level, set by the resistor ratio | Igniter present, both switches open |
| ≈0 V | Igniter or harness open, or the low side is closed (or shorted) |
| Above its disarmed reading, up to near the armed rail | Arm closed and the high side conducting: leaking or shorted |

## What each part does

| Part | Job | Failure it covers |
| --- | --- | --- |
| External arm switch via J6101 | Physically disconnects energy from all three channels | Software, switch or wiring fault on the pad; the barrier that protects people |
| F6101 | Clears a shorted switch or harness | TPS1H100 failed short; short to structure |
| TPS1H100 high side, R6314 / R6414 / R6514 = 1.24 kΩ | Switches the battery side; limits to ≈2.0 A (1.233 V × 2000 / 1240 Ω); thermal shutdown | Shorted igniter after firing; harness short during a pulse |
| CSD17318 low side, gate from its own GPIO through 100 Ω, 100 kΩ pull-downs | Switches the return. Off at reset and power-off | One stuck GPIO or one shorted high side can't fire alone. Brings back continuity sensing |
| U6103 arm sense | Reports armed energy present on PE13 (its staging input is tied to GND since D-1Dec.10) | Firmware sees disarmed vs armed, not a guess |
| 06e / 06f continuity | Small test current through the igniter, read at the return node | Open igniter or harness; a dead low side; a leaking high side |

One fault, armed, and what happens:

| Single fault | Result |
| --- | --- |
| High-side fire pin stuck high, or a TPS1H100 shorted | No fire: the low side is open and R6913 / R6914 limit the current. The return node reads near the rail, so firmware sees it |
| Low-side GPIO stuck high, or a CSD17318 shorted | No fire: the high side is off. Continuity reads zero, so firmware sees it |
| Low side fails open | That channel can't fire. The pre-arm self-test catches it |
| One bad write to GPIO port E | No fire: the low sides sit on ports C, B and D. Port E's outputs change: the three high sides, the power hold (rewritten every loop), Churro's return enable, the NOR chip select, IO2 and reset request, a CAN peer LED and the watchdog line (one edge can't keep a hung loop alive). The CAN standby is on PD15 (D-22Nov.25) |
| A solder bridge between neighbouring pads | No fire pin or low-side select sits beside another, an arm sense or a supply pad (D-22Nov.25; the checker's A26, which holds the whole rule since D-23Nov.25). A bridge to a fire pin turns that high side on alone, which the armed check sees: PE7 sits between PB2 and PE8, both no-connect since D-4Dec.2, PE9 between PE8 and the timing strobe (PE10), PE15 between the power hold (PE14) and the MS5607's I²C clock (PB10). A bridge to a low side shows only while its neighbour is high, so the pre-arm self-test runs with every neighbour live and checks that no channel's reading moves: PC4 (channel 1) sits between the LSM6DSV32X's SPI data out (PA7) and PC5 (no-connect since D-4Dec.2), PB1 (channel 2) between the 3.3 V reading (PB0, analog) and PB2 (no-connect), PD4 (channel 3) between the magnetometer's data-ready (PD3) and the sounder (PD5) (D-23Nov.25). Sensors streaming, sounder on, the 3.3 V reading taken |

## Firing and checks

**Fire:** low side on, high side on for the configured pulse, high side off,
low side off. One channel at a time: one fire slot in firmware, the next channel
after the previous one's step 4 and a gap (D-2Dec.2).
If current still flows after the high side is switched off, opening the low
side stops it; report the channel and don't use it again.

**Before arming (arms open):** with no energy on the outputs, close each low
side alone and check its continuity drops to zero while the other channels'
readings stay put, then reopen it and check the reading returns. If an igniter
reads open, the low-side check for that channel can't conclude; report it.

**After arming:** a channel whose return node reads above its disarmed level,
anywhere up to the armed rail, has a high side that conducts: leaking or
shorted. Never close that channel's low side; report it and stop the countdown.
A partial leak counts too: closing the low side takes R6913 / R6914 out of the
path and lets the leak current rise. Set the margin above the disarmed level on
the bench, across temperature: arming alone moves the reading a little (the
TPS1H100 body diode when disarmed, its off-state open-load current when armed;
detail in the [firmware interface](../firmware-interface.md#pyro-outputs)).
Don't run the low-side self-test with an arm closed: if the high side were
shorted, closing the low side would fire it.

## Removed, and why

| Removed | Reason |
| --- | --- |
| LTC6993 one-shots and timing parts | Only shorten a firing already under way; the switch limit and thermal shutdown already bound a stuck channel |
| Recovery and staging permit gates (SN74LVC1G97s), and later U6502 | The arm switch removes energy. U6502 kept channel 3's reset latch until D-1Dec.10 |
| Staging arm J6102, fuse F6102, reset latch U6001 and gate U6502 | Channel 3 became a plain third channel on the recovery arm (D-1Dec.10) |
| Low-side select gates U6303 / U6403 / U6503 | The GPIO drives each low side directly; the gate added a permit input that no longer exists |
| Anav's shared low-side switch | Considered. One open part would stop every deployment; one low side per channel instead |

D-6.2 also removed the low-side FETs themselves; D-2Nov.1 put them back for the
reasons above. They were never deleted from the CAD.

## Firmware rules

- The flight MCU alone commands outputs. Radio, USB and CAN cannot.
- Fire one channel at a time (D-2Dec.2). The AV pack's fuse and, with Churro, its shunt
  carry the pulse and the logic (≈0.6 A) together (D-14Dec.14); there are no servos (D-19Nov.2).
- Bound each firing pulse in the per-flight configuration.
- No channel ignites a motor (D-1Dec.10).
- After an in-flight reset, pyro resumes only through the phase-specific path
  in the [recovery logic](10-recovery-logic.md).
- Report arm sense and continuity at 1 Hz on the pad
  (D-2Nov.10), as evidence, never as proof of deployment.
- Pin map and sequences: [firmware interface](../firmware-interface.md#pyro-outputs).

## Still open

1. Igniters: all-fire current well under the limit's
   low corner (≈1.7 A: TI gives ±14% above 1.6 A, plus the resistor) at minimum
   battery, harness resistance, the low side's on-resistance (≤30 mΩ at a 2.5 V
   gate) and one Q101 body-diode drop (D-2Nov.5), and a no-fire current of 25 mA
   or more. R69x1–R69x4 are 3.9 kΩ 1% (D-2Nov.14): with one resistor shorted,
   8.4 V armed and 1% parts, that's 0.88 mA through the igniter on the self-test
   (R69x1 / R69x2, low side closed) and 2.33 mA with a shorted high side
   (R69x3 / R69x4, low side open), a tenfold margin at 25 mA. R69x1 / R69x2 also
   carry 1.3 mA back into the flight rail whenever a high side is on; check
   that against the rail's lightest load. "Present" reads about a quarter of a
   volt at the ADC. An igniter rated below 25 mA changes the values, not the
   layout.
2. The arm switch, on J6101 (Mini-Fit Jr. 39281023, D-21Nov.12). It must be maintained, rated above
   F6101 at 8.4 V DC, operable from outside the airframe and reachable from the
   ground with the rocket on the rail (EuRoC LV-0270, 0280, 0540–0550).

## Bench tests, inert loads only

- Arms open: no voltage at J6601 with the board powered and firmware commanding fire.
- Pre-arm self-test: each low side alone pulls its continuity to zero; reopening restores it.
- Arm closed, one high side commanded on with its low side open: load current
  stays below the igniter's no-fire figure and the return node reads near the rail.
- Fire into a resistor at minimum battery, and again with U101 shut down (one
  body-diode drop): current reaches the igniter all-fire with margin.
- Short an output during a timed pulse: FLIGHT_3V3 and U101 stay up; the switch limits.
- Measure the continuity current with each low side closed against the igniter's no-fire figure.

The full test list and release gates: [11 Verification](11-verification.md).

[Capture delta](schematic-capture-spec.md#output-energy-and-pyro-outputs) ·
[Connectors and arming](09-connectors-arming.md) ·
[Earlier circuit record](../archive/architecture/implementation-reference/03-energetic-outputs.md)
