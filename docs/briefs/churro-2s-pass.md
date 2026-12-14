# Churro, the 14 December requirements pass

Opus, 14 December 2026, after Seán's answers to the Elon-algorithm questions (D-14Dec.5 to D-14Dec.8). Evidence
for the decisions, not a decision itself. Every number without a source is marked ASSUMED or MODEL.

## What Churro is now

Three identical 2S charge channels and two protected actuator feeds. No MCU, no ORing, no 6S.

| Channel | Pack | Charged from | Feeds |
|---|---|---|---|
| AV | 2S 21700 | the umbilical's charge pair | Burrito's J101, through a fuse (D-14Dec.8) |
| Actuator | 2S 21700 (1P or 2P, below) | the same | PROP to Fajita; ACT through Salsa's key to Salsa |
| CATS | 2S 21700 | the same, at the pack's own lead | the CATS Vega, unmodified (LV-0430) |

Burrito reads every channel's voltage, current and temperature over J102's I²C, and Churro's fault line on J102
pin 5. Pin 6 (power hold) has no job on Churro since D-14Dec.8.

## 1. Load table

No servo, solenoid or cable length is chosen yet, so the currents are the model of
[actuator-branch-estimate.py](../calculations/actuator-branch-estimate.py), rerun at 2S in
[actuator-2s.py](../calculations/actuator-2s.py). Its servo figures come from data sheets: Hitec DB961WP 6.5 A
stall at 7.4 V, Savox SB-2290SG 9.2 A, Kpower HB80T 12.3 A.

| Branch | Load | Starts staggered (low / central / high) | Starts together |
|---|---|---|---|
| PROP | 2–4 of Fajita's 9 valve servos plus the e-reg | 11 / 20 / 47 A | 20 / 32 / 62 A |
| ACT | 4 fin servos plus 2 solenoids held open | 10 / 23 / 43 A | 18 / 35 / 54 A |

Both branches draw on one actuator pack, so the pack sees their sum when they overlap: about 43 A staggered,
67 A together, in the central case. Seán's call before these numbers: about 20 A in total, 3 A a servo (2/5).
The data sheets put a single servo's stall at 6.5–12.3 A.

Cell: Molicel INR21700-P45B, the PDR's "about 4000 to 5000 mAh" class: DC internal resistance 15 mΩ at 50% SOC,
45 A continuous (Molicel data sheet).

## 2. Voltage at the servo

Pack sag plus 10 mΩ of board (ASSUMED) plus the harness out and back. Harness ASSUMED 0.5 m to Salsa, 2.5 m to
Fajita. HV servos are specified down to 6.0 V. Central case; "at Go" is a pack held at 8.2 V by its charger,
"late" is 7.4 V.

| Branch, pack, wire | At Go: staggered / together | Late: staggered / together |
|---|---|---|
| PROP, 2S1P, 14 AWG | 6.6 / 5.6 V | 5.8 / 4.8 V |
| PROP, 2S2P, 12 AWG | 7.2 / 6.6 V | 6.4 / 5.8 V |
| ACT, 2S1P, 14 AWG | 7.1 / 6.5 V | 6.3 / 5.7 V |
| ACT, 2S2P, 14 AWG | 7.4 / 7.0 V | 6.6 / 6.2 V |

Each row loads one branch alone; with both drawing on one pack, the pack's share of the drop roughly doubles.

Verdicts:
- **ACT at 2S holds** with a 2S2P pack.
- **PROP at 2S holds only** with a 2S2P pack, 12 AWG to Fajita and starts staggered by Fajita's firmware. Overlapping
  starts late in a mission fall below 6.0 V. With 6S and a buck at the load (D-21Nov.1) the valve servos saw a
  regulated 7.4 V whatever the pack did; at 2S their torque follows the pack.
- Ways out if PROP fails at the real numbers: a 6S pack for PROP alone (two pack voltages again), heavier copper, or
  Fajita powered in the propulsion bay (Seán said no, 14 Dec).

## 3. Modes

| Mode | Burrito | CATS Vega | Fajita, Salsa | Charge bus |
|---|---|---|---|---|
| On the rail, umbilical in | AV pack; its charger carries the load and tops it up | CATS pack, same | actuator pack; ACT open until Salsa's key | live |
| Umbilical pulled at Go | AV pack | CATS pack | actuator pack | dead: no charger may drain its pack |
| Armed, flight | AV pack | CATS pack | actuator pack through PROP and ACT | dead |

