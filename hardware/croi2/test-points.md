# Burrito test points

**3 December 2026, tentative** (D-1Dec.12). Burrito has 33 test points. They were numbered
fore to aft on the 3 December island-by-island placement (60 × 126.95 mm): rows of 6 mm,
left to right. Since then two GND loops are gone (TP1 and TP9, D-3Dec.6; their numbers are left
empty) and some test points moved a few millimetres so their number fits beside them, so the
order is approximate. It is redone once the board is routed. The silkscreen shows only the TP number.
The back silkscreen's table is from the 80 × 160 board and is redrawn with the back silk.

- **Black loop:** GND only, at the board edges. It's for a scope ground clip.
- **Yellow loop:** each regulator or switch output, the timing strobe and GNSS PPS.
  It's where a probe stays clipped on. Surface mount since D-22Nov.24 (Keystone 5194TR;
  it was the orange through-hole 5003).
- **1.0 mm pad:** nets you only touch with a probe.

No test point goes on a fire net or a line that drives a fire switch (B-02). The scaled
ADC nodes show each channel's state instead.

Positions are board-local in mm: x across from the left edge and y aft from the
forward edge, seen from the top, at the courtyard's centre. The GND loops are TP14 and
TP23 (D-3Dec.6); TP14 is not on an edge.

Earlier numbers: the "Was" column maps to the 2 December numbering (git history has it, and
the 22 November table of 47 points before that).

| TP | Net | Size | x, y (mm) | Sheet | Was |
| --- | --- | --- | --- | --- | --- |
| TP2 | `TP_STROBE_PAD` | yellow loop (Keystone 5194TR, surface mount) | 3.7, 12.8 | 02a-flight-support | TP9 |
| TP3 | `TP_PA11` | 1.0 mm pad | 49.1, 17.9 | 02a-flight-support | TP10 |
| TP4 | `TP_PA9` | 1.0 mm pad | 49.5, 21.3 | 02a-flight-support | TP11 |
| TP5 | `TP_PA12` | 1.0 mm pad | 47.7, 16.1 | 02a-flight-support | TP12 |
| TP6 | `RESET_MEMORY` | 1.0 mm pad | 2.3, 26.7 | 02a-flight-support | TP8 |
| TP7 | `ADC_PYRO2_CONTINUITY` | 1.0 mm pad | 49.5, 28.2 | 10-test-points | TP1 |
| TP8 | `ADC_PYRO1_CONTINUITY` | 1.0 mm pad | 51.1, 24.8 | 10-test-points | TP3 |
| TP10 | `FLIGHT_BOOT0` | 1.0 mm pad | 36.7, 42.0 | 02flight-reset-debug | TP5 |
| TP11 | `ADC_PYRO3_CONTINUITY` | 1.0 mm pad | 52.7, 42.0 | 10-test-points | TP2 |
| TP12 | `SUPERVISOR_WDI` | 1.0 mm pad | 44.1, 43.7 | 10-test-points | TP7 |
| TP13 | `COMMS_BOOT0` | 1.0 mm pad | 35.0, 53.2 | 02comms-reset-debug | TP15 |
| TP14 | `GND` | black loop (Keystone 5011) | 42.3, 50.4 | 02comms-reset-debug | TP13 |
| TP15 | `USB_VBUS` | yellow loop (Keystone 5194TR, surface mount) | 50.1, 53.0 | 10-test-points | TP16 |
| TP16 | `GNSS_PPS` | yellow loop (Keystone 5194TR, surface mount) | 37.6, 58.8 | 10-test-points | TP14 |
| TP17 | `EXT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 45.1, 71.4 | 10-test-points | TP17 |
| TP18 | `CAN_3V3` | yellow loop (Keystone 5194TR, surface mount) | 28.5, 85.2 | 05-can | TP18 |
| TP19 | `VBAT_PROTECTED` | yellow loop (Keystone 5194TR, surface mount) | 26.9, 92.3 | 01-power | TP24 |
| TP20 | `FLIGHT_LDO_PG` | 1.0 mm pad | 37.0, 95.0 | 10-test-points | TP25 |
| TP21 | `COMMS_3V3` | yellow loop (Keystone 5194TR, surface mount) | 4.7, 106.8 | 01comms-ldo | TP27 |
| TP22 | `FLIGHT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 36.3, 98.7 | 01flight-ldo | TP29 |
| TP23 | `GND` | black loop (Keystone 5011) | 54.6, 97.4 | 10-test-points | TP31 |
| TP24 | `COMMS_LDO_PG` | 1.0 mm pad | 12.8, 107.6 | 10-test-points | TP30 |
| TP25 | `4V_PRE` | yellow loop (Keystone 5194TR, surface mount) | 12.2, 95.4 | 01c-preregulator | TP19 |
| TP26 | `CORE_HELD_4V` | yellow loop (Keystone 5194TR, surface mount) | 31.2, 102.9 | 01d-held-core | TP26 |
| TP27 | `FC_POWER_HOLD` | 1.0 mm pad | 52.6, 103.3 | 10-test-points | TP21 |
| TP28 | `BRANCH_FAULT_N` | 1.0 mm pad | 5.8, 93.6 | 10-test-points | TP20 |
| TP29 | `VBAT_BURRITO_INPUT` | yellow loop (Keystone 5194TR, surface mount) | 11.3, 113.1 | 01-power | TP33 |
| TP30 | `BUCK_PG` | 1.0 mm pad | 11.7, 102.5 | 01c-preregulator | TP23 |
| TP31 | `BAT_BLOCK_GATE` | 1.0 mm pad | 27.0, 112.4 | 01-power | TP32 |
| TP32 | `RECOVERY_ARM_SENSE` | 1.0 mm pad | 22.5, 106.9 | 10-test-points | TP22 |
| TP33 | `BAT_SOURCE_FAULT_N` | 1.0 mm pad | 33.1, 118.7 | 10-test-points | TP34 |
| TP34 | `BAT_SOURCE_PG` | 1.0 mm pad | 23.9, 124.3 | 01-power | TP28 |
| TP35 | `BAT_SHDN_N` | 1.0 mm pad | 22.8, 116.5 | 10-test-points | TP35 |
