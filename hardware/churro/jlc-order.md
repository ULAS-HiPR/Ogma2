# Churro Rev A: JLC order lines

Written 17 December 2026 for the adversarial review's C1, C2, C3 and C5 (Seán: "6. Oui"). **The files named below still
show J601 and J604 as Micro-Fits; they're made again before the order (D-31Dec.2).** Churro goes in the same
JLC basket as Burrito (D-10Dec.5). Seán builds the basket and pays; a model never orders. Read each line back
against the order page before paying.

Files, all in [output/fab-2026-12-17](output/fab-2026-12-17/): `Churro-R1.0-gerbers.zip` (Gerbers, drills and the
Gerber job file), `jlc/Churro-BOM-JLC.csv`, `jlc/Churro-CPL-JLC.csv`, and `jlc/Churro-pin1-check.csv` for the
placement preview.

## PCB

| Setting | Value | Why |
| --- | --- | --- |
| Layers | 4 | Board file |
| Size | 60 × 48 mm (the job file says 60.05 × 48.05, the outline's line width) | Board file |
| Quantity | 5 | Five Burritos (D-9Dec.4) |
| Thickness | 1.6 mm | Stack-up |
| Stack-up | JLC04161H-7628 (the 0.2 mm 7628 prepreg), as drawn in KiCad; no impedance control | The board's stack-up; no controlled-impedance net on Churro |
| Outer / inner copper | 1 oz / 0.5 oz | Stack-up |
| Via covering | Epoxy filled and capped | 186 of the 249 vias touch an SMD pad (counted 19 Dec), among them the 27 thermal vias in the three chargers' exposed pads; open, they draw solder out of the joints (review C2). JLC charges for it on four layers |
| Smallest via | 0.20 mm hole in a 0.35 mm pad | 82 vias are 0.35 / 0.20 mm and 139 are 0.45 / 0.20 mm; JLC charges for holes under 0.3 mm |
| Surface finish | ENIG | As Burrito (D-9Dec.7); the job file states it. Test points and C602's DNP pads stay solderable |
| Edge rails and fiducials | By JLC, on the two 48 mm edges only, by V-cut | Remark below (review C3) |

Remark for JLC: "Please add edge rails by V-cut on the two 48 mm edges only. Those edges are 4 mm bands with no
copper; the 60 mm edges carry connectors at the board edge and must stay as routed."

The 48 mm edges slide into the av-bay rails (D-14Dec.1): if a V-cut ridge binds, sand it flat.

## Assembly

| Setting | Value | Why |
| --- | --- | --- |
| Service | Standard PCBA, top side | Five through-hole connectors need JLC's hand soldering: Micro-Fits J401, J602 and J603, Nano-Fits J601 and J604 (D-31Dec.2) |
| Quantity | 5 | |
| Tooling holes | Added by JLC, on the rails | |
| Confirm parts placement | Yes | The CPL carries KiCad's rotations, uncorrected (review C1) |
| BOM | 34 lines, 106 parts; one line per LCSC number, the MPN as its comment (review C5) | `tools/jlc_files.py` |
| Not placed | C602 (DNP, D-16Dec.7) | Left out of the BOM and CPL |

Confirm each LCSC number on jlcpcb.com as the basket is built (D-17Dec.1).

## Placement preview

Open `jlc/Churro-pin1-check.csv`. For each of the 18 polarised parts (C401, D401, D501–D503, J605, Q401, Q501–Q503,
U101, U201, U301, U501–U505) find pad 1 in JLC's preview on the side the row names, top view, and tick the last
column. Then tick them again against JLC's confirmation photos.

Expect some to show turned. A community table of JLC's footprint orientations (matthewlai `cpl_rotations_db`,
via the review) gives offsets for these packages: VQFN-24, VSSOP-10 and TSSOP-24 270°, SOT-23 −90°,
CP_Elec 6.3 × 7.7 180°, JST GH 180°. Check Q401 (PowerPAK 1212-8) by its pin-1 dot. Burrito's SOT-23s showed 180° off in its preview on 9 December. Turn a
part in the preview until pad 1 matches its row; don't pre-correct the CPL from the table.

A turned charger or monitor puts the 5 V bus, a pack or EXT_3V3 on the wrong pins and dies at first power; a
reversed C401 fails at the first plug-in.
