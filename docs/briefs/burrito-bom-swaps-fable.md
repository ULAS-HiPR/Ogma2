# Burrito Rev 1.0: part swaps before the JLC order (review brief for Fable)

8 December 2026. Written by Claude (Opus) for Fable, from the chat with Seán that afternoon. Repository:
ULAS-HiPR/ogma2, `main` (d36cf4c and later). Data: a jlcparts scrape of JLC's library, deployed 8 Dec 2026
15:06 UTC; stock figures are third-party and change daily.

## Where the board is

Burrito is captured and laid out: 60 × 126.95 mm, six layers, single-sided, routed; KiCad 10 DRC 0 errors and
0 unconnected. 411 fitted parts in 139 BOM lines; 393 parts (124 lines) carry an LCSC number. The order is JLC
Standard PCBA, five boards (D-1Dec.8). Seán's guess at the quote, logged before it: €900 for all five, 4/5.

## Seán's decision (8 Dec), in his words

> "Anything that we can't directly order from JLC's LCSC stock, let's just get it from DigiKey ... and we just
> place it on the boards ourselves at home. They're single-sided boards. ... I don't want to redesign this board
> again. ... So I think we can swap things with no layout change. Anything that we can, we do. As long as it
> doesn't change functionality or something crazy. And then swaps that need a footprint change, let's not do that.
> And let's just find those components on DigiKey or Mouser. And then we can just add them when we get the boards
> in-house."

> "I would prefer the newer and better BMP 580 if I could. But yeah, we're at a point in time where I just want to
> order this."

His kit and experience: SMD291 flux on the pads to be fitted; a trinocular microscope; he has hand-placed 01005
(metric) LEDs. His assumption: JLC's stencil pastes every pad, fitted or not, so unfitted pads arrive tinned
(not verified with JLC).

So the rule is: (1) JLC places only what it stocks; (2) a stocked part replaces a chosen one only on the same
footprint and with the same function; (3) no footprint changes; (4) everything else is bought from DigiKey or Mouser
and fitted by hand after delivery.

## The 16 items (15 BOM lines JLC doesn't stock, plus J102's stock)

"Call" is Claude's, with confidence 1–5. Nets are from the board.

| # | Refs | Part now | Its job on Burrito | Stocked candidate, same footprint (LCSC, stock) | What would change | Claude's call |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | U4301 | TXU0202DCUR | UART level boundary between the flight and comms MCUs (`FLIGHT_TO_COMMS`, `COMMS_TO_FLIGHT`), VSSOP-8 | TXU0202QDCURQ1 (C7372013, 1,028) | Automotive grade of the same part | Swap, 4/5 |
| 2 | D501, D502 | ESD2CAN24DBZRQ1 | CAN bus TVS, one per bus (`CAN+`, `CAN-`), SOT-23 | ESD2CANFD24DBZRQ1 (C20345392, 12,484) | Same TI family and pinout, lower capacitance (CAN FD grade) | Swap, 4/5 |
| 3 | U1002 | LM4040CEM3-3.0/NOPB | 3.0 V shunt making `BAT_SWITCH_3V`, the bias of J103's enable loop (fed from the battery through R1012 + R1013); accuracy doesn't matter here | LM4040BIM3-3.0/NOPB (C139380, 8,252) or LM4040CIM3-3.0/NOPB (C132056, 2,880) | Rated to 85 °C instead of 125 °C; B grade is tighter (0.2 %) | Swap to BIM3, 4/5 |
| 4 | R1012, R1013 | CRCW20104K70FKEF | 4.7 kΩ 1 % 0.75 W 2010, the feed to that shunt (`BAT_SW_DIODE` → `BAT_SW_RMID` → `BAT_SWITCH_3V`) | RC2010FK-074K7L (C513572, 4,716) | Same value, size and rating; Yageo thick film for Vishay thick film | Swap, 4/5 |
| 5 | U3403 | BMP390 | Barometer 1 on its own I²C bus (`BMP_SCL`, `BMP_SDA`); MS5607 (U3503) is barometer 2 | BMP580 (C22391138, 17,798) or BMP388 (C779278, 7,462) | See below | BMP580 if the land pattern matches, 3/5 |
| 6 | U7101 | INA228AIDGSR | Burrito's input current and voltage monitor (5 mΩ shunt R7101), on `EXT_SCL` / `EXT_SDA`, VSSOP-10 | INA237AIDGSR (C2864837, 4,204) | 16-bit instead of 20-bit; no hardware energy and charge accumulators (they keep counting through a flight-MCU reset). Churro's ACT monitor is already an INA237, so no new driver | Swap, 3/5 |
| 7 | U3604 | MX66L2G45GMI00 | 2 Gbit (256 MiB) NOR flight recorder, SOIC-16 300 mil | W25Q01JVSFIQ (C2962013, 45) | Half the capacity (128 MiB). D-21Nov.16 kept 2 Gbit for the Kármán window (about 199 MB) | Open: Seán to say whether Rev A still needs the Kármán window |
| 8 | C1403 | Nichicon PCW0J102MCO1GS | 1000 µF 6.3 V polymer hold-up on `CORE_HELD_4V` (the LM73100 held core), φ8 × 10 mm SMD | SVZ1AM102FBRE00RAXXX (C2939794, 934): 1000 µF 10 V polymer, 15 mΩ, φ8 × 11.5 mm | 1.5 mm taller; land pattern of the 8 mm can to check against `CP_Elec_8x10` | Swap after the land-pattern check, 3/5 |
| 9 | J102 | JST BM06B-GHS-TBT | 6-pin GH external port to Churro (D-27Nov.3), SMD | Genuine: C189892, **1 in stock**; clones plentiful (e.g. WAFER-GH1.25-6PLB, C3029372, 29,839) | Clone latch and retention with genuine GHR housings unproven | Genuine JST, hand-fitted, 4/5 |
| 10 | U4302 | TXU0101DCKR | Flight → comms reset request translator (`COMMS_RESET_REQUEST` → `COMMS_MR_N`), SC70-6 | TXU0101DBVR (C7136368, 2,820) is SOT-23-6: **footprint change** | — | Hand-fit (DigiKey/Mouser), 5/5 |
| 11 | U2302 | TPS3430WDRCR | Flight watchdog (`SUPERVISOR_WDI`, `FLIGHT_MR_N`), VSON-10 3 × 3 mm with thermal pad | TPS3435 is a different package and pinout: **footprint change** | — | Hand-fit, 5/5 |
| 12 | U1301 | TPSM63603RDHR | 4.0 V buck module, the whole logic supply (RDH0030A, 4 × 6 mm, 30 non-uniform pads) | TPSM53603 (C2860943, 996) is a different package: **re-layout** | — | Hand-fit, 4/5 (hardest part to fit by hand; see question 4) |
| 13 | BZ9001 | PUI SMT-1028-T-2-R | Sounder, 2.83 kHz, 90 dBA at 10 cm, 10 × 10 mm (chosen for IREC 6.16, D-21Nov.20) | 8.5 mm parts (MLT-8540H, 85 dB) need a new footprint | — | Hand-fit, 5/5 |
| 14 | J501, J502 | Harwin G125-MS10605M2P | CAN connectors, Gecko-SL SMT with screw-lok fixings | Only a few through-hole Gecko variants stocked: **footprint change** | — | Hand-fit, 5/5 |
| 15 | U4606 | Seeed Wio-LR2021 | Sub-GHz radio module (22 SMD pads) | Not in JLC's library | — | Hand-fit (buy from Seeed), 4/5 |
| 16 | J101 | Molex 1053111102 | Nano-Fit 2-circuit through-hole power input (pack or Churro) | 1053111202 (2), 1053111302 (50) stocked; what the last digits change isn't checked | — | Hand-fit, 5/5 |

