# Churro capture spec, after the second Elon pass

Opus, 14 December 2026. DRAFT, not decided: the deletions in section 1 wait on Seán. Values come from the TI BQ25886
data sheet (read 14 Dec) unless marked INFERRED or MODEL. Supersedes the 8 September sheets f01–f08 once decided.

## 1. The second pass (the deletions were not taken, D-14Dec.11)

Seán, 14 Dec: the AV path stays on Churro ("Non"); the link to Burrito stays ("Non. Je n'aime pas cela."); fuse plus
TVS replaces the active cut-off ("Oui"). On measurement: "Je ne veux pas dupliquer les INA237s ... Burrito lis sa
batterie ... c'est un préoccupation locale de chaque plat non?" Proposed from that, not decided: the three INA237s
and the ADS1115s go; J102 stays with the TCA9535 alone (three STAT, three PG); Fajita and Salsa each judge their own
servo supply and report one health state on CAN, no voltage.

Seán, 14 Dec, to that: the INA237s, ADS1115s and TCA9535 stay ("Non"); Fajita and Salsa each report one "servo
supply OK" health state on CAN, no voltage ("Oui").

What each remaining block is for, and whether something already does that job.

| Block | Its job | Who already does it | Proposal |
|---|---|---|---|
| AV current path through Churro to J101 | Feed Burrito | The pack's own lead, as PROP, ACT and the Vega now do (D-14Dec.10) | Delete: every pack gets a Y lead at the pack, one leg to its load, one fused leg to Churro. Churro carries charge current only (< 1 A a channel) |
| Three INA237s | Pack voltage and current to Burrito | AV: Burrito's own INA237 (U7101). Vega: its own telemetry. Actuator: Fajita and Salsa, if each reports its servo-rail voltage on CAN (the Salsa requirement agreed 14 Dec, extended to Fajita) | Delete |
| ADS1115s, NTC readings | Temperature to Burrito | Each charger's TS pin stops charging outside 0–60 °C; nobody acts on the reading in flight | Delete |
| TCA9535 (STAT, PG) | Charger state to Burrito | A pack held at 8.4 V on the rail, seen by whoever reads it, shows its charger works; a stopped charger shows as a slow fall | Delete; an LED on each STAT for the bench |
| J102 to Burrito | I²C, fault line, power hold | Nothing on Churro left to read | Delete: Churro has no wire to Burrito |
| Umbilical sense contact | Pull-away detection | Burrito's accelerometer sees lift-off; nothing in the logic uses pull-away | Delete |
| Active over-voltage cut-off | The common-cause path | A TVS that conducts above about 7 V and the input fuse it then blows; the chargers stop at 6.2–6.6 V and survive 20 V | Replace with fuse plus TVS |
| On-board chargers | Hold the packs for 6 h (LV-0320, no hatch) | Ground chargers through a six-contact umbilical were the alternative: live pack voltage on the vehicle's half after pull-away, so a diode and fuse per pack again, and a bigger connector | Keep |

Cost of the pass: Burrito learns nothing from Churro directly; a charger fault is seen only as a pack voltage that
falls on the rail. Every pack's negative still meets at Churro's ground, so a short from the Vega's positive to
Burrito's ground now has a path: the pack-end fuse on each charge leg covers the positive side only.

## 2. What is left

```
umbilical 5 V (2 contacts) ── fuse ── TVS ── bulk ──┬── charger AV  ── charge leg (3 pins) ── AV pack Y lead
                                                    ├── charger ACT ── charge leg (3 pins) ── actuator pack Y lead
                                                    └── charger CATS── charge leg (3 pins) ── Vega pack Y lead
```

