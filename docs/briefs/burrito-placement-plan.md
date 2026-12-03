# Burrito placement plan, for Opus

**2 December 2026.** Written by Fable for Opus to carry out. Seán routes; this plan places.

## Job

Solve each subcircuit's internal arrangement, one at a time, band by band, with its own local copper. Then tessellate the solved islands. No global tracks.

## Why tonight's pack was not this

- It moved 111 islands rigidly. They were found by proximity (courtyards within 0.5 mm) on a placement inherited from the scripted 80 mm board. No island was re-solved, rotated or reshaped.
- Each island's target was its old position, scaled. Nets steered only the strays.
- Bands were full-width strips, so each band is as tall as its tallest stack.
- 13 courtyard overlaps were carried over.
- Result: 60 × 138.4 mm, about 59% of the area under courtyards (inferred from D-1Dec.1's count).

## Rules

1. Copper inside an island is allowed (Seán, 3 Dec, superseding the first draft): its vias, and the tracks of nets that start and end inside it, by hand or with an autorouter run on that island alone. Nothing global: every net that leaves an island stays unrouted and gets a free via site on its side. Seán routes between islands.
2. An island comes from the schematic: one IC or connector plus every part that hangs only off it. A part between two ICs goes with the pin it protects or sets (TVS with the connector, divider with the ADC pin, series resistor with the driver). Old positions carry no weight.
3. Don't change the netlist, footprints, references, design rules, the 60 mm width, the single side, or the zone order (D-1Dec.4).
4. Read first: each IC's datasheet layout section, and JLC's minimum spacing between parts for assembly. Tonight's 0.3 mm gap had no source.

## Each island

1. List its members, its anchor part, its hard rules with their source, and its ports: each net that leaves and the side it should leave from.
2. Place the anchor. Place the rest in order: decoupling, then loop-critical parts (buck input, crystal, feedback, current-limit and sense), then everything else. Turn each passive so its pad faces the pin it joins.
3. Compact.
4. Done when:
   - no courtyard overlaps;
   - every hard rule is met, with the measured distance listed;
   - the ratsnest inside the island has no crossings, or each crossing is named;
   - every port has a free via site on its side;
   - the packing ratio (courtyard area over outline area) is reported.
5. Save a card: picture, outline polygon, ports, numbers.

Solve repeated circuits once and copy them: the three pyro cells, the two CAN channels, the two LDOs.

## Tessellating a band

- Pack the outline polygons, not bounding boxes. Whole islands may turn 0, 90, 180 or 270°. They can't be mirrored (single-sided parts).
- Fixed: connectors on their edges as now, the holes, the armed-rail corridor, 0.5 mm round fire copper, the IMUs' distance from holes, the magnetometer's distance from the sounder and buck, the short RF runs.
- Then minimise band length. Then minimise the ratsnest and crossings between islands; ports that share nets face each other.
- U201: put each neighbour island on the side its pins are on (pin map in the routing brief). Try U201 at 0, 90, 180 and 270°. Compare fire-net length first, total second.

## Order

1. **Pyro.** One cell, copied three times: the quickest test of the method. Floor about 14.5 mm (J6601's depth).
2. **Power.** Tallest band, strictest datasheets, most of the 13 overlaps.
3. **Comms.** Width-bound.
4. **Flight.**
5. **CAN · port.** Fills what's left.

After each band: write the file, Seán reverts, runs DRC and looks, then says go. After the last: close the gaps between bands, pull in the aft edge, move the holes, renumber the test points.

## Stop rule

If the Pyro band's packing ratio isn't clearly better than tonight's, stop and tell Seán before doing the other four.

## Stop and ask

- A hard rule can't be met, or two conflict.
- An island wants a footprint or netlist change.

## Checks

- Scripts: overlaps, rule distances, crossings, netlist unchanged.
- Seán's DRC in KiCad per band (the cloud can't open KiCad 10 files).

## Seán's answers, 3 Dec

- Rule 1: replaced as above (vias and island-local tracks, an autorouter per island allowed, nothing global).
- Rules 2–4 and the rest: agreed.
- Band borders may interlock: "yes absolutely" (all four borders; the 1|2 caution is dropped).
- Tonight's pack is committed first as the baseline.
- His call on the final length: **130 mm, 2/5**. Settles when the last band is packed and the aft edge pulled in.
