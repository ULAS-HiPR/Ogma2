# Burrito PCB scripts, 2–4 December 2026

The scripts that placed and routed Burrito's board from 2 to 4 December: island placement band by band,
tessellation, closing the bands up, packing the passives, routing subcircuit by subcircuit, rip-up and reroute, the
taut-trace tidy, and the LGA work. They ran from a session's scratch folder until 4 December; they live here so the
board's lineage reruns from a clean clone. The board itself is `../../Burrito.kicad_pcb`.

## Setting up

`./setup.sh` makes the two boards everything here reads, and the KiCad work folders:

- `pk_all2.kicad_pcb`, the BASE: the placement-stage copper, which is the board at commit `e8ee75b` (its 898 tracks
  and vias match the scratch BASE exactly). Copper not in BASE is "trial" copper: the only copper rip-up, tidy and
  cleanup touch, and what `fcheck.py` checks.
- `start.kicad_pcb`: the committed board, with the five nets that `finalize.sh` renames (`POWER_HOLD_RC`,
  `TP_STROBE_PAD`, `CAN_REF`, `CAN2_REF`, `RECOVERY_ARM_FEED`) back under their short names, the form every script
  here reads and writes. `finalize.sh` (and `drc.sh`, which calls it) gives them their sheet paths again.

Needs Python 3 with shapely, numpy and matplotlib, and for anything KiCad-checked (`drc.sh`, `kadj.sh`, `tidy.sh`):
kicad-cli and pcbnew 9.0.8 in a minimal Ubuntu 26.04 root at `$KROOT` (as in `../capture/README.md`), with `$RENDER`
bound at `$KROOT/rend`. The board is KiCad 10; `kicad/conv9.py` writes a copy pcbnew 9 loads. Defaults:
`KROOT=/home/claude/kroot`, `RENDER=/home/claude/render`.

Coordinates are board-local mm: KiCad x − 103.75, y − 50, y down. Run every script from this folder.

## What does what

