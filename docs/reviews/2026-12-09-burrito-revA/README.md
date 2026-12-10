# Burrito Rev A adversarial review, 9 December 2026

Before the fresh JLC order, four agents reviewed the Rev A order files in parallel, one lens each, from
[the review prompts](../../briefs/burrito-adversarial-review.md). Each agent was Claude Opus 5.5 at extra effort
(Seán, 9 Dec). The brief asks for every S1 and S2 to go to a second model to confirm or knock down before anyone
acts on it; that check is below.

| File | Lens | Commit reviewed | S1 | S2 | S3 |
| --- | --- | --- | --- | --- | --- |
| [lens-a-power.md](lens-a-power.md) | A, power and protection | 1c1bcbf | 0 | 1 | 9 |
| [lens-b-processors.md](lens-b-processors.md) | B, processors, clocks, resets and buses | 1c1bcbf | 0 | 1 | 7 |
| [lens-c-pyro.md](lens-c-pyro.md) | C, pyro and arming safety | 1c1bcbf | 0 | 1 | 6 |
| [lens-d-manufacture.md](lens-d-manufacture.md) | D, manufacture and assembly | a3662b2 | 0 | 3 | 5 |
| [pin1-check.csv](pin1-check.csv) | D's checklist: where pad 1 of each of the 64 polarised placed parts must sit, board top view | | | | |

The four reports are the agents' own text, unedited. They are model output and are committed at Seán's request
(9 Dec), an exception to AGENTS.md's rule against raw model output. Read every finding as a claim until it is
checked. Both 1c1bcbf and a3662b2 hold the same board as 5a45ce0, the export for the order.

## Second check of the S1s and S2s

Done on 9 Dec in Seán's working session (Claude Opus 5.5, a fifth session, not one of the four; the same model, so
not fully independent). Board checks on a KiCad 9 copy of `Burrito.kicad_pcb` (`tools/pcb/kicad/conv9.py`), refilled
and DRC'd by KiCad 9.

