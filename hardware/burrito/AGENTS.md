# Burrito (Croí2) hardware

Read README.md, schematic-status.md, full-checks.json and ../../standing-rules.md (the layout rules).
This is a tracked engineering draft in the Ogma2 monorepo, not manufacturing or flight release.

- The MCU pin allocations in libraries/inputs are the maps captured on
  21 November 2026 (capture specification, D-21Nov.9) and re-allocated for the
  placement on 22 November (capture step 19, D-22Nov.25) and for the escapes on
  4 December (capture step 23, D-4Dec.2), with exact native net
  names: flight STM32H563VIT6 (LQFP100), comms STM32H563RIT6 (LQFP64); the Rev A boards carry the pin-identical
  STM32H563VGT6 (D-9Dec.4) and STM32H562RGT6 (D-21Dec.1), 1 MB of flash each. The
  7 September versions are in history/baseline-2026-09-08/inputs. Pin functions
  may change once the check passes (D-23Nov.16, standing-rules.md): record the
  decision and check it against ST's pin data in
  libraries/inputs/st-open-pin-data and the checker's A24–A26. The firmware
  interface is not a constraint.
- Croí must operate standalone. Flight must complete with comms held in reset.
  The processors separate responsibilities; they are not redundant.
- Preserve the accepted CAN and output pinouts; J102 is the 6-pin GH external port (D-27Nov.3, D-1Dec.5). No servo
  outputs (D-19Nov.2): J6602 and sheet 06d are gone. One arm connector, J6101 (Mini-Fit Jr.), feeds all three
  pyro channels; J6102 and the staging latch went with D-1Dec.10. Igniter values and
  output release remain unresolved. Keep the three DNP energy links
  R6310 / R6410 / R6510 and the other documented DNP safeguards.
- Native KiCad files are current working CAD. The PCB is edited in KiCad
  (D-25Nov.1; the scripted-board rule D-21Nov.21 ended there). Opus places vias
  and each subcircuit's copper, one subcircuit at a time and looked at as it
  goes; nothing global (D-4Dec.7). Copper scripts edit the committed board
  (tools/pcb); refill zones in KiCad 10 after any copper change; one writer at a
  time. Never overwrite manual schematic edits.
- Keep active symbols, footprints and models local to this repo. Preserve
  provenance, update intentional library hashes, and rerun native checks.
- J101 (Molex Nano-Fit 105311-1102) uses `Ogma2:105311-1102`, drawn by script
  from Molex's drawing SD-105311-100 rev H (capture step 15, D-22Nov.13); no
  105309 substitute. C1403 is the Nichicon PCW0J102MCO1GS again (D-9Dec.2), fitted by hand.
- Preserve symbol UUID paths, DNP flags, pad nets and schematic-sheet groups.
- Use the parent Ogma2 review branch; do not initialise a nested repository.
  Publication is not purchase, hazardous-test or flight authority.
