# Burrito test points

**3 December 2026, tentative** (D-1Dec.12). Burrito has 33 test points, numbered TP1–TP33
fore to aft on the 3 December island-by-island placement (60 × 126.95 mm): rows of 6 mm, left
to right, by the courtyard's centre. Renumbered after two GND loops went and some test points
moved so their number fits beside them (D-3Dec.6). It is redone once the board is routed. The
silkscreen shows only the TP number.
The back silkscreen's table is from the 80 × 160 board and is redrawn with the back silk.

- **Black loop:** GND only, at the board edges. It's for a scope ground clip.
- **Yellow loop:** each regulator or switch output, the timing strobe and GNSS PPS.
  It's where a probe stays clipped on. Surface mount since D-22Nov.24 (Keystone 5194TR;
  it was the orange through-hole 5003).
- **1.0 mm pad:** nets you only touch with a probe.

No test point goes on a fire net or a line that drives a fire switch (B-02). The scaled
ADC nodes show each channel's state instead.

Positions are board-local in mm: x across from the left edge and y aft from the
forward edge, seen from the top, at the courtyard's centre. The GND loops are TP12 and
TP22 (D-3Dec.6); TP12 is not on an edge.

Earlier numbers: the "Was" column gives each test point's number in commit de08e1a; that
commit's table maps those to the 2 December numbers, and git history has the 22 November
table of 47 points before that.

| TP | Net | Size | x, y (mm) | Sheet | Was (de08e1a) |
| --- | --- | --- | --- | --- | --- |
| TP1 | `TP_STROBE_PAD` | yellow loop (Keystone 5194TR, surface mount) | 3.7, 12.8 | 02a-flight-support | TP2 |
| TP2 | `TP_PA12` | 1.0 mm pad | 47.7, 16.1 | 02a-flight-support | TP5 |
| TP3 | `TP_PA11` | 1.0 mm pad | 49.1, 17.9 | 02a-flight-support | TP3 |
| TP4 | `TP_PA9` | 1.0 mm pad | 49.5, 21.3 | 02a-flight-support | TP4 |
| TP5 | `RESET_MEMORY` | 1.0 mm pad | 2.3, 26.7 | 02a-flight-support | TP6 |
| TP6 | `ADC_PYRO2_CONTINUITY` | 1.0 mm pad | 49.5, 28.2 | 10-test-points | TP7 |
| TP7 | `ADC_PYRO1_CONTINUITY` | 1.0 mm pad | 51.1, 24.8 | 10-test-points | TP8 |
| TP8 | `FLIGHT_BOOT0` | 1.0 mm pad | 36.7, 42.0 | 02flight-reset-debug | TP10 |
| TP9 | `SUPERVISOR_WDI` | 1.0 mm pad | 44.1, 43.7 | 10-test-points | TP12 |
| TP10 | `ADC_PYRO3_CONTINUITY` | 1.0 mm pad | 52.7, 42.0 | 10-test-points | TP11 |
| TP11 | `COMMS_BOOT0` | 1.0 mm pad | 35.0, 53.2 | 02comms-reset-debug | TP13 |
| TP12 | `GND` | black loop (Keystone 5011) | 42.3, 50.4 | 02comms-reset-debug | TP14 |
| TP13 | `USB_VBUS` | yellow loop (Keystone 5194TR, surface mount) | 50.1, 53.0 | 10-test-points | TP15 |
| TP14 | `GNSS_PPS` | yellow loop (Keystone 5194TR, surface mount) | 37.6, 58.8 | 10-test-points | TP16 |
| TP15 | `EXT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 45.1, 71.4 | 10-test-points | TP17 |
| TP16 | `CAN_3V3` | yellow loop (Keystone 5194TR, surface mount) | 28.5, 85.2 | 05-can | TP18 |
| TP17 | `BRANCH_FAULT_N` | 1.0 mm pad | 5.8, 93.6 | 10-test-points | TP28 |
| TP18 | `4V_PRE` | yellow loop (Keystone 5194TR, surface mount) | 12.2, 95.4 | 01c-preregulator | TP25 |
| TP19 | `VBAT_PROTECTED` | yellow loop (Keystone 5194TR, surface mount) | 26.9, 92.3 | 01-power | TP19 |
| TP20 | `FLIGHT_LDO_PG` | 1.0 mm pad | 37.0, 95.0 | 10-test-points | TP20 |
| TP21 | `FLIGHT_3V3` | yellow loop (Keystone 5194TR, surface mount) | 36.3, 98.7 | 01flight-ldo | TP22 |
| TP22 | `GND` | black loop (Keystone 5011) | 54.6, 97.4 | 10-test-points | TP23 |
| TP23 | `COMMS_3V3` | yellow loop (Keystone 5194TR, surface mount) | 4.7, 106.8 | 01comms-ldo | TP21 |
| TP24 | `BUCK_PG` | 1.0 mm pad | 11.7, 102.5 | 01c-preregulator | TP30 |
| TP25 | `COMMS_LDO_PG` | 1.0 mm pad | 12.8, 107.6 | 10-test-points | TP24 |
| TP26 | `RECOVERY_ARM_SENSE` | 1.0 mm pad | 22.5, 106.9 | 10-test-points | TP32 |
| TP27 | `CORE_HELD_4V` | yellow loop (Keystone 5194TR, surface mount) | 31.2, 102.9 | 01d-held-core | TP26 |
| TP28 | `FC_POWER_HOLD` | 1.0 mm pad | 52.6, 103.3 | 10-test-points | TP27 |
| TP29 | `VBAT_BURRITO_INPUT` | yellow loop (Keystone 5194TR, surface mount) | 11.3, 113.1 | 01-power | TP29 |
| TP30 | `BAT_BLOCK_GATE` | 1.0 mm pad | 27.0, 112.4 | 01-power | TP31 |
| TP31 | `BAT_SHDN_N` | 1.0 mm pad | 22.8, 116.5 | 10-test-points | TP35 |
| TP32 | `BAT_SOURCE_FAULT_N` | 1.0 mm pad | 33.1, 118.7 | 10-test-points | TP33 |
| TP33 | `BAT_SOURCE_PG` | 1.0 mm pad | 23.9, 124.3 | 01-power | TP34 |