| ID | Finding | Second check | Verdict | Before the order? |
| --- | --- | --- | --- | --- |
| A1 | All logic power reaches the shunt R7101 through one 0.3 mm track, 13 mm of it on In2.Cu (0.5 oz), with one 0.3 mm via at each end; `LOGIC_FEED` asks for 1.0 mm | Observed: eight `VBAT_SHUNT_IN` segments, all 0.3 mm (0.71, 1.55, 0.25, 1.35, 0.57 mm on F.Cu; 3.11, 9.10, 0.78 mm on In2.Cu) and two 0.6/0.3 mm vias, as the lens says. Observed: `VBAT_PROTECTED`'s only load is U1301, so the current is capped by what the buck can deliver. Inferred: the 4 V loads are all limited (U1701 1.5–1.9 A, U1501 0.35–0.44 A), so a sustained overload draws about 1.8 A at U101's 6.0 V turn-off, which warms the track but shouldn't open it; a short on `VBAT_PROTECTED` itself takes the logic down whatever the track does. Widening it where it lies doesn't fit: at 0.6, 0.8 and 1.0 mm KiCad 9 finds 3, 10 and 16 clearance or short errors against GND, 4V_PRE, BAT_OV_DIV, BAT_SHDN_N and ENERGY_TAP copper on In2.Cu and F.Cu. | Confirmed as drawn; harm lower than the lens says. S3. | No. A fix is a hand re-route (Seán's call); otherwise a thermal camera at 2 A on board 1. |
| B-1 | SET0 and SET1 both on GND with CWD pulled up, so the TPS3430 watchdog can't be disabled: a blank or halted flight MCU is reset every ≈0.3 s | Observed: U2302 pads 3 (SET0) and 6 (SET1) each run to the exposed pad by a 0.25 mm F.Cu track under the body; pad 2 (CWD) on `WATCHDOG_CWD` (R2310 to FLIGHT_3V3). TI SBVS366 (read 9 Dec): with CWD at 10 kΩ to VDD and SET0 = SET1 = 0, tWDL 7.65–10.35 ms and tWDU 92.7–125.4 ms; SET0 = 1, SET1 = 0 is the only disable; disabled at power-up until tRST (170–230 ms) ends; WDI acts on falling edges only. | Confirmed. | No. U2302 is fitted by hand: leave it off for bring-up and fit it once the heartbeat firmware runs. On a fitted board, drive TP9 (`SUPERVISOR_WDI`) at 20–80 Hz for SWD. Rev B: SET0 to VDD through a jumper. |
| C1 | R69n1.1 (`FLIGHT_3V3`) sits 0.60 mm from R69n2.2 (`OUTPUTn_HIGH`) on all three channels; a solder bridge puts 3.3 V on the igniter's high side, past the arm switch and the TPS1H100 | Observed: lands R6911.1 x 129.500–130.450 and R6912.2 x 127.950–128.900 at the same y, a 0.600 mm gap; the same on R6921/R6922 and R6931/R6932; nets as stated. Inferred: 0.6 mm between 0603 lands is ordinary spacing, so a bridge is unlikely, and a meter reading finds one for certain. | Confirmed as a path. S2 stands for its consequence. | No layout change proposed. Every board, before first power: `FLIGHT_3V3` to each `OUTPUTn_HIGH` reads 7.80 kΩ ±2 %. Firmware: no low side closes in the pre-arm test unless the open reading is in the expected band. Rotating R69n2 by 180° would leave a bridge shorting only one 3.9 kΩ leg, but re-routes three channels. |
| D1 | Every pour runs to 0.20 mm from the board edge; standing rule 4 (D-4Dec.13) says 0.3 mm | Observed: `min_copper_edge_clearance` is 0.2 in `Burrito.kicad_pro`; KiCad 9's refill puts every pour (GND on five layers, FLIGHT_3V3 on In4.Cu) at exactly 0.200 mm. Set to 0.3 and to 0.4 mm and refilled, the pours sit at exactly that, DRC finds no new item and nothing is unconnected. | Confirmed. | Yes: set 0.4 mm (it also clears JLC's 0.4 mm from a V-cut, D6), refill, DRC and export in KiCad 10. |
| D2 | The CPL carries KiCad's rotations with no correction for JLC's footprints; orientation rests on JLC's placement confirmation | Observed: `jlc_files.py` copies KiCad's rotation. pin1-check.csv checked against the board: 60 of 64 rows match the footprint origin and rotation to 0.02 mm; J103, J4401, J6101 and J6601 give pad 1 from the pad centre, which is consistent; every LED's and diode's pad 1 is its cathode net (D9002's cathode on FLIGHT_3V3, as a flyback diode should be). | Confirmed. | Yes, at JLC: check each row against the placement preview before paying, and again on the confirmation images. |
| D3 | The hot plate named for U1301 reheats the whole board, including three Molex headers rated for wave soldering only | Not re-checked: Molex's process ratings for 39281023, 43650-0215 and 43045-0600 weren't read. The change costs nothing. | Accepted. | Done: `jlc-stock.md` now says hot air on the tinned pads, with the air kept off J6101, J103 and J6601. |

No S1. Only D1 needs the board changed before the order; D2 and D3 change how the order and the hand-fit go.

## The S3s

Text fixed on 9 Dec against the board and the datasheets:

- A10: `02-power.md` gives R1701 and R1801 as 32 kΩ and the rails as 3.360 V, and the NOR and CAN no longer appear
  as lost in a dip under 1 ms (both are on `FLIGHT_3V3`, held by C1403, since D-27Nov.2). C1005's value field says
  16 V; the part ordered is 25 V, which is fine.
- B-2: `firmware-interface.md` asks for one falling edge on `SUPERVISOR_WDI` per earned heartbeat, not a toggle.
- B-5: `firmware-interface.md` drops the comms pins the board no longer uses (PC5, PB1, PC2) and says PC1 has no
  driver.
- C5: `firmware-interface.md` no longer says DIAG_EN is tied high when armed: it is on GND on all three TPS1H100s.
- Lens B also found the MS5607's address missing: `firmware-interface.md` now gives 0x77 (PS high, CSB to GND, checked on the board).

On the first boards (bench), with their lens IDs:

- Every board on arrival: meter each `OUTPUTn_HIGH` to `FLIGHT_3V3` (C1), `FLIGHT_3V3` to `RECOVERY_ARMED_VBAT`
  (C2), each DNP energy link R6310, R6410, R6510 open (C7, D4), `FLIGHT_3V3` to GND, and look at the edges (D1).
- Inert fire into ≈0.5 Ω with a current probe on every channel of every board, pass 1.69–2.29 A (C4); into 1 Ω and
  0.5 Ω at 8.4 V and 2 Ω at 6.0 V (C6).
- A1 and A2 under a thermal camera at 2 A; A3 OVLO recovery; A4 a 4V_PRE dip; A7 three inert fires from a sagging
  supply; A9 a load step on 4V_PRE.
- A6: both CAN buses at full load, then one bus shorted, watching the other.
- C3: a short past F6101 from a 6 A limited supply and from a pack, inert, links fitted.
- B-3: hold comms in reset and scope flight's USART3 RX (expect a held break).
- D8, B-7: measure HSE and LSE (MCO) and time LSERDY at each LSEDRV setting.
- B-8: read each MCU's REV_ID at first connect.

For firmware: B-3 (a held-low RX means link down), B-4 (PD7 ODR = 1 before open drain; check IO2SV for I²C4),
B-6 (ignore `EXT_IO2` while `EXT_3V3` is off), B-7 (LSEDRV medium-high or high before LSEON), A5 (`CORE_IMON` can
pass its 1.8 V maximum in an overload; R1406's value is a Rev B item).

Taken into Rev A before the order (D-10Dec.1, [the brief](../../briefs/burrito-revA-changes.md)), after Fable's pass on this list: A3 (R1401 30 kΩ), A4 (C1402 10 nF), A5 (R1406 0 Ω), A6 (R502 113 kΩ), D1, D4, C1 and C2 (rotations), a new pair found by `tools/pcb/bridge_scan.py` (C6605's `OUTPUT3_HIGH` 0.595 mm from C6603's `OUTPUT2_HIGH`), A1 and A2 (the shunt feed and the single vias), and B-1 (SET0 to J2301 pin 6 with a pull-down). For Rev B: B-3 (pull-ups on the TXU inputs), B-5 (drop R9004).

Left as written, nothing to change now: A8 (reversed pack at U101's dividers), C5's leakage size, D5 (check Fajita's
and Salsa's Gecko pad numbering when those boards are drawn), D6 (rails by routed tabs, or ask JLC), D7 (answer JLC's
BOM query if it comes; the footprint names are the old parts').
