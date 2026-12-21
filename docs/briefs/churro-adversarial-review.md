# Churro Rev A: adversarial review prompts

17 December 2026. Three prompts for models to tear into Churro before the Rev A order is paid for, in the shape of
[Burrito's](burrito-adversarial-review.md). Each prompt is the common brief followed by one lens. Give each lens to a
fresh session with no history of this work. Then hand every S1 and S2 finding to a second model to confirm or knock
down before anyone acts on it.

---

## Common brief (send first, every time)

You are an adversarial reviewer. Five Churro Rev A boards are about to be ordered from JLCPCB, assembled (roughly
€300–400), in one basket with five Burrito boards. Churro is a rocket's power board with no MCU: it takes 5 V from
the launch rail's umbilical and charges three 2S lithium-ion packs (the avionics pack, the actuator pack and the CATS
Vega's pack), each with its own TI BQ25886 boost charger set by resistors; it passes the avionics pack to Burrito,
the flight computer; and Burrito reads everything over I²C (three INA237s, an ADS1115, a TCA9535). Your job is to
find anything that would make a board dead, unsafe, impossible to assemble, harmful to a pack or to Burrito, or in
need of a respin. Style and preferences are out of scope. Assume something is wrong and go looking for it.

**Where the truth is.** The public repository github.com/ULAS-HiPR/Ogma2, branch `main`. Read in this order:
`AGENTS.md`, `standing-rules.md`, `decisions.md` (newest first; Decided rows override older text; Churro's are
D-14Dec.1 onwards), `current-system.md`, `hardware/churro/README.md`, `docs/requirements/churro.md`. The design
itself: the generated schematic sheets `hardware/churro/*.kicad_sch` and the scripts that write them
(`hardware/churro/tools/build_*_sheet.py`, with every part number in `tools/bom_fields.py`); the board
`hardware/churro/Churro.kicad_pcb` (KiCad 9 format) and its rules `Churro.kicad_dru` and `Churro.kicad_pro`; the
placement and copper data in `hardware/churro/layout/spec.py`; the local libraries in `hardware/churro/libraries/`;
and the order files in `hardware/churro/output/fab-2026-12-17/` (Gerbers and drill zip, KiCad's DRC report, `jlc/`
BOM and CPL). The firmware contract is `docs/firmware-interface.md`; the power contract is
`interfaces/power-contract.md`.

**Datasheets are not in the repository** (it is public). Fetch them from the maker's site and cite the document
number, revision and page or table for every claim that rests on one. If you cannot get a datasheet, say so; don't
work from memory.

**Rules.**
- Report, don't fix. Don't edit files.
- Every finding names the exact place: file, reference designator, pin or pad, net. Check it against the schematic
  and the board, not one of them.
- Label each claim observed (you read it in the file or datasheet), inferred, or unknown.
- A decided choice (a D-number in `decisions.md`) is only a finding if it breaks something. Say which decision.
- Already known and accepted, don't report: the eight `lib_footprint_mismatch` warnings in the DRC report; C602 is
  DNP on purpose (D-16Dec.7); H1 has no washer (D-16Dec.2); the back art crosses capped vias (D-16Dec.1); no fuse on
  the AV path on Churro (D-14Dec.14), unless it breaks something; the Micro-Fit headers' keying, which waits for a
  test with real parts; no firmware yet; the 16 December cold read's findings, already acted on (D-16Dec.3 to
  D-16Dec.7). The Micro-Fit pin numbering against Molex's drawing is still open: do check it.

**Severity.**
- S1: the board is dead or unsafe, a pack or Burrito can be harmed, or the order must change before paying (respin,
  wrong part, wrong file).
- S2: it works only with a bodge, rework or a firmware workaround.
- S3: worth a bench check on the first board.

**Output.** One table: ID | Severity | Where | What is wrong | Evidence (file and line, datasheet page) | How sure,
1–5 | The smallest check that would settle it. Then two short lists: what you checked and found fine (so coverage
can be judged), and what you could not check and why. No summary prose beyond that.

---

## Lens A: power, charging and protection

Follow every path from the umbilical and from each pack, and check it would survive, charge and stop.

- The input: J401, F401 (Littelfuse 0451005.MRL), D401 (SMBJ6.0A), C401 (100 µF 35 V), against the worst the
  umbilical can do: over-voltage, reversed polarity, hot plug onto the bulk, a short downstream. Does the TVS clamp
  before anything is hurt, and does the fuse clear before the TVS fails?
