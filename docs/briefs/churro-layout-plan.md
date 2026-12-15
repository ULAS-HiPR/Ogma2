# Churro layout plan, before placement

Opus, 14 December 2026. Written under [standing-rules.md](../../standing-rules.md) before any part moves: the hard
copper, the chip makers' layout sections, one distance row per passive, the floor plan. Nothing here is placed yet.
Each number is marked **[R]** when a requirement or a datasheet fixes it and **[J]** when it is engineering judgement
for Seán to challenge. The first placement of 14 Dec, made without these rules, was withdrawn. Fable's review the same
evening changed four things, all approved by Seán: the SYS capacitors' rule measures the loop, the AV connectors sit
side by side, F601 is gone (D-14Dec.14), and the pull-ups carry no distance rule.

## 1. Chip makers' layout sections (D-24Nov.4 rule 6), read 14 Dec

| Chip | Source | What it says |
|---|---|---|
| BQ25886 (U101, U201, U301) | TI BQ25886 data sheet, 11.1, "in this specific order" | 1 SYS capacitor as close to SYS and GND as possible; 2 PMID capacitor as close to PMID and PGND as possible, shortest copper; 3 inductor terminal to SW as close as possible, SW copper area minimal but wide enough for the input current; 4 decoupling on the same side, next to the IC, shortest connections; 5 analog and power ground joined at the thermal pad; 6 thermal pad soldered, enough thermal vias to the ground plane; 7 vias sized for the current. Pin table: VBUS 1 uF as close to the IC as possible; 2 x 22 uF on SYS and 10 uF on BAT "closely"; REGN 4.7 uF; BTST 47 nF from SW to BTST |
| INA237 (U501-U503) | TI INA237 data sheet, 10.1 and 9 | IN+ and IN- to the shunt by a Kelvin (4-wire) connection; the VS bypass, typically 0.1 uF, as close as possible to the supply and ground pins |
| TCA9535 (U505) | TI TCA9535 data sheet, 7.4.1 and 7.4.2 | Bypass and decoupling capacitors as close to the TCA9535 as possible; the example shows an 0603 cap and 10 k pull-ups, no value or distance |
| ADS1115 (U504) | TI ADS1115 data sheet, 11.1 and 10.2 | At least 0.1 uF on VDD, as close to the pin as possible, on the same layer, with no via between it and the device; good ground returns; fill voids with ground |

None of the four gives a number, so every distance below is [J], by Burrito's precedents (D-23Nov.1: 3 mm for a
chip's 100 nF, 2 mm for regulator input and output capacitors, 1.5 mm for a switcher's power capacitors).

## 2. Hard copper, reserved before placement (D-23Nov.23)

