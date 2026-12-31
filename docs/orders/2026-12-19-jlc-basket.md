# JLC basket, 19 December 2026: Burrito and Churro Rev A

One JLC basket, both boards (D-10Dec.4, D-10Dec.5): five of each, all assembled, Standard PCBA (D-1Dec.8). Seán
builds the basket, checks it and pays; a model never orders. Reimbursement goes through Jay with the receipts
(D-1Dec.8). Nothing here is ordered yet.

## Before uploading

1. **Burrito's fab set is older than its board.** `hardware/burrito/output/fab-2026-12-08` was exported on 10 Dec
   (27c7540). D-17Dec.4 then turned U101's nine thermal holes into board vias (e2f550e), and the zones were not
   refilled; U401, the back silk and U101's vias have changed since (D-21Dec.1, .4, .5). After a pull, KiCad closed:
   `cd hardware/burrito && sh tools/export_fab.sh`. It refills, runs DRC in KiCad 10, stops on an error, and writes
   `output/fab-<date>` with the Gerbers, BOM and CPL. Upload that set, not the 8 Dec one.
2. **Five Burrito lines need a look on the day.** All 135 LCSC numbers of both boards were read live from JLC's parts
   library on 21 Dec 2026, about 22:10 UTC. The first number is JLC's "In Stock"; "free" is what is left after
   other people's reservations. Every other line had plenty. Seán approves any swap. Two lines at 0 are already
   replaced: U401 by the STM32H562RGT6 (C19711662, 1,691 free, $7.36; D-21Dec.1) and Churro's R502 and R503 by the
   WSLP0805R0500FEA (C844495, 6,602, $0.63; D-21Dec.2).

   | Ref | Line now | Live, 21 Dec | Way out |
   | --- | --- | --- | --- |
   | U3701 | MMC5983MA, C404329 | 0 | no other listing at JLC: if still 0, six from Mouser or DigiKey, fitted by hand (D-21Dec.3) |
   | J4401 | USB4105-GF-A, C3020560 | 8 (−1,038 free) | USB4105-GF-A-060 (C3025063, 1,691 free) or -120 (C5184243, 1,240 free): same series, another shell-stake length; check the land and the board's thickness first |
   | U3304 | ADXL375BCCZ, C579466 | 25 (15 free) | the same part on reel: C662206 (548) or C481898 (99) |
   | Y201, Y401 | ECS-160-10-36Q-ES-TR, C2449898 | 33 (30 free), 10 needed | C6611802, -DS-TR (29), looser tolerance |
   | Q101 | CSD18532Q5B, C882766 | 739; the free count moved between −974 and 639 within minutes | CSD18502Q5B, C473915 (1,708), 40 V: check the rating first |

   The table of 19 Dec here (U201 to VIT6, U401 to RIT6, U3604 to C2962013) was wrong. It rested on a parts scrape of
   17 Dec that leaves out lines JLC does stock. Live, U201's STM32H563VGT6 has 1,587 (1,552 free) and U3604's C5830874
   has 744 (743 free), so both stay; the parts proposed in their place had 0, 0 and 6.

3. **Churro's fab set is older than its board too.** J601 and J604 became Nano-Fits on 31 Dec (D-31Dec.2) and
   `hardware/churro/output/fab-2026-12-17` still has Micro-Fits there. A new set is made before the order. Its two new
   lines were not read live: the parts list of 22 Dec shows 381 of Molex 1053131104 (C561765) and 35 of 1053131102
   (C564339), and five of each are needed. If one is at 0 on the day, it comes from DigiKey and is soldered by hand,
   four pins or two. Settings and the placement check are in
   [hardware/churro/jlc-order.md](../../hardware/churro/jlc-order.md).

## Quantities

| Board | PCBs | Assembled | JLC places | Fitted by hand |
| --- | --- | --- | --- | --- |
| Burrito | 5 | 5 | 402 parts per board, 129 lines | 10 lines, from Mouser, DigiKey and Seeed |
| Churro | 5 | 5 | 106 parts per board, 34 lines | none (C602 is DNP) |

## Burrito's settings (D-9Dec.7, D-22Nov.29, D-22Nov.2)

| Setting | Value |
| --- | --- |
| Layers, stack-up | 6, JLC06161H-3313, no paid impedance control |
| Surface finish | ENIG |
| Via covering | Epoxy filled and capped |
| Smallest via | the 0.2 mm hole option (537 vias at 0.2 mm, 9 Dec) |
| Assembly | Standard PCBA, top side; parts placement confirmed by JLC |
| Stencil | openings for the unpopulated pads too, so the hand-fit pads arrive tinned |
| Shipping | DHL Express DDP |
| Placement preview | pad 1 of each part against Burrito's pin-1 marks (D-9Dec.7); U3604's pin 1 is bottom right, beside R3608 |

## Burrito's hand-fit carts

The ten lines in `hardware/burrito/output/fab-2026-12-08/jlc/Burrito-hand-fit.csv`, five sets: BZ9001, C1403, J101,
J102, J501, J502 (with two G125-4500000B nuts each, D-9Dec.6), U1301, U2302, U4302, U4606. U1301 is the 4.0 V buck:
no Burrito powers up until it is fitted. As TPSM63603EXTRDHR (D-9Dec.4) it had 1,186 at Mouser and 3,302 at DigiKey
on 9 Dec. J102 had none at either on 9 Dec (DigiKey expected 2,500 on 14 Dec). Neither site could be read on 21 Dec.

## Estimate, 21 December 2026

Opus. JLC's checkout gives the figure. $1 = €0.9346 on 21 Dec. U401's cheaper part takes about €60 off and isn't
counted. This replaces the estimate of 19 Dec (about €2,300), which used JLC's first €900 quote instead of its 9 Dec
checkout and counted the hand-fit carts too low.

| Part | Ex VAT | Inc VAT | Basis |
| --- | --- | --- | --- |
| Burrito at JLC, with DHL DDP | €1,196 | €1,472 | JLC's checkout of 9 Dec: merchandise $1,229.80, DHL $41.42, duties and taxes $295.05, disbursement $8.27; $1,574.54 before coupons |
| Churro at JLC, same parcel | €280 | €345 (270–440) | live part prices of 21 Dec ($100 for five boards); fees and PCB estimated |
| Mouser | €213 | €262 | cart of 9 Dec |
| DigiKey | €172 | €211 | cart of 9 Dec |
| Seeed | €55 | €68 | 6 × Wio-LR2021 at the 9 Dec price; delivery estimated |
| **Total** | **€1,916** | **€2,358 (2,200–2,700)** | |

## When, and what to check on the day

The order waits for UL finance's approval. China's new year holiday runs 5 to 13 February 2027. JLC has not published
its 2027 dates; in 2026 it stopped production for four days around New Year's Day. Burrito's build was quoted at 11 to
13 days on 9 Dec, so order by about 15 January; after about 22 January the boards may not ship until late February.

1. Read JLC's live stock and price for all 137 lines again, the five above first, then U401's and R502's new parts and
   Churro's J601 and J604.
   The STM32H563 (U201) is short everywhere.
2. Read the Mouser, DigiKey and Seeed carts again: U1301 first, then J501, J502, J102 and U4606. Order them with
   the basket.
3. Burrito: the fab set from `tools/export_fab.sh` (step 1 at the top). Churro: the set made
   after D-31Dec.2, not `fab-2026-12-17`.
4. JLC's cart: total, coupons, DHL DDP and taxes, exchange rate, and its new year notice. Above the approved ceiling, stop.
5. The placement preview against both pin-1 lists before paying.
