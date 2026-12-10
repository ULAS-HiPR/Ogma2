# Burrito Rev A: changes before the order

9 December 2026. Fable read the four review reports and the second check and proposed what to change; Seán is happy to
rip up and re-route by hand where it's needed. This brief is Opus's check of Fable's list, with the moves worked out on
a KiCad 9 copy of the board. Seán approved it on 10 Dec (D-10Dec.1). Reviews:
[docs/reviews/2026-12-09-burrito-revA](../reviews/2026-12-09-burrito-revA/README.md).

## Done, 10 December

Seán asked Opus to go ahead while he was away, so the copper went in as text edits to the KiCad 10 board
(`tools/pcb/revA_reroute.py`, one step per change, each asserting the copper it expects), checked step by step on a
KiCad 9 copy: refilled, DRC with no new item and nothing unconnected, `bridge_scan.py` 0 broken and 4 accepted.

| Item | Planned | Done |
| --- | --- | --- |
| Values, D1, D4 | as below | as below |
| C1 | R69n2 turned 180° | As planned. `OUTPUTn_HIGH` reaches R69n2's top pad by a 0.18 mm track up the 0.6 mm gap beside the TPS1H100's exposed pad (fire copper inside its courtyard keeps 0.2 mm). `TEST_MID` runs round R69n1 on F.Cu on channels 1 and 3; on channel 2 (where `OUTPUT2_HIGH` runs 1 mm wide just below) it drops through vias in the two pads to In3. A diagonal between the four pads breaks the 0.5 mm fire rule, and B.Cu fire tracks under channels 1 and 3 leave no room for vias there. |
| C2 | R8007 turned 180° | R8007 moved 0.3 mm east instead: its armed pad is 0.955 mm from `FLIGHT_3V3`. Turning it would have put the divider's midpoint track within the armed pad's 0.5 mm. |
| C6605 | ≥0.25 mm east | 0.25 mm east; J6601's "+1-3 -4-6" silk label 0.25 mm east to clear its mask. |
| A1 shunt feed | 0.6 mm at x ≈ 133.6, two vias each end | 0.6 mm on In2 at x 133.45, the most that fits between BAT_SHDN_N's via and the 4V_PRE and BAT_OV_DIV vias; one GND stitching via moved. No second via fits at either end (R1002, R1406 and the In2 `ENERGY_TAP` run crowd them). |
| Q101 → U101 | widen the link, three vias | The link wasn't the weak point: the B.Cu `ENERGY_TAP` pour already joins both vias. U101's input sat on its own F.Cu island, split from Q101's drain by BAT_BLOCK_GATE's branch to Q102. That branch now runs on In2, and the F.Cu pour joins U101's input to Q101's drain directly. |
| Single vias | double them | Seven second vias: both ends of the pyro feed, both 4V_PRE hops, the three VBAT_PROTECTED hops. |
| SET0 | to J2301 pin 6 with a pull-down | As planned, schematic and board: R2312 10 kΩ left of U2302, In3 under U2302 to a via beside J2301 pin 6. TP8's label moved beside its pad. |

JLC now places 402 parts in 129 lines; the BOM and CPL in `output/fab-2026-12-08/jlc` are regenerated.

## Still to do

1. Seán, KiCad 10, after pulling: open the board and refill (B). The stored pours predate these edits, so an
   export without a refill would put pour copper over the new tracks. Run DRC. Run Update PCB from Schematic: it
   should change nothing. Run the bridge scan in the scripting console:
   `exec(open('/Users/sean/Critical/HiPR/ogma2/ogma2/hardware/burrito/tools/pcb/bridge_scan.py').read())`, ending
   `0 broken, 4 accepted`. Save and push.
2. Seán: the export (the fish block), then JLC, checking every part's pad 1 against
   [pin1-check.csv](../reviews/2026-12-09-burrito-revA/pin1-check.csv).
3. Make the flight debug cable: on the 10-pin side, pin 1 to pin 6 through 1 kΩ.

## Values (no copper)