| Path | Current | Reservation |
|---|---|---|
| AV: J601 pin 1, R501 (5 mOhm shunt), the CHG_AV node, J604 pin 1, and GND back | Burrito's draw; U101 limits near 6 A | J601 and J604 side by side with R501 between, about 15 mm, as a pour both ways (D-14Dec.14). U101's BAT pins tap the node; they carry charge current only. For scale: 2.5 mm of 1 oz outer copper at 6 A rises about 18 C, about 3.5 mm for 10 C [J: IPC-2221, Fable's calculation] |
| 5 V bus: J401, F401, VBUS_5V to the three chargers' VBUS pins | 3 x 1.22 A, 3.7 A at most [R: ILIM, D-14Dec.9] | 1.5 mm, or a pour [J] |
| Each charger's PMID, SW and SYS loop | about 1.2 A in, switching at 1.5 MHz | TI 11.1 order; SW copper as small as the current allows [R: TI] |
| Actuator and CATS charge legs, J602 and J603 to their shunts and chargers | about 0.6 A [R: ICHG] | 0.4 mm [J] |
| Each charger's thermal pad | | Thermal vias to the inner ground plane [R: TI 11.1 item 6]; count to follow TI's example once the stack-up is set |

Ground: one continuous plane on an inner layer (the guide's rule 4 "before either board"); each charger's analog and
power ground meet at its thermal pad [R: TI 11.1 item 5]. The board stays four layers, as the 8 September draft, unless
Seán says otherwise [J].

## 3. One row per passive (D-24Nov.1)

Every row names the part, its chip and the pin it serves. The three charge channels are identical, so each row holds
for n = 1, 2, 3.

| Part | Chip, pin | Job | Distance |
|---|---|---|---|
| Cn04 (22 uF 0805) | pad 1 to Un01 SYS 15, 16; pad 2 to Un01 GND 19, 20 | the boost's switching loop is SYS to GND, TI order 1; the rule measures both pads (D-14Dec.15). It takes the tight spot | 1.5 mm each pad [J] |
| Cn05, Cn09–Cn11 (22 uF 1206) | Un01 SYS 15, 16, by the SYS pad only | bulk SYS capacitance behind the 0805 (D-14Dec.19): two face-to-face pairs on one SYS pour, each SYS pad within 1 mm of its partner's, each ground pad with its own plane via | 8.0 mm from the SYS pins, 1.0 mm to the partner [J] |
| Cn02 (22 uF) | pad 1 to Un01 PMID 21, 22; pad 2 to Un01 GND 19, 20 | PMID input capacitance, TI order 2 | 1.5 mm each pad [J] |
| Cn03 (22 uF) | the same pins | second PMID capacitor: optional in TI's figure 20, stacked beyond the first in figure 35 | 3.0 mm each pad [J] |
| Ln01 (1 uH) | Un01 SW 17, 18 | the boost inductor, TI order 3, SW copper small | 1.5 mm [J] |
| Cn01 (1 uF) | Un01 VBUS 23 | VBUS bypass, "as close as possible" | 1.5 mm [J] |
| Cn07 (4.7 uF) | Un01 REGN 11 | gate-drive supply, TI order 4 | 1.5 mm [J] |
| Cn08 (47 nF) | pad 1 to Un01 BTST 12; pad 2 to Un01 SW 17, 18 | bootstrap; BTST and SW sit at opposite ends of the SYS side, 2.8 mm apart, so one 0402 can't be 1.5 mm from both (Fable, approved 14 Dec) | BTST 1.5 mm, SW 2.5 mm [J] |
| Cn06 (22 uF 0805) | Un01 BAT 13, 14 | BAT capacitance, "closely" (D-14Dec.19) | 2.0 mm [J] |
| Cn12 (22 uF 1206) | Cn06's BAT pad | bulk BAT capacitance, face to face with Cn06 | 1.0 mm [J] |
| Rn01 (ILIM) | Un01 ILIM 8 | sets the input limit; a long trace picks up SW noise | 3.0 mm [J] |
| Rn02 (ICHGSET) | Un01 ICHGSET 10 | sets the charge current | 3.0 mm [J] |
| Rn03 (VSET) | Un01 VSET 6 | selects 8.4 V | 3.0 mm [J] |
| Rn05 (RT2) | Un01 TS 7 | the TS divider's bottom sits at the pin (D-24Nov.4 rule 4) | 3.0 mm [J] |
| Rn04 (RT1) | Un01 REGN 11 | the TS divider's top, fed from REGN | 3.0 mm [J] |
| C501-C503 (100 nF) | U501-U503 VS 6 | INA237 bypass | 2.0 mm [J] |
| R501-R503 (shunts) | U501-U503 IN+ 10, IN- 9 | Kelvin sense; the sense pair runs as a pair | 5.0 mm [J] |
| C504 (100 nF) | U504 VDD 8 | ADS1115 bypass, same layer, no via between [R: TI] | 2.0 mm [J] |
| R504 (divider top) | the VBUS_5V copper | what leaves a rail leaves through its resistor, at the rail (D-24Nov.4 rule 4) | 2.0 mm from the rail [J] |
| R505 (divider bottom) | U504 AIN3 7 | the divider's bottom at the pin (D-24Nov.4 rule 4) | 3.0 mm [J] |
| C505 (100 nF) | U505 VCC 24 | TCA9535 bypass | 2.0 mm [J] |
| R512-R514 (560 Ohm) | the CHG_ACT copper | LED current leaves the actuator pack through its resistor, at the pack's copper (D-24Nov.4 rule 4) | 2.0 mm from the rail [J] |
| R515-R517 (100 k) | Q501-Q503 gate 1 | gate pull-down at the gate, so an open line holds the LED off | 2.0 mm [J] |
| D401 (TVS) | J401 pin 1, after F401 | clamps the bus where it enters | 5.0 mm of J401 [J] |
| F401 (5 A) | between J401 pin 1 and VBUS_5V | on the line from the connector | 5.0 mm of J401 [J] |
| C401 (100 uF) | VBUS_5V, by D401 | bulk against the cable on a hot plug | 10 mm of J401 [J] |
| C601 (1 uF) | J605 pin 1 (EXT_3V3) | bulk where Burrito's 3.3 V arrives | 3.0 mm [J] |

The checks follow D-24Nov.4 rule 2: the build reports how many rows it measured, and each rule is first shown failing
on a planted miss.

## 4. Floor plan (D-4Dec.4, D-4Dec.5, D-14Dec.1)

- 60 mm wide; 4 mm of bare board along both short edges for the rails; no holes [R].
- Left long edge: the three pack connectors J601-J603, in channel order [R: every connector at the edge].
- J601 (AV pack) and J604 (AV lead to Burrito) side by side on one long edge, R501 between them (D-14Dec.14).
- The other long edge: J401 (umbilical) and J605 (GH to J102); J602 and J603 wherever the edges have room, packed.
- The STAT and PG pull-ups carry no distance rule: slow DC lines (Fable, approved 14 Dec).
- Three identical channel strips across the board, each: pack connector, shunt and INA237, then the charger block in
  TI's order (SYS and PMID capacitors first, inductor at SW) [J].
- Between the strips and the right edge: the input block at J401, then the TCA9535 with its pull-ups, the ADS1115
  with its divider, the LED drivers [J].
- Length from placement, packed (D-4Dec.6).

## 5. Before placement starts

- Approved by Seán, 14 Dec: the [J] rows as corrected, four layers, the AV pour.
- Check before ordering: a 22 uF 25 V 0805 loses much of its capacitance at 8.4 V (order of magnitude, not read on a
  data sheet); TI wants 2 x 22 uF on SYS after derating, so 1206 parts or a third capacitor may be needed.
- Port this into `hardware/churro/layout/spec.py` in Burrito's format, so the same engine (`tools/layout/`) places,
  checks and counts, with Burrito's checks reused (`hardware/burrito/tools/pcb/`).
- JLC's current capabilities for the stack-up, looked up and cited (D-23Nov.17).
