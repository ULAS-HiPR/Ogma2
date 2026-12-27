# Ogma 2

HiPR's workhorse flight computer: **Burrito** (Croí2), the flight board, and
**Churro** (Foinse2), an MCU-less power board. **Fajita** is the separate
propulsion controller. Burrito is captured (21 November) and laid out: 60 × 126.95 mm,
six layers, routed, with KiCad 10 DRC and ERC at 0 errors (8 December). Churro is placed and
routed, 60 × 48 mm on four layers (15 December). Nothing is built or flown yet.

**Start here:** [system tour](docs/architecture/system-tour.md) →
[decisions](decisions.md) → the chapter for your block.

## Burrito, laid out

<table>
<tr>
<td align="center"><a href="docs/assets/burrito-top-full.png"><img src="docs/assets/burrito-top.png" width="260" alt="Burrito, front, 3D render"></a></td>
<td align="center"><a href="docs/assets/burrito-bottom-full.png"><img src="docs/assets/burrito-bottom.png" width="260" alt="Burrito, back, 3D render"></a></td>
<td align="center"><a href="docs/assets/burrito-copper-full.png"><img src="docs/assets/burrito-kicad.jpg" width="260" alt="Burrito's six copper layers and front silk, plotted by KiCad"></a></td>
</tr>
<tr>
<td align="center">Front</td>
<td align="center">Back</td>
<td align="center">Copper, all six layers</td>
</tr>
</table>

60 × 126.95 mm, six layers, 1541 pads, 1088 vias, 362 nets, none unrouted; KiCad 10 DRC 0 errors
(10 December 2026, `main`, with the review's Rev A changes). Renders by `kicad-cli pcb render`; the copper view is a `kicad-cli pcb export svg` plot
of all six copper layers and the front silk, pours hidden (10 December). Click an image for the full-resolution copy, about
64 pixels per millimetre, to zoom in.

## Churro, laid out

<table>
<tr>
<td align="center"><a href="docs/assets/churro-top-full.png"><img src="docs/assets/churro-top.png" width="260" alt="Churro, front, 3D render"></a></td>
<td align="center"><a href="docs/assets/churro-bottom-full.png"><img src="docs/assets/churro-bottom.png" width="260" alt="Churro, back, 3D render"></a></td>
<td align="center"><a href="docs/assets/churro-copper-full.png"><img src="docs/assets/churro-kicad.jpg" width="260" alt="Churro's four copper layers and front silk, plotted by KiCad"></a></td>
</tr>
<tr>
<td align="center">Front</td>
<td align="center">Back</td>
<td align="center">Copper, all four layers</td>
</tr>
</table>

60 × 48 mm, four layers, 378 pads, 242 vias, 68 nets, none unrouted; KiCad 9 DRC 0 errors with schematic parity
(17 December 2026, after the pre-order pass). The back carries its name, test point legend and parts list, as Burrito's does, and a churro
rocket drawn for it. Renders by `kicad-cli pcb render`; the copper view is a
`kicad-cli pcb export svg` plot of the four copper layers and the front silk, pours hidden. Click an image for the
full-resolution copy, about 64 pixels per millimetre.

## Read in this order

1. [System tour](docs/architecture/system-tour.md): boards, power, data, connectors with photos.
2. [Decisions](decisions.md): what is settled, what is proposed, what is open.
3. [Current system](current-system.md): what is true now.
4. [Requirements](docs/requirements/README.md): Burrito's, frozen 21 Nov; Churro's, draft. Then the [behaviour map](docs/architecture/behaviour-map.md).
5. [Block chapters](docs/architecture/README.md): one page per block, plus the capture specification.
6. [Hardware](hardware/README.md) for CAD, or the [firmware interface](docs/firmware-interface.md) for firmware.
7. [Verification](docs/architecture/11-verification.md): release gates and what has to pass.

Don't start at the project log or `docs/archive/`.

## Repository

| Path | Contents |
| --- | --- |
| `hardware/burrito/`, `hardware/churro/` | Native KiCad projects, tracked directly; no submodules |
| `docs/requirements/` | Requirements with their sources, mechanisms and verification; the dated rules sweep |
| `docs/architecture/` | Block chapters, behaviour map, capture specification, justifications |
| `interfaces/` | Owned contracts: power, flight fault, reset, vehicle boundary |
| `docs/archive/` | Superseded reviews, studies and history: evidence, not instructions |
| `project-log.md` | Append-only history |

Use branches and bounded pull requests. `main` is reviewed truth once merged.
Native CAD, contracts and measurements outrank prose. No raw transcripts,
private correspondence, generated dumps or render trees. No licence selected;
Rev 1 is a separate project.
