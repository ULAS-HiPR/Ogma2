# Churro

14 December 2026: the schematic is being recaptured to the decided design (D-14Dec.5 to D-14Dec.13). The root
[Churro.kicad_sch](Churro.kicad_sch) places four generated sheets: [c01-charger](c01-charger.kicad_sch) three times
(AV, actuator, CATS), [c02-input](c02-input.kicad_sch), [c03-monitor](c03-monitor.kicad_sch) and
[c04-connectors](c04-connectors.kicad_sch). Each is built by `tools/build_*_sheet.py`: regenerate, do not hand-edit.
ERC in KiCad 9: no findings but two footprints still to draw (the Murata DFE252012F inductor, the JST SM06B-GHS-TB).
The PCB below is still the 8 September draft; it is replaced at placement. The 8 September sheets are kept in
[history/2026-09-08-draft-sheets](history/2026-09-08-draft-sheets/), and the text from here down describes them.

# Foinse2

8 September 2026. Readable, connected engineering draft. Not ready for manufacture or flight.
Churro's decided design (D-21Nov.1, D-21Nov.2, D-22Nov.4–7, D-27Nov.3) is not drawn here yet (Open: Churro Rev A).

Open [Churro.kicad_pro](Churro.kicad_pro), then its schematic and PCB from that project.
Reopen old editors without saving stale in-memory drawings over these files.

12 schematic pages, 113 physical symbols, 112 assigned PCB footprints.
Each circuit explains what it does and what it connects to. Follow the root
index, then trace the local wires. Labels identify connections between sheets.

The external master-enable contacts are implemented in the draft.
Read the [installation change record](installation-change-record.md) for exact
parts, connector pins, limitations and required tests.

Existing component positions, angles, sides and PCB identities are preserved.
12 new footprints are staged outside the provisional outline for Seán to
integrate. No automatic routing or further packing was done. Native identities
and pad nets match the schematic; GUI cross-selection itself was not exercised.
Both editors must use this project for native cross-probing.

- [Current engineering status](schematic-status.md).
- [Schematic checks](full-checks.json), [PCB checks](board-checks.json),
  [independent identity checks](native-identity-checks.json).
- [Local library inventory](libraries/board-library-manifest.json).
- [Architecture reading pack](../../docs/architecture/README.md).
- [Earlier README, preserved as history](history/pre-readable-2026-09-08/README.md).

Current ERC: zero findings. PCB DRC: 24 findings, plus unrouted
connections and missing J101 Nano-Fit. These are not clean release files.
Exact models remain incomplete. Pack-specific fusing, charging service and actuator requirements remain open.
There is no MCU, onboard charger or regulated 24 V stage.
