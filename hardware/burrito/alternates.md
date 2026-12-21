# Burrito Rev 1.0: alternates for the short parts

9 December 2026, Claude (Opus), from the brief in `docs/briefs/burrito-shortfall-alternates-opus.md`. **Accepted the
same evening as D-9Dec.4** ("i accept all"; 1 MB of flash: "1mb sholud be fine"), and written into the fields by
`tools/jlc/apply_swaps.py`. On 21 December U401 became the STM32H562RGT6, with JLC at 0 on both H563 versions (D-21Dec.1). U7101 became the INA237 at JLC and C1403 stays the Nichicon by hand (D-9Dec.5). J501 and J502 became the through-hole
G125-MV10605M2P on a new footprint (D-9Dec.6), in stock, so the CAN connectors no longer miss the January target. Five boards are wanted complete by the end of January 2027,
which J501 and J502 (Mouser, 2 Mar) miss.

Labels: **observed** (read today, source and time given), **inferred** (reasoned from observed facts), **unknown**.
JLC figures are from JLC's own part search, read as text in the browser pane, 16:40–16:50 UTC on 9 Dec. Figures
marked "am" were read earlier on 9 Dec (DigiKey, Mouser) and are in D-9Dec.2 or that session's notes. The
jlcparts scrape (9 Dec) was used to find candidates only: its stock figures were days old and disagreed with JLC
(TPS1H100B 273 in the scrape, 1 at JLC).

Pin fit is checked by `tools/jlc/pin_check.py` (output in `tools/jlc/pin_check.out`): ST's open pin data for the MCUs,
datasheet pin tables against each pad's net for the rest. Every alternate below passes.

## The table

Rungs: **a** same part, other source · **b** another orderable of the same die · **c** a different part, form, fit
and function · **d** none, hand-fit later. Quantities are for five boards.

