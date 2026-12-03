# Burrito test points

**2 December 2026, tentative** (D-1Dec.12). Burrito has 35 test points. They are numbered
fore to aft on the 2 December packing: zone by zone, then rows of 6 mm, left to right. Seán
asked for this numbering as a first pass; it is redone once the board is routed. The
silkscreen shows only the TP number. The back silkscreen's table is from the 80 × 160 board
and is redrawn with the back silk.

- **Black loop:** GND only, at the board edges. It's for a scope ground clip.
- **Yellow loop:** each regulator or switch output, the timing strobe and GNSS PPS.
  It's where a probe stays clipped on. Surface mount since D-22Nov.24 (Keystone 5194TR;
  it was the orange through-hole 5003).
- **1.0 mm pad:** nets you only touch with a probe.

No test point goes on a fire net or a line that drives a fire switch (B-02). The scaled
ADC nodes show each channel's state instead.

Positions are board-local in mm: x across from the left edge and y aft from the
forward edge, seen from the top, at the courtyard's centre. Fourteen of these (sheet 10)
were placed for the first time on 2 December, beside their net. GND loops not on an edge
yet: TP4, TP6, TP13.

Earlier numbers: the 22 November table (47 points, numbered at the 80 × 180 mm placement)
is in git history; the "Was" column maps to it.

| TP | Net | Size | x, y (mm) | Sheet | Was |
| --- | --- | --- | --- | --- | --- |
| TP1 | `ADC_PYRO2_CONTINUITY` | 1.0 mm pad | 3.5, 8.1 | 10-test-points | TP11 |
| TP2 | `ADC_PYRO3_CONTINUITY` | 1.0 mm pad | 6.7, 11.0 | 10-test-points | TP7 |
| TP3 | `ADC_PYRO1_CONTINUITY` | 1.0 mm pad | 7.2, 6.8 | 10-test-points | TP6 |
| TP4 | `GND` | black loop (Keystone 5011) | 20.7, 13.7 | 10-test-points | TP1 |
| TP5 | `FLIGHT_BOOT0` | 1.0 mm pad | 49.6, 19.2 | 02flight-reset-debug | TP17 |
| TP6 | `GND` | black loop (Keystone 5011) | 8.2, 29.7 | 02flight-reset-debug | TP16 |
| TP7 | `SUPERVISOR_WDI` | 1.0 mm pad | 12.8, 39.8 | 10-test-points | TP4 |
| TP8 | `RESET_MEMORY` | 1.0 mm pad | 16.0, 37.3 | 02a-flight-support | TP18 |
| TP9 | `TP_STROBE_PAD` | yellow loop (Keystone 5194TR, surface mount) | 29.4, 39.9 | 02a-flight-support | TP19 |
| TP10 | `TP_PA11` | 1.0 mm pad | 37.7, 41.0 | 02a-flight-support | TP14 |
| TP11 | `TP_PA9` | 1.0 mm pad | 39.9, 37.0 | 02a-flight-support | TP12 |
| TP12 | `TP_PA12` | 1.0 mm pad | 40.1, 42.9 | 02a-flight-support | TP13 |
| TP13 | `GND` | black loop (Keystone 5011) | 12.5, 47.2 | 02comms-reset-debug | TP23 |
| TP14 | `GNSS_PPS` | yellow loop (Keystone 5194TR, surface mount) | 38.5, 47.1 | 10-test-points | TP15 |
| TP15 | `COMMS_BOOT0` | 1.0 mm pad | 29.8, 65.0 | 02comms-reset-debug | TP24 |
| TP16 | `USB_VBUS` | yellow loop (Keystone 5194TR, surface mount) | 47.2, 64.9 | 10-test-points | TP20 |
| TP17 | `EXT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 27.7, 78.7 | 10-test-points | TP40 |
| TP18 | `CAN_3V3` | yellow loop (Keystone 5194TR, surface mount) | 23.3, 87.5 | 05-can | TP34 |
| TP19 | `4V_PRE` | yellow loop (Keystone 5194TR, surface mount) | 9.9, 113.9 | 01c-preregulator | TP39 |
| TP20 | `BRANCH_FAULT_N` | 1.0 mm pad | 26.9, 113.4 | 10-test-points | TP33 |
| TP21 | `FC_POWER_HOLD` | 1.0 mm pad | 35.6, 113.4 | 10-test-points | TP28 |
| TP22 | `RECOVERY_ARM_SENSE` | 1.0 mm pad | 41.8, 113.4 | 10-test-points | TP22 |
| TP23 | `BUCK_PG` | 1.0 mm pad | 6.0, 117.7 | 01c-preregulator | TP36 |
| TP24 | `VBAT_PROTECTED` | yellow loop (Keystone 5194TR, surface mount) | 23.9, 115.4 | 01-power | TP46 |
| TP25 | `FLIGHT_LDO_PG` | 1.0 mm pad | 24.7, 119.9 | 10-test-points | TP38 |
| TP26 | `CORE_HELD_4V` | yellow loop (Keystone 5194TR, surface mount) | 18.2, 124.9 | 01d-held-core | TP27 |
| TP27 | `COMMS_3V3` | yellow loop (Keystone 5194TR, surface mount) | 46.7, 121.8 | 01comms-ldo | TP31 |
| TP28 | `BAT_SOURCE_PG` | 1.0 mm pad | 15.0, 129.8 | 01-power | TP41 |
| TP29 | `FLIGHT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 18.2, 128.1 | 01flight-ldo | TP25 |
| TP30 | `COMMS_LDO_PG` | 1.0 mm pad | 47.6, 128.1 | 10-test-points | TP26 |
| TP31 | `GND` | black loop (Keystone 5011) | 2.3, 137.6 | 10-test-points | TP47 |
| TP32 | `BAT_BLOCK_GATE` | 1.0 mm pad | 8.0, 135.2 | 01-power | TP43 |
| TP33 | `VBAT_BURRITO_INPUT` | yellow loop (Keystone 5194TR, surface mount) | 25.1, 133.3 | 01-power | TP42 |
| TP34 | `BAT_SOURCE_FAULT_N` | 1.0 mm pad | 20.8, 143.4 | 10-test-points | TP45 |
| TP35 | `BAT_SHDN_N` | 1.0 mm pad | 27.3, 140.4 | 10-test-points | TP44 |