### The BMP580 (item 5), as far as Claude has checked

- Pin functions match (BMP580 datasheet table 28 against Burrito's pad nets for U3403): 1 VDDIO (`BMP_3V3`),
  2 SCK (`BMP_SCL`), 3 VSS (GND), 4 SDI (`BMP_SDA`), 5 SDO (GND: I²C address 0x46), 6 CSB (`BMP_3V3`: I²C at
  power-up), 7 INT (not connected; the datasheet allows it unconnected or at GND), 8 VSS, 9 VSS (GND), 10 VDD
  (`BMP_3V3`). VDD 1.71–3.6 V and VDDIO 1.08–3.6 V cover 3.3 V. Package: 10-pin metal-lid LGA, 2.0 × 2.0 × 0.75 mm,
  MSL1.
- Not checked: the BMP580's land pattern and pin-1 orientation against Burrito's BMP390 footprint (datasheet
  section 8.2 is a figure); the BMP580's datasheet copy read was a third-party mirror.
- Firmware: a different register map and driver from the BMP390; I²C address 0x46 instead of 0x76. The BMP388 is
  the BMP390's predecessor in the same LGA-10, with nearly the same registers, and noisier.

## Seán's other points

- No redesign: "We wasted so much time already. It works. It looks great."
- Hand-fitting is fine with him for anything JLC can't place.
- He prefers the BMP580.

## What Fable is asked for

1. For each same-footprint swap (items 1–8): **swap or hand-fit the original**, a confidence 1–5, and the smallest
   check before ordering. Say plainly which of them "changes functionality" under Seán's rule: the INA237's lost
   accumulators, the 1 Gbit flash, the BMP388's noise, the LM4040's 85 °C rating, C1403's height.
2. The BMP580: is the swap sound for Rev A, given what is and isn't checked above? What would settle the land
   pattern?
3. Item 7: the Kármán window question is Seán's, but give the facts that bear on it (record rate against capacity
   for EuRoC and IREC flights, if the repository holds them: `docs/architecture/07-sensors-logging.md`).
4. Hand-fitting risk for each part on the in-house list (10–16 and whatever 1–8 keep): especially the TPSM63603
   (30 non-uniform pads with large thermal pads, on JLC-tinned pads, among parts already reflowed), the TPS3430's
   thermal pad, an LGA barometer by hot air, and the Wio-LR2021. For any part where hand-fitting is a poor bet,
   say so and give the alternative (consigning the part to JLC, or a stencil or hot plate at home).
5. Anything Claude missed before the order: JLC's paste on unfitted pads (true or not, and what tinned pads do to
   LGA and QFN hand-fitting); MCU stock (STM32H563VIT6 43, STM32H563RIT6 12 at JLC today, five of each needed);
   J102's single genuine part; JLC's rotation offsets in the position file.

Answer one line per item: `#n: swap | hand-fit | other, c/5, check: ...`, then the two lists: what JLC places, and
what Seán fits at home, with the parts to buy from DigiKey or Mouser.