| Line | Job | Leaned-on parameters | Best option (rung) | Where, stock | Date | Price | What changes | Evidence | Conf. | Smallest check left |
|---|---|---|---|---|---|---|---|---|---|---|
| **U201** flight MCU, STM32H563VIT6 (D-9Dec.2 made it the H573VIT6) | Flight MCU: timing, sensors, NOR, pyro authority, both CANs (D1) | LQFP-100 pins and alternate functions as mapped; 640 KB RAM; 250 MHz. Internal flash size is not recorded as a requirement anywhere (inferred from decisions, current-system, firmware-interface) | **STM32H563VGT6 (b)**: same die (ST pin data: DIE484), 1 MB flash instead of 2 MB | JLC C18221950: 2,100 in stock (observed) | Now | $9.76 at 1 | Value, MPN, LCSC; the `Assembly` field goes, so JLC places it. Firmware target H563xG | pin_check PASS, 100 pins, name, type and every signal identical (VGTx vs VITx) | 4 hardware; firmware fit unknown | Anav: do the flight image and anything planned in internal flash fit 1 MB (two 512 KB banks)? |
| **U401** comms MCU, STM32H563RIT6 | Comms MCU: radio, GNSS, USB service (D1) | LQFP-64 pins as mapped; 640 KB RAM | **STM32H563RGT6 (b)**: same die, 1 MB flash | JLC C22470894: 23 in stock (observed); DigiKey 0, one due 10 Feb 2027 (observed) | Now | $18.18 at 1 | As U201 | pin_check PASS, 64 pins identical (RGTx vs RITx) | 4 hardware; firmware fit unknown | As U201, for the comms image. 23 is thin: re-check at upload |
| **U6304, U6404, U6504** pyro high sides, TPS1H100BQPWPRQ1 | One high side per pyro channel with a set current limit (D-6.2, D-2Dec.2) | HTSSOP-14 pins; CL pin: 2000 × 1.233 V / 1.24 kΩ (R6314) ≈ 1.99 A; DIAG_EN to GND; 40 V | **TPS1H100AQPWPRQ1 (b)**: same datasheet (SLVSCM2D), version A | JLC C478465: 1,766 in stock (observed). Version B: JLC 1, pre-order | Now | $3.58 at 1 | Fields only. Pad 14 becomes ST (open drain) instead of CS; it is unconnected, and with DIAG_EN low both are high impedance (SLVSCM2D table 2). Limit unchanged, 1.99 A | pin_check PASS ×3: only pad 14 differs, unconnected. SLVSCM2D table 5-1: pin 14 is the only difference | 4 | The K_CL row is printed under "Current sense (version B) and current limit"; the text says the external limit is always active and names no version (inferred common). Measure the limit on one channel, inert load, first board |
| **Q101** reverse-blocking FET, CSD18540Q5B | Blocks a reversed pack on the 6 A input path; driven by U101's B_GATE (D-2Nov.5) | DNK0008A land; S 1–3, G 4, D 5–8; 60 V; V_GS ±20 V against B_GATE's 8.3–14 V above IN_SYS (SLVSE94G); R_DS(on) at 6 A | **CSD18532Q5B (c)** | JLC C882766: 1,858 in stock (observed). CSD18540Q5B: JLC 0, pre-order est. 11 days | Now | $2.36 at 1 | Fields only. R_DS(on) at 10 V 2.5 / 3.2 mΩ typ / max (was 1.8 / 2.2): 6² × 3.2 mΩ = 115 mW at worst, was 79 mW. Q_g 44 nC (was 41): B_GATE's 19.4 µA turns it on about 7 % slower | pin_check PASS (the footprint merges pins 5–8 into the drain pad). SLPS322E and SLPS488B: both DNK0008A, same top-view pin graphic | 4 | None before order; gate and drop at 6 A on the first board |
| **C1403** hold-up, Nichicon PCW0J102MCO1GS (JLC had 4 of 5 of the AiSHi) | Flight hold-up on `CORE_HELD_4V`, about 1.1 ms at 400 mA (PWR-01) | ≥ 1000 µF; ≥ 6.3 V on 4 V; polymer ESR; φ8 can on `CP_Elec_8x10` lands; AEC-Q200 | **The same Nichicon (a)**, hand-fit as D-9Dec.2 has it | Mouser 712, DigiKey 941 (am); Farnell 16 weeks | Now | ≈ €0.5 (Farnell €0.51) | Nothing | Land checked against Nichicon's data on 22 Nov (schematic-status, step 11) | 4 | None. To put it on JLC instead: Lelon OVZ102M0JTR-0812 (C250085, 546 in stock, 6.3 V, φ8 × 12 mm, 2 mm taller) after a check of Lelon's land drawing (not done) |
| **U1301** 4 V buck module, TPSM63603RDHR (D-9Dec.2 made it the S) | 2S to `4V_PRE`, 3 A logic supply | Pin table; FB 1.0 V (30k / 10k gives 4.0 V); R_RT 16.5 kΩ gives 800 kHz; EN/SYNC on VIN, free-running | **TPSM63603EXTRDHR (b)**: the −55 °C grade of the same module (SLVSGL3) | DigiKey 3,302 (296-TPSM63603EXTRDHRCT-ND), Mouser 1,186 (am). Not in JLC's library | Now | €21.07 at 1 DigiKey, €19.61 Mouser (am) | Fields only. T_J −55 to 125 °C. Spread spectrum: SLVSGL3 contradicts itself (table: yes; text: S only); both behaviours were already accepted (RDHR without, S with) | pin_check PASS, 30 pins. Frequency tables identical in SLVSGL3 (8-4) and SLVSFS5A (7-4): 16.5 kΩ is 800 kHz in both | 4 | None before order |
| **U7101** logic-path monitor, INA228 (D-9Dec.2: INA228AQDGSRQ1 from DigiKey) | Croí's monitor at 0x40, with energy and charge accumulators (D-21Nov.16) | DGS pins; 0x40 at A1 = A0 = GND; ENERGY and CHARGE registers; 20-bit | **None in stock (d)**: keep INA228AQDGSRQ1, backorder | DigiKey, due 8 Mar 2027 (am). Mouser: Q1 expected 4 Oct 2027 (32,684), INA228AIDGSR 26 Aug 2027 (observed 16:4x). Farnell none, JLC none | 8 Mar 2027 | €6.04 at 1 (Mouser) | Nothing; the board powers up, flashes and fires without it | Same pins, -Q1 (SLYS021A) | 3 | DigiKey's date on the cart. Rung c exists but changes function: INA237AIDGSR, JLC C2864837, 9,979 in stock, $1.84, same pins and 0x40 (pin_check PASS; SBOSA20A), no ENERGY or CHARGE registers, 16-bit, gain ±0.3 % (INA228 ±0.05 %). Seán's call |
| **U3604** NOR, W25Q01JVSFIQ (D-9Dec.2, placed by JLC since D-9Dec.3) | Flight log, 128 MiB (20 min at the Kármán rate against D-6.8's 30) | SOIC-16 300 mil pins, /RESET on pin 3 | **Same part, other JLC listing (a)**: C5830874 | JLC C5830874: 767 in stock; the listing in the BOM, C2962013, has 13 (45 on 8 Dec) (observed) | Now | $21.40 at 1 | LCSC field only | Same MPN; D-9Dec.2's pin check stands | 4 | JLC's BOM check on re-upload. No 2 Gbit part in SOIC-16 can be bought yet (D-9Dec.2; none at JLC today) |
| **J102** external port, BM06B-GHS-TBT(LF)(SN) | 6-pin GH port: 3V3, I²C, two IO (D-27Nov.3, D-1Dec.5) | Vertical SMT GH, 6 pins plus two mounting pads | **Same part (a)**, backorder | DigiKey 2,500 due 14 Dec 2026 (observed 16:4x); JLC 1; Farnell 40 weeks | 14 Dec 2026 | €0.43 at 1 | Nothing | SM06B-GHS-TB (side entry, 43,069 at DigiKey) needs another footprint: not a drop-in | 4 | DigiKey's ship date on the cart |
| **J501, J502** CAN, Harwin G125-MS10605M2P | CAN buses 1 and 2, Gecko-SL screw-lok (D-18Nov.4, D-21Nov.13) | 6-contact SMT male, screw-lok M2 fixings, 5 mm studs, mating the Fajita and Salsa harnesses | **None in stock (d)** | Mouser 677 due 2 Mar 2027 (am); DigiKey 10 due 20 Apr 2027; Farnell 20 weeks; TME 0 (observed 16:4x) | 2 Mar 2027 | €14.36 at 1 (DigiKey), €10.71 (Farnell) | Nothing | Other Gecko codes change the studs, thread or fixing, so the mating harness; through-hole Gecko needs another footprint | 3 | Mouser's date on the cart; a Harwin sample request (offered, unverified) |
| **U4606** LoRa radio, Seeed Wio-LR2021 | Telemetry radio (D-1Dec.4) | Module land and castellations | **Same part (a)** | Seeed only; stock not in the page text (observed 16:4x) | Unknown | $6.99 | Nothing | Seeed product page, SKU tape-reel module | 2 | Add to a Seeed basket and read the ship date |

## What each line gates

1. First power-up: Q101 and U1301. Without Q101 there is no input path; without U1301 no `4V_PRE`. C1403 is
   hold-up only.
2. Firmware on both MCUs: U201, U401.
3. CAN: J501, J502.
4. Pyro: U6304, U6404, U6504.
5. Monitoring, logging, ports and telemetry: U7101, U3604, J102, U4606.

With the rows above, every line that gates 1–4 is either at JLC or in stock to hand-fit, except the CAN connectors.

## Order now or hold, for the five JLC-short lines

| Line | Order now, alternate at JLC | Order now, hand-fit the original | Hold the JLC order for a pre-order |
|---|---|---|---|
| U201 | H563VGT6, 2,100 at JLC | H563VIT6: Mouser 0, due 17 May; H573VIT6 due 25 Feb | VIT6: JLC est. 6 days, $27.24 each |
| U401 | H563RGT6, 23 at JLC | RIT6: DigiKey one due 10 Feb; Mouser due 22 Feb (am) | RIT6: JLC est. 7 days, $11.02 |
| TPS1H100 ×3 | A version, 1,766 at JLC | B: DigiKey due 27 May, Mouser due 1 Apr (am) | B: JLC est. 8 days, $6.16 |
| Q101 | CSD18532Q5B, 1,858 at JLC | CSD18540Q5B: Mouser 94 (am) | JLC est. 11 days |
| C1403 | Lelon, 546 at JLC, land unchecked | Nichicon, Mouser and DigiKey in stock | Not needed |

JLC's 2026 notice for the Spring Festival stopped pre-order and Global Sourcing parts for nine days and the factory
for four. The 2027 festival falls on 6 February (holiday 5–13 February, officeholidays.com); JLC's 2027 notice is not
out. A build ordered this month finishes well before it, with or without a week of pre-order (inferred).

Moving U201, U401, the three TPS1H100s and Q101 to JLC adds about $41 a board in parts ($205 for five, plus JLC's fee
per new extended line) and takes six parts a board off the hand-fit buy: JLC would place 400, 11 by hand.

## For Anav, one line each

- U201, U401: target STM32H563xG, 1 MB flash in two 512 KB banks, same RAM, pins and peripherals; keep each image
  under 1 MB and move any end-of-flash storage.
- TPS1H100A, CSD18532Q5B, TPSM63603E: nothing.
- U3604: as D-9Dec.2 (two dies, 3-byte addressing at power-up).
- INA237, only if Seán chooses it: no ENERGY or CHARGE registers, so integrate POWER in firmware; Churro already
  carries an INA237 (0x44), so the driver exists.

## Lifecycle and samples

TPS1H100AQPWPRQ1: active (TI package addendum, Nov 2025). CSD18532Q5B: datasheet revised July 2026. STM32H563RGT6:
active (DigiKey). TPSM63603EXTRDHR: in TI's addendum. Change notices were not searched (unknown). Sample routes for
the parts that can't be bought: Harwin's sample request for the Gecko; TI's own store for the INA228 (stock not
readable here). Whether to use them is Seán's call.