Charge leg: BAT+, BAT−, NTC (the NTC's other end on BAT−). Each leg fused at the pack, in the harness.

## 3. One charger channel (×3, identical)

| Pin or part | Value | Why |
|---|---|---|
| U: BQ25886RGER | VQFN-24 4 × 4 | D-14Dec.9 |
| VSET | 1 MΩ to GND | > 150 kΩ selects 8.4 V; a resistor rather than a floating pin (INFERRED: the data sheet says floating) |
| ICHGSET | 2.26 kΩ 1% | ICHG = R / 3810 Ω/A = 0.59 A; termination at 59 mA |
| ILIM | 909 Ω 1% | IINMAX = 1110 / R = 1.22 A; three channels 3.7 A on the bus at most |
| D+ to D− | shorted | BC1.2 reads a short as a dedicated charger, 3 A, so ILIM sets the limit (INFERRED from BC1.2; open would give 500 mA) |
| CE | to GND | charge always enabled (900 kΩ internal pull-down as well) |
| OTG | to GND | never drive the bus from a pack |
| TS | 5.23 kΩ REGN to TS, 30.1 kΩ TS to GND, 103AT NTC at the pack | TI's values for 0–60 °C |
| STAT | TCA9535 input, 10 kΩ pull-up to `EXT_3V3` | Burrito reads it (D-14Dec.11) |
| PG | TCA9535 input, 10 kΩ pull-up to `EXT_3V3` | also shows the umbilical is in |
| Inductor | 1 µH, Isat ≥ 2.5 A (Murata DFE252012F-1R0 or Vishay IHLP2525CZER1R0M01) | TI's typical application |
| VBUS | 1 µF 25 V | data sheet minimum |
| PMID | 2 × 22 µF 25 V 0805 | about 20 µF at 5 V; TI's minimum is 10 µF after derating, 44 µF recommended |
| SYS | 22 µF 25 V 0805 at the pins, 4 × 22 µF 25 V X6S 1206 behind | boost output, no load on SYS; about 44.9 µF at 8.4 V against TI's 44 µF after derating (D-14Dec.19) |
| BAT | 22 µF 25 V 0805 at the pins, 22 µF 25 V X6S 1206 behind | about 15.5 µF at 8.4 V against TI's 10 µF after derating (D-14Dec.19) |
| REGN | 4.7 µF 10 V | |
| BTST | 47 nF | SW to BTST |

The pack and its load sit on BAT, never on SYS (D-14Dec.9).

## 4. Input

| Part | Value | Why |
|---|---|---|
| Umbilical connector | 2-contact, keyed, locking (part with Jay) | charge pair only |
| Fuse | 5 A, fast | 3.7 A worst case |
| TVS | SMBJ6.0A-class: 6.0 V stand-off, 6.67 V minimum breakdown | conducts on a supply set too high or reversed, so the fuse opens before the chargers see 20 V |
| Bulk | 100 µF | the cable's inductance on a hot plug |

## 5. Open

- Parts against JLC stock (D-10Dec.5): BQ25886RGER, the inductor, the connectors.
- Whether VBUS removal resets the 12 h timer (data sheet silent): bench.
- Reverse blocking with the bus shorted: bench (D-14Dec.9).
- Size, MODEL: about 1,100 mm² of parts, so about 60 × 45 mm with the rail bands; Seán's call 60 mm (2/5). The STEP
  follows the circuit.

## 6. Packs (provisional, Seán 14 Dec)

AV 2S1P Molicel P45B; actuator 2S2P P45B; CATS Vega 2S1P P45B.

CATS Vega battery port: 7–24 V (CATS manual §5.1.1; §5.4: 2–5 cell LiPo or Li-ion, reverse-polarity protected,
about 100 mA). Its pack stays 2S1P Molicel P45B (sizing provisional): 8.4 V full, 7.0 V floor (3.5 V a cell), a
higher floor than the 6.0 V the servos need on the actuator pack, so it flies fully charged. The BQ25886 at 8.4 V is
inside the range. Checked 14 Dec 2026.

## 7. Antennas (D-14Dec.18)

Burrito's J4501 (GNSS) and J4601 (LoRa) are vertical SMA. Each antenna ends in SMA, with no U.FL joint in the path
(Seán: a U.FL is a point of failure under launch loads).

| Job | Antenna |
|---|---|
| GNSS, passive, L1 | Taoglas TFX125.B: flexible film, 176 × 37 mm, SMA jack on its housing, SMA male-to-male lead |
| LoRa, 868 and 902–928 MHz | C&T RF adhesive blade (115 × 22 mm, SMA male, 1 m RG174; a shorter cable if the maker allows; VSWR measured on arrival) |

Both assume the av-bay wall is RF-transparent where they sit; that is Rose and Alex's material choice.

## 8. Status lights (Seán, 14 Dec: "les ajoute sur churro", then "Trois leds? Vert, blanc, or.")

Three single-colour LEDs, green, white and amber, each from a spare TCA9535 pin (it has 10 free), sinking current
from `EXT_3V3` through a resistor. No new chip: the LP5012 proposed earlier goes.

- IR-7 is amended: Burrito reads Churro, and writes only the TCA9535's three LED outputs (Seán, 14 Dec: "Burrito
  peut écrire à Churro"). A wrong write lights a wrong LED; the charger inputs on the same chip are inputs, and
  nothing on the power path listens to the outputs.
- At power-up every TCA9535 pin is an input, so the LEDs are off until firmware sets them.
- Bright, as Seán asked ("je pense de façon brillante", 14 Dec): each TCA9535 pin drives a small N-MOSFET
  (2N7002-class, gate pulled down), and the LED runs from the actuator pack through about 560 Ω, about 10 mA. Off at
  power-up: the TCA9535's pins start as inputs and the pull-downs hold the gates low. The actuator pack, not a
  recovery pack, pays for the light: about 30 mA, under 0.2 Ah over the 6 h on the rail. DRAFT, Seán's call.
- Burrito's I2C4 is its own controller, apart from the flight sensors (I2C1–3), but U7101, Burrito's battery monitor,
  shares it with J102 (D-1Dec.3). Firmware (Anav): time-outs and a bus clear (nine clocks) on I2C4.
