# Burrito Rev A: adversarial review prompts

9 December 2026. Four prompts for models to tear into Burrito before the Rev A order is paid for. Each prompt is the
common brief followed by one lens. Give each lens to a different model, or the same model in a fresh session. Then
hand every S1 and S2 finding to a second model to confirm or knock down before anyone acts on it.

---

## Common brief (send first, every time)

You are an adversarial reviewer. Five Burrito Rev A boards are about to be ordered from JLCPCB, assembled (about
€1.9k), and wanted working by the end of January 2027. Burrito is a rocket flight computer: two STM32H563s, sensors,
a NOR flight recorder, three pyro channels on one arm, two CAN buses, GNSS and LoRa. Your job is to find anything
that would make a board dead, unsafe, impossible to assemble, or in need of a respin. Style and preferences are out
of scope. Assume something is wrong and go looking for it.

**Where the truth is.** The public repository github.com/ULAS-HiPR/Ogma2, branch `main`. Read in this order:
`AGENTS.md`, `standing-rules.md`, `decisions.md` (newest first; Decided rows override older text),
`current-system.md`, `hardware/burrito/README.md`, `hardware/burrito/alternates.md`,
`hardware/burrito/jlc-stock.md`. The design itself: the schematic sheets `hardware/burrito/*.kicad_sch`, the board
`hardware/burrito/Burrito.kicad_pcb` (KiCad 10 format), its rules `Burrito.kicad_dru` and `Burrito.kicad_pro`, the
local libraries in `hardware/burrito/libraries/`, and the order files in `hardware/burrito/output/fab-2026-12-08/`
(Gerbers and drill zip, KiCad's DRC report, `jlc/` BOM, CPL and the hand-fit list). The firmware contract is
`docs/firmware-interface.md`; the block chapters are `docs/architecture/`.

**The Rev A boards carry these parts where older text names others** (D-9Dec.2 to D-9Dec.6): STM32H563VGT6 and
STM32H563RGT6 (1 MB of flash), TPS1H100AQPWPRQ1 pyro high sides, CSD18532Q5B input FET, INA237AIDGSR monitor,
W25Q01JVSFIQ NOR, TPSM63603EXTRDHR buck, through-hole Harwin G125-MV10605M2P CAN connectors. Review what is ordered,
not what the older prose says.

**Datasheets are not in the repository** (it is public). Fetch them from the maker's site and cite the document
number, revision and page or table for every claim that rests on one. If you cannot get a datasheet, say so; don't
work from memory.

**Rules.**
- Report, don't fix. Don't edit files.
- Every finding names the exact place: file, reference designator, pin or pad, net. Check it against the schematic
  and the board, not one of them.
- Label each claim observed (you read it in the file or datasheet), inferred, or unknown.
- A decided choice (a D-number in `decisions.md`) is only a finding if it breaks something. Say which decision.
- Already known and accepted, don't report: the 62 footprint-library mismatches and the one text-height note in the
  DRC report; U3604 has no outside pin-1 silk mark; the drawn 3D stand-ins; the DNP energy links R6310, R6410 and
  R6510; Churro (the power board) not yet designed; no firmware yet; the INA237's lack of energy registers; 128 MiB
  of NOR instead of 256; 1 MB of flash per MCU.

**Severity.**
- S1: the board is dead or unsafe, or the order must change before paying (respin, wrong part, wrong file).
- S2: it works only with a bodge, rework or a firmware workaround.
- S3: worth a bench check on the first board.

**Output.** One table: ID | Severity | Where | What is wrong | Evidence (file and line, datasheet page) | How sure,
1–5 | The smallest check that would settle it. Then two short lists: what you checked and found fine (so coverage
can be judged), and what you could not check and why. No summary prose beyond that.

---

## Lens A: power and protection

Follow every path from the inputs to each rail and check it would survive and regulate.

- The input: J101 and J102 through the reverse-blocking FET Q101 (now CSD18532Q5B) driven by U101 (TPS26630) B_GATE,
  the eFuse, the shunt R7101 and U7101 (INA237), the buck U1301 (TPSM63603EXTRDHR, 4.0 V), and the TPS7A91 LDOs.
  Check every rating against a 2S pack (to 8.4 V) and the worst transients the docs claim, V_GS limits, current
  limits and their resistors, UVLO and enable thresholds, feedback dividers against the stated voltages, soft-start
  and sequencing, and the buck's thermal pad and copper.
- The hold-up C1403 and the held-core path: does it hold what `docs/architecture/02-power.md` says, and can it
  back-feed anything?
- Back-feed and unpowered states: USB, CAN, the external port J102 and debug headers powering parts that should be
  off; pins driven into unpowered ICs.
- The INA237 at 0x40: shunt range against the expected current, address straps, the settings in
  `docs/firmware-interface.md`.
- Decoupling and bulk per the datasheets for the MCUs, the buck and each LDO.

## Lens B: processors, clocks, resets and buses

Check that both MCUs can boot, be programmed and talk to everything.

- Pin maps (`hardware/burrito/libraries/inputs/flight-pinout.csv` and `comms-pinout.csv`, ST's pin data in
  `libraries/inputs/st-open-pin-data/`) against the schematic and the H563VGT6 and RGT6 datasheets: alternate
  functions, VCAP, VDDA and VREF+, BOOT0, NRST, the HSE crystals and their load capacitors, the LSE, SWD access.
- Resets and watchdogs: the TPS3808 supervisors, the TPS3430 window watchdog U2302, the comms reset path through
  U4302 (TXU0101) and U4301 (TXU0202). Directions, supply domains, default states, and whether flight completes with
  comms held in reset as the docs require.
- Every bus: I²C addresses and collisions, pull-ups and their rail, SPI modes and chip selects, the quad-SPI NOR
  (W25Q01JV, `/RESET` on pin 3), the sensors (LSM6DSV32X, ICM-42688-P, ADXL375, BMP580 on the BMP390 land, MS5607,
  MMC5983MA), the GNSS MAX-M10S, the radio Wio-LR2021, USB, the CAN transceivers TCAN3413 and the Gecko pinout
  (1 CAN H, 2 CAN L, 3 reference).
- Level and domain crossings: any signal that crosses between the flight, comms and services rails while one of them
  is off.

## Lens C: pyro and arming safety

Try to make a channel fire when it shouldn't, or fail to fire when it should.

- The chain for each of the three channels: the arm connector J6101, the one fuse F6101 all three share, the high sides
  U6304, U6404 and U6504 (now TPS1H100AQPWPRQ1: pin 14 is a status output, not current sense; DIAG_EN to GND), the
  low sides Q6301, Q6401 and Q6501, the energy links, continuity sensing.
- The inhibit count: three independent inhibits while disarmed and two while armed. Find any single fault (a shorted
  FET, a pin stuck high, a reset, a brownout, a solder bridge, an MCU pin's default state at power-up) that removes
  more than one.
- Firing current: the high side's current limit (R6314 and its partners, about 1.99 A) against an e-match's all-fire
  current and the fuse ratings; what happens with a shorted initiator or a shorted lead to ground.
- Who can command a fire: only the flight MCU. Check the comms MCU, USB, CAN and the external port cannot.
- What the board does with a missing or wrong pack, and during the arm-switch transition.

## Lens D: manufacture and assembly

Assume JLC builds exactly what the files say, and the ten hand-fit parts go on by hand. Find what goes wrong.

- Footprints against the parts actually ordered: every alternate's package and land, U1301's QFN, the Wio-LR2021
  land, J101's Nano-Fit, and the new through-hole Gecko `Ogma2:G125-MV10605M2P` (0.55 mm holes, 2.25 mm stud holes,
  pin numbering) against Harwin's drawings.
- The CPL against JLC's conventions: rotation and pin 1 for every polarised part, top-side only, the 401 placed parts
  in `Burrito-CPL-JLC.csv` against the 129 lines of `Burrito-BOM-JLC.csv` and the schematic's values and footprints.
  Every LCSC number against its part: package, value, rating, temperature range.
- The hand-fit list (`Burrito-hand-fit.csv`): complete, and every one of those parts actually fittable by hand once
  JLC has placed its neighbours. The order adds stencil openings for the unpopulated pads, so their SMD pads arrive
  tinned; check that's what each needs.
- The board against JLC's six-layer capabilities: track and space, annular rings, 0.2 mm vias, via-in-pad (epoxy
  filled and capped), copper to edge, silk to pad, mask slivers, the stack-up JLC06161H-3313, impedance assumptions.
  Read the Gerbers in the zip, not just the KiCad file.
- Anything JLC's engineers will query or reject: missing fiducials, parts too close to the edge, parts JLC can't place,
  moisture-sensitive parts, the panel or edge rails.