| Stage | Scripts |
| --- | --- |
| Islands (2–3 Dec): each IC or connector with its own parts, solved alone | `isl.py` (solver core, rules from the project), `solve.py`, `pyro_islands.py`, `power_islands.py`, `flight_islands.py`, `comms_islands.py`, `can_islands.py`, `labels.py` (LED labels as pseudo-parts), `card.py` |
| Bands (2–3 Dec): islands tessellated band by band, then the bands closed up | `tess.py`, `band1*.py` (pyro), `band2g.py`, `band2s.py`, `mkband2.py`, `repair2.py` (flight), `band3*.py`, `mkband3.py` (comms), `band4s.py`, `eval4.py` (CAN·port), `band5.py` (power), `final.py` (poses and island copper to the board), `writer.py`, `copper.py`, `router.py` (island-local L1 copper), `close.py`, `fixlen.py`, `repack*.py`, `leftovers.py`, `tpmove.py`, `relabel.py`, `upmark.py`, `silk*.py`, `rename_burrito.py` |
| Packing (3 Dec): "grouped tighter", nothing jutting | `compact.py`, `gapstat.py`, `groups.py` |
| Fire and armed-rail copper (3 Dec) | `safety_fire.py`, `srouter.py`, `fire2.py`, `fire_width.py`, `rail*.py`, `trunk.py`, `runall.sh` |
| Routing by subcircuit (3–4 Dec) | `groute.py` (the router: A* over L1, L3, L6 and L4 with through vias, the DRU's clearances), `route_band.py`, `rr.py` (rip-up and reroute), `routeone.py`, `fixnets.py`, `liberate*.py`, `restore.py`, `merge.py`, `strip_new.py`, `swaptrial.py`, `batfix.sh`, `tdkfix.sh`, `mcurot.py` |
| Tidy (3–4 Dec): no jerky, wrapping traces | `tidy.py` (each chain pulled taut, octilinear), `simplify.py`, `cleanup2.py`, `nearfix.py`, `trimfix.py`, `netrevert.py`, `dupfix.py`, `prune.py`, `fixloss.py`, `necks.py`, `tidy.sh`, `final.sh`, `finalize.sh` |
| LGA work (4 Dec) | `lgazones.py`, `gndtrace.py`, `rot180.py`, `planefix.py`, `place.py`, `nudge.py`, `handedit.py` with the `he*.json` specs, `chk.py` |
| Pairs (4 Dec) | `pairroute.py` (a pair as two tracks offset from one centreline, given or routed as one wide track), `pairs/*.json` and `pairs/run_pairs.sh`, `he25.json`, `dpcheck.py` (KiCad's diff-pair gap test, offline) |
| Weird traces and stitching (7 Dec) | `weird.py` (the D-7Dec.2/.3/.5 checker), `wtrace/run.sh` (the whole pass), `wtrace/wf.py` (drop, add and clearance-check copper), `wtrace/fix1.py`, `fix2.py`, `fix3.py` (W1–W16 by hand), `wtrace/tidy.py` (chamfers, jog folds, off-angle splits), `wtrace/stitch.py` (L4 GND stitching, D-7Dec.7), `wtrace/zfills.py`, `kicad/fillback.py` (KiCad 9's refill into the KiCad 10 board) |
| D-7Dec.3 (e)'s T joins (7 Dec, D-7Dec.9) | `wtrace/run3c.sh` (the whole pass), `wtrace/tees.py` (joins in scope), `wtrace/tfix.py` (thin Ts onto their pad), `wtrace/tfix2.py` (the rest by hand), `wtrace/gstub.py` (U1401.7's GND stub), `wtrace/nofill.py` (drop zone fills), `wtrace/deadvia.py` (R8007's dead via, D-7Dec.11) |
| Silk (4 Dec), in the KiCad 9 root | `kicad/art60.py` (the back art for 60 x 126.95 mm, and MK1 on the back), `kicad/merge_art.py`, `kicad/silkfix.py` and `kicad/silkapply.py` (front silk on pads and overlaps), `kicad/rback.sh`; their reports `kicad/art60-2026-12-04.json`, `kicad/silkops-2026-12-04.json` |
| Checks | `fcheck.py`, `openlist.py`, `openmap.py`, `rats.py`, `reach.py`, `probe.py`, `near.py`, `padclr.py`, `padxy.py`, `kocheck.py`, `kochk2.py`, `lgacheck.py`, `parity.py`, `dupvia.py`, `junctions.py`, `funky.py`, `conn.py`, `conncmp.py`, `conncheck.py`, `dangling.py`, `overlaps.py`, `drc_lite.py`, `splits.py`, `netinv.py`, `check2.py`, `precheck.py`, `silkcheck.py`, `silkaudit.py`, `zfill.py`, `kpart.py`, `kadj.sh`, `drc.sh` |
| Views | `zoom.py`, `zoomL.py`, `rview.py`, `hl*.py`, `regprev*.py`, `fireview.py`, `silkview.py`, `bands_render.sh`, `b*prev.py`, `prev*.py` |
| Rev A changes (9 Dec) | `swap_gecko_mv.py` (D-9Dec.6: draws `Ogma2:G125-MV10605M2P`, swaps J501 and J502, re-routes their CAN tracks), `clip_backsilk.py` (back art clear of the new through-hole pads), `check_clearance_local.py` (copper and hole clearance around a change), `add_pin1_marks.py` (D-9Dec.7: front-silk pin-1 and cathode marks outside the bodies; `--redo REF,...` re-plans) |
| Rev A review changes (10 Dec, D-10Dec.1) | `revA_reroute.py` (the copper and SET0 changes, step by step, each asserting the copper it expects), `k10edit.py` (text edits that keep the board in KiCad 10 format), `route_one.py` (via sites and an A* path for one new net, from a KiCad 9 dump), `bridge_scan.py` (pad pairs one solder bridge could join to harm) |
| Before the order (17–21 Dec) | `u101_thermal_vias.py` (D-17Dec.4, D-21Dec.5), `add_back_line.py` (D-21Dec.4: one line of text in the back's waves, the waves round it drawn again by `engine/art.py`'s rule), `../export_fab.sh` (refill, DRC and the fab set in KiCad 10) |
| KiCad 9 helpers (`kicad/`) | `conv9.py`, `to9.py` (KiCad 10 board to 9), `fill.py` (pours), `kadj.py` (KiCad's own connections), `drcsum.py` |

The JSON files are the stages' inputs and results: island and band solutions, plans, test-point maps, the hand-edit
specs.

## Limits

- The command lines from 2 December to 4 December 12:49 UTC weren't kept. The project log records each stage and
  what it produced; `runlog-2026-12-04.md` holds the commands since then. Several placement searches sample at
  random, so a rerun gives an equivalent board, not necessarily the same one.
- Untouched since they ran; some take paths to boards that only existed in the scratch folder. Each script's
  docstring gives its arguments.
- Rules the solver and checks apply that aren't written elsewhere are listed as candidates in `standing-rules.md`
  (4 Dec), waiting for Seán's approval.