## Not read

RS, Arrow, Avnet, Future and Rutronik were not read (script-rendered or sign-in pages, or not tried). Mouser began
refusing scripted reads at 16:4x UTC, so its figures for the MCUs, the TPS1H100A and the Nichicon are from the
morning. Seeed's stock is not in its page text.

## Correction

Earlier today I wrote that the TPS1H100A "is not a swap". That was wrong: on this board DIAG_EN is grounded and
pin 14 is unconnected, so version A drops in (rows above).

## Recommended plan

1. Put U201, U401, U6304, U6404, U6504 and Q101 back on JLC with the H563VGT6, H563RGT6, TPS1H100A and CSD18532Q5B,
   once Anav says 1 MB flash is enough; move U3604 to C5830874.
2. Hand-fit buy now: U1301 as TPSM63603EXTRDHR (overturns D-9Dec.2's S), the Nichicon C1403, J102 on DigiKey's
   14 Dec backorder, U4606 from Seeed, and the rest of today's hand-fit list.
3. Backorder U7101 (INA228-Q1, DigiKey 8 Mar) and J501, J502 (Mouser 2 Mar). Nothing in bring-up waits for them.
4. Re-upload to JLC; the BOM check must show no shortfall; fix the rotations in JLC's preview; then pay.
5. ERC, DRC and `full-checks.json` re-run after the field changes; first power-up on a current-limited supply.

## Seán's calls

1. Which rows he accepts. Fields change only after that.
2. 1 MB flash on both MCUs (with Anav), or hold the JLC order a week for the 2 MB parts on pre-order.
3. U7101: wait for the INA228-Q1 (8 Mar), or the INA237 at JLC now and lose the hardware accumulators.
4. How many boards must be complete by when, and whether the scarce hand-fit parts are bought for two boards first.
5. Harwin samples for J501 and J502.
6. C1403: the Nichicon by hand (recommended) or the Lelon at JLC after its land check.