| Ref | Now | New | LCSC (stock 9 Dec) | What it changes | Source |
| --- | --- | --- | --- | --- | --- |
| R1401 | 26.7 kΩ 0.1% (C728587) | 30 kΩ 0.1% | C723585 RT0603BRD0730KL (365k) | U1401's OVLO trips at 4.72–4.90 V and re-enables below 4.30–4.47 V. Now the re-enable point, 3.95–4.10 V, overlaps the buck's 3.95–4.05 V, so one over-voltage trip can leave the flight core off until a power cycle (A3). Downstream parts still have margin: U1701 takes 6.5 V, C1403 10 V, C1705 16 V. | Thresholds 1.183–1.223 V rising and 1.076–1.116 V falling, as lens A read them in TI SNOSDC0A; restart only below the falling threshold, SNOSDC0A §7.3.3 (read 9 Dec) |
| R1406 | 10 kΩ (C25804) | 0 Ω | C21189 (basic) | Nothing reads `CORE_IMON`; in an overload the pin passes its 1.8 V maximum (A5). | SNOSDC0A pin table, IMON: "Connect to ground if not used." Fast-trip has its own fixed threshold, so grounding IMON changes no protection. |
| R502 | 210 kΩ 1% (C2933168) | 113 kΩ 1% | C2933131 FRC0603F1133TS (284k) | The CAN limiter's trip goes from 110–151 mA to 207–270 mA (TI's equations), so one bus held in a fault (≈130 mA from its TCAN3413) no longer latches off both buses (A6). Fable's other reason, that tolerances alone could trip it, doesn't hold: dominant bits last microseconds and the -1 part latches only after 3–11 ms over the limit. | TI SLVS841G, I_OS(min) = 25230 / R^1.016, I_OS(max) = 22980 / R^0.94 (read 9 Dec); TCAN3413 currents as lens A read SLLSFS8A |
| C1402 | 47 nF (C880605) | 10 nF 50 V X7R 0402 | C15195 (basic) | Meets TI's ≤10 nF on dVdT without the 100 Ω series resistor (A4). `CORE_HELD_4V` rises in ≈20 ms instead of ≈94 ms; inrush into C1403 and C1705 (≈1.05 mF) is ≈0.21 A, against a 3 A buck. | Slew from lens A's reading of SNOSDC0A |

