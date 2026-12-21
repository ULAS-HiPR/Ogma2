# Churro engineering status

17 December 2026, Rev A. The 8 September Foinse2 status is in
[history/pre-readable-2026-09-08](history/pre-readable-2026-09-08/schematic-status.md) and the git history.

## Where it stands

Captured to the decided design (D-14Dec.5 to D-14Dec.19, D-15Dec.2, D-16Dec.3 to D-16Dec.7, D-17Dec.5, D-19Dec.1):
five generated sheets, 115 parts, of which JLC places 106; C602 is DNP and the eight test points are pads. Placed and routed by the
scripts in `layout/`, 60 × 48 mm, four layers; the pre-order pass of 17 December checked JLC's stock, the
inductor's land and the thermal vias (D-17Dec.1 to D-17Dec.3), the adversarial review's fixes followed
(D-17Dec.5 to D-17Dec.7, D-19Dec.1), and the fab set is in `output/fab-2026-12-17`.

ERC 0; DRC no errors, parity clean, 0 unconnected, eight accepted `lib_footprint_mismatch` warnings; 112 distances,
0 misses; silkscreen 0 misses.

## Before the order

- The Micro-Fit pin numbering against Molex's drawing.
- The connector keying test with real parts (16 Dec).
- JLC's placement preview, part by part.

## After the build

Bench tests with current-limited supplies and inert loads: each charger's states read over I²C4, the TS readings
with Burrito off, the hot-plug ring on the AV pack (D-16Dec.7), the INA237 gains. Firmware is Anav's.
