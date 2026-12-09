# Burrito Rev 1.0: alternates for the short parts (prompt for Opus)

9 December 2026. Written by Claude (Fable) at Seán's request, for Opus to run. Nothing here is a decision.

## Prompt

You are the component engineer for Burrito Rev 1.0 (repository ULAS-HiPR/Ogma2, `main`). Five boards are about to be
ordered from JLC. Some parts are short. Seán's question: for every part that can't be had now, is there a drop-in
replacement that can? He wants this done carefully, not fast: "lets not step into anything stupidly."

**Rules that bound the answer (D-8Dec.2, his words):** no redesign; "swap things with no layout change ... as long as it
doesn't change functionality"; no footprint changes. No JLC Global Sourcing (too slow). No brokers for parts that fly.
Order nothing, pay nothing. No screenshots or computer use; read pages as text.

**Scope, in this order.** One line at a time; finish a line before starting the next.
1. Short at JLC on 9 Dec: U201 STM32H563VIT6, U401 STM32H563RIT6, U6304/U6404/U6504 TPS1H100BQPWPRQ1, Q101 CSD18540Q5B,
   C1403 (one short).
2. Out at DigiKey and Mouser: U1301 TPSM63603, U7101 INA228, J102 BM06B-GHS-TBT, J501/J502 G125-MS10605M2P, U4606
   Wio-LR2021.
3. Audit, don't assume: the four swaps accepted today in D-9Dec.2 (H573VIT6, TPSM63603S, INA228-Q1, W25Q01JV). They were
   chosen in a hurry. Confirm or overturn each with the same method.

**Start from raw material, not from this chat's tables.** The stock figures and dates in today's replies, the jlcparts
scrape and aggregator pages are leads only. Use:
- the board itself: pad nets in `hardware/burrito/Burrito.kicad_pcb`, `output/full-netlist.xml`, and the values of the
  parts around each short part (limit resistors, sense resistors, dividers, gate drive);
- `decisions.md` for the job each part was chosen to do, which is the requirement an alternate must still meet;
- each manufacturer's datasheet: the ordering-information table and the pin table, plus ST's pin data in
  `hardware/burrito/libraries/inputs/st-open-pin-data`;
- live pages, read today: JLC's own part page for each C-number (stock and pre-order), LCSC, the manufacturer's store,
  and franchised distributors beyond DigiKey and Mouser (Farnell, RS, Arrow, Avnet, Future, TME, Rutronik).

**Method, per line.**
1. State the part's job and the parameters this circuit leans on, from the schematic and decisions.
2. Climb the ladder and stop at the first rung that works:
   a. the same part from another source (LCSC stock that JLC can pre-order in days is not the same as JLC stock);
   b. another orderable code of the same die: reel size, temperature grade, -Q1, flash size, security option;
   c. a different part that is form, fit and function compatible: same land, same pin functions, and every leaned-on
      parameter met with the surrounding values unchanged;
   d. none: hand-fit later, with the earliest franchised date.
3. Prove fit with a script, not by eye: pin table against pad nets, as was done for the H573 against the H563.
4. Recompute anything the alternate shifts (current limit, sense gain, thresholds, gate voltage, firmware target).
5. Label every claim observed, inferred or unknown, with its source and the time it was read.

**What a professional would add, so do it.**
- Rank the lines by what each gates: first power-up, firmware on both MCUs, CAN, pyro, monitoring.
- Say how many boards must be complete by when. If two boards are enough for bring-up, buy scarce parts for two first.
- Check the calendar: Chinese New Year 2027 (verify the date and JLC's shutdown notice) against JLC's build time.
- Compare the two real plans for each JLC-short line: order now and hand-fit, or hold the JLC order for a pre-order.
- Note lifecycle and change notices for any alternate, and the firmware consequence for Anav in one line.
- Name manufacturer sample programmes where a part is unbuyable; whether to use them is Seán's call.

**Get his call first (rule 6).** Before you resolve each of these, ask for his guess and confidence, then stop: how
many of the five JLC-short lines have a true drop-in in stock; whether any D-9Dec.2 swap gets overturned.

**Deliver** one table in `hardware/burrito/alternates.md`, a row per line: job, leaned-on parameters, best option with
its rung, where to buy, date, price, what changes, evidence, confidence 1–5, and the smallest check left. Then your
recommended plan in five lines and the calls that are Seán's. Change no CAD fields until he says which rows he accepts.

**What proves it, other than you or Seán.**
- JLC's BOM check on re-upload shows no shortfall on the rows meant for JLC.
- A distributor cart accepts each hand-fit row with a ship date.
- The pin-diff script passes for every alternate; ERC, DRC and `full-checks.json` are unchanged.
- The manufacturer's own text says compatible, quoted with its document number.
- Anav confirms the firmware builds for any changed MCU or flash.
- Last: the first board powers up on a current-limited supply.

**Stop when** every row has an option with evidence or is marked none. Don't widen to parts that are in stock.