R7004 (the external port's limiter, also 210 kΩ) stays.

## Copper: the plan, 9 December

The rule behind C1, C2 and C6605: no single solder bridge may put a supply onto an igniter's high side, the pack or the
armed rail onto a logic rail, or join two channels' high sides. `bridge_scan.py` checks it at 0.8 mm pad to pad. On
the board as it stands it reports five broken pairs, below. Four more are accepted, each with a check on arrival
(listed in the script).

### C1: the 3.9 kΩ test resistors, all three channels

Now: R69n1's `FLIGHT_3V3` pad sits 0.60 mm from R69n2's `OUTPUTn_HIGH` pad, so one bridge puts 3.3 V on the igniter
past the arm switch and the high side.

- Rotate R6912, R6922 and R6932 by 180° in place. Their `OUTPUTn_HIGH` pad moves to the top row, beside R69n1's
  `TEST_MID`, and their `TEST_MID` pad to the bottom row, beside `FLIGHT_3V3`. A bridge in either row then shorts one
  3.9 kΩ leg: at most 0.85 mA into the igniter.
- `OUTPUTn_HIGH` now has to reach R69n2's top pad from the TPS1H100's output pins (it runs along the bottom row today).
- `TEST_MID` joins R69n2's lower pad to R69n1's upper pad on a 45° diagonal between the four pads. A 0.15 mm track
  there clears each pad corner by about 0.41 mm.
- After the rotation, `OUTPUTn_HIGH` sits 0.85 mm (diagonally) from R6n10's armed-rail pad. That bridge bypasses only
  the high side, needs the arm closed, and reads as a short on arrival with the links not fitted.

Lay the three channels out the same way.

### C2: R8007

Now: R8007's `RECOVERY_ARMED_VBAT` pad sits 0.655 mm from R6931's `FLIGHT_3V3`: armed, a bridge puts the pack on the
flight MCU's rail. Rotate R8007 by 180°. `FLIGHT_3V3` then faces `PYRO_RAIL_MID`, the divider's midpoint (≈0.23 mA
through 22.1 kΩ, harmless). The armed via-in-pad moves to the right-hand pad; `PYRO_RAIL_MID` to R8008 leaves from
the left-hand one. The armed pad then sits 0.625 mm from R8008's `PYRO_RAIL_MID` (shorts one divider leg) and 0.885 mm
from R8009's GND.

### New: C6605 against C6603

`OUTPUT3_HIGH` (C6605.1) sits 0.595 mm from `OUTPUT2_HIGH` (C6603.1). Move C6605 at least 0.25 mm right. Rotating it
doesn't help (0.669 mm diagonally). Moving C6603 left brings `OUTPUT2_HIGH` within 0.6 mm of J6601 pin 6
(`OUTPUT3_LOW`), so move C6605.

### A1: the shunt feed, and single vias on the feeds

`VBAT_SHUNT_IN` carries all logic power from U101 to R7101 on 0.3 mm track with one 0.3 mm via at each end. Opus's
check found it can't burn: the buck is its only load, about 1.8 A at most. Fable's point stands, though: the logic
power depends on two single vias, so double them.

- On In2.Cu, move the 9.1 mm segment from x = 133.355 to about x = 133.6 and widen the run to 0.6 mm. The KiCad 9
  trial at 0.6 mm hits only two things: the GND stitching via at (134.15, 162.28) and the `BAT_SHDN_N` via at
  (134.20, 164.40). Move both about 0.4 mm right. Go to 0.8–1.0 mm (the `LOGIC_FEED` class) if your moves make room.
  At 0.8 and 1.0 mm it also hits `BAT_SHDN_N`'s In2 track and `ENERGY_TAP`.
- Widen the F.Cu ends (0.3 mm now) to at least 0.6 mm.
- Put a second via beside each end: (133.91, 166.32) and (131.16, 154.47).

Add a second via, or more, at each of these single-via hops. They are lens A's list; each carries a whole branch's
current:

| Net | Via | What it carries |
| --- | --- | --- |
| `ENERGY_TAP` | (129.05, 168.32) and (127.35, 168.32), joined by 1.7 mm of 0.3 mm on B.Cu | Q101's drain to U101's IN: all logic current, up to U101's 6 A limit. Widen the link to ≥1.0 mm and use three vias at each end if they fit. |
| `ENERGY_TAP` | (125.75, 168.52) and (158.10, 150.87) | The pyro feed's 2 mm In2 run to F6101, ≈2 A per channel |
| `4V_PRE` | (125.57, 150.15) and (130.92, 159.75) | The buck's output to U1401: the flight core |
| `VBAT_PROTECTED` | (128.12, 145.55), (123.62, 146.65), (122.32, 152.45) | R7101 to the buck's VIN |

### The watchdog: SET0 to the flight debug connector

The TPS3430 can't be disabled with SET0 tied to ground (B-1), so the flight MCU can't be programmed or halted at a
breakpoint while U2302 is fitted. TI SBVS366 (read 9 Dec): SET0 = 1 with SET1 = 0 disables it; the SET pins may change
while the part runs (not both within 500 µs); enabling or disabling takes effect at once; WDO stays high while
disabled; VIH is 0.8 V and VIL 0.25 V.

Schematic (`02flight-reset-debug.kicad_sch`):

- U2302 pin 3 (SET0) comes off GND onto a new net `WATCHDOG_SET0`.
- New R2312, 10 kΩ 0402 to GND (C25744, as R2310).
- `WATCHDOG_SET0` goes to J2301 pin 6, the flight Tag-Connect pin that is unused today (comms uses its pin 6 for SWO;
  flight's PB3 is `TE_SDA`).

Layout:

- Cut the 0.25 mm F.Cu stub that runs from pad 3 to the exposed pad under the part.
- R2312 fits in the free patch left of U2302, x 137.5–140.7, y 89.3–90.9 (between R2310 and TP8; there is a GND via
  at (138.22, 90.76)).
- Run to J2301 pin 6 at (152.4, 91.3) on an inner layer.

For debugging, use a flight cable whose 10-pin end links pin 1 (VTref) to pin 6 through 1 kΩ. With it plugged in, SET0
sits at about 3.0 V and the watchdog is off; unplugged, R2312 holds SET0 low and it is on. In flight nothing is
plugged in, so it can't be left off by mistake, as a clip on a test pad could. The 1 kΩ means the same cable on comms'
J4201, where pin 6 is a driven SWO, sources only 3.3 mA. The pin mapping (TC2030 pin 6 to the 10-pin header's pin 6)
is Tag-Connect's standard one; check it on the cable itself.

Fable: check what your probe does on that pin first. A debugger with a pull-up on SWO disables the watchdog with any
cable; harmless, but test the watchdog with the probe unplugged.

The simpler fallback is a test pad on `WATCHDOG_SET0`, clipped to 3.3 V. Its drawback is that a clip left on disables
the watchdog in flight.

## Checks on arrival, added

- Meter `OUTPUTn_HIGH` to `RECOVERY_ARMED_VBAT`: open, while the links are not fitted.
- Meter `RECOVERY_ARMED_VBAT` and each `PYROn_ENERGY` to GND: no short. A short there opens F6101 at arming (on
  `PYROn_ENERGY`, once its link is fitted) and loses all three channels.
- Meter TP19 (`VBAT_PROTECTED`) to TP18 (`4V_PRE`): no short.
- Q101 in diode mode: conducts one way only.
- J6601: no short between any two pins.

## Not changed, and why

- C4, R6x14 (`CL`) 0.65 mm from R6x04 (gate): either orientation of R6x14 makes a bridge there fail to fire, not fire.
  The inert fire into ≈0.5 Ω on every channel of every board finds it.
- D201's `FLIGHT_3V3` pad sits 0.90–0.975 mm from U6304's output pins, above the 0.8 mm rule.
- The buck's input and output caps (C1304, C1305, C1306, R7101) sit 0.55–0.64 mm apart. A bridge there puts the pack on
  4V_PRE, where U1401's OVLO cuts the core off. That is accepted in the scan and metered on arrival.
