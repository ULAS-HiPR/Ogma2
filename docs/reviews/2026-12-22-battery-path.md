# Burrito's battery path against Rev 1's in-flight power loss, 22 December 2026

On 15 August the whole Rev 1 stack restarted twice in flight, about 0.3 s apart
([correction](../../sources/project/ogma-rev1/ogma-rev1-flight-closure.md#correction-22-december-2026-all-four-boards-restarted)).
This checks what the same loss would do to Burrito, before the JLC order.

## Answer

- **Nothing on Burrito or Churro has to change before the order.**
- Burrito rides through a cut at J101 of about **0.2 ms** (0.05 to 0.6 ms over pack voltage and load). Any longer
  cut restarts both MCUs.
- After a restart it should be flying from its checkpoint about **0.15 s** after the contact closes. That includes
  the 100 ms firmware target, which nobody has measured.
- The checkpoint outlasts every cut considered here by at least a factor of three, by calculation.
- What protects a flight is the harness, the checkpoint firmware and the CATS Vega on its own cell.

Calculated, not measured. Model: [battery-cut.py](../calculations/battery-cut.py). It assumes 200 mA on
`FLIGHT_3V3`, 150 mA on `COMMS_3V3` and ceramics derated by about 30 % at the pack voltage; none of these is measured.
The buck's figures come from the base part's sheet (SLVSFS5A). The fitted TPSM63603EXTRDHR's own sheet wasn't read.

## One opening stops the board

| Section | In series |
| --- | --- |
| Pack | Cells and their welds, pack-end fuse and its holder; 2 contacts and 2 crimps more if the pack has its own plug |
| Lead | 2 wires, 2 crimps, J101's 2 contacts (VBAT, GND) and their solder joints |
| Reverse blocking | Q101 (its body diode still conducts if the gate drive fails) |
| eFuse | U101; R1001 open (UVLO low), R1004 open (OVP high), R1005 open (ILIM fault, SLVSE94G p. 24) |
| Shunt | R7101 |
| Buck | U1301; R1301 or R1302 (feedback); R1303 (RT must not be open, SLVSFS5A p. 4) |
| Held core | U1401; R1210 open (EN low), R1402 open (OVLO high) |
| Regulator | U1701; R1702 open (0.8 V out); R1701 open (output rises to about 4 V: over-voltage, not a stop); R1704 |
| Enable loop, until the hold is asserted at launch detect | J103's 2 contacts, 2 crimps, the wire and its switch; D1002, R1012, R1013 |

**Through Churro, add:** J601 pins 1 and 2 with their crimps, R501, J604's 2 contacts with their crimps, and the lead
to J101. That is 4 contacts, 4 crimps and one resistor more than the pack straight on J101. Churro's two 22 µF
capacitors sit on the lead side of R501, so a cut at J601 is ridden through a little longer, about 0.35 ms. A cut at
J604 or J101 is the same as with the pack direct.

## What a cut does

At 7.4 V. Times to a reset count from the cut; times to a return count from the contact closing.

| Cut | `4V_PRE` | `COMMS_3V3` | `FLIGHT_3V3` | U101 back | Resets released | Flying again |
| --- | --- | --- | --- | --- | --- | --- |
| 1 ms | Collapses | Reset at 1.3 ms | Reset at 4.8 ms | 5.2 ms | Comms 29 ms, flight 48 ms | ≈0.15 s |
| 10 ms | Collapses | Same | Same | 5.2 ms | Comms 38 ms, flight 48 ms | ≈0.15 s |
| 100 ms | Near zero | Same | Same | 5.2 ms | Comms 38 ms, flight 50 ms | ≈0.15 s |
| 250 ms | Near zero | Same | Same | 5.2 ms | Comms 38 ms, flight 50 ms | ≈0.15 s |

Part tolerances put the flight reset's release between about 35 and 80 ms, so flying again between 0.13 and 0.18 s
with the firmware target. For the 250 ms cut that is about 0.43 s in all, inside the 550 ms target.

**Why 0.2 ms and not C1403's 2 ms.**

1. Only about 23 µF sits between J101 and U1301. U101 sees undervoltage (6.20 V) about 0.15 ms after the cut
   (threshold 1.122 V, SLVSE94G p. 6).
2. U101 comes back fast, in 70 to 251 µs, only if its output is still above 5.53 V (PGTH, p. 8; behaviour, p. 19).
   That lasts about 0.04 ms more.
3. After that it takes 742 + 49.5 × 22 = 1,831 µs (p. 8), then a 3.4 ms ramp (Eq. 2, p. 18).
4. The buck has dropped below 3 V by then and soft-starts: 0.7 ms, then 3.5 to 7 ms (SLVSFS5A p. 7).
5. U1401 has switched off below 3.27 V and restarts at about 0.2 V/ms with C1402's 10 nF (SNOSDC0A p. 19): about
   16 ms, the longest step.
6. C1403 carries flight for about 4.8 ms at 200 mA (2.3 ms at 400 mA). The path back takes about 28 ms.
7. The TPS3808 then holds reset for 12 to 28 ms (SBVS050N p. 7).

**A contact that bounces.** Openings under about 0.2 ms are ridden through. A longer one restarts the sequence, so
Burrito stays down until about 0.15 s after the last one. Rev 1's pattern, two cuts 0.3 s apart, gives two restarts
with a short spell of flying between them. In flight the enable hold covers at least 0.75 s with the MCU off
(D-2Nov.18). J103's loop, when closed, recharges the enable anyway.

**The checkpoint.** The H563 draws 1.84 µA typical from VBAT with backup RAM, RTC and LSE on; 5.5 µA maximum at
25 °C and 17.25 µA at 85 °C (DS14258 Rev 6, Table 37, p. 145). C219 falls from about 3.1 V to the 1.2 V minimum in
about 30 s typical, about 8 s with the 25 °C maximum, and 1 to 2 s at 85 °C. The capacitor's derating (45 µF) and the
leakage of C219 and D201 are estimates.

**GNSS.** The receiver's `V_BCKP` is not connected, so every cut means a cold start. Rev 1 took 36 s to get its fix
back.

## If the cut lands just after apogee, before the main

- **Checkpoint good:** Burrito comes back in DROGUE with its datum and fires the main at its altitude. At 60 m/s,
  Rev 1's speed at the reset, 0.43 s is about 26 m. Also lost: up to 0.43 s of recording, the radio for about as long,
  and GNSS for half a minute or more.
- **Checkpoint bad:** the armed-without-checkpoint row applies ([recovery logic](../architecture/10-recovery-logic.md#after-a-reset)).
  The main fires on absolute pressure from the last stored datum, or not at all. The CATS Vega, on its own cell, is
  then the only main.
- **Cut during the drogue pulse:** the pulse stops with the pack. Whether Burrito fires that channel again is still
  open (EX-07). This is the real gap.

## What the decisions already cover

| Decision | Covers | Doesn't cover |
| --- | --- | --- |
| D-6.3 | A broken J103 loop in flight; U101 retries after an over-current | Power lost at J101 |
| D-6.4 | The checkpoint through every cut here, by calculation | The restart itself, which needs firmware |
| D-1Dec.5 | J103 chatter for about 42 ms before launch detect; a reset loop can't restart the flight-time cap | Power lost at J101, as it says itself |

## What is left, and the cheapest fix

| Left | Fix | Where | Owner |
| --- | --- | --- | --- |
| A contact opens under shock | Tie each power lead to the sled beside J101, J601 and J604 so the crimps carry no load; check each latch; pull-test each crimp; never fly a contact that was squeezed, glued or repaired. The ties and the last rule are decided (D-22Dec.1), and so is keeping J101's and J102's leads apart (D-26Dec.1) | Harness | The av-bay repository, as [R-1 to R-3](https://github.com/ULAS-HiPR/avbay/blob/main/docs/requirements/README.md) |
| Burrito restarts on any cut over about 0.2 ms | Checkpoint written first at launch detect, restored before anything else (D-19Nov.1, D-6.11); backup-RAM retention switched on in VBAT mode | Firmware | Anav |
| Drogue pulse cut short | Decide the re-fire rule before the first flight | EX-07 | Anav, Seán |
| The numbers are calculated | The test below | Bench | Seán |
| A longer ride-through | Nothing. 220 µF more on `VBAT_PROTECTED` buys about 1.9 ms; 250 ms would take 20 to 30 mF | None | |

## What only the bench can settle

The real ride-through; whether U101 takes its fast path; whether the buck restarts cleanly into a charged output;
whether U1501, which latches off, stays on through the return; C219's real retention; firmware boot time; and
whether the real harness opens at all under a knock.

## Bench test, first board

First PCBA, G0 rules. Inert resistors on J6601, no e-matches in the room. Bench supply limited to 2 A for tests 1 to
5; the real pack with its fuse for test 6.

**Set-up.** An N-MOSFET in the positive lead beside J101, driven by a pulse generator, body diode blocking the supply.
Trigger on TP29 (`VBAT_BURRITO_INPUT`). Scope TP19 (`VBAT_PROTECTED`), TP18 (`4V_PRE`), TP27 (`CORE_HELD_4V`), TP21
(`FLIGHT_3V3`), TP23 (`COMMS_3V3`), ground on TP12 or TP22. Test firmware: a marker pin from the essential loop,
a checkpoint counter every 10 ms, and at boot the reset cause and whether the checkpoint was valid.

| # | Test | Pass |
| --- | --- | --- |
| 1 | One cut, lengthened from 20 µs to 5 ms, at 6.8, 7.4 and 8.4 V, at the pad load and at 400 + 300 mA | Burrito always comes back by itself. Record the longest cut without a reset; below 0.05 ms, look again at C1304 and R1007 / R1008 |
| 2 | Cuts of 1, 10, 100 and 250 ms, 50 of each, phase set to DROGUE, hold asserted. Repeat 10 of each with J103 open | Flight reset released within 80 ms of the contact closing; marker back within 180 ms, and within 550 ms of the last heartbeat; checkpoint valid 50 of 50; phase, launch time and datum restored; no output fires; comms back every time |
| 3 | Two 100 ms cuts 0.3 s apart, then 20 cuts of 1 ms spaced 5 ms, 20 runs each | As test 2, counted from the last closing |
| 4 | J101 open for 1, 2, 5, 10 and 30 s, at room temperature and with C219 warmed to 60 °C | Checkpoint valid at 1 s, 10 of 10 (D-6.4). Once invalid, Burrito takes the armed row, never PAD |
| 5 | A 10 ms cut in the middle of a drogue pulse, into the inert resistor | What the re-fire rule says. Don't run it until that rule is decided |
| 6 | The flight harness and pack, pack straight on J101, then through Churro. Load 1 A. Shake each lead by hand for 5 minutes, pull it sideways at 5 N, then knock the sled 20 times on each axis until Burrito's own ADXL375 reads at least 30 g | Scope trigger at 6.5 V on TP29: no trigger, no reset. The drop across each mated connector changes by less than 10 mV from before to after |

Limits in tests 1 to 4 come from the calculation and the [reset contract](../../interfaces/reset-recovery-contract.md).
The 5 N, 30 g (Rev 1 saw 26.7 g) and 10 mV in test 6 are engineering judgement.

**Stop** if the supply reaches its limit, any part passes 80 °C, or an output fires.
