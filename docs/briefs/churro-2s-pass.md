# Churro, the 14 December requirements pass

Opus, 14 December 2026, after Seán's answers to the Elon-algorithm questions (D-14Dec.5 to D-14Dec.8). Evidence
for the decisions, not a decision itself. Every number without a source is marked ASSUMED or MODEL.

## What Churro is now

Three identical 2S charge channels and two protected actuator feeds. No MCU, no ORing, no 6S. Sections 5 and 6
were rewritten the same day from the data sheets (D-14Dec.9). *(Later that day the two feeds left Churro for the
harness, D-14Dec.10, and AV's fuse went, D-14Dec.14.)*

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

## 5. Charger (decided, D-14Dec.9)

Needs: 2S, 0.2 C or less, charging with its load connected, standalone, reverse blocking, JLC stock (D-10Dec.5).
TI data sheets and product pages read 14 December; stock from LCSC's pages (copies of 26 Nov to 5 Dec).

| | BQ25886 (chosen) | BQ25887 | BQ25756 (D-22Nov.5) |
|---|---|---|---|
| Bus | 5 V (4.3–6.2 V) | 5 V (3.9–6.2 V) | 24 V |
| Set by | pins: VSET, ICHGSET, ILIM | I²C registers; runs on factory defaults | resistors |
| Input over-voltage | stops at 6.2–6.6 V, withstands 20 V | the same | 70 V operating |
| Mid-point wire | none | MID and CBSET pins, balancing on by default | none |
| Area | about 200 mm² (MODEL) | about 200 mm² (MODEL) | about 500 mm² (MODEL) |
| A charger failed short | 5 V on an 8 V pack | the same | 24 V on a pack |
| LCSC stock | 4,608 | 97 | not re-read |

- The chargers do not have to charge. Packs go in full; the job is to hold them for 6 h on the rail (LV-0320)
  against Burrito's, the Vega's and the actuators' idle draw. So balancing has no job and the mid-point wire goes.
- Load on BAT, not on SYS. The BQ25886 has a power path (SYS, through a 17 mΩ battery FET that opens at
  termination and at depletion). Using it would put a switch in each recovery chain's flight path and cannot be done
  for the Vega, whose pack is charged at its own lead. With the load on BAT the charger sees load plus pack current,
  so termination (a tenth of ICHG) may never come; it then holds 8.4 V until the 12 h timer, which counts at half
  rate while the input limits. On expiry it stops until CE toggles (data sheet); whether pulling and refitting the
  umbilical also restarts it is UNVERIFIED.
- Input limit on a plain 5 V supply: D+ and D− left open read as an unknown adapter, 500 mA; shorted together they
  read as a dedicated charger, 3 A, capped by ILIM (KILIM/RILIM, 500 mA minimum). 500 mA at 5 V is about 0.28 A into
  the pack, above Burrito's 0.15 A.
- The cable: Seán's call is about 2 m (2/5). 2 m of 18 AWG at 3 A drops about 0.25 V, 22 AWG about 0.65 V, against
  0.7 V between a 5.0 V supply and the 4.3 V minimum. Past that the chargers cut their own current (VINDPM).
- Reverse blocking is INFERRED: with the converter off the pack sits above the bus behind the boost stage's
  high-side switch and the input blocking FET (QBLK). TI does not state it for a shorted bus. OTG, the one mode that
  drives the bus from the pack, is tied off by its pin. Bench test before trusting it.
- TS: charge stops below 0 °C and above 60 °C and the voltage drops to 8.0 V above 45 °C. If that is accepted for
  C-12, the three NTC comparators of D-22Nov.5 go.

## 6. PROP and ACT protection at 2S (open, waits on the servo list)

Needs as written on 14 December: 6–8.4 V, a limit near the staggered current (20–23 A central), auto-retry so PROP
stays on through an abort (C-05), a fault output for J102 pin 5. Read 14 December:

| Part | Fits electrically | Out of the box | LCSC stock |
|---|---|---|---|
| TI TPS25985 | 4.5–16 V, 60 A, limit 10–60 A, retry or latch | pins only | not listed |
| TI TPS25990 | 2.9–16 V, 50 A, limit 7–50 A | latches off (RETRY_CONFIG default); under-voltage fault default about 11 V; its memory programs only with VDD at 10 V or more | 2,988, about $14 |
| TI TPS25984B | 4.5–16 V, 55 A | not read | 5 |
| TI TPS24770 with a FET | 2.5–18 V | the 70 latches, the 71 retries | 7 (the 70) |
| TI LM5060 with a FET | 5.5–65 V | latches until EN or UVLO toggles | not read |

No eFuse in stock works at 2S without a programming step. Two candidates, neither decided:

- **A fuse on each lead, at the pack.** A fuse opens only on a real short, where a retry would save nothing, so
  C-05's purpose holds. If PROP's and ACT's leads each leave the pack through their own fuse, the 40 A need not
  cross Churro at all: Churro keeps a third, small fused lead for the charger. Against it: Churro has a PROP enable
  today, and something would still have to do that job, or the job be questioned; no fault line (a divider after
  each fuse into the TCA9535 would report it).
- **The TPS25990 programmed once on a bench**, as the branch switch and limit.

What neither fixes, and what it costs. PROP and ACT share one pack. With the two leads joined only at the pack, the
shared resistance is the pack's own: 15 mΩ for 2S2P P45B (MODEL from the cell's 15 mΩ). An ACT servo stalled at
30 A, below any limit sized for four fins, takes 0.45 V off PROP for as long as it lasts and empties a 9 Ah pack
in about 18 minutes. PROP's late, staggered figure in section 2 is 6.4 V, so this lands at about 5.95 V against the
servos' 6.0 V. It is bounded and visible (Burrito reads the pack's voltage), not unbounded. Ways out, in order of
cost: Salsa's firmware limits how long a fin may stall; ACT's fuse sized just above its own staggered current;
Salsa back on its own pack with a fourth charge channel (option D of D-14Dec.4).
Proposed requirement: PROP holds 6.0 V at the servo with ACT drawing its fuse rating.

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
| The umbilical's length and gauge | Jay, launch operations |
| Whether anything must switch PROP off on Churro | Seán, propulsion |