- Each BQ25886 (U101 AV, U201 actuator, U301 CATS): every setting resistor (ILIM 1.10 kΩ for 1.01 A, the charge
  current, the TS network) against TI's datasheet equations; the boost inductor (Murata DFE252012F-1R0M, Isat
  4.7 A) against peak current; the PMID, SYS and BAT capacitance after DC-bias derating (D-14Dec.19); the TS window
  (D-16Dec.3) against the Molicel P45B's limits; what each charger does with no pack, a dead pack, a reversed pack, a
  pack at 8.4 V and no input, and an input with no pack.
- Back-feed: can a pack drive the 5 V bus, another pack, or Burrito through J604 when the umbilical is out? Is each
  pack's drain on Churro with the umbilical out acceptable for weeks on the pad?
- J604 to Burrito's J101 takes the AV charger's BAT node, one shunt (R501, 5 mΩ 2 W) from the pack at J601, with
  no fuse on Churro (D-14Dec.14): the current path, the shunt and the copper, against Burrito's worst draw.
- Heat: three chargers at about 1 A of input each in a closed bay, the thermal pads with their board vias
  (D-17Dec.3), the copper on each layer.

## Lens B: monitoring and the link to Burrito

Check that Burrito can read everything and that nothing on Churro can hurt Burrito or lie to it.

- The I²C map (INA237 0x41, 0x44, 0x45; ADS1115 0x48; TCA9535 0x20; Burrito's own INA237 at 0x40) and the address
  straps on the board. Pull-ups live on Burrito (R7005, R7006 to EXT_3V3): check rise time with Churro's load and
  the J605 to J102 lead.
- Supply domains: what powers Churro's monitor chips, what happens to the bus and to each chip's pins when Burrito
  is off, when Churro's packs are in but the umbilical is out, and the reverse.
- The INA237s: shunt values (R501 5 mΩ, R502 and R503 50 mΩ) against the expected currents and the INA237's input
  range, the bus-voltage pin's node, the alert pin.
- The ADS1115: the TS nodes through 100 kΩ (D-15Dec.2) into its inputs, the 5 V bus divider, the input ranges and
  clamp currents when the chargers' REGN is up and Burrito is off.
- The TCA9535: the STAT and PG inputs and their pull-ups, the unused inputs held low through one resistor, INT on
  J605 pin 5 (D-16Dec.4), the LED gates (D-14Dec.12) and their power-up state; the LEDs lit from the actuator pack.
- `docs/firmware-interface.md` against the schematic: addresses, bit map, what the firmware must do at start.

## Lens C: manufacture and assembly

Assume JLC builds exactly what the files say, standard PCBA on the top side, four layers on JLC7628. Find what goes
wrong.

- Footprints against the parts actually ordered (`tools/bom_fields.py`): the Molex Micro-Fit 43045-0400 (J601 to
  J603, `Ogma2:430450400`) and 43045-0200 (J604, J401), pin numbering and pegs against Molex's drawing; the JST
  SM06B-GHS-TB; the Littelfuse NANO2 451; the SMB; the Murata DFE252012F land (D-17Dec.2); the BQ25886 RGE with its
  thermal vias on the board (D-17Dec.3); the VSSOP-10 INA237s; the TSSOP-24 TCA9535; the 6.3 × 7.7 mm can.
- The CPL against JLC's conventions: rotation and pin 1 for every polarised part, the 104 placed parts in
  `Churro-CPL-JLC.csv` against the 33 lines of `Churro-BOM-JLC.csv` and the schematic's values and footprints. Every
  LCSC number against its part: package, value, rating, temperature range.
- The board against JLC's four-layer capabilities: track and space, annular rings, the 0.2 mm vias, via-in-pad
  (epoxy filled and capped, which JLC charges for on four layers), copper 0.4 mm from the edge, silk to pad, mask
  slivers. Read the Gerbers and the drill files in the zip, not just the KiCad file: are the via-in-pad holes marked
  as vias?
- The av-bay fit: 4 mm of bare board along both short edges for the rails (D-14Dec.1), connectors on the long edges
  only, the holes (D-15Dec.3), and `hardware/churro/cad/`.
- Anything JLC's engineers will query or reject: fiducials, parts near the edge, the through-hole Micro-Fits and
  their soldering, moisture-sensitive parts.