## 4. Single faults on what the two recovery chains share

Burrito's chain and the Vega's chain share only Churro: the charge bus, its ground and the board itself.

| Fault | Effect | What contains it |
|---|---|---|
| Charge bus or umbilical shorted | Bus collapses | Input fuse; each charger must block reverse current from its pack (requirement, below) |
| Ground supply set too high, or a surge on the umbilical | Reaches all three chargers at once: the one common-cause path | Over-voltage cut-off and TVS at the bus input, rated above any supply the pad could connect (requirement) |
| One charger fails short, input to pack | The bus voltage reaches that pack and its load: one chain | A low bus voltage makes this benign; Burrito's own over-voltage stops trip near 9 V; the Vega's input limit is unknown |
| One charger fails on (overcharge) | One pack | The temperature gate; a charger with its own over-voltage stop |
| A short on Churro from a pack's net to ground | That pack | A fuse at the pack end of each lead (D-22Nov.6 did this for the CATS cell) |
| AV net shorted to the CATS net | Two 2S packs in parallel; neither is lost | Same voltage by design |
| PROP or ACT shorted | The actuator pack | Its branch protection; separate packs keep both recovery chains |

No single fault takes both chains if four requirements hold: each pack has its own charger; each charger blocks
reverse current; each pack's lead is fused at the pack; the bus input has over-voltage protection.

## 5. Charger

Needs: 2S, 0.2 C or less (about 0.9 A on a 4.5 Ah cell), charging with its load connected, so termination
settable or defeatable; standalone, or configured by Burrito over I²C; reverse blocking; JLC stock (D-10Dec.5).

- **Low-voltage bus, boost chargers.** TI BQ25887 (2S from a 5 V input, cell balancing, I²C): UNVERIFIED, the data
  sheet is not read yet. For it: a shorted charger puts 5 V on a 2S pack, which is harmless. Against it: the bus
  carries about 3 × 9 W at 5 V, about 5.6 A; three parts on one I²C address need a mux or must run on defaults.
  Configuring them from Burrito would also break IR-7 (Burrito only reads Churro), so they would have to run on
  their defaults.
- **24 V bus, buck-boost.** BQ25756, already decided (D-22Nov.5): standalone by resistors, any pack voltage. Against
  it: about 500 mm² each with four FETs and an inductor, and a shorted charger can put 24 V on a pack.
- The termination behaviour with a load attached is UNVERIFIED for both. The choice waits on the data sheets.

## 6. PROP and ACT protection at 2S

The LM5069 needs 9 V or more. Needs: 6–8.4 V, a limit at the staggered current (20–23 A central), auto-retry so
PROP stays on through an abort (C-05), a fault output for J102 pin 5.

- TI LM5060: high-side controller with an external FET, 5.5–65 V, but it latches on over-current until EN or
  UVLO toggles (TI product page). That fights C-05.
- TI TPS25985, an integrated eFuse for about 4.5–16 V at tens of amps: UNVERIFIED, product page not read yet.
- Pick after the servo currents exist; the limit follows the staggered figure.

## 7. Size

Inventory, MODEL courtyards: three charge channels (about 200 mm² each with boost chargers, 500 with BQ25756),
three INA237s with shunts, three NTC gates, three pack connectors, three pack fuses, PROP and ACT stages, output
connectors to Burrito, Fajita and Salsa's key, the umbilical connector, the J102 GH, bulk on each actuator output.
About 2,300 mm² with boost chargers, 3,200 mm² with BQ25756.

At a power board's density (about 0.5) and 60 mm wide, plus the 4 mm rail bands: about **85 mm** with boost
chargers, **115 mm** with BQ25756. Seán's call: 80 mm (2/5). MODEL, 2/5.

## Missing inputs

| Input | Who |
|---|---|
| Every servo's part number (Salsa's fins and lock, Ériú's canards, Fajita's valves, the e-reg) | Jay, the Salsa owner, propulsion |
| Fajita's harness length | Jay, propulsion |
| RCS solenoid voltage and current | Salsa owner |
| The CATS Vega's input range | its manual |
| Charger and branch-protection data sheets | Opus, once ti.com can be read |
