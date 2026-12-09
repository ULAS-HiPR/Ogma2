# Ogma 2 hardware

The native KiCad projects live in this repository:

| Board | Project | State, 9 December 2026 |
| --- | --- | --- |
| Croí2 (Burrito) | `burrito/Burrito.kicad_pro` | Captured (40 sheets) and laid out: 446 footprints, 60 × 126.95 mm, six layers, routed; KiCad 10 DRC 0 errors, 0 unconnected; ERC 0 errors; Rev A order set up, not placed (D-9Dec.7) |
| Foinse2 (Churro) | `foinse2/Foinse2.kicad_pro` | The 8 September draft: 12 pages, 113 symbols, 112 footprints, unrouted |

A normal clone has both projects with their local symbols, footprints, available
3D models and check reports. No submodules, no second repository. Generated
scratch, backups and editor caches are left out.

- [Burrito](burrito/README.md): its status, checks and [3D model](burrito/cad/README.md)
- [Croí reading PDF](burrito/output/pdf/Burrito-readable.pdf)
- [Foinse reading PDF](foinse2/output/Foinse2-readable.pdf)
- [Architecture](../docs/architecture/README.md)
- Changes waiting for Churro's capture: [decisions](../decisions.md) and the
  [capture specification](../docs/architecture/schematic-capture-spec.md)

## Rules for the CAD

- Burrito's board is edited in KiCad (D-25Nov.1). Opus places vias and each
  subcircuit's copper, one subcircuit at a time and looked at as it goes;
  nothing global (D-4Dec.7). The layout rules are standing rules
  ([standing-rules.md](../standing-rules.md)); the copper scripts are in
  `burrito/tools/pcb/`.
- Churro's CAD is on hold until its capture (Open: Churro Rev A).
- Keep symbol UUIDs, sheet-instance paths, references, footprint assignments,
  pin nets and DNP / BOM attributes. That keeps schematic cross-selection linked
  to the PCB.
- A drawing-only schematic change is no reason to move PCB parts. A real
  electrical change must update schematic and PCB explicitly.
- Work from each board's own AGENTS, README, schematic-status, current pin CSVs
  and native check reports.
- `burrito/libraries/inputs/` holds Burrito's current pin maps. Foinse's inputs
  and construction tools are older snapshots; some describe an older servo count and the E22
  radio. Don't regenerate them over the working projects.

## Where each board stands

| Item | Croí | Foinse |
| --- | --- | --- |
| Board | Six layers, JLC06161H-3313 (D-22Nov.29); 60 × 126.95 mm on six plated M3 holes (D-3Dec.5); routed | 4 layers, 1.6 mm, unrouted; 60 × 80 mm provisional canvas |
| Placement | Island by island (D-3Dec.5, D-4Dec.4) | 9 groups |
| 3D models | 414 in the [STEP](burrito/cad/README.md); drawn stand-ins and borrowed models listed in [GENERATED.md](burrito/libraries/3d/GENERATED.md) | 100 instances resolve |
| Checks | `burrito/full-checks.json` (schematic, capture assertions) | 306 pin and 117 boundary checks |
| ERC | KiCad 10: 0 errors, 25 warnings (7 Dec) | Clean |
| DRC | KiCad 10.0.7: 0 errors, 0 unconnected (9 Dec) | 24 findings, plus unrouted |

- Burrito's J101 is drawn from Molex's drawing (capture step 15). Churro's
  Nano-Fit footprint is still missing.
- Check counts describe the drafts, not physical qualification.
- Burrito's energy links R6310 / R6410 / R6510 and the energetic-setting DNPs
  stay. Don't connect initiators.
- Foinse's counts were re-checked with KiCad 9.0.6 on 30 September
  ([archived audit](../docs/archive/architecture/2026-09-30-repository-sanity.md)).

Each board carries its used symbols, assigned footprints and available models in
local libraries, with provenance. Missing exact models are written down. A body
model doesn't approve a footprint.

## After any CAD edit

1. Export a fresh native netlist, ERC report and reading PDF.
2. Compare full pin connectivity and symbol and footprint identity.
3. Run the board's checker and the native schematic/PCB parity check.
4. Look at every drawing.

Keep existing failure findings. Don't suppress them to get a clean result.

The board checkers cover the frozen MCU maps, selected fault and power
boundaries, pad-net identity, UUID paths, models, DNP and outlines. They don't
prove analog behaviour, surge survival, physical arming or routing quality.

First block tests use the first complete engineering PCBA with current-limited
supplies and inert loads. No separate mini-PCB step. Seán owns layout, Anav owns
firmware. Buying parts and releasing for flight are separate decisions.

## Layout references

Burrito's layout follows the [standing rules](../standing-rules.md) and the
December decisions; its history is in the [project log](../project-log.md). The
September [layout guide](../docs/pcb-layout-guide.md) still applies to Churro
where nothing newer says otherwise.
