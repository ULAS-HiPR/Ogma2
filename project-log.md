# Project Log

Append-only; oldest to newest. Add a dated correction instead of rewriting an
earlier checkpoint. Spelling and broken links may be corrected in place.

[`current-system.md`](current-system.md) is the canonical architecture snapshot.
This log preserves how it changes. If a newer entry changes that snapshot, sync
the accepted change into `current-system.md` before schematic capture.

## 2026-08-28 — Ogma/Foinse power split simplified

### Context

During the Belfast trip, the Ogma 2 discussion returned to the rule of one
workhorse flight computer and one separate power board. The team tested whether
Foinse 2 needed its own MCU, duplicated logic-power conversion, source ORing, or
general-purpose inputs. The aim was to remove another firmware target and every
power stage without a named job.

These are architecture decisions and working directions. No Ogma 2 schematic or
PCB exists yet, and none of the proposed power paths has been electrically
qualified.

### Direct observations

- The existing [`current-system.md`](current-system.md) still describes a Foinse
  MCU as open and has Foinse generate protected logic power. The newer discussion
  narrows both points.
- The saved 19:50, 20:02, and 20:14 stream notes describe Foinse as a directly
  attached, non-load-bearing Ogma mezzanine board with no MCU.
- The stream notes are not speaker-labelled. They attribute the monorepo proposal
  specifically to Anav and record Seán's agreement; the other points are retained
  as team discussion rather than assigned to one speaker.
- Earlier that afternoon, Seán explicitly recorded: “Need one workhorse board and
  then a power board. Mezzanine connector.”

### Explicit statements and proposals

- Ogma 2 must work alone from its own battery input.
- In a larger vehicle, Foinse 2 should be the only board directly connected to
  the vehicle batteries and should pass `VBAT` to Ogma over the board pair.
- Ogma should contain the single `VBAT -> preregulator -> 3.3 V LDO` logic-power
  chain. The intermediate preregulator target remains approximately 3.8 V.
- In the integrated configuration, Ogma should return its regulated 3.3 V rail
  over the mezzanine for Foinse's low-power monitoring devices.
- Foinse should have no MCU. The proposal is a set of bounded I2C monitoring or
  control devices plus the required analogue and power circuitry.
- Ogma's pyro and servo power should come from `VBAT` without another buck or
  boost stage on Ogma. This does not remove channel switching, protection,
  continuity measurement, current limits, or the need to qualify the selected
  loads.
- Vehicle-specific actuator power remains on Foinse. The discussion used a
  roughly 20 V solenoid rail, bulk capacitance, flyback components, inductors,
  and drivers as an example, not a frozen electrical requirement.
- The 12 V barrel-jack idea and a duplicate `7.4 V -> 3.8 V -> 3.3 V` chain on
  Foinse were rejected as unnecessary complexity.
- Ogma and propulsion firmware should live in one monorepo. The saved notes
  attribute this proposal to Anav and record Seán's agreement. The purpose is to
  make changes to the shared CAN contract atomic across both targets.

### Interpretation

- Foinse becomes a vehicle-specific energy and power-interface board, not a
  third computer. Ogma remains the common flight-compute board in both standalone
  and integrated configurations.
- Returning 3.3 V from Ogma removes a second logic regulator, but it also makes
  Foinse's low-power instrumentation part of Ogma's logic-rail load and fault
  budget. Every I2C branch still needs defined power-up behaviour, loading, and
  isolation from a clamped bus or failed peripheral.
- Supplying pyros and servos from `VBAT` deletes an unneeded conversion stage. It
  does not justify an unprotected raw-battery plane or erase the separate
  energetic and actuator safety analysis.
- A monorepo removes cross-repository version skew. It does not merge the two
  firmware targets or their authority boundaries.
- Placing solenoid drivers on a dumb Foinse board is compatible with the existing
  architecture only if the propulsion controller retains local command,
  redlines, safe-state enforcement, abort authority, and loss-of-link behaviour.
  The discussion did not settle that physical/control boundary.

### Decisions

- Baseline Foinse 2 has no MCU.
- Baseline physical pairing is a non-load-bearing Ogma/Foinse mezzanine;
  standoffs and fasteners carry mechanical load.
- Ogma owns the only 3.3 V logic-generation chain used by the pair.
- Standalone Ogma accepts its battery directly. Integrated Foinse passes `VBAT`
  to Ogma; Ogma returns regulated 3.3 V for bounded Foinse instrumentation.
- Ogma's two servo channels and three pyro channels use the defined `VBAT`
  domain without a dedicated buck/boost stage on Ogma.
- No 12 V barrel jack and no duplicated Ogma logic regulator on Foinse.
- Ogma and propulsion firmware will use one monorepo with one versioned CAN
  contract.

### Not decided

- Power ORing is not resolved. A simple BAT54C selector was considered and then
  retracted because the integrated path must also deliver `VBAT` to Ogma's pyro
  and servo domains. “No ORing” is not yet a safe schematic decision.
- The exact source-selection, USB coexistence, hot-plug, reverse-current, and
  backfeed circuit remains open.
- The roughly 20 V solenoid example is not a selected rail voltage.
- The physical owner of liquid-engine driver circuitry and the high-rate
  propulsion-data path remain open.

### Consequences

- Two provisional statements in `current-system.md` now need synchronization:
  Foinse-side logic generation and the possibility of a Foinse MCU.
- The Ogma/Foinse interface now needs one complete two-board power tree rather
  than two independently regulated logic systems.
- The mezzanine must carry `VBAT`, returned 3.3 V, ground, I2C, and any defined
  status/control signals with measured current and fault margins. High-current
  actuator paths may still require separate locking connectors.
- Foinse no longer needs a firmware image, boot process, or release target. Its
  devices, register configuration, power-up defaults, and fault responses still
  require a checked interface specification and HIL tests.
- The monorepo should hold one machine-readable CAN contract or generated shared
  definitions. Hand-maintained duplicate protocol files would preserve the
  failure mode the monorepo is meant to remove.

### Unknowns

- Permitted battery chemistry, voltage range, current, brownout margin, and
  connector for standalone and integrated modes.
- Source priority and safe behaviour for every combination of USB, standalone
  battery, and Foinse-supplied `VBAT`.
- Whether `VBAT` and the returned 3.3 V can use the mezzanine at the required
  current and transient margin, or need separate locking connections.
- Foinse I2C device list, addresses, power-up defaults, interrupt lines, branch
  isolation, and behaviour if a device clamps the bus.
- Pyro and servo peak-current paths, protection, return routing, noise coupling,
  and the loads that define qualification.
- Whether solenoid conversion and drivers belong on Foinse, the propulsion
  controller, or a separately bounded power stage.
- How a dumb Foinse preserves propulsion-controller local authority and a safe
  de-energised state under loss of Ogma, CAN, I2C, or either power domain.
- Required high-rate propulsion output, medium, data rate, and relationship to
  the bounded control/status CAN link.
- Exact mezzanine family, pinout, current rating, stack height, wipe, retention,
  vibration qualification, test access, and serviceability.

### Next checkpoint

Draw one page containing the standalone Ogma, integrated Ogma/Foinse, and
Ogma/Foinse/propulsion power trees. Label every source, conversion, protection
element, connector pin group, current domain, controller, safe state, and data
link. Resolve the solenoid-driver authority boundary on that page. Then sync the
accepted result into `current-system.md` before selecting regulator, connector,
or driver parts.

### Evidence

- [`current-system.md`](current-system.md)
- 2026-08-28 16:30 attributed Seán note in Connective Tissue record
  `rec_443820df07f258acba2a8de9d2a64741ed54ca70bd735e13a6bae186f547e07d`
- 2026-08-28 19:50 stream note:
  `rec_344f5d45ca7942c19ac9dd3aad91e3b7d45dbc55bac5a763d08fd397bb6b44dc`
- 2026-08-28 20:02 stream note:
  `rec_c95f38a847a33ecebbe398bf2fc963661f95ef5401eacc7fa597ce03e7ef65cd`
- 2026-08-28 20:14 stream note:
  `rec_206fee31be7370f41f5d7876d8f2297129a0ea7342b17aa689a846d31c724c63`

## 2026-08-29 — Simplicity, serviceability, and the operator contract

### Context

The last five days of Ogma 2 discussion, the local CATS Vega and Fluctus
photographs, the saved CATS Configurator screens, the earlier Ogma/Fluctus/CATS
UI comparison, and the 29 August field integration were reviewed together.
Seán sharpened the governing principle using Colin's phrase: “the genius is in
the simplicity.” Ogma 2 should contain the complete essential flight computer;
Ogma 3 should mainly correct what real use exposes.

This is an architecture and operating-model checkpoint. No Ogma 2 schematic or
PCB exists. “Space-shot capable” is a target whose mission and environmental
requirements remain undefined.

### Direct observations

- The local CATS Vega photographs show readable functional regions and
  USB-C/debug access. One photographed revision uses large edge lever
  connectors.
- The local Fluctus photographs show two closely spaced boards joined by long
  pin headers. The inner faces are hidden. Inspection or rework requires
  separating the pair. Its battery and pyro field connections use small screw
  terminals.
- The photographs establish geometry and access. They do not measure noise,
  vibration performance, connector resistance, or EMC.
- On 29 August, one Fluctus powered its indicators but did not complete startup,
  light its front display, or enumerate over USB. The battery input measured
  about 8.3 V. Pyro wiring was removed; the battery screws were tug-checked;
  known-good cables and two laptops were tried; the board was cleaned; and the
  suspected screw terminal was bypassed. It did not recover and was swapped.
- The failed unit had been close to a black-powder charge and may have received
  soot. Terminal, stack, contamination, firmware, connector, and board damage
  remained possible. No root cause was established.
- Later that day, Seán recorded the first full CATS Vega/Fluctus integration.
  Anav owned the Fluctus workflow. The replacement hardware and pop tests
  worked.
- The CATS screenshots expose board/app/firmware identity and connection state;
  show event/action sequences; read, export, and compare profiles; make unsaved
  state visible; run a read-only preflight sequence check; and separate normal
  and hardware-test modes.
- One configuration capture reports 0.24 V in its information panel; a later
  preflight capture reports `READY`. The captures do not establish the supply
  context, measurement validity, or whether voltage was part of that check.
- In the 14 July comparison, Seán said the succession goal directly: a future
  team member should be able to plug the flight computer in and have it work.
  The useful CATS ideas were safety fallbacks and legible operating state; the
  Fluctus configuration experience was rejected as operationally poor.
- On 29 August, Seán explicitly set Ogma 2 as the intended space-shot platform,
  preferred factory PCBA, and described Ogma 1 as the project that exposed what
  the team did not know.

### Interpretation

- Simplicity includes interfaces, tools, and service operations. One deleted
  header, connector, VM, configuration path, or hidden PCB face can matter more
  than deleting one small IC.
- A single board removes inter-board joins and makes ownership legible. It does
  not guarantee low noise; return paths, RF, clocks, pyro and servo currents,
  conducted transients, and EMC still require layout review and measurement.
- The Fluctus fault is evidence that opaque hardware and ambiguous indications
  increase diagnosis time. It is not evidence that its screw terminal, stack,
  or soot caused the fault.
- Presentation is insufficient evidence. A large `READY` result must trace to
  current valid checks; unavailable, stale, and unmeasured states remain
  explicit. General `PYRO ON -> DELAY -> PYRO OFF` editing is too permissive for
  Ogma's energetic authority.
- “It just works” can be tested: supported laptop, one ordinary USB-C cable,
  exact identity and configuration readback, typed mission editing, output-safe
  simulation, explicit GO/NO-GO evidence, write/readback comparison, automatic
  telemetry capture, and log extraction without a VM or network.
- Operator delegation worked during the final integration. The design should
  preserve that: one person can own a bounded workflow whose state and result
  are visible to the rest of the team.

### Decisions

- Ogma 2 remains one double-sided flight-computer PCB with no plug-on
  daughterboard or component-obscuring stack.
- The 28 August vertically stacked Ogma/Foinse mezzanine direction is
  superseded. Foinse remains separate and MCU-less, but both boards must be
  visible, independently removable, and probeable. Side-by-side, accessible
  edge, and short locking-harness arrangements remain candidates.
- Exposed pin-header stacking is excluded from the flight interconnect.
- Miniature PCB screw terminals are excluded from battery, arm, pyro, and other
  flight-critical field wiring. Exact connector families remain open pending
  real-wire, current, retention, vibration, contamination, and workflow tests.
- Factory PCBA is the baseline for Ogma 2 assemblies. In-house work is reserved
  for rework, recovery, test coupons, and fixtures.
- Normal configuration, verification, testing, telemetry, and log access use
  USB-C and a maintained Ogma tool on supported macOS and Windows hosts. No VM,
  internet connection, proprietary service adapter, or custom loose lead is
  part of routine field operation.
- The configuration surface is a small typed mission profile. General-purpose
  action scripting is excluded. Pyro firing is a finite one-shot firmware
  action with fixed guards, not an operator-assembled ON/delay/OFF sequence.
- Fixed soldered storage with USB-C extraction is the working baseline.
  Removable storage returns only if measured volume, endurance, retention, or
  extraction requirements force it.
- PMOD and the onboard LCD are removed from the baseline. Neither has a named
  first-mission job that survives the deletion test.
- Ogma 2 is the intended complete platform for the named missions through the
  space-shot target. This does not add speculative hardware: the mission
  envelope must justify every capability before schematic capture.

### Consequences

- Fewer connectors and hidden faces become explicit system requirements rather
  than layout preferences.
- The Ogma/Foinse power tree must be redrawn without assuming a vertical
  mezzanine. Each current and signal path needs a physical connector and return
  path in the avionics-bay CAD.
- Connector selection moves earlier. Pyro, battery, arm, servo, Foinse, CAN,
  antenna, USB-C, and debug access must be reviewed with actual wires and tools.
- Factory assembly shifts effort into DFM, substitution control, incoming
  inspection, first-power checks, serialisation, and fixtures.
- The host tool and firmware contract are part of flight-computer acceptance.
  A board that flies but cannot be configured, verified, diagnosed, or handed
  over simply has not met the product goal.
- CATS remains a reference for legibility, preflight, readback, and profile
  comparison. Its exact connectors, actions, checks, and UI are not copied
  without Ogma-specific requirements and fault analysis.

### Unknowns

- Exact space-shot trajectory, staging, thermal, pressure, vibration, shock,
  RF, logging, recovery, and reliability envelope.
- Root cause of the failed Fluctus unit.
- Final battery, arm, pyro, servo, Ogma/Foinse, and vehicle-CAN connector
  families.
- Side-by-side, accessible edge, or short-harness Ogma/Foinse arrangement.
- Conducted/radiated susceptibility and emissions limits and the tests needed to
  qualify the real avionics assembly.
- Supported host versions, installer/driver packaging, offline update/recovery
  path, and USB ownership between the two MCUs.
- Fixed-storage capacity, endurance, retention, and extraction-time budget.
- Exact minimum LED and buzzer code set.

### Next checkpoint

Draw the revised standalone Ogma, integrated Ogma/Foinse, and
Ogma/Foinse/propulsion power trees without a stacked mezzanine. In parallel,
place 1:1 board outlines, actual candidate wires/connectors, battery, antennas,
and service tools inside the controlled 3-inch envelope. The checkpoint passes
only if every board face and service connection is visible, reachable, retained,
and independently removable. Then freeze the connector shortlist and write the
one-page “plug in and it works” host acceptance script.

### Evidence

- [`current-system.md`](current-system.md)
- [CATS Vega and Fluctus hardware photographs](sources/inspiration/hardware-comparison/README.md)
- [CATS Configurator interaction references](sources/inspiration/cats-configurator/README.md)
- 14 July attributed Seán UI and succession-goal record:
  `rec_71b955b3852b9b61da05ecc03d624d705125a3a1b18c1bd65c3e87c976dada93`
- 29 August Fluctus field-fault and screw-terminal-bypass records:
  `rec_9b6120c76ca276eeaa9ab5aeeab95c5b0d44ecb8963065d593b04d3fcce70603`
  and `rec_a9adbe04a1dee23ce1829a1570bb39636775f7f93c05f01f3e885c753af1248c`
- 29 August attributed Seán simplicity, space-shot, and PCBA record:
  `rec_6476129ca703e2e37ec71f4afdecb5ec708d121f4370a6d85c34feea2c876bdb`
- Seán's 29 August instruction rejecting miniature screw terminals and the
  Fluctus-style header sandwich and requiring the sharpened vision to be made
  durable here.

## 2026-08-29 — Bounded Kármán-line mission and hardening study

### Context

Seán narrowed “space-shot capable” to the actual target: one suborbital sortie
that reaches at least 100 km near apogee and returns through descent and
recovery. This is intentionally different from a spacecraft that must operate
in orbit for six months or years without repair.

The framing came from Seán's 28 August notes while watching Sir Peter Beck. The
notes compare reaching orbit with living there for twelve years and compare the
qualification duration of a single-use engine with a reusable one. “Valley of
death” appears in Seán's note. This record supports Seán's design framing; it is
not a verified verbatim Beck transcript.

Seán also identified live video as a wanted vehicle capability and raised
microSD reliability. The currently available cameras include RunCam Split 4 V3
units; a GoPro was considered as an alternative.

### Decisions

- The Ogma 2 space-shot target is one bounded flight: power up, launch, survive
  ascent and any staging, reach at least 100 km near apogee, descend, execute
  recovery, land, and preserve local evidence.
- Orbital insertion, months/years of autonomous operation, repeated
  radiation-belt exposure, long-term total-dose accumulation, orbital thermal
  cycling, autonomous on-orbit repair, and uninspected reuse are outside the
  baseline.
- Mission duration and phase are first-order requirements. Short transients,
  second-scale resets, minutes near vacuum, hours of pad/recovery operation,
  and years in orbit are not one reliability problem.
- Video remains a separately powered evidence payload. Its storage, RF, camera,
  and power faults cannot enter the Ogma flight-critical tree.
- The mission boundary was added to [`current-system.md`](current-system.md).

### Direct observations from primary sources

- The 1976 US Standard Atmosphere gives near-vacuum pressure at 100 km. Its gas
  temperature does not directly set the board temperature during a short
  transient flight.
- NASA radiation guidance separates cumulative total-ionising-dose and
  displacement-damage effects from prompt single-event effects. Event risk
  depends on trajectory, duration, particle environment, and device response.
- The STM32H573 provides flash ECC and optional ECC on SRAM2, the first 256 KB
  of SRAM3, and backup SRAM. SRAM1 and the remaining 64 KB of SRAM3 are not ECC.
  ST describes one-bit correction and two-bit detection at a 64-bit SRAM
  doubleword. A corrected read does not rewrite the bad cell automatically.
- The TMS570LS1227 provides dual lockstep Cortex-R4F execution, ECC memory,
  BIST, and error signalling, but requires a large LQFP144 package, an
  additional core rail, and a different toolchain. It is not radiation-qualified.
- The u-blox MAX-M10S operational limits are 80,000 m altitude, 500 m/s
  velocity, and 4 g. It cannot be specified as the full-trajectory 100 km
  receiver without contradicting its datasheet.
- Common board-mount barometers have minimum specified pressures many orders
  above the nominal pressure at 100 km. They remain lower-flight instruments.
- The RunCam Split 4 V3 records to microSD and exposes analog video. Live video
  requires a separate transmitter and ground link. GoPro HERO cameras also use
  microSD; changing camera does not remove removable-flash risk.
- Connector manufacturer ratings depend on the exact contact, wire, circuit
  count, temperature, and test configuration. Headline family ratings are not
  installed Ogma ratings.

### Engineering study

[`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
was created as a separate pre-schematic design study. It covers:

- mission duration and environment;
- radiation mechanisms and mission-integrated risk;
- MCU selection and the STM32H573/TMS570 comparison;
- SRAM/flash ECC, scrubbing, critical-state encoding, cache/control-flow gaps,
  logging integrity, watchdogs, reset evidence, and fault injection;
- flight, communications, sensor/storage, servo, and pyro power domains;
- input hot-plug, transient, brownout, current-limit, and latch-up containment;
- energetic-output hardware bounds and independent vehicle recovery;
- barometer, GNSS, high-g, inertial, and external altitude-proof roles;
- grounding, CAN/UART/USB protection, galvanic-isolation criteria, ESD, and EMC;
- connector families, crimp workmanship, RF retention, PCB layers, placement,
  coating, staking, and factory PCBA controls;
- separate RunCam/GoPro storage and live-video architecture;
- qualification, environmental, HIL, and fault-injection gates.

### Working recommendations, not decisions

- STM32H573 is the current flight-MCU candidate because it adds real ECC while
  preserving the STM32 development path. It still requires an exact
  pin/memory/DMA/timer/errata and injected-fault audit.
- TMS570LS1227 is the lockstep comparison if fault injection shows that the
  H573's single core leaves unacceptable coverage.
- Rad-hard MCU families remain outside the baseline unless a trajectory and
  device-cross-section calculation shows that system-level containment cannot
  meet the allocated risk.
- Communications/RF should move to a switchable, current-limited branch with
  independent reset and no back-power path.
- An external windowed supervisor should complement the MCU watchdogs.
- Flight-critical objects and stacks should be build-enforced into ECC SRAM;
  corrected SRAM should be read and rewritten by a bounded scrub.
- The vehicle should use a genuinely independent recovery controller rather
  than treating the second or a third on-board MCU as redundancy.
- The direct Ogma-to-Foinse 3.3 V return should be replaced by Foinse local
  regulation or a dedicated current-limited auxiliary branch.
- Micro-Fit-class locking crimp connectors are current-path candidates;
  Harwin Gecko-class parts are high-reliability signal candidates; JST GH is a
  low-current candidate only. Exact parts remain open.
- Four versus six PCB layers should be decided by placement and return-path
  evidence. One board and no hidden stack remain unchanged.
- The permanent 2×3 debug header should be reopened against a no-mass
  Tag-Connect-style footprint.

### Unknowns

- Exact trajectory, duration, acceleration, rotation, vibration, shock,
  thermal, pressure, RF, radiation, and recovery envelopes.
- Quantitative acceptable probability of inadvertent fire, lost recovery,
  lost primary log, and lost telemetry.
- Independent method and uncertainty for proving at least 100 km.
- Exact recovery and staging topology.
- Battery and Foinse power tree.
- Exact MCU, regulator, supervisor, sensors, storage, transceivers, connectors,
  harness, PCB stack-up, antenna, and video assembly.
- Device radiation cross-sections and the resulting mission event probability.
- Qualification and acceptance levels.

### Next checkpoint

Write the one-page trajectory, duration, environment, recovery, and reliability
envelope. In parallel, run a small STM32H573 ECC/watchdog/reset spike and build
the real-harness battery-input/communications-branch power mule. Those results
decide whether the current MCU and power recommendations can enter the
architecture before schematic capture.

### Evidence

- [`current-system.md`](current-system.md)
- [`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
- [`ogma-rev1-flight-closure.md`](sources/project/ogma-rev1/ogma-rev1-flight-closure.md)
- 28 August attributed Seán/Peter Beck viewing notes:
  `rec_443820df07f258acba2a8de9d2a64741ed54ca70bd735e13a6bae186f547e07d`
- Seán's 29 August mission-timescale and video clarification.
- Primary manufacturer, NASA, ESA, ECSS, and US Standard Atmosphere sources
  linked at the claims they support in the hardening report.

## 2026-09-02 — Avionics-bay service and contamination boundary

### Context

Seán requested a review of the previous five days of Stream material before
continuing the Ogma section-by-section design review. Most of the 1 September
work concerned the liquid-test-stand controller, GSE, and DAQ. It was kept out
of Ogma except where an already accepted interface principle applied.

The Ogma-specific material added one missing system boundary: the flight
computer cannot be designed independently of how a tested avionics assembly is
closed, serviced, connected to e-matches, vented, and protected from energetic
residue. Seán reviewed the proposed document scope and authorised these changes.

### Direct observations and evidence

- A voice memo recorded on 1 September and transcribed on 2 September contains
  one speaker saying, “Anav was saying” that pop tests should not require the
  whole avionics bay to be disassembled. The proposal was to connect permanent
  internal pyro wiring to service connections in the bay wall, attach
  replaceable e-matches outside, keep soot out of the closed bay, test the
  assembly in advance, and then stop disturbing it.
- The same memo discusses removable side access for programming and battery
  charging and prefers it to loose USB extension wiring. It explicitly
  describes the immediate terminal retrofit as a Multistage measure and says a
  future Ogma bay should receive a better purpose-designed solution.
- The voice transcription uses anonymous speaker labels. Recognition and
  diarisation may contain errors. Attribution to Anav is indirect through the
  speaker's words rather than provider identity metadata.
- An explicitly attributed Anav/Seán conversation on 31 August raised
  conformal coating, high-g sensing, GNSS valid through the real trajectory,
  battery and MCU thermal behaviour, extensive error checking, and measured
  software timing. Anav did not see a present need for FreeRTOS. BPS.space was
  suggested as a possible external review contact.
- “Conformal coating could have saved Fluctus” was Anav's hypothesis. No
  Fluctus root cause has been established. Acrylic and parylene material saved
  nearby was model-authored guidance, not a component or process decision.
- In an explicitly attributed 1 September exchange about ownership of payload
  structures and avionics bays, Seán stated: “This must be a part of
  electronics.”
- A saved model launch-process debrief proposed one manifest, an early complete
  rehearsal, and a configuration freeze. Seán's direct follow-up recalled the
  Anav/Ashen pyro test matrix marked “Test v2,” “Seal everything!” and
  “Pins = Flight.” The saved model analysis is not treated as raw launch
  evidence; the attributed follow-up is treated as Seán's recollection.
- The live Ogma documents already covered high-g measurement, full-envelope
  GNSS limits, low-pressure thermal testing, ECC and state protection,
  execution monitoring, selective post-test coating, locking harnesses, and
  the complete avionics bay as the qualification article. They did not define
  the closed-bay service workflow or clean/dirty interface.

### Interpretation

- The important idea is not a screw terminal. It is a system state: integrate,
  inspect, test, close, and stop disturbing the flight assembly.
- E-match leads are consumable and repeatedly handled. Ogma, Foinse, batteries,
  internal harnesses, and mounts are qualified flight hardware. Their service
  boundaries should reflect that difference.
- “Sealed” cannot silently mean hermetic. Near 100 km, an unvented sea-level
  cavity approaches a one-atmosphere pressure differential. Unless qualified
  as a pressure vessel, the bay needs controlled pressure equalisation that
  does not use the dirty energetic opening as the barometer reference.
- A removable maintenance panel and externally available routine interfaces are
  different things. E-match replacement, normal USB work, and charging should
  not open the electronics volume. Raw debug, rework, board removal, or internal
  harness changes may use the maintenance panel, but they invalidate the
  flight-ready state.
- Electronics ownership means ownership of functional layout, electrical
  integration, service procedure, and acceptance evidence. Structures still
  reviews and accepts primary load paths, pressure loads, retention, and any
  airframe cut-out.

### Decisions

- Electronics owns the functional integration of the Ogma avionics bay.
- The complete avionics assembly must have a recorded closed flight-ready
  state. Opening it or disturbing an internal item triggers the defined
  inspection and regression path.
- Replaceable e-matches connect outside the protected electronics volume.
  Ogma connects through a retained internal harness and mechanically supported
  bay-wall interface. Continuity and firing-current evidence cover the whole
  installed path.
- Routine identity/configuration readback, log extraction, and the defined
  Foinse charging operation must be possible without opening or moving the
  flight assembly.
- Raw SWD, invasive probing, rework, and internal changes are maintenance
  operations rather than ordinary closed-bay service.
- The bay needs a deliberate pressure-equalisation path unless later designed
  and qualified as a pressure vessel. The barometer port and contamination path
  are separate design subjects.
- Miniature PCB screw terminals remain excluded. The voice memo's screw
  terminal/WAGO examples do not select an Ogma connector.
- LTS common-board, GSE, DAQ, Linux-host, valve-control, and E-stop decisions do
  not enter the Ogma architecture. The existing rule remains: safety-critical
  decisions stay local; CAN carries bounded coordination and summaries.

### Working directions, not decisions

- A retained removable side or service panel is the current maintenance-access
  direction. Geometry, fasteners, sealing, structural role, RF effect, and
  vent relationship remain open.
- Selective conformal coating and staking remain candidates only after
  manufacture, cleaning, inspection, bring-up, rework, and development tests.
  Acrylic is a development candidate; no chemistry or process has been chosen.
- BPS.space remains a possible benchmarking or external-review contact.
  No outreach is recorded or authorised by this checkpoint.
- The current cyclic executive remains the software baseline. Measured deadline
  evidence, not preference, decides whether an RTOS returns.

### Consequences

- Board connectors cannot be selected in isolation. The board connector,
  internal harness, bay-wall interface, external lead, e-match, strain relief,
  contamination cover, and operator procedure form one qualified current path.
- Avionics-bay CAD must include routine service operations, clean/dirty
  boundaries, pressure paths, insertion/removal paths, witness marks, and
  actual hands, tools, wires, and connector envelopes.
- Qualification gains closed-bay e-match replacement, short/miswire/partial-
  mate/pull tests, external contamination exposure, pressure cycling,
  service-panel cycling, and a closure/reopening record.
- Software qualification gains target-hardware deadline and execution-time
  tests under simultaneous worst-case traffic, storage, ECC, timeout, and
  output conditions.
- [`current-system.md`](current-system.md) now records the accepted boundary.
  [`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
  now carries its engineering and qualification consequences.

### Unknowns

- Exact external e-match connector or terminal family, pinout, cover, wire,
  feedthrough construction, and mounting.
- Exact service-panel geometry and whether it carries structural load.
- Bay volume, vent area, pressure history, contamination barrier, and separate
  barometer-port geometry.
- Exact external USB-C and Foinse charging implementation.
- Closure authority, checklist, witness method, and exact regression depth after
  each class of disturbance.
- Coating chemistry, masking, thickness, supplier, rework process, and
  qualification article.
- Whether BPS.space or another external reviewer will be contacted.
- Independent recovery architecture, which remains the unresolved subject of
  Ogma design review Section 2.

### Next checkpoint

Resume Ogma design review Section 2 and decide the independent recovery
architecture. Then review the avionics-bay boundary directly: make a 1:1
service mock-up with the actual candidate boards, battery, e-match leads,
feedthroughs, USB-C, charging lead, vent path, removable panel, hands, and tools.
The mock-up passes only when every routine operation occurs without disturbing
the closed flight assembly.

### Evidence

- [`current-system.md`](current-system.md)
- [`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
- 31 August attributed Anav/Seán space-shot and coating discussion:
  `rec_75acf8afac76014b1eadade505eb0de9dec1ec3c9cc25e8ee824cbb31b154ae4`
- 1 September attributed Seán avionics-bay ownership statement:
  `rec_9a8411aad8ba4018258da2e2aaa77bf172014f20561de31095004834a2906cdc`
- 1 September voice memo, transcribed 2 September:
  `rec_b94e2f6e4e8e8225a37a366d267af763114dea3afbd970cddb1eed1f4bad5d26`
- 1 September saved model debrief and attributed Seán pyro-matrix recollection:
  `rec_282f3ba5050e5b35a0fd9db774b446a937fc09b46364eacc8e0e093919d4d110`
- Seán's 2 September authorisation of the proposed three-document update, with
  connector, coating, panel geometry, and independent recovery left open.

## 2026-09-03 — Proper flight connectors and detachable raw-wire adapters

### Context

Seán clarified the connector discussion after the avionics-bay boundary was
recorded. The earlier wording still allowed screw, WAGO, or another terminal to
be read as a possible Kármán e-match interface. That is not the intended
architecture.

There are two different jobs:

1. Ogma and its flight harness need compact, keyed, retained, protected
   connectors.
2. Development and some earlier vehicle work may need repeated connection of
   bare servo or e-match leads.

The second job does not justify putting a raw-wire terminal on Ogma or carrying
one into the space-shot configuration.

### Explicit statements and acceptance

- Anav likes screw terminals because they are small.
- Seán dislikes them because they are fiddly, permit shorts, and leave the
  electrical connection exposed.
- Seán considers WAGO-style terminals better for temporary bare-wire work but
  generally too large.
- Seán stated that such terminals are temporary connections for later servo and
  pyro work and will not be used for the space-shot launch.
- Seán stated that Ogma will use proper battery and CAN connectors from the
  start.
- The model proposed extending that rule to pyro and servo: proper locking
  connectors on Ogma from Rev A, detachable WAGO/raw-wire adapters for
  development, and connectorised servo or charge assemblies for Kármán flight.
- Seán answered, “fantastic. write all of this shit down. thank you so much. and
  also the strong candidates.” This checkpoint treats the complete proposed
  lifecycle as accepted and the named families as candidates, not selected
  parts.

### Decisions

- Ogma Rev A uses proper shrouded, polarised, positive-lock connectors for
  battery, CAN, pyro, and servo.
- No bare-wire screw, spring, push-button, or lever terminal is mounted on
  Ogma.
- Screw terminals are rejected. Their board-area saving does not compensate for
  tool use, exposed conductors, loose-strand/short risk, poor insertion
  visibility, or operator difficulty at energetic interfaces.
- When bare servo or e-match leads are useful during development, pop tests, or
  an earlier vehicle, a detachable harness or breakout converts the proper Ogma
  connector to a tool-free terminal.
- The raw-wire adapter is replaceable, visibly non-flight hardware, and absent
  from the Kármán manifest and physical configuration.
- The Kármán connection is:

  ```text
  Ogma locking connector -> qualified retained harness -> keyed connectorised servo or charge assembly
  ```

- A bare-lead e-match is terminated into its controlled replaceable charge
  assembly away from the vehicle, then inspected and tested before installation.
  Exact termination workmanship remains open.
- Battery, CAN, pyro, servo, and charge-module connectors may use different
  families or mechanical keys. Nothing may cross-mate with battery or the wrong
  energetic channel.

### Strong candidates

#### Battery and higher-current paths

- **Molex Nano-Fit:** strongest small candidate. The family uses 2.50 mm pitch,
  26–20 AWG wire, positive locking, isolated contacts, optional TPA/CPA, and
  mechanical/colour keying. Molex states up to 8 A at family level; the real
  Ogma value depends on the exact contact, loaded circuits, wire, PCB copper,
  temperature, and duty.
- **Molex Micro-Fit 3.0:** slightly larger established comparison. Positive
  latch, polarised housing, isolated contacts, TPA/secondary-lock options, and
  an 8.5 A family-level maximum. Exact parts and derating remain open.

These are the primary battery, Ogma/Foinse, pyro-power, and high-current servo
candidates. Neither is selected.

#### CAN and compact low-current harnesses

- **Molex Micro-Lock Plus 2.0:** strongest compact CAN candidate. Positive
  latch, board-retention solder tabs, 22–26 AWG support, and a stated maximum up
  to 4.7 A depending on configuration.
- **JST GH:** smallest current comparison. Secure lock, 1.25 mm pitch, 1 A with
  AWG 26, and AWG 30–26 wire. Its wire size and installed harness retention may
  be too delicate for the final vehicle.
- **Harwin Gecko:** Kármán high-reliability comparison. 1.25 mm pitch, locking
  options, published shock/vibration performance, 2 A per contact with all
  contacts loaded, and available cable assemblies. Cost, tooling, procurement,
  and assembly burden may make it excessive outside the highest-consequence
  links.

#### Pyro and servo flight connectors

- **Nano-Fit or Micro-Fit 3.0:** primary candidates where measured pulse/stall
  current and wire size require a power connector.
- **Micro-Lock Plus 2.0:** candidate where the measured servo or pyro path stays
  inside its exact contact, wire, temperature, and pulse limits.
- A standard friction-fit RC servo plug is not accepted as the Ogma board
  interface. It may remain beyond a retained development adapter or be replaced
  on the controlled flight assembly.

#### Temporary bare-wire adapters

- **WAGO MCS MICRO 2712:** strongest compact tool-free candidate. Pluggable
  lever connection, 2.54 mm pitch, 28–20 AWG, optional locking, gold contacts,
  and inverse coding. WAGO positions it for low-current/low-voltage use. It
  requires pyro pulse testing and remains adapter-only.
- **WAGO 2601:** larger-wire alternative. Fixed 3.5 mm-pitch lever PCB terminal
  accepting 26–16 AWG. It belongs on a detachable breakout board, not Ogma.

### Interpretation

- The useful modularity is in the harness, not on the flight PCB. Ogma keeps one
  stable qualified connector surface while cheap adapters absorb changing
  servos, e-matches, wire sizes, and test procedures.
- A small screw terminal optimises PCB area while making the human operation
  worse. The detachable adapter permits a physically larger, clearer terminal
  without consuming flight-board area or entering the flight failure tree.
- The connectorised charge module preserves Anav's underlying goal: e-matches
  can be replaced without opening or disturbing the avionics bay. It removes the
  exposed field terminal from the Kármán implementation.
- “Proper connector” is still a requirement category, not a part number.
  Manufacturer headline current and shock/vibration claims do not qualify the
  installed Ogma harness.

### Consequences

- The schematic reserves proper connector footprints for battery, CAN, pyro,
  and servo; it does not reserve space for screw or WAGO terminals.
- Development hardware includes one or more separately controlled adapter
  drawings/BOMs. An adapter cannot silently become flight hardware.
- The flight manifest and visual inspection include an explicit check that no
  raw-wire adapter is installed.
- Pyro qualification covers board connector, internal harness, external
  connector, pre-terminated charge assembly, e-match, and physical retention as
  one path.
- CAD and service testing use the real connector bodies, latches, wire bend
  radii, strain relief, hands, and tools rather than nominal pitch alone.

### Unknowns

- Exact family and part number for battery, Ogma/Foinse, CAN, each pyro channel,
  servo, arm, and charge-module interfaces.
- Actual battery, pyro pulse, servo stall, and combined connector current.
- Exact wire gauges, insulation diameters, contact plating, contact count,
  keying, TPA/CPA, strain relief, and backshells.
- Whether Micro-Lock Plus 2.0 is mechanically preferable to JST GH for CAN after
  real-harness vibration.
- Whether Gecko's extra reliability is justified by the Kármán fault allocation.
- Whether MCS MICRO 2712 can carry any intended pyro-development pulse without
  unacceptable resistance, heating, damage, or state ambiguity.
- Exact off-vehicle process for turning a bare-lead e-match into a controlled
  connectorised charge assembly.

### Next checkpoint

Buy or request samples rather than selecting from drawings. Build one small
comparison fixture using the intended wires and test:

1. gloved mating and clear latch/lever-state inspection;
2. deliberate wrong-interface and wrong-channel attempts;
3. crimp/termination inspection and wire pull;
4. four-wire contact/path resistance before and after repeated mating;
5. battery continuous current, servo stall, and instrumented pyro pulse;
6. harness-supported vibration and shock disturbance;
7. contamination, partial-mate, open, short, and conductor-pull faults;
8. 1:1 bay access, bend radius, strain relief, and removal;
9. manifest check that rejects the temporary adapter from the Kármán article.

The result freezes connector families. Until then, the shortlist remains open.

### Evidence

- [`current-system.md`](current-system.md)
- [`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
- Seán's 3 September connector clarification and authorisation in the current
  conversation.
- Molex [Nano-Fit](https://www.molex.com/en-us/products/connectors/wire-to-board-connectors/nano-fit-connectors)
- Molex [Micro-Fit 3.0](https://www.content.molex.com/dxdam/literature/987650-5984.pdf)
- Molex [Micro-Lock Plus](https://www.molex.com/en-us/products/connectors/wire-to-board-connectors/micro-lock-plus-connectors)
- [JST GH](https://www.jst-mfg.com/product/pdf/eng/eGH.pdf)
- [Harwin Gecko](https://www.harwin.com/hri-range/gecko)
- WAGO [MCS MICRO 2712](https://www.wago.com/us/pluggable-pcb-connectors/mcs-micro-2712)
- WAGO [2601](https://www.wago.com/global/products/electrical-interconnections/discover-pcb-connection/pcb-terminal-blocks-with-levers-2601-series)

## 2026-09-03 — Ogma 2 separated into its own collaboration repository

### Context

Seán asked for the same boundary used by the LTS workspace: one small active
Git repository for current design decisions and planning, surrounded by a local
archive for raw, duplicate, generated, and superseded material. He then made the
repository boundary explicit: Ogma 2 must be a new project and repository; the
original Ogma repository remains the Rev 1 project.

### Observed

- `ULAS-HiPR/Ogma` already exists as a private repository for the first Ogma
  project. No remote change was made to it during this restructure.
- The pre-split Ogma 2 directory contained three current Markdown documents,
  four CATS Vega/Fluctus hardware photographs, eleven CATS Configurator
  screenshots, and two `.DS_Store` files.
- All three documents are active. The photographs and Configurator screens are
  cited by current architecture decisions about serviceability, connector scale,
  identity/readback, preflight, event visibility, and test mode.
- Several Configurator screens are alternate or collapsed views of the same
  state. The full capture is useful provenance but not required in every clone.

### Decisions

- The new private `ULAS-HiPR/Ogma2` repository is the canonical Ogma 2
  collaboration repository.
- `current-system.md` and `project-log.md` remain at repository root.
- The Kármán hardening study lives under `docs/`.
- The owned Ogma/Foinse/propulsion authority, power, and CAN boundary lives
  under `interfaces/`; downstream projects may carry explicit snapshots.
- Four unique hardware photographs and seven non-redundant Configurator screens
  are kept under `sources/` with descriptive filenames, scope limits,
  provenance notes, and SHA-256 hashes.
- The complete original four-photo and eleven-screen capture, original
  filenames, macOS metadata, and future bulky/superseded material remain in the
  local sibling `archive/` outside Git.
- Ogma Rev 1 evidence remains in the original Ogma workspace and repositories.
  It may be cited; it is not moved or merged into Ogma 2.

### Consequences

- A clean clone now contains the current architecture, deep design study,
  chronology, controlled cross-system boundary, and the visual evidence needed
  to review them.
- Raw model runs, duplicate captures, temporary output, personal material, and
  stale working files do not enter collaborator review by default.
- Future Ogma 2 hardware, firmware, host tooling, fixtures, tests, requirements,
  and qualification evidence have one repository boundary instead of reviving
  the Rev 1 multi-repository split.
- The reference images remain internal. Repository privacy does not resolve
  their unknown reuse rights.

### Unknowns

- The new repository's software, hardware, and documentation licences. The Ogma
  Rev 1 GPL-2.0 file was deliberately not copied into the separate Ogma 2
  project without an explicit licensing decision.
- Creator, source URL, and publication rights for the hardware photographs and
  CATS Configurator screenshots.

### Next checkpoint

Review the initial repository pull request. Then add the first mission-envelope
artifact and begin implementation only after its decision-critical ranges and
fault allocations are accepted.

### Evidence

- [`README.md`](README.md)
- [`current-system.md`](current-system.md)
- [`docs/karman-line-mission-hardening-report.md`](docs/karman-line-mission-hardening-report.md)
- [`sources/README.md`](sources/README.md)
- [`interfaces/ogma-foinse-propulsion-boundary.md`](interfaces/ogma-foinse-propulsion-boundary.md)
- Local sibling `archive/README.md`
- Seán's 3 September instruction to mirror the LTS active-repository/archive
  split while keeping Ogma 2 separate from the first Ogma repository.

## 2026-09-03 — Workhorse role and provisional platform envelope accepted

### Context

The hardening report initially treated the missing final trajectory and
environment as blockers to part selection. Seán corrected that framing. Ogma 2
must be a workhorse flight computer for the team's competition launches. Exact
vehicle values will not exist until each rocket is mature enough for simulation
and instrumented testing; Rev A needs provisional values now.

### Observed evidence

- The public 2025 EuRoC rules define 3 km and 9 km solid, hybrid, and liquid
  categories and permit multistage vehicles.
- The public 2024 EuRoC Design, Test & Evaluation Guide warns that a vehicle may
  remain on the rail for several hours.
- No current Ogma 2 vehicle simulation or measured environment exists. The
  numerical values below are engineering budgets, not observed vehicle loads.

### Decisions

- Ogma 2 is HiPR's default workhorse flight computer for ordinary competition
  and development launches across solid, hybrid, liquid, single-stage, and
  multistage vehicles.
- A new rocket should normally change the typed mission profile, harness,
  Foinse configuration, external assemblies, and qualification evidence rather
  than force a new Ogma PCB.
- The bounded flight to at least 100 km remains the short-duration extreme case.
  Orbital lifetime remains out of scope.
- The following values are locked as the provisional Rev A platform envelope:

| Dimension | Provisional value |
| --- | --- |
| Normal mission set | 3–9 km competition flights; solid, hybrid, liquid; single-stage or multistage |
| Extreme mission | One short-duration flight to at least 100 km followed by recovery |
| Powered operation | 8 hours through bench/pad wait and flight |
| Recovery reserve | A further 4 hours of reduced-duty beacon and log protection |
| Full-rate flight record | At least 30 minutes |
| Supported service period | 5 years |
| Reuse | 25 inspected flight cycles; acceptance test after every flight |
| Powered electronics temperature | −20 to +70 °C |
| Component temperature grade | Prefer at least −40 to +85 °C |
| Ambient-pressure survival | Sea-level pressure down to approximately 0.01 Pa; sensor validity separate |
| Acceleration measurement | Separate ±200 g channel |
| Board structural design case | 50 g quasi-static |
| Angular-rate measurement | At least ±2000°/s with saturation handling |
| Shock screening | 200 g short-duration provisional target; waveform open |
| Vibration | Exploratory sine/random testing, replaced later by measured vehicle spectra |
| Moisture | Closed-bay rain and splash survival; no exposed-wet-PCB requirement |

### Interpretation

- “Provisional” means accepted for present design use and explicitly replaceable
  by better evidence. It does not mean optional or undefined.
- Exact mission values block final qualification, mission thresholds, and
  release—not initial architecture, component comparison, or schematic work.
- The workhorse role does not reverse the deletion rule or justify generic
  expansion. Every interface still needs a named function and fault boundary.
- The 100 km case should select short-duration pressure, thermal, sensing, upset,
  and evidence controls. It must not import orbital-lifetime architecture.

### Consequences

- MCU, sensor, storage, power, connector, and mechanical comparisons can proceed
  against one stated envelope.
- Battery budgeting must support eight powered hours plus four hours of reduced
  recovery duty.
- Logging design must distinguish long low-rate ground operation from at least
  thirty minutes of full-rate flight evidence.
- Part selection targets industrial temperature margin, while board-level test
  covers the narrower accepted powered range.
- Reuse requires cycle records, post-flight inspection, acceptance testing, and
  retirement criteria; it is not uninspected indefinite reuse.
- The first mature vehicle creates a mission-overlay artifact. Simulation and
  measured environments replace affected provisional values before release.

### Unknowns

- First vehicle and date for the first mission-specific overlay.
- Actual vibration power spectral density and shock waveform.
- Quantitative reliability targets and vehicle-level hazard allocation.
- Exact low-rate/full-rate log schedule needed to meet the energy and storage
  budgets.

### Next checkpoint

Use the provisional envelope in the MCU and sensor resource matrix. Record which
candidate passes each value, where it depends on an external sensor or power
domain, and which later mission evidence could overturn the choice.

### Evidence

- [`current-system.md`](current-system.md)
- [`Kármán-line mission hardening report`](docs/karman-line-mission-hardening-report.md)
- [2025 EuRoC Competition Rules](https://euroc.pt/wp-content/uploads/2025/03/PTS_EDU_EuRoC_ST_001905_CR_v01-1.pdf)
- [2024 EuRoC Design, Test & Evaluation Guide](https://euroc.pt/wp-content/uploads/2024/04/PTS_EDU_EuRoC_ST_000455_DTEG_v05.pdf)
- Seán's 3 September acceptance of the proposed workhorse role and provisional
  values.

## 2026-09-05 — Reconcile LTS implementation without changing flight requirements

**Context:** Seán authorised document updates after the LTS engineering review.
The Ogma description still placed separate propulsion, GSE and DAQ controllers
on the stand, whereas LTS decisions of 3–4 September now use one unified stand
PCB/primary MCU and no longer require that PCB to fly.

**Correction:** Updated only the test-stand relationship in
[`current-system.md`](current-system.md) and the
[owned interface](interfaces/ogma-foinse-propulsion-boundary.md). CAN A retains
the two-node production Ogma/propulsion boundary; separate unbridged CAN B serves
GSE. Both LTS partitions stop on a shared primary-MCU reset. Linux remains
outside the required local measurement/decision/action path.

**Scope retained:** Ogma flight architecture, Foinse power authority, the
self-governing vehicle propulsion peer, and full-rate local flight-recording
requirements are unchanged. LTS incident-only local recording is a stand
decision, not permission to remove flight evidence. Later flight hardware
requires its own qualification and cannot depend on the stand PC.

**Still proposed/open:** The LTS end-to-end expiring operator-permission scheme,
its timeout and integration with real Ogma need joint review. No such timeout
was adopted for autonomous flight. Exact LTS incident reset/power-loss coverage
is also unproven.

**Next checkpoint:** Review the two interface snapshots together when the CAN
contracts and flight/stand test modes are implemented. No firmware, circuit,
physical test, component choice, commit, push or external message resulted from
this documentation correction.

## 2026-09-05 — Reliability review made executable; source corrections recorded

### Context and authority

Seán requested a deeper independent review, then authorised writing the
findings into project documentation in an executable form. This authorises the
review, work breakdown and evidence templates. It does not accept every new
circuit, exact part, reset policy, recovery allocation or release-gate proposal.

Seán also reconfirmed that Foinse has no microcontroller after Anav asked
whether that boundary had been understood. The power review concerns analogue
and dedicated-function device dependencies. It adds no Foinse MCU or firmware.
No private correspondence was imported into the repository.

### Observed evidence

- The repository has architecture, studies and curated predecessor evidence;
  no Ogma 2 hardware or firmware test result was established by this work.
- The Rev 1 closure records the unexplained aloft reset, subsequent
  recalibration, missing voltage evidence, and valid recovered flash records.
  It does not qualify Ogma's own energetic recovery path.
- ST AN5342 Rev 8 and H5 RAM configuration material describe 32-bit SRAM ECC
  words and reserved SRAM3 check storage. The earlier 64-bit wording came from
  a conflicting statement in ST UM3150 Rev 2, not a measured Ogma result.
- UM3150 limits its documented H5 ECC diagnostic injection method to RAM3.
  The earlier plan for the same injection in every protected bank was not
  supported by that source.
- The study coupled watchdog feeding to logger progress while requiring
  continued flight under a storage fault. It needed an explicit degraded-mode
  policy rather than contradictory unconditional requirements.
- An LTS reconciliation appeared in current-system, the owned interface and
  this log during the work. Its changes were preserved; this review does not
  reverse the unified stand-controller or stand-recording decisions.

### Documentation changes

- Added the indexed reliability review covering fault allocation, reset/time
  semantics, retention/ECC interaction, MCU-less Foinse startup, protection
  coordination, power budgets, sensor validity, physical actuation evidence,
  storage/configuration, installed-bay behaviour and bounded radiation claims.
- Added EX-01–EX-10 with dependencies, required roles, planned outputs,
  controlled bench procedures, measurable closure criteria, numerical inputs
  still needed, and a decision register. All tasks remain not started and
  personnel unassigned.
- Added a reusable verification record for exact configuration, instruments,
  stimulus, limits, raw evidence, failures, interpretation and disposition.
- Corrected the active study's SRAM geometry, unavailable-memory assumption,
  bank-specific ECC test coverage and unsafe blanket retention initialisation
  wording. Marked the watchdog/degraded-logger correction as proposed policy.
- Clarified that communications failure must preserve essential local flight
  functions; losing GNSS aiding need not leave numerical estimates unchanged.
- Corrected the independent-recovery status leak: mission-specific need and
  coverage remain open. No commercial backup was selected or mandated here.
- Indexed the new work from README, docs index and current-system. Flagged the
  mixed prototype/qualification evidence list and proposed separate G0–G3 gates
  without waiving existing flight evidence.

### Interpretation and unresolved decisions

The basic single-board/two-MCU architecture remains coherent. Its main open
reliability work is closing power containment, supported reset/restart classes,
and the available sensing through the unaided flight interval. The accepted
provisional workhorse envelope is unchanged and supports present bench work.

Exact MCU/package, Foinse auxiliary supply topology, memory/time retention,
degraded flight policy, output fault allocation, independent recovery and gate
adoption remain explicit decisions. Tests in the plan are unperformed. No
radiation susceptibility, numerical reliability probability, environmental
qualification or flight readiness is claimed.

### Next checkpoint

Review EX-01's communications-loss, logger-failure, warm-reset and total-power-
loss rows with their actual surviving capabilities. Draw EX-02's MCU-less
Foinse source dependency and EX-03's retention classes. Use those to run the
first externally instrumented, current-limited power interruption and restart
on an identified development assembly with inert outputs.

### Evidence

- [Reliability design review](docs/reliability-design-review.md)
- [Reliability execution plan](docs/reliability-execution-plan.md)
- [Verification-record template](docs/templates/verification-record.md)
- [Corrected hardening study](docs/karman-line-mission-hardening-report.md)
- [Rev 1 flight closure](sources/project/ogma-rev1/ogma-rev1-flight-closure.md)
- Primary manufacturer links and exact source-conflict notes are retained in
  the review and corrected study.

### Documentation verification

- Checked nine changed/new Markdown files: 81 relative links and referenced
  heading anchors resolved; code fences were balanced.
- Verified that the pre-existing project log remains an unchanged prefix.
- Verified preservation of all added lines from the concurrent LTS changes in
  current-system, the owned interface and the log.
- `git diff --check` passed. Changes remain local on
  `docs/reliability-review-execution`; no commit, push or pull request was made
  by this review task. No hardware/firmware test was run.

## 2026-09-06 — Recommendation-first design-review procedure

### Context and decision

Seán asked the model to propose potential answers to each section's questions
using engineering judgment, then let the team guide the choices. He requested
a formal operating procedure in Ogma 2 and the saved text verbatim in chat for
his own Stream record.

The active collaboration procedure is recommendation-first: concrete default,
reason, cost, material alternative, uncertainty, validation and next action.
Review one coherent section at a time unless a batch is requested. Distinguish
what needs reading, an external wait or bounded model work; do not hand the
team a blank requirements questionnaire when a defensible proposal is possible.

### Changes and boundaries

- Added [the operating procedure](docs/design-review-operating-procedure.md),
  linked from AGENTS, README and the document index.
- Kept recommendations, accepted architecture and chronological evidence
  separate. No EX-01 fault response, independent-recovery policy, staging
  inhibit or release gate was accepted by documenting this working method.
- Included coordination of overlapping repository work and a single writer
  for shared staging/commit/push operations, following the prior coordination
  issue. No other task was messaged or assigned by this update.
- Preserved the pre-existing execution-plan edit. No hardware, firmware,
  architecture, test result, commit or push changed in this documentation task.
- The procedure is returned verbatim for Seán to capture if he chooses. No
  Stream or Connective Tissue write is performed.

### Next checkpoint

Continue the EX-01 conversation from the proposed answers already presented.
Resolve the consequential technical choices explicitly, then prepare the
bounded contracts and tests required by those choices.

## 2026-09-06 — EX-01 policy accepted

### Decision and authority

After reading EX-01, Seán explicitly agreed with all recommendations, had no
notes, and requested that the agreement be recorded before moving on. This
accepts the EX-01 policies already presented. It does not accept every proposal
in the broader reliability study or close unperformed engineering work.

### Accepted policies

- Unexplained communications, logger, flight-MCU reset or flight-power faults
  stop initial launch preparation. Required recording must work before launch.
- In flight, contain communications failure and continue local flight work;
  allow only bounded electrically safe communications-only recovery. Persistent
  failure leaves the branch disabled; telemetry loss does not justify a flight
  MCU reset.
- Contain bulk logger failure, end failed transactions within their bound and
  enter supervised degraded recording. Preserve minimal evidence where hardware
  allows it; do not reset the flight controller repeatedly to regain a log.
- Essential acquisition/validation, estimation and phase-policy progress earn
  watchdog feeding. A degraded logger/radio is not an unconditional in-flight
  reset trigger, nor an excuse to conceal a stalled core.
- Use a bounded validated in-flight restart without pad recalibration, a new
  launch datum, a GNSS-acquisition wait or a full-log scan. Complete power loss
  means primary unavailability; power return is not presumed a warm restart.
- Any in-flight flight-MCU reset inhibits further sustainer ignition for that
  flight. Recovery may resume only from a validated phase-specific path; reboot
  alone grants no actuation authority. The accepted cost is possible loss of
  the staging objective after a recoverable reset.
- Require appropriately independent recovery on initial flights with live Ogma
  recovery authority and on the Kármán mission. Later ordinary-flight changes
  require vehicle review, not an automatic successful-flight-count rule.
  Primary Ogma recovery still requires its own qualification.
- Adopt G0 inert bench, G1 engineering PCB, G2 installed qualification and G3
  unit/mission release. No existing flight obligation is waived.

### Documentation and evidence status

Created the [initial fault contract](interfaces/flight-fault-contract.md) with
FF-01–FF-04 and explicit remaining closure work. Updated current-system, the
execution plan/decision register, discovery links and current review position.
Added dated acceptance notices to the studies; previous log entries remain
unchanged. The operating procedure now points to EX-02.

EX-01 policy is accepted, but the package is not closed. Numerical detection,
interruption and restart limits, mission-specific independent coverage, exact
hardware/software, implementation owners, independent reviewers and tests
remain open. No commercial recovery device, Foinse supply topology, MCU, circuit
or firing threshold was selected. No physical test, flight release, purchase,
cross-project authority change, commit or push occurred.

### Next checkpoint

Present EX-02's recommended source dependencies, protected branches and source
handling for review. Its recommendations remain proposals. After acceptance,
produce the bounded power contract and first inert, externally instrumented
source-transition/branch-containment experiment definition. Exact component and
fixture limits must precede fault injection; final vehicle simulations need not
block initial characterisation.

## 2026-09-06 — EX-02 accepted; preregulator and low-noise LDO retained

### Decision and correction

Seán accepted the five EX-02 recommendations, then clarified that switching
preregulation followed by a low-noise LDO is wanted because it came from the
first external Ogma 1 review. That explicit correction supersedes the model's
direct-buck-first recommendation. No direct-buck implementation or hardware
change had occurred.

Accepted: autonomous MCU-less Foinse source/protection without Ogma software or
returned 3.3 V; retain the protected auxiliary return subject to device-level
feasibility; bound communications/RF, bulk storage and auxiliary-branch faults;
keep USB servicing free of actuator-power/backfeed/unintended-charge paths;
allocate bounded core hold-up and the existing 8 h + 4 h energy budget.
The preregulator/low-noise LDO cascade remains the logic baseline. Exact devices,
intermediate voltage, module versus IC and VIOC use remain open.

### Source evidence and its limits

Seán supplied the first reviewer's power/mechanical comments and a second
reviewer's packaging feedback. The first recommended compact switchers and
low-noise LDO post-regulation where noise matters, and warned about unsupported
TO-220s and heavy components. The second discussed assembly order, captive
metal spacers/nuts, harness restraint and realistic printed-material/load
assumptions. Seán's supplied reply clarified that the sled was a visual mock-up
without modelled flight loads. These are attributed reviews and replies, not
measurements or proof of implementation.

ADI's primary documentation confirms that LT3045-1 has VIOC whereas LT3045 does
not. LT3045-1's documented VIOC differential starts at 1 V, so the approximately
3.8 V to 3.3 V placeholder cannot be assumed to implement that configuration.
The cited TI SNVA935A body was not retrievable in this pass. No detailed claim
from it is presented as independently checked.

The [external-review note](docs/rev1-external-review-lessons.md) preserves source
roles, available links and unknown dates. XT30 with a cable tie remains
historical candidate advice; it does not replace the current connector rule.
The packaging questions feed EX-08 without making every comment architecture.

### Documentation and remaining engineering

Created the [initial power contract](interfaces/power-contract.md): three
functional source drawings, branch requirements, source-state table, numerical
budget framework, candidate constraints and first inert PWR-01 definition.
Updated current-system, the owned interface, execution status/decision register,
studies, indexes and the review procedure. Existing edits and prior log entries
remain intact. Foinse/propulsion ownership and LTS behaviour are unchanged; exact
Foinse device feasibility still needs its owner's review.

EX-02 defaults are accepted, but the work package is not closed. No real pack,
current, noise, hold-up, startup or fault result exists from this work. No part
purchase, physical test, firmware change, commit, push, Stream write or flight
release occurred.

### Next checkpoint

Continue with EX-03's proposed reset, retained-state and time semantics. In
engineering, fill the power contract with exact candidate-device limits and
mode currents, then define the rated inert fixture before applying faults.
Retain the preregulator/LDO chain while testing its implementation; bring back
contradictory evidence rather than silently deleting it.

## 2026-09-06 — EX-03 accepted; first host checkpoint replay

### Decision

Seán accepted all five EX-03 recommendations and requested the next section.
Accepted: distinguish reset/power-loss classes; use two alternating small
checkpoints in verified MCU retention independently of bulk logging; preserve
local mission time without depending on GNSS; make new-flight preparation and
clearing prior authority deliberate and disarmed; retain attempted action
separately from observed physical result. External FRAM is not the default.
Mechanism-specific replay/suppression policy remains open under EX-07.

The [reset contract](interfaces/reset-recovery-contract.md) records those
decisions and remaining implementation work. Current-system, the execution
plan/decision register, indexes, studies and review procedure now point to
EX-04. EX-01's staging inhibit and EX-02's preregulator/LDO direction remain
unchanged. No adjacent project's authority changed.

### Executed model and observed result

Added and ran the [non-actuating host checkpoint model](tests/reset_replay/README.md)
using Python 3 with no external dependencies or device access. All 12 test
methods passed. Coverage includes 420 interrupted-update cases across four
synthetic phase transitions and sequence wrap, 35 interrupted first-checkpoint
cases, 264 single-bit slot-corruption cases, identity/time validation,
reset-class gating and preservation of attempted versus observed action.

Removed slot invalidation temporarily in memory and reran the interruption
test: 12 expected failed subcases, no execution errors. This demonstrates that
the test detects early publication through a reused valid marker. The source
remains unmutated. Commands and model assumptions are in the test README.

### Limits and unresolved work

The model assumes ordered atomic byte writes and supplies power validity and
mission time as test inputs. Its encoding, generation arithmetic, synthetic
times and phase labels are fixture choices, not selected flight firmware.
It returns a data candidate and has no actuator API. It does not establish
actual RAM/ECC behaviour, clock survival, cache/DMA ordering, MCU startup,
estimator reconstruction, restart latency or physical deployment.

EX-03 is not closed. Actual bank/clock/supply, production schema, checkpoint
frequency, interruption/age/error limits, implementation owners and independent
review remain open. No firmware was flashed, physical test run, part purchased,
commit/push made, Stream record written or flight authorised. Existing edits
and previous log entries were preserved.

### Next checkpoint

Review EX-04's recommended MCU family/package, memory placement, timing margin
and provisioning approach. Its exact-part resource work must establish whether
the accepted reset and power contracts can be implemented. Port the model's
tested invariants onto actual firmware and hardware without presenting the
host result as proof of the port.

## 2026-09-06 — EX-04 accepted; initial MCU resource reservation

### Decision

Seán accepted all EX-04 recommendations. Start with STM32H563VIT6/LQFP100
as the first exact allocation candidate and compare H573 directly. Start flight
and communications in the same MCU family; a smaller communications device
needs a justified saving. Require simultaneous resource allocation, checked
critical-state/stack/checkpoint placement in verified ECC regions, an initial
30% scheduling and critical-memory reserve, workload/power-based clock choice,
and reversible development provisioning with exact configuration and errata
records. Production MCU selection remains open. Neither MCU is redundant.

### Work and evidence

Created [MCU resource and timing results](docs/mcu-resource-and-timing-results.md).
It compares exact candidates using ST DS14258 Rev 6 and DS14121 Rev 5,
distinguishes the H563VIT6 non-SMPS core-supply pinout from Q-suffix variants,
reserves digital resources for both roles, and records the protected-memory
budget and first ES0565 Rev 8 applicability items. The external
preregulator/low-noise-LDO decision remains unchanged.

The initial map proposes buses and GPIO reservations, not final circuits or
released physical pin numbers. A local consistency check found 40 distinct
flight port pins and 20 distinct communications port pins with no duplicates
within either table. Per-bank and combined memory-reserve arithmetic passed.
Checked 104 local Markdown link targets across eight updated documents; all
resolved. The existing 12 checkpoint-model test methods still pass.
Whitespace checks passed. The prior 73,118-byte log prefix was unchanged.

Manufacturer PDFs were readable through web extraction. Direct downloads and
the screenshot attempt failed; no visual symbol/footprint audit was performed.
There was no target build, fitted-part inspection or hardware measurement.

### Limits and next checkpoint

EX-04 is not closed. ADC and circuit-level output/control needs, DMA routing,
physical pin/symbol audit, full errata applicability, memory placement,
retention, clocks, power and timing remain open. Host checks establish only
table consistency, arithmetic and the previously scoped checkpoint semantics.
They do not establish whole-board fit, schedulability or flight reliability.

Current-system, active indexes, review status and the hardening study now
record EX-04 acceptance. H563-first supersedes the study's H573-leading ranking;
extra security hardware is not presumed to provide better flight reliability.
Previous log entries and unrelated edits were preserved. No commit, push,
purchase, physical test, Stream write or flight release occurred.

Continue the conversational review with EX-05: measurement validity, sampling
and unaided coast. Its rates and limits feed the MCU timing/resource work;
EX-07 supplies the remaining output-circuit allocation. Those recommendations
remain proposals until explicitly accepted.

## 2026-09-07 — Complete architecture accepted; first-PCBA block tests; library feasibility

### Explicit decisions

Seán read and accepted the complete 6 September architecture review, including
its qualifications and tradeoffs. He separately endorsed the connectors. All
rewritten EX-01–EX-10 recommended answers now form the implementation baseline;
there is no remaining sequential approval round merely because the older
checklist stops at EX-04. Explicitly deferred questions and unmeasured claims
remain deferred and unmeasured.

Seán changed the build sequence: no separate mini-PCBs/coupons before the first
full PCBA order. Functional-block tests move to that first assembled hardware.
Pre-order pin/footprint/rating, inhibit, schematic/layout, mechanical and
assembly checks remain. The first PCBA is an engineering test article, not a
qualified flight assembly. Tests are moved, not silently counted as passed.

Seán states he sent Anav the firmware handoff and Anav can start coding the
architecture. This records that statement, not independently observed delivery
or coding progress. Preserve the hardware interface and leave firmware
implementation to Anav and his chosen collaborator.

### Current authority and files

Added the [acceptance record](docs/architecture-acceptance-2026-09-07.md), including
exact major parts/connectors, source hashes, amended sequence and retained
qualifications. Updated current-system, reader indexes, affected fault/power/
reset/vehicle interfaces, execution status and the review procedure. Earlier
candidate discussions and test ideas remain explicitly labelled as preceding
material where superseded, rather than erased or presented as current choices.

The original seven-chapter review, full MCU CSVs and research remain unchanged
under local `../architecture-review-2026-09-06/`. This is a declared local
dependency; curate its implementation inputs before a self-contained repository
handoff. No private source-history dump was imported into the repository.

### Library feasibility: observed, not imported

Seán asked whether the Ultra Librarian-to-KiCad work can be handled for him.
Read-only audit found KiCad 9.0.6, 11 stock symbol/family matches against 40
unique MPNs in the partial core table, and six stock matches for nine distinct
PCB connector footprint requirements. The selected H563 symbol is the non-Q
100-pin variant. Native parsing confirmed its 100-pad footprint and the six
connector footprints. This is availability/parse evidence, not completed
datasheet or land-pattern validation.

The exact Samtec pair and Nano-Fit 1053111102 footprints are missing. Old Croí
contains reusable MS5607 assets and embedded ADXL375 data; reuse still needs
checking. Its old library tables contain another computer's absolute Windows
paths and must not be copied. Three stock Micro-Fit STEP references are absent.
The old-board parse emitted a wxApp assertion while returning the expected
objects; that limitation is retained in the audit.

The [library preparation note](docs/kicad-library-preparation.md) records exact
native identifiers, gaps, verification and portable project-local workflow.
No library files or global configuration were changed. The next bounded model
deliverable is checked project-local symbols, footprints and available models,
with exact MPNs and explicit per-part verification status.

No schematic/PCB routing, firmware implementation, hardware test, purchase,
commit, push, upload, external message, Stream write or flight release occurred.
Earlier log entries and unrelated working-tree changes were preserved.

Documentation checks: 101 local link targets resolved across 12 changed/new
documents (only this entry checked in the log). Whitespace checks passed.
The preceding 76,087-byte log prefix retained its exact SHA-256. No hardware
or firmware test was rerun for this documentation-only change.

## 2026-09-07 — Project-local KiCad library build, draft handoff

Seán's “GO” authorised the library implementation after the feasibility and
effort-level discussion. Architecture, exact selected parts, firmware ownership
and the first-full-PCBA test sequence remain unchanged.

Created `hardware/` with portable project-local symbol/footprint tables,
`Ogma2.kicad_sym`, `Ogma2.pretty`, available local models, source/verification
manifest, inventory, deterministic generators and structural/native checks.
Curated unchanged copies of the four accepted parts/connector/MCU CSV inputs;
did not import private context dumps. Stock assets retain KiCad licensing and
attribution. Public PDFs and temporary renders remain outside this repository.

Observed result: **46 selected PCB symbols, 44 assigned footprints, 27 parts
with resolved local models**, plus 11 off-board inventory entries. This is the
major-parts inventory, not a finished schematic BOM. Exact MPNs are retained;
no easier-to-import component was substituted.

Drawing-derived footprints include both Samtec halves, BMP390, SAM-M10Q,
E22-900M22S, two crystals, CSD17318Q2, LM73100 and TPS1H100B. The latter's
candidate stock mask opening differed from current TI PWP0014K; replaced it
with drawing-derived copper/mask/paste geometry. Samtec contact groups have six
tails each and opposite pin-1 orientations. The GNSS land pattern includes its
four-per-pad paste apertures. Radio host-land dimensions are explicitly a
design choice because the source gives module pads, not a host-land drawing.

**Unfinished:** TPSM63603RDHR stepped-corner/stencil geometry and the exact
Nano-Fit 1053111102 footprint are deliberately unassigned. TPSM source drawings
were obtained; transcription/audit remains work. Nano-Fit direct PDF/visual
retrieval repeatedly failed although source text was accessible. No retention
coordinates were invented. Stock-family dimensional/pin audits, stated custom
geometry qualifications, 3D coverage, support-part selection and manufacturing
checks remain open. [Review notes](hardware/libraries/review-notes.md) identify
the exact next work. This is a draft library, not fabrication approval.

Verification observed: KiCad 9.0.6 exported all 46 symbols and 44 footprints.
All 1,149 structural checks passed; both accepted 100-pin allocations match
the H563 non-Q package after GPIO/debug-name normalisation. No alternate-function
or firmware-timing validation is implied. Native KiCad loaded 44 footprints
and found no unexpected differently numbered front-copper overlaps. USB's
four common VBUS/GND pairs are explicit checked exceptions. Initial testing
emitted a wxApp assertion; framework initialisation and an allowed rerun gave
a clean native result. Native/structural tests do not replace schematic ERC,
board DRC, manufacturer drawing review or physical measurements.

No schematic/PCB routing, global KiCad configuration change, firmware work,
hardware test, purchase, commit, push, upload, external message or Stream write
occurred. Existing unrelated changes and all preceding log text were preserved.
The preceding 79,992-byte log prefix has SHA-256
`fb5fd18e2ae5a0480e6c4d6cd87b612a67d118e1c6d91a7b84a6bfeda8d5f6a6`.

### Same build — regulator footprint added after final geometry pass

Completed the TPSM63603RDHR draft footprint after cross-checking the annotated
RDH0030A land pattern against vector coordinates in TI's PDF. Added nonuniform
pad placement, stepped corners and the specified reduced exposed-pad paste
apertures. Same-number primitives approximate the corner fillets; final
stencil/assembly review remains explicitly open. No architecture changed.

Current coverage is **46 symbols, 45 assigned footprints and 27 parts with local
models**. Nano-Fit 1053111102 is the sole blank footprint assignment. All 1,194
structural checks pass. KiCad exported the additional footprint; the clean
native geometry run now covers 45 footprints. Earlier 44-footprint checkpoint
and its unfinished-work record remain above as history.

## 2026-09-07 — Native schematic pilot after GUI-control experiment

Seán created `hardware/Ogma2/Ogma2.kicad_pro`. Initial GUI work saved its
title block and one blank power sheet; canvas/keyboard control proved unreliable.
Seán then explicitly approved direct native schematic-file authoring and review.
No further GUI navigation was used for this implementation.

Built seven editable sheets, 26 footprint-assigned symbols, a detailed CAN block
and five accepted CAN-related flight-MCU connections. The power, sensors/storage,
communications and output sheets remain explicit placeholders. Other 95 MCU pads
remain unfinished. No architecture/pin-allocation or firmware-ownership change.
Foinse2 remains separate; the project PCB remains the original empty file.

CAN includes the accepted TPS2553DBVR-1 limiter, TXU0304 boundary, TCAN3413,
fixed 120 Ω termination and JST GH mapping. Added draft support values, one
ESD2CAN24DBZRQ1 TVS proposal, rail/ground loops, signal pads and a removable
positive supply link. The 210 kΩ resistor's tolerance-inclusive estimate is
109.2–152.3 mA, not an exact 110–150 mA assembly guarantee. Aggregate fault
pull-up, supply/ramp containment, installed grounding and final part/drawing
audits remain open. These are circuits to review/test, not hardware results.

Observed checks: KiCad 9.0.6 parses and exports all seven sheets; 79 independent
expectation checks pass on its exported netlist. A negative test deliberately
swapping connector H/L is rejected. Full-board ERC reports 108 errors, zero
warnings: 104 on the unfinished MCU sheet and four undriven-power checks on CAN.
CAN has no dangling-pin, library or footprint-link warnings. Nothing was excluded
or falsely driven to make ERC green. All PDF pages were visually inspected.

Early native checks caught missing T-junction segmentation, then an accidental
CAN termination connection to the other line; both were corrected and exact H/L
node sets retested. The checker was corrected to recognise the stock MCU's five
stacked VSS pads as a floating internal node, not external ground wiring.
System Python's XML loader failed; bundled Python completed the checks.
Local font-configuration warnings did not prevent native exports.

[Pilot status](hardware/Ogma2/schematic-status.md) records source citations,
remaining work, reproduction and editing boundaries. The builder refuses the
live project directory; future generation must be reviewed before installation.
The nested project has local library tables plus a relative model-path symlink.
Project-memory updates distinguish this implementation checkpoint from the
unchanged accepted architecture. Original GUI drawings and full native reports
remain in local `../schematic-work-2026-09-07/`; rendered output is Git-ignored.

Next: source/regulation/supervision and flight-MCU support circuitry. No PCB
layout, hardware test, firmware work, purchase, commit, upload or flight release.
The preceding 84,039-byte log prefix has SHA-256
`a2f129708f93e2d3abb4bf865a8786f339da6ea546d6e28350adc876f4c9501a`.

## 2026-09-07 — Croí2 full engineering schematic draft

Seán authorised the remaining schematics after the CAN pilot. Expanded the
existing native project to **42 pages**: root index and 41 functional sheets.
Both complete MCU allocations/support networks, source protection/mux/bootstrap,
4 V preregulation, held core and three main LDO domains, five sensor branches,
NOR, reset/watchdog/debug, MCU crossing, USB/GNSS/radio, CAN, auxiliary monitoring,
rail ADCs, indicators and energetic/servo topologies are drawn. Foinse2 itself
remains a separate future CAD project. No GPIO allocation or firmware work changed.

The installed draft contains 612 physical symbols, including 29 DNP components
and 51 test points, plus 19 ERC power annotations. These are schematic counts,
not an orderable BOM. Local Croí protection for standalone operation, extra
powered-off boundaries, comms supervision and the servo switch/buffer supply are
circuit-level implementation proposals. Support values, cost and physical area
still need review; authorisation to draw them is not another team-approved freeze.

Physical arm hardware, source contacts/proof contact and group protection remain
unspecified. No power source is connected to the recovery, staging or servo arm
rails. All four output-energy links, pulse/current-setting resistors and twelve
continuity injection/return resistors are DNP. No operative firing, continuity,
single-fault no-fire or servo-load capability is claimed. Exact load/arm choices
need team input. Nano-Fit and the DNP transducer still lack exact footprints;
C1403 has only a volume reservation pending a real hold-up capacitor selection.
Input transient/fuse coordination, LDO shutdown reverse-voltage protection,
USB CC/service behavior and comms local fault-pin semantics remain explicit gaps.

Observed verification from the **installed project**: KiCad 9.0.6 exports all
42 sheets; **2,116 physical pin checks and 275 architecture checks pass**.
Generated pin expectations verify drawing connectivity; separate assertions
verify both accepted MCU CSVs with documented physical-net aliases, CAN node
sets, source-policy truth tables, reset/staging connections and DNP states.
Negative tests reject a swapped CAN contact and a short bypassing the MCU VDDA
link. They are regression checks, not independent proof of all circuit behavior.

Native ERC: **four errors and four warnings**, no exclusions. Errors identify
the four deliberately unsupplied output domains. Warnings identify ST's two
grounded mode-1 auxiliary pins, BMP's grounded address strap and the unresolved
servo arm-source label. No other dangling-pin, off-grid, library-link or
footprint-link findings remain. Nineteen legitimate external/component-mediated
source annotations let ERC traverse modeled supply paths; none pretends the
missing output source exists. Four support-symbol views retain physical
pin/name/footprint maps while marking repeated internally common output contacts
passive, leaving one power-output pin for ERC. The canonical major library is
unchanged. All pages were visually inspected, including re-rendered corrections.

Construction exposed and corrected a TPS26630 MODE strap which would have
selected retry instead of latch-off, a generated VDD bus bypassing the VDDA
link, incomplete inherited-symbol graphics/pins, label alignment and page-frame
collisions. The VDDA fault now has a negative test. System Python's XML loader
failed; bundled Python ran the checks. Local font warnings did not prevent
exports. No analogue simulation, target timing, thermal, ESD, inrush or hardware
test was performed, and no such success is inferred from native parsing/ERC.

[Current schematic status](hardware/Ogma2/schematic-status.md) records the page
map, circuit proposals, primary sources, remaining closures and reproduction.
[Native check report](hardware/Ogma2/full-checks.json) records the schematic
hashes and installed netlist hash. The previous
[pilot status](hardware/Ogma2/pilot-status-2026-09-07.md) is preserved as history;
the older log's pilot-status link now leads to the superseding current status.
The complete pre-install project is recoverable from local
`../schematic-work-2026-09-07/pre-full.99GULg/`. Native reports and the reading
PDF are under `hardware/Ogma2/output/`, ignored by Git. Builders refuse the live
project directory: regeneration must be reviewed before applying any delta.

The original project settings, library tables and empty PCB are byte-for-byte
unchanged. PCB SHA-256:
`3e491cd8085eff0d6c95f0a11a135421cbcfce4c5620e6356c3896e122f1772b`.
No GUI control, PCB layout, firmware changes, purchase, Git staging/commit/push,
upload or external message occurred. Current-system and reader entrypoints now
describe the engineering draft without promoting provisional support choices.

Next: review the power-entry circuit and collect the concrete arm/load choices;
close the named schematic/library gaps before manufacturing release. Functional
block qualification remains on the first full engineering PCBA with current
limiting and inert loads, not separate pre-order mini-PCBs.
The preceding 87,107-byte log prefix is unchanged, SHA-256
`9876d277e698df5451fb44f691cf5f336b77be882b281b35a66eb3318a4ec293`.

## 2026-09-07 — Foinse2 schematic, independent board repos and PCB floorplans

Seán authorised Foinse schematics, a Croí/Foinse subrepo split inside the existing
Ogma2 umbrella, portable symbol/footprint/model linkage, basic board outlines
and scripted functional-block placement. He was asleep; the stated unattended
interpretation was local-only repositories, no invented remotes or uploads,
and the accepted report's provisional 60 × 120 mm / 60 × 80 mm outlines.

Active projects are now `hardware/croi2/Croi2.kicad_pro` and
`hardware/foinse2/Foinse2.kicad_pro`. Each is an independent Git repo on
`schematic-layout-draft`, with no commits or remote. The umbrella ignores both;
they are not yet registered submodules and a parent clone does not fetch CAD.
Remote creation and reviewed submodule registration remain for later authorised
publication. No old Ogma/Rev 1 repository was touched.

Foinse's new 11-page, 110-symbol engineering draft draws two autonomous source
paths: 2S avionics and separate 6S propulsion, each TPS26630/CSD18540 reverse
protection, source-powered enable, open MODE for latch-off, input TVS, protected
discharge shunt and probes. INA228 monitors are 0x40/0x41; ADS1115 is 0x48;
TMUX1511 isolates voltage inputs with the monitor rail absent. TCA4307 and all
monitoring use Croí's protected auxiliary supply. No Foinse MCU, CAN endpoint
or monitoring prerequisite for source startup was added. The accepted Samtec
contact map is preserved. Pack-positive branches never join.

New draft connector proposals are a two-way Micro-Fit 430450200 raw propulsion
output and four-way JST GH dedicated thermistor connector. They are recorded
as model-authored implementation proposals, not silently promoted to another
team-approved inventory. Nominal thresholds, current limits, shunts and TVS
choices likewise need circuit/rating review. The 3 A-class 6S source is not an
allocation for unspecified valves. Regulated 24 V conversion remains conditional
on the coil schedule; charging remains external matched balance chargers and
a passive pack-specific harness. No unspecified converter, charger, balance
connector or independent-recovery source was invented.

Croí retains its 42-sheet connectivity and frozen MCU allocations. Its native
project was renamed from Ogma2 to Croi2, instance project names updated, and
overlong title-block titles shortened without changing full sheet headings or
electrical intent. Both board repos vendor embedded symbols, every assigned
footprint and all available existing 3D models. All active library/model paths
are project-relative, without a parent-library symlink. Board manifests retain
hashes, source roles, licences and explicit model gaps. Some exact 3D models
remain absent; no decorative substitute was called an exact model.

Both PCBs have closed rectangular Edge.Cuts outlines, four copper layers and
1.6 mm thickness. Samtec origins are at Croí's bottom / Foinse's top board edges,
opposite orientations, for a nominal 7.39 mm board-edge gap. No mounting-hole
pattern, tracks, vias or copper pours were added. Functional-sheet PCB groups
retain each part's schematic UUID path and all repeated-pad net assignments.
Croí imports 610 footprints in 41 groups: 529 inside, 81 explicitly staged
beside the outline. Foinse imports 109 in ten groups, all inside. The coarse
packing is not proof of fit impossibility or of routing/assembly feasibility.
The GNSS reference rectangle is on Dwgs.User, never a ground split or cutout.

Molex 1053111102 remains footprint-blocked on both boards. Bounded attempts to
obtain a visually readable exact manufacturer drawing failed; extracted text
does not establish retention-hole geometry. No 105309 lookalike was substituted.
Both layouts reserve visibly labelled, unverified space without electrical pads.
Croí BZ9001 remains unselected DNP; C1403 remains a volume allocation rather
than a fully selected hold-up capacitor. Those gaps survive this folder change.

Observed native checks: Croí 2,116 physical schematic pins / 275 architecture
checks, four ERC errors and four warnings unchanged; Foinse 304 pins / 102
boundary checks, zero ERC findings and no exclusions. Foinse's negative test
rejects merging the two battery-positive rails. Saved-PCB checks verify 2,183
Croí and 364 Foinse numbered pads, UUID/value/DNP/BOM linkage, local model paths,
library hashes, group membership, outlines/layers and courtyard/drill
reservations. Model references resolve locally: 554 Croí and 95 Foinse instances.
Native schematic parity reports only the known missing footprints.

Initial native checks caught stock test-pad BOM attributes differing from the
schematic, backside parts beneath debug-hole footprints, and long title-block
text crossing the page frame. Those were corrected. DRC findings were not
hidden: fine-pitch pad clearance against default rules, 0.2 mm thermal-via
drilling versus default 0.3 mm constraints, and Croí USB/library/cosmetic issues
remain. Unrouted-item report counts can be capped. There is no clean DRC,
thermal, analog, RF, ESD, surge, fuse, charging, vibration or hardware claim.

The complete original `hardware/Ogma2` directory, including its original empty
PCB, user settings, pilot records and native reports, is recoverable under
`../schematic-work-2026-09-07/two-board.8O7gAe/original-Ogma2/`, with the matching
library tree beside it. Original PCB SHA-256 remains
`3e491cd8085eff0d6c95f0a11a135421cbcfce4c5620e6356c3896e122f1772b`;
project-settings SHA-256 remains
`e9510236e90b16fbaff736efb2cee26e6dd0fdc9b23da60fe85bd298b6f4c48a`.
Older log links naming `hardware/Ogma2` refer to that archived location; the
[current hardware entrypoint](hardware/README.md) routes to the active repos.

Seán can begin detailed placement from the grouped files, while the named
electrical/library/mechanical gaps close before ordering. Functional testing
still uses the first full engineering PCBA, not new pre-order mini-PCBs. No
firmware, purchase, GUI automation, Git staging/commit/push, upload or external
communication occurred. Project-memory work updated active routing/status;
it did not convert draft implementation details into new approved requirements.
The preceding 92,363-byte log prefix is unchanged, SHA-256
`7846e53cc9e0ab387084a42a7a2da4d7eb348758a1ab3e48895e534daae17238`.

Final readback addition: the native Samtec pair check passes all eight opposing
contact positions and net assignments, including all six tails per contact.
Comparing Croí's 42 schematic trees against the recovery snapshot finds only
the intended project-name and presentation-title changes. An exact project-file
comparison exposed that native `SaveBoard` had rewritten the project settings,
dropping the schematic/ERC sections while populating board defaults. The
original schematic/ERC and other non-board settings were restored; only the
new project filename, current 42-sheet index and native board defaults differ.
The builder now sets `aSkipSettings=True` and asserts that saving a PCB leaves
the project file byte-for-byte unchanged. The original archived settings and
the 92,363-byte pre-turn log prefix remain intact.

The corrected save call passed an isolated native regression test: the complete
project file remained byte-identical. Croí ERC was rerun with its restored
settings and still returned the same four errors and four warnings. Final
schematic PDFs were visually inspected across all 42/11 pages. Front/back
placement previews use the final saved boards; older exports and placement
attempts remain outside the active repos in the recovery work directory.

## 7 September 2026 — standalone current evidence, indication, time and layout references

Seán asked for an ordered PCB-layout reference pack, original manufacturer
layout pages, a sensing/indication/RTC judgement carried through the documents
and CAD, and a new self-contained firmware handoff for Anav. He explicitly
authorised reasonable implementation decisions while away. This is model-authored
engineering work under that authority, not a claim of Anav's review or hardware
qualification. No MCU allocation or accepted connector pinout changed.

Native inspection found the existing Croí protected-battery ADC, three status
LEDs, an unselected buzzer/transistor circuit and flight LSE/internal RTC.
Ogma 1 Foinse firmware identifies ACS71240 sensing, with 132 mV/A, 1650 mV zero
and eight-sample averaging; this establishes the design precedent, not installed
calibration. Seán's reported current/servo/reset observation remains attributed
to him, not a new bench measurement.

Implemented recommendation: move the AV INA228 and 5 mΩ shunt from Foinse to
Croí. U7101 is INA228AIDGSR at 0x40; R7101 proposes WSLP2512R0050FEA. Both
mechanically exclusive source inputs feed the common reverse blocker/eFuse,
then this shunt, then VBAT_PROTECTED. Future arm feeds must originate after the
shunt, but their physical source/arm circuits remain unfinished and all four
output-energy DNP links remain. Foinse's 2S output now reaches its Croí connector
without a duplicate shunt. Propulsion R2011/U5001 at 0x41 and ADS1115 at 0x48
remain on Foinse. Source protection stays autonomous and MCU-less.

The Croí monitor uses the protected AUX side of the existing optional I²C bus.
Firmware must enable historical FOINSE_RETURN_EN even standalone. External bus
failure can also lose this local measurement; it is bounded diagnostic evidence,
not an essential flight or firing dependency. INA VBUS measures reverse-protected
pre-eFuse input; PA0 measures post-shunt protected voltage. USB, charging,
propulsion and upstream protection quiescent/leakage currents are outside Croí's
measurement. Local capacitors can delay the battery response to load events.
Current is electrical corroboration, never proof of motion/ignition or permission
to retry an energetic action. Preserve sample gaps after AUX loss/reset.

Retained three direct GPIO LEDs, proposed green/red/amber, and added hardware
green PWR D9301/R9301. LED MPNs/brightness remain open. Selected passive
CPT-9019S-SMT-TR for pitch-controlled ground tones, using existing PD6/Q9001
with R9005 discharge and D9002 clamp. No NeoPixel or display. PD6 is a frozen
GPIO, not a hardware PWM allocation; bounded timer-driven ground chirps only,
silence before flight acquisition/calibration. The exact manufacturer-derived
9 mm piezo footprint is local to Croí; no exact 3D model was invented. Its
−30 to +70 °C operating grade is an explicit nonessential-indication exception.

No external RTC or backup cell added. Keep flight internal RTC/LSE for qualified
reset continuity, HSE-derived monotonic fast time for acquisition/deadlines, and
optional GNSS time mapping. The held-3.3-V backup domain cannot preserve time
after complete source loss. Illustrative HSE 100 ppm gives 90 ms/15 minutes;
provisional LSE 200 ppm allows 180 ms/15 minutes pending measured temperature,
load and startup evidence. Room-temperature ±20 ppm is not a full-temperature
bound. Neither timing allowance is a tested guarantee.

Current-logging starting proposal: range 0, 100 µA current LSB, calibration
register 6554, 150 µs shunt/bus conversions with averaging 16, 100 Hz records.
Optional 500 Hz bursts remain bus-budgeted, bounded and nonblocking. Independent
arithmetic gives 96,672 B/s normal recorder allocation and 180,587,776 bytes
for the retained mission budget before bursts; 30 seconds aggregate extra burst
capture adds 230,400 bytes. These fit the 256 MiB NOR minus 64 MiB reserve.
[Calculation results](hardware/sensing-revision-calculations.json) are arithmetic,
not throughput or measurement evidence. Anav retains firmware implementation.

Updated [decision/reasoning](docs/sensing-indication-time-review-2026-09-07.md),
[ordered layout guide](docs/pcb-layout-guide.md), current-system and power/module
contracts, hardware status and [standalone handoff](docs/firmware-handoff-2026-09-07.md).
The handoff embeds both actual native 100-pad MCU tables and DMA allocation;
the original allocation CSVs are byte-identical. Its new revision has not been
sent to or reviewed by Anav. Earlier acceptance and historical logs are preserved.
Project-memory work kept current truth, durable reasoning and append-only history
separate; it did not rewrite prior enthusiasm into new decisions.

The local [reading pack](../layout-reference-2026-09-07/START-HERE.md) contains
31 component-named PDFs comprising 50 original manufacturer pages. Original
URLs, source/extract SHA-256 and original page numbers are indexed. Every
extracted page was checked for preserved text/page geometry and rendered for
visual inspection. ST H563/AN5711, LSM6DSV16X, TDK ICM-42688-P and LTC6993
layout-page downloads remain unavailable after bounded manufacturer/mirror
attempts; the cached TDK file was not a PDF and was rejected. Nano-Fit's exact
drawing and C1403's exact selection remain open. These gaps are explicit in the
index, not silently substituted. ADXL375 uses the original ADI document from
Adafruit's mirror. Different-package TI layout examples are marked as routing
guidance, not our pad geometry.

The guide starts with the Samtec datums and carrier, then GNSS reservation,
source/shunt/regulation, MCUs/clocks, sensing/storage/comms, indication and outputs;
Foinse has its own ordered sequence. A material finding: Croí's initial GNSS
support row does not establish the manufacturer's 10 mm component clearance.
The guide gives a first rearrangement and the no-under-module-signal/20 mm
layer-change rules. The PCB now labels this placement unqualified. Its old
Dwgs.User ground rectangle is not a keepout or performance proof.

Observed checks: Croí 43 PDF pages, 625 physical symbols, 28 DNP, 2,150 pins and
283 assertions; ERC remains four deliberate unpowered-output errors and four
warnings. Foinse 11 pages, 101 symbols, 278 pins and 91 assertions; ERC zero.
All 54 schematic pages were rendered/reviewed, with updated monitor/indicator
pages inspected individually. Native PCB checks pass 2,219/338 numbered pads,
schematic UUID/value/DNP/BOM identity, local models and no courtyard collisions.
There are 624/100 footprints, 567/86 resolved model instances, 43/9 groups;
Croí stages 95 parts, Foinse none. All 610 retained Croí and 100 retained Foinse
footprint placements/identities match the recovery snapshot. Fourteen new Croí
footprints are separately staged; no existing placement, routing or outline was
silently regenerated. Samtec opposing contact checks pass. DRC remains non-clean
with documented clearance/drill/library/cosmetic findings and expected unrouted
connections; schematic parity reports the missing J101 footprint on each board.

Nine obsolete Foinse components were removed from active schematic/PCB:
R1011, U4001, R4001–R4004 and C4001–C4003. They are recoverable with the complete
pre-change projects at
`../schematic-work-2026-09-07/sensing-status.KvNwHP/{croi2,foinse2}-before/`.
Croí project settings changed only by adding the correct new sheet-instance
metadata; existing settings and sheet records remain intact. Final PCB SHA-256:
Croí `a3df196d67a5ed6f4f9b1219034f13065ebd5106c40f0a4185680f30cbe1e34f`;
Foinse `fc07b76b59e4e3215bef99b6c6b5430871171db650c8b9c8f3e587383f996e93`.

Mac GUI work hit the locked-session boundary. Markdown Preview's normal open
requests also failed in this session despite its executable being present;
no security setting or app installation was changed. Finder accepted the handoff
reveal request, but the selected window cannot be verified while locked. The
guide was requested in Codex's right-hand file panel as a fallback. Do not claim
that Markdown Preview was successfully left open. No external message, upload,
Git staging/commit/push, purchase, charging or live-load test occurred. First
functional tests still use the first full engineering PCBA with inert loads.

The preceding 99,988-byte log prefix remains unchanged, SHA-256
`1e4408090b6e9373c8a5c717d6046928009ff5e8c0c22d6d1c2bd93e643a3805`.

## 2026-09-07 — Circuit clusters before board packing

Seán authorised building every Croí subcircuit locally, choosing preferred
faces, and accounting for copper/keepout space before determining the final
outline. He proposed 80 mm width from avionics-bay constraints and authorised
adjusting length. This is the next packing budget, not measured vehicle fit.

Created a separate [portable placement study](../cluster-layout-2026-09-07/START-HERE.md)
outside the Git-tracked umbrella. The live Croí/Foinse CAD, schematics, settings,
libraries, pin allocations and output safeguards were not changed. All 624
assigned Croí footprints are in 25 physical review groups containing the original
43 sheet groups. There are 483 front and 141 back footprints. The source-entry
and INA228 shunt sheets share one physical group because they form one current
path. MCU support/reset/debug sheets now move with their actual processor.

Critical placements use explicit IC anchors and native pad-net assignments for
bypass, oscillator, feedback, Kelvin-filter and selected damping parts. Remaining
local support uses net-aware positioning and is labelled as a review suggestion.
All recorded pin-distance checks pass; these distances are placement heuristics,
not routed loop/EMI validation. Ground-reference rectangles and thermal/quiet
reservations travel with their physical groups. The study has no Edge.Cuts,
tracks, vias or filled pours. No board packing or final length is claimed.

Front: power conversion, MCU/high-frequency support, sensor bodies, NOR, RF,
CAN/USB and drivers. Back: slow permission/timing/observation logic and six MCU
bulk capacitors. The latter are an explicit layout tradeoff; AN5711 recommends
same-side non-BGA decoupling, and equally short front placements remain preferable
if final packing allows them. Inertial bodies are front/unmirrored, but their
body-to-board transforms still require visual source and physical sign checks.

GNSS planning preserves the separate 50 mm ground, 10 mm component-clearance and
20 mm signal-layer-change concepts. Native rule areas exclude centre/buried
tracks and unsuitable component placements while retaining ground. A custom
non-GND-via rule leaves ground stitching possible. Positive-control tests on an
isolated, deliberately invalid copy verify rejection of a signal via, buried
trace, rear component and wrong-net filled pour, and acceptance of a ground via.
The test copy's synthetic outline/filled copper are not present in the study.

Observed checks: unchanged source-board hash; identical copied schematics,
project settings and libraries; preserved footprint identities/pad nets/DNPs and
original group membership; no courtyard collisions; no newly introduced native
clearance, drill, hole-clearance or keepout findings. Full DRC remains non-clean:
36 existing clearance findings, four hole-clearance, nine drill, one library
mismatch, twelve text-height, two silk-overlap findings, the deliberate missing
outline, 499 unconnected items and missing J101 parity warning. The source had
one silk-overlap finding; this study has two. No rule was weakened to hide them.
[Validation details](../cluster-layout-2026-09-07/croi2/validation.json).

The [reading views](../cluster-layout-2026-09-07/preview/index.html) provide native
front/back geometry for each cluster; duplicate fabrication-reference text is
simplified only in the reading renders. The study notes identify fixed geometry,
movable satellites, copper intent, source status and unresolved work. Project
memory links distinguish this candidate from the active CAD and preserve the
earlier starter's history. The REV-B label denotes the sensing/status update;
those parts are intended for the first engineering PCBA, not a later board order.

Next: review critical local circuits, then pack within 80 mm and let length
follow routing/service/mechanical needs. Exact J101/C1403, sensor axes/assembly
audits, thermal sizing, output/arm closure and hardware proof remain open. No
firmware implementation, Git staging/commit/push, external publication, purchase
or live-load test occurred.

Pre-entry log prefix: 108,432 bytes, SHA-256
`3ffd0fa89a4da2e936b08dc35f4294cd8b9015b3faf3f4c7d176333fb8b3ad80`.

Final visual review also moved the monitor's R7105 supply-isolation link from
the connector rail to the local U7101 supply node. All electrical identities
remain unchanged. Opening the study in KiCad stopped at the computer-use
locked-Mac boundary; no unlock bypass was attempted. The guide-open request in
this task's file panel was queued, not visually confirmed.

## 2026-09-07 — Functional blocks installed in the working Croí PCB

Seán authorised placing components from the reviews and guides, accepting
group-level placement for his fine-arrangement pass. He then explicitly kept
board dimensions provisional: arrange the functional blocks first, let him
bring them together, then establish how compact the board can be. This
supersedes treating 80 mm as a hard packing constraint for this pass.

Installed the reviewed local circuit geometry into
`hardware/croi2/Croi2.kicad_pcb`: 624 assigned footprints, 25 physical groups
containing the 43 original schematic-sheet groups, 483 front and 141 back.
The 130 × 300 mm Edge.Cuts rectangle is an oversized working canvas only,
not a minimum-area claim, a proposed production envelope or vehicle-fit proof.
There are no remaining old staging banks, routes or filled pours. Twenty-eight
native rule areas and the project-local GNSS custom rules are installed.
The original separate cluster catalogue remains intact.

Kept each circuit's local geometry while translating blocks. Turned the two
Micro-Fit connectors and their local resistor networks together toward the
right edge. Moved Samtec and its input test point together to the provisional
bottom datum. All connector nets, physical MCU pins, DNP safeguards and
schematics remain unchanged. Interblock spacing is deliberately unfinished:
NOR/flight, LoRa/comms, LDO/load and the source-power path must be brought
together before routing. The updated placement notes name these moves.

Observed candidate checks: all 624 footprint identities, 2,219 numbered pad
nets, 567 model instances, 28 DNP flags and 43 sheet groups preserved; all 499
local pin-distance checks pass; zero courtyard collisions and no new critical
native DRC geometry/keepout findings. After promotion, the native working-board
checker passed against the schematic netlist, including its in-memory negative
pad-net test. Movement and reversal of every outer physical group was tested
in memory: all nested components/drawings/rule areas followed, with no saved
CAD change. The Samtec pair check passes using relative connector datums,
independent of the two provisional board widths.

Existing native DRC remains visible: 36 clearance findings, four hole-clearance,
nine drill, one footprint-library mismatch, twelve text-height, two silk-overlap,
499 unconnected items and one missing-J101 parity finding. No invalid outline
or keepout violation. No rule was weakened. J101's exact land pattern, C1403's
part/retention, sensor body-axis transforms, routed return paths, mechanical
integration, thermal design and circuit/arm/load qualification remain open.

Before replacement, saved the old board, reports and changed documentation in
`../placement-work-2026-09-07/pre-placement/`, with file hashes. All 145 Croí
schematic/settings/library files remain byte-identical; Foinse PCB hash remains
`fc07b76b59e4e3215bef99b6c6b5430871171db650c8b9c8f3e587383f996e93`.
New Croí PCB hash:
`c71bf80a7355fd493af4a1c1be892ab49174b6575cf855ea1a7896f1c753bcb3`.
The guide, hardware entrypoints and current-system now identify the working
PCB and distinguish local circuit placement from final packing. Native
front/back and reservation views are retained with the scratch candidate.

Next: Seán's fine placement and compaction; then final outline and routing.
Anav retains firmware ownership. No Git staging/commit/push, publication,
purchase, charging or live-load test occurred.

Pre-entry log prefix: 113,036 bytes, SHA-256
`e7579c4cc6d35d85527c0c5491406c6af3b155545371575ab493adb9f7c5bdcf`.

## 2026-09-07 — Local rigid-block compaction

Seán authorised treating the functional groups as Tetris pieces: consider their
nearest neighbours and bring them together, without rearranging group internals.
Performed bounded local translation sweeps and neighbouring contact-chain moves.
No group or component was rotated, flipped, split or internally rearranged.

The working Croí outline is now **123.75 × 269.75 mm**, reduced from 130 × 300:
33,381.5625 versus 39,000 mm², **14.40625% less area**. This is an observed local
compaction result, not a packing optimum, final production size or vehicle-fit
claim. The earlier 80 mm width target is not reached. The source-entry/mate
group's roughly 90 mm envelope and the output bank's roughly 74 × 118 mm
envelope remain coarse rigid pieces; they were not silently split to force fit.

Saved-CAD checks verify rigid translation of all 624 footprint origins and
2,353 pad positions, including mechanical/unnumbered pads. All 2,219 numbered
pad nets, 28 DNP flags, 43 sheet groups, 483 front/141 back choices and local
models are preserved. All 499 recorded circuit-distance checks still pass.
All 28 rule areas travel with their groups. The unassigned J101 reservation
drawings now belong to the source group too. No routed copper or filled pours.

Native working-board/netlist checks pass, including the negative pad-net test;
no courtyard collision or added critical DRC finding. Existing DRC counts remain
36 clearance, four hole-clearance, nine drill, one library mismatch, twelve
text-height, two silk-overlap, 499 unrouted items and one missing-J101 parity
finding. No invalid outline or keepout violation. No rule was weakened.
Samtec contact-order/edge-datum checks pass; Croí's provisional local mate
coordinate is now (68.5, 269.75), 0°. Alignment uses connector datums rather
than assuming the different-width boards have coincident left edges or centres.

The prior working board and reports are recoverable at
`../compaction-work-2026-09-07/pre-compaction/`. All 146 schematic, project,
custom-rule and library files remain byte-identical; Foinse is unchanged.
Current Croí PCB SHA-256:
`e1357bbf100452989d1a231f6549416bdaacb066c4df0b9b5788b2832d58b9e0`.
The [placement notes](docs/croi2-functional-placement-2026-09-07.md), current
system and hardware guide reflect the new geometry. Native front/back views
and the movement history are retained in the compaction scratch directory.

Further compaction, routing, exact J101/C1403 closure, mechanical integration
and qualification remain open. Firmware, schematics and electrical architecture
were not changed. No Git staging/commit/push, publication or live-load testing.

Pre-entry log prefix: 116,640 bytes, SHA-256
`134f166c89a94bc17639edcfda29f1378bddb24ea8acc573606182b2b1a6e6c6`.

## 2026-09-07 — Second compaction; insulated rail test points

Seán requested another rigid-group compaction pass and raised rail test points
with a small cylindrical plastic body and short exposed loop, replacing the
bare-loop style. Scope was Croí2; Foinse and firmware were left unchanged.

The working outline is now **123.75 × 260.75 mm**, from 123.75 × 269.75:
another **9 mm shorter / 3.3364% less area**. Area is 32,267.8125 mm²; total
reduction from the original 130 × 300 canvas is 17.2620%. This is a bounded
local packing result, not a minimum, final dimension or vehicle-fit claim.
The 80 mm width target remains unmet. Translation sweeps followed by a bounded
local shuffle/settle search moved the same 25 rigid groups. No group was split,
rotated or flipped; no internal circuit geometry was rearranged.

Replaced all 20 generic raised loops: 17 supply points now specify **Keystone
5000 red**, and TP2304/TP4204/TP502 specify **5001 black ground**. The 31 flat
signal-probe pads are unchanged. Selected the stock miniature Keystone footprint:
nominal 2.5 mm body diameter, 4.6 mm installed height, 3.3 mm courtyard, one
1 mm plated hole and 2 mm pad. The former pad, hole, centre, net and UUID remain.
Fifteen schematic sheets and PCB metadata now name the MPN/manufacturer;
rail-name values are retained. The library snapshot records provenance.

The manufacturer catalogue was downloaded and visually checked. The exact STEP
named by KiCad is absent locally and from direct upstream lookups; the vendor's
STEP download requests contact details, which were not submitted. Removed the
broken model reference rather than attaching the wrong bare-wire shape. Thus
547 model instances resolve, down from 567. These twenty parts have footprints
and procurement identities but no exact 3D bodies. Installed-height/probe-access
checks and finished-hole fit remain necessary. See
[test-point selection](hardware/croi2/libraries/testpoint-selection.md).

Saved-CAD checks passed for all 2,353 translated pad positions, 2,219 numbered
pad nets, 28 DNP flags, all 43 sheet groups and all 28 rule areas. All 499 local
pin-distance checks pass. Full native netlist comparison found all 2,150 nodes
unchanged; the 283 architecture checks pass. ERC remains four errors and four
warnings. Native DRC adds no finding in any category; one old silk overlap
disappeared. Remaining: 36 clearance, four hole-clearance, nine drill, one USB
library mismatch, twelve text-height, one silk-overlap, 499 reported unconnected
items and one missing-J101 parity finding. No routing, vias or filled pours.
No design rule was weakened.

Samtec edge/contact checks pass. Croí's datum is now (68.75, 260.75), 0°;
Foinse remains (30, 0), 180°, with the nominal 7.39 mm edge gap. Final supports,
connector access, J101/C1403 closure, routed returns, thermal/RF/assembly review
and hardware qualification remain open. Anav's MCU allocations are untouched.

The previous board and full local dependencies are recoverable in
`../compaction-2-2026-09-07/pre-pass/croi2/`; source hashes, exact movements,
native reports and inspected previews are in the same scratch work directory.
Working PCB SHA-256:
`3759817698e843a1d42adc1c0167675bfe845fdbe8febee37de9198df8d63586`.
Foinse remains SHA-256
`fc07b76b59e4e3215bef99b6c6b5430871171db650c8b9c8f3e587383f996e93`.
The current-system, layout guide, hardware entrypoints and placement notes now
match the saved CAD. No Git staging/commit/push, publication, procurement,
charging or live-load test occurred.

Pre-entry log prefix: 119,451 bytes, SHA-256
`639ed7941a6f32a426362a84ae27cc76e2983c0f75e7dd3e8de7c6207737785f`.

## 2026-09-07 — Release subsystem rigidity; 80 mm placement width

Seán paused the new keepout/polygon request after inspecting the 2D and 3D
PCB views. He explicitly asked to stop treating groups as rigid because many
contain multiple widely spaced circuits. This supersedes the earlier instruction
to preserve each whole subsystem internally. No additional rule area or copper
polygon was created for the paused request.

Inspection: the old compactor already used individual footprint occupancy, not
solid subsystem bounding boxes. The restrictive assumption was frozen internal
spacing across 25 groups. The output group contained 121 footprints; source
entry was tied to its distant Samtec and blank battery connector reservation.
The 3D image also omits several real footprints whose exact models are missing.
Both PCB faces and the native reservation overlay were used for review.

Built 97 small placement cells from all 499 recorded local distance constraints,
plus explicit clock/regulator/shunt/MOSFET relationships. Independently moved
debug, interfaces, sensor support, source stages, output channels and connectors.
All 43 original sheet groups and the 25 outer groups remain; the latter are
logical selection aids, not placement constraints. The 97 cells are recorded
relationships, not native KiCad groups. A moved local circuit needs its own
named rule area/drawing moved with it; an IC-only mouse move does not do that.

The saved working outline is now **80 × 230 mm**, from 123.75 × 260.75 mm:
18,400 mm², **42.98% less area**. An 80 × 220 trial fit geometrically but
scattered several connected circuits; it was not promoted. The selected trial
keeps extra height and prioritises the source/shunt, power chain and CAN region.
This is a provisional placement result, not routing capacity or assembled fit.

Footprint-origin distances, before → after: flight/NOR 33.3 → 30.2 mm;
comms/radio 73.6 → 47.5; entry/mux 26.3 → 17.7; mux/buck 19.8 → 14.1;
CAN boundary/transceiver 12.0 → 7.6. Not every connection improves: channel 3
driver/J6601 grows 44.2 → 50.9 mm and remains a refinement target. These
distances are neither routed lengths nor an electrical-performance result.

Native readback checks preserve 624 footprint identities, all 2,353 pad
translations, 2,219 numbered pad nets, 28 DNP flags, 43 sheet memberships and
28 rule areas. All 499 local pin-distance checks pass. Component rotations,
483 front/141 back allocation, schematic UUID paths, libraries, MCU pin maps,
project settings and custom rules are unchanged. No courtyard/drill-reservation
collision or newly added native DRC finding in any category. Remaining DRC:
36 clearance, four hole-clearance, nine drill, one USB library mismatch,
twelve text-height and one silk-overlap. There are 499 reported unconnected
items and the known missing-J101 parity finding. No rule was weakened.

The conservative 56 × 56 GNSS packing reservation remains, in addition to
the existing native rules; it is broader than the native via-only restriction
and is not presented as a new manufacturer component-clearance requirement.
All existing thermal/quiet areas follow their actual owner. No routing,
routing vias or copper pours. Insulated Keystone test points are unchanged.

Samtec opposing contact/edge checks pass. Croí J102 is (40, 230), 0°; Foinse
J301 remains (30, 0), 180°, with nominal 7.39 mm edge gap. Foinse itself is
unchanged. Native source hashes were checked before promotion to avoid
overwriting concurrent edits. Live PCB SHA-256:
`eae51e3f801186ac5857a22d812e96d1ab95990acc33babfe17ce6266ac29f10`.

The previous project is recoverable in
`../flex-placement-2026-09-07/source/`; previous notes, source hashes, circuit
membership, final plan and native previews are beside it. The
[layout notes](docs/croi2-functional-placement-2026-09-07.md), current-system,
hardware entrypoints and ordered guide now replace the old rigid-group advice.
Next: visually review the tighter board, refine actual signal/power paths,
close J101/C1403 and mechanical constraints, then route. Do not save an old
open editor over the disk update. No firmware work, Git staging/commit/push,
publication, procurement or live-load testing occurred.

Pre-entry log prefix: 123,107 bytes, SHA-256
`65f2728b915d94271d994ddafdf27c871778490f819b9192713d697d48c79223`.

## 2026-09-07 — Six-action avionics review; above-80-km study non-binding

Seán authorised the follow-up research from his discussion with Anav and added
an explicitly exploratory sixth action: what accurate height estimation above
80 km would require. This authorises research and review documents, not a new
parts freeze, CAD change or mission requirement.

The [review](docs/avionics-options-review-2026-09-07.md) covers radio modules,
GNSS alternatives, sensors, a CAN harness drawing and the actual CATS comparison.
The leading proposed radio upgrade is Seeed Wio-LR2021: a small solder-down SPI
module with official CAD assets and a listed US$6.99 price/in-stock indication
on the review date. E22 remains accepted. Exact revision, host RF launch,
TCXO/BUSY treatment, current-table ambiguity and driver limitations need closure
before substitution. Faster PHYs trade away sensitivity; no live-video promise
or full-rate flight-data radio requirement was added.

The selected ST/TDK IMUs already provide dissimilar low-g sensing. No sixth
sensor is proposed. The [Anav supplement](docs/sensor-configuration-review-2026-09-07.md)
preserves allocations and asks for explicit range/filter/validity/timing checks.
SAM-M10Q four-constellation 10 Hz requires the high-performance configuration
in the R05 table; TE's MS5607 extended ADC range is not its full-accuracy range.
These qualifications do not silently revise the accepted firmware contract.
Anav has not been messaged or assigned a new implementation schedule.

The CAN drawing preserves J501 pin 1 H / 2 L / 3 reference, two-node fixed
termination and no power contact. It proposes short untwist and chassis strain
relief. It is not a mating-face drawing or fabrication release: compatible
120 Ω cable part, installed length, propulsion cavity numbering and bonding
remain open. The CATS product page's 10 km flight-tested radio range does not
establish the discussed 100 km altitude rating; that claim remains unverified.

The [height study](docs/height-estimation-above-80km-2026-09-07.md) separates
real-time navigation, telemetry and post-flight altitude proof. It covers
supported high-dynamic GNSS, installed antennas, inertial propagation, ground
tracking, height reference and error budgets. DLR's published 309 km sounding-
rocket result is relevant evidence, with documented outages and specialised
configuration; it is not a qualification of an arbitrary retail receiver.
Full-envelope altitude proof remains outside ordinary Croí in the accepted
Kármán configuration. No receiver, accuracy requirement or extra PCB selected.

Executed the small standard-library calculation accompanying the reports.
Golden LoRa airtimes, distance scaling, inverse-square coast energy and
half-step convergence checks pass. In the deliberately idealised 100 km radial
coast, speed at 80 km is 617.6 m/s and time above 80 km is 129.67 s. This exposes
why a valid SAM fix at exactly 80 km cannot be assumed. It is not a HiPR flight
simulation, calibrated error bound or hardware test. Existing first-full-PCBA
testing policy remains; no separate custom evaluation-board gate was introduced.

Indexed the new documents and added a proposal-status pointer to current-system.
Corrected stale discovery text that still described Croí staging banks/rigid
groups; it now matches the already-saved placement. No CAD, symbols, footprints,
pin maps or firmware changed. No staging, commit, push, publication, procurement,
supplier contact or live-load test occurred.

Pre-entry log prefix: 127,463 bytes, SHA-256
`22c260bd8bc1eb552bbe8fd9779dc8ff073f12f6a3c6d920e54c2ce3bf453f0a`.

## 2026-09-07 — Six recommendations accepted; Wio radio installed

Seán accepted the recommendations and instructed continuation. Wio-LR2021
868/915 MHz, Seeed SKU 100058045, replaces E22. SAM-M10Q, the five sensors,
CAN connector/pinout, MCU physical allocations and Croí/Foinse boundary remain.
The sensor checklist and CAN harness recommendation are accepted; cable part,
length and propulsion cavity numbering remain open. Above-80-km work stays
explicitly non-binding. No pre-order custom evaluation-board gate was added.

Downloaded Seeed's official KiCad assets and STEP. The assets used KiCad 10
syntax; adapted them to KiCad 9 and independently checked all 22 pad locations,
numbers and sizes. Removed the supplied footprint's DNP/net-tie flags and
replaced its incomplete courtyard and pad-crossing silk. Original source and
checksums remain in `../radio-upgrade-2026-09-07/sources/` and its audit JSON.
The official STEP is retained but deliberately not linked: its compound
assembly origin has not been verified. No guessed model alignment was installed.

Replaced U4606 in the two radio sheets and PCB. Removed U4605, C4605, R4606
and R4607; disabled the unused U4604 channel. Added seven 470 Ω digital series
resistors, a 10 kΩ switched-rail BUSY pull-up and J4601 U.FL host connector.
Pad 10 is the single sub-GHz RF path; pad 13 is NC. Historical LORA_DIO1 reaches
Wio DIO5. MCU PC3/PC4 remain named/reserved but no longer drive external RF
switches. Radio bypass placement follows the changed supply contact.

Source-to-candidate checks: all 41 unrelated schematic files and both frozen
MCU CSVs byte-identical; 617 unaffected footprint states identical; module
board UUID and schematic paths preserved; all 28 rule areas unchanged.
Native results: 630 symbols, 629 footprints, 2,148 schematic pin checks,
322 architecture checks, 2,218 numbered PCB pads, 552 resolved model instances,
28 DNP parts, 488 front/141 back, 96 recorded cells, 68 native groups. The
80 × 230 mm provisional outline and unrouted state remain. No new native DRC
finding by type and implicated-item identity. Existing DRC categories remain:
36 clearance, four hole-clearance, nine drill, one USB library mismatch,
eleven text-height and one silk-overlap; 499 reported unconnected items and
the known missing-J101 parity finding. ERC has four existing errors and six
warnings: two additions identify the intentionally unused RXEN/TXEN labels.
No rule was suppressed. Radio sheet renders and the PCB export were inspected.

Promoted only 22 explicitly allowed files after verifying the live source had
not changed. Live PCB SHA-256:
`ec3b7997d8969aac0a2e591dc0dc63d387548b5474217be8d06733e34ee11dd8`.
The prior complete Croí draft remains at
`../radio-upgrade-2026-09-07/before/`; candidate, scripts, read-back checks and
promotion manifest are beside it. Foinse PCB hash is unchanged. Previous
PDF/PNG/SVG exports are explicitly marked stale for the radio revision.

Updated [Anav's handoff](docs/firmware-handoff-2026-09-07.md),
[radio contract](docs/radio-change-2026-09-07.md), ordered layout guide,
current-system and discovery records. Preserved earlier acceptance/research
records with supersession notes. Anav retains firmware implementation.
The radio still needs exact revision/clock-startup confirmation, final SPI
timing and installed RF/power tests on the first PCBA. Wio STEP alignment and
existing board release gaps remain open. This is not fabrication/flight release.
No firmware, external message, purchase, Git staging/commit/push or publication.

Pre-entry log prefix: 131,098 bytes, SHA-256
`88bb1d554cd488c6d7e290868376f3e0956c72d04fc09f1c11159a56e64ef4da`.

## 2026-09-07 — Third servo, complementary readiness and vertical SMA

Seán explicitly withdrew the USB-C placement request: the current connector was
correct and the observed issue belonged to an older version. USB schematic and
footprint remain unchanged. He accepted Jay's third servo requirement and the
one-GPIO complementary red/green readiness proposal, then authorised implementation.

Installed flight PD10/pad57 as SERVO3_PWM, LPTIM2_CH2 AF3. All other flight
allocations and the complete comms CSV remain unchanged. Existing TXU0304 A3/B3Y
now carries the third PWM; R6606 100 ohm and R6607 100k complete its boundary.
J6602 is now ten-contact Micro-Fit 430451000 with three PWR/PWM/GND triplets
1/2/3, 4/5/6, 7/8/9 and contact10 NC. This intentionally supersedes the entire
old eight-contact harness pinout. Its common 2A limit remains provisional, not
a grid-fin load qualification. All four output-energy links remain DNP.

PD7 retains its existing green LED and now drives U9101 SN74LVC1G04DBVR for
complementary red indication. Added 47k pull-down and 100n bypass. Low/reset
with valid flight supply means red/not ready; high means green/selected-profile
preflight checks passed. No armed/launch authority is implied; a stuck-high
MCU can leave stale green. Comms amber, hardware power LED and buzzer are unchanged.

J4601 is now vertical standard SMA female Amphenol 132134, preserving Wio pad10
RF connectivity and GND. J6601 pyro symbol and footprint already existed and
remain unchanged. Exact 3D bodies for pyro, new servo and SMA connectors remain
unavailable: public model attempts failed/returned404, Amphenol STEP needs login.
No browser control or substitute model was used. This is an explicit remaining
library gap, not completed model acquisition.

Native verification: 635 symbols, 634 footprints, 2163 pin checks, 346 independent
architecture checks, 2235 numbered PCB pads, 556 resolved model instances,
493 front/141 back, 99 recorded cells, 68 native groups, 28 rule areas and 28 DNP.
Four existing ERC errors/six warnings remain. No new DRC finding by type and
implicated-item identity; existing clearance/drill/library/text findings persist.
All 629 existing footprint UUIDs retained, 622 unaffected states identical and
38 unrelated sheets byte-identical. J6602 moved 3 mm upward; R6602/R6603 moved
locally to clear it; five new parts placed. Outline remains 80 x 230 mm, unrouted.
Foinse PCB hash is unchanged. Schematic and PCB previews were inspected.

Promoted only checked files after verifying live originals matched the snapshot.
Current PCB SHA256: `03bb9ba5b0731cf31ad1bf958eeb063147fd269cf90446388e2afe51e2bcaf7c`.
Recovery snapshot, bounded scripts and promotion record:
`../connector-servo-2026-09-07/`. Current-system, power contract, layout guide,
connector inputs, library manifest, checks and Anav handoff were reconciled.
The original shared-library/architecture-review input snapshots are historical;
current physical MCU CSV authority is inside the Croí board repository.
See [full revision](docs/connector-servo-readiness-revision-2026-09-07.md).
No firmware, hardware/energetic test, purchase, commit/push or external message.
Next: layout review and first-PCBA waveform/indicator/load/RF checks; exact
connector bodies and existing Nano-Fit land-pattern gap remain open.

Pre-entry log prefix: 134,777 bytes, SHA-256
`a76bce3dfeef146b194f9aefa6b89984942df742c68b350a979564f72e2d8ed0`.

## 2026-09-07 — Model recovery; remaining gaps counted explicitly

Seán flagged SMA solder/rework access beside an IMU and requested all missing
models/parts, explicitly including Foinse, LoRa, GNSS and the power module.

Installed eight model instances: Croí U4606 Wio, U4504 SAM-M10Q, BZ9001 sounder,
J6601/J6602 Micro-Fit and U503 DRB-package CAD; Foinse J201/J701 Micro-Fit.
Seeed's original radio STEP needed coordinate alignment. The buzzer came from
Same Sky's public download service. GNSS was extracted as an explicitly named
SAM-M10Q-00B from Vimdrones' public assembly and checked against u-blox geometry;
no carrier board was imported. Rejected a Boardoza download whose internal
identities say SAM-M8Q, and mismatched local generic package/crystal models.
Micro-Fit sources are manufacturer-derived community CAD, not vendor-certified
geometry. Exact source roles, transformations and limitations are recorded in
each board's library and the [recovery register](docs/model-recovery-2026-09-07.md).

Observed remaining gaps: 39 Croí and one Foinse placed physical bodies, covering
14 part numbers. Another 44 footprints are intentionally bodyless flat probes/
Tag-Connect patterns. Both J101 Nano-Fit footprints remain absent, outside those
placed-footprint counts. C1403 is still an unselected volume reservation. No
separate L-reference exists in the inspected Croí PCB; the user's inductor may
mean the TPSM63603 integrated-inductor module, but that identification is inferred.

Both native checks pass, 2235/338 numbered pads and 562/88 model instances.
DRC remains 62/24 findings with identical violation types/item identities.
Parsed boards excluding model entries are exactly unchanged: no pad/net,
placement, outline, group, rule-area, DNP or schematic change. Original PCB
hashes were checked immediately before promotion. Current hashes:
Croí `582f1b38f3ab7e2cf222722da714037cafcb8ad4c533f6b8f975dd45f24489bc`;
Foinse `fcaa39f752b3da5e984106606e324e95a72784e351fe7e7c0d5ab15a697c0698`.

SMA edge positions beside CAN were checked but collided with other cells on
one/both faces. Nothing moved. Its soldering/mating access needs a coordinated
local placement pass, not a claimed universal thermal clearance. USB stays put.

Next acquisition checkpoint: exact gated STEP downloads for the 14 remaining
part numbers, and Nano-Fit vendor land pattern, followed by geometry checks.
No browser control, registration, personal-data submission, purchase, firmware,
Git staging/commit/push or public redistribution. Recovery snapshots, downloaded
sources, hashes and scripts: `../model-recovery-2026-09-07/`.

## 2026-09-07 — Public-library model follow-up

Seán asked to find the rest. Public EasyEDA records yielded eight STEP candidates.
Installed three package models on five Croí instances: U1101 TPS2121, U1401
LM73100, Q6301/Q6401/Q6501 CSD17318Q2. Measured package/terminal geometry and
native preview checked; library CAD provenance and geometric simplifications
are explicit. No EasyEDA footprint/symbol was imported. Rejected five candidates
for height or part-identity mismatches; no generic substitute silently installed.

Croí now has 567 resolved model instances and 34 remaining physical body gaps;
Foinse remains unchanged with one gap. Eleven part numbers remain, plus the
separate missing Nano-Fit footprint on both boards. Public Samtec records and
TPSM63603 model lookup did not recover assets. Keystone contribution searches
did not locate the announced source; Nano-Fit distributor fetch failed.

Parsed board excluding model nodes is identical. Native checks pass 2235 pad
identities; all 62 DRC finding types/item identities and 499 unconnected entries
remain unchanged. Snapshot hashes checked before promoting 12 bounded files.
Croí PCB SHA256: `8357ca46c3ddcf8ff5011edf37fa0c08195efcf52d30ef2584a49ffc17b1aa87`.
No placement, routing, schematic, Foinse, firmware or external account change.
Sources, dimensions, rejected candidates and next acquisition pointers:
[follow-up register](hardware/croi2/libraries/model-recovery-easyeda-2026-09-07.md).
Recovery snapshot/check evidence: `../model-recovery-2026-09-07/easyeda-pass/`.
Next: obtain exact remaining vendor/account downloads, then validate geometry.

## 2026-09-07 — 99-cell local-routing study checkpoint

Seán requested pin-aware placement and real cell-local traces/vias across all
current Croí cells, without inter-cell wiring. Created a separate recoverable
study outside the live hardware repository; no live PCB promotion.

Observed in the saved candidate: 99 cells, 634 footprints, 2,993 trace segments,
122 vias; 78 footprints moved or rotated. Native copper connectivity finds no
open local pad groups in 86 cells (including three single-resistor cells with
no internal wiring). Thirteen cells remain partially routed. Every cell has an
illustrated before/current view and exact open-net register. This is a partial
checkpoint, not completion of every circuit's layout.

Native DRC adds zero findings over the existing 62. All 2,235 numbered pad
identities/nets, 28 DNP flags, original groups and custom clearance rules remain.
No copper connection spans different cells. Live Croí PCB SHA remains
`8357ca46c3ddcf8ff5011edf37fa0c08195efcf52d30ef2584a49ffc17b1aa87`.
Foinse, schematics, firmware and external services were not changed.

Pin-order corrections cover U6802 support, three LDO support networks, buck
support, INA differential filtering, HSE load-capacitor corridors and three TXU
input bypass capacitors. Native connectivity is not electrical-layout approval:
power/return paths and 0.125/0.2 mm study widths remain provisional; RF/USB,
Kelvin geometry, quiet returns, thermal implementation and manufacturing review
remain open. No claim of 99 manufacturer-reviewed or production-ready cells.

Next: close the 13 listed partial cells, then perform the per-family electrical
layout review. Do not promote this candidate as a finished board.
[Study inventory, diagrams and native evidence](../local-routing-2026-09-07/START-HERE.md).

## 2026-09-08 — evening review: readable architecture first

Authority: Seán's instruction in this task after the evening team discussion.
Reviewed all 74 stream records in the rolling eight-hour window ending
2026-09-08 00:58:44 Europe/Dublin, including complete recording transcripts.
Private recordings and unrelated personal material are not copied here.

The 7 September 22:34 recording establishes the relevant sequence: external
GNSS and external switches at 00:30–00:33; short domain explanations at
00:56–01:14; connected schematics and schematic/PCB cross-selection at
01:15–01:31; independent reading before joint review at 01:32–01:33.
Quoted BPS hardware is a comparison, not authority to duplicate its design.

Decided:

- Publish the readable documentation baseline to the existing HiPR review
  branch. Retain the earlier research; remove contradictory repetition from
  the current entrypoint.
- Add a short architecture layer explaining the actual circuit, rationale,
  alternatives, drawbacks and remaining questions for each domain. Seán and
  Anav read independently before discussing it; Arnav can test its readability.
- Implement an external GNSS antenna arrangement for the carbon airframe,
  external power-switch connections on Foinse and standalone Croí, and explicit
  separation between ordinary power control and physical energetic arming.
  Exact circuit changes require a checked implementation record.
- Make schematics genuinely wired and readable. Retain symbol UUIDs, MCU pins,
  footprint assignments and PCB paths; prove any electrical delta separately.
- Freeze automatic PCB arrangement and routing. This supersedes the previous
  routing-study entry's immediate next step. Seán owns final layout; Anav owns
  firmware. Do not restart all requirements or impose a weekly review gate.

Observed documentation checkpoint: current-system reduced from 1,303 to 185
lines; its previous body is preserved verbatim in `docs/history/`. Added one
overview and eight short domain chapters under `docs/architecture/`. The new
reading path is self-contained; older records may retain clearly labelled
workspace-local CAD/research links. Publication excludes child hardware repos,
raw transcripts, third-party PDF/image dumps and private correspondence.

At this checkpoint the new electrical changes are still pending. Baseline CAD
is Croí 43 sheets / 635 physical symbols and Foinse 11 sheets / 101 symbols.
Equivalent redraws are being checked in scratch before any live promotion.
The shared preregulator remains a common failure point to discuss; no extra
processor, display, boost converter or generic exposed I²C connector was
authorised by the BPS comparison.

## 2026-09-08 — readable CAD and installation changes installed

The preceding documentation baseline was pushed as `bd3c28d` to
`docs/reliability-review-execution`. No child hardware repository was published.

Installed the checked readable schematics in both local board projects: Croí
44 pages / 643 physical symbols / 642 footprints; Foinse 12 / 113 / 112.
Circuit pages now explain purpose and connections and show local wiring.
The 56-page export set was rasterised and visually checked for clipping;
detailed circuit views were inspected during redraw. Digital zoom is needed
on large sheets. This is not a claim of manufacturing-ready drawing polish.

The explicit electrical delta is MAX-M10S external passive GNSS reception with
vertical SMA/RF protection, and independent external maintained source-enable
contacts on standalone Croí and Foinse's two branches. Exact parts, pins,
limitations and tests are in the
[installation record](docs/installation-change-record-2026-09-08.md).
Anav's handoff and the power contract carry the same change. The PPS/SAFEBOOT
startup constraint remains; no MCU allocation or firmware ownership changed.

Native exports were rechecked after installation. Croí: 2,179 schematic pins,
381 architecture checks, the original four ERC errors/six warnings. Foinse:
306 pins, 117 boundary checks, zero ERC findings. Independent symbol/path/net
checks and saved-board library/geometry checks pass. Native schematic/PCB
parity reports only the existing unassigned Nano-Fit J101 on each board.
GUI cross-selection itself was not exercised. Host replay tests: all 12 pass.

All original PCB positions, angles, sides, UUIDs and existing copper remain.
U4504 intentionally changes package at its previous origin. Eight Croí and
twelve Foinse additions are staged outside the outlines, deliberately ungrouped
for manual integration. The original groups are retained. Eight SAM-specific
rule areas and two obsolete custom rules were retired; 20 Croí rule areas
remain. Native DRC: Croí 61 findings, previously 62; Foinse 24 unchanged,
plus unrouted connections. No DRC exclusions were added to disguise findings.

Scratch redraw checks caught and corrected passive-orientation/connection
mistakes before promotion. Readability and connectivity are separate checks;
neither proves analog performance. Full pre-promotion working-file recovery
copies and an exact changed-file/hash ledger remain in the workspace-only
`readable-schematics-2026-09-08` study directory. Child READMEs/status pages are
current; their earlier complete text remains in each child's history folder.

Open: physical energetic arm assembly, all 28 Croí DNP safeguards, Nano-Fit
lands, C1403 selection, remaining models, existing DRC findings, switch/cable
fault tests and installed antenna/RF/power qualification. No initiators, live
load testing, purchases or hardware publication were performed. Next: independent
reading and joint circuit review, then Seán's layout and Anav's firmware work.

## 2026-09-08 — restore research depth to the architecture chapters

Seán found the GitHub architecture chapters too sparse for the flight-computer
team review. Expanded the overview and all eight domain chapters using the
6 September architecture research and 7 September follow-ups, reconciled with
the 8 September installed changes. The concise current-system remains the
orientation; the architecture pack now carries the substantive design argument.

Recovered material includes the H563/H573/lockstep/radiation-oriented comparison,
ECC memory consequences, buck/LDO and hold-up tradeoffs, output fault boundaries,
servo supply alternatives, Hall/shunt/IMON comparison, indication and timekeeping,
radio/GNSS shortlists, airtime/sensitivity calculations, each sensor's range and
timing limits, NOR capacity/commit throughput, battery-energy assumptions,
conditional propulsion conversion and the interboard connector audit.

This is evidence curation, not a new component-selection decision or live market
survey. Dated prices stay dated; desk calculations are not measurements. The
original sensor study checked a selected suite and meaningful architectural
alternatives but did not exhaustively benchmark every competing sensor. That
coverage limit is explicit. Historical SAM/E22/two-servo/coupon-first language
does not override the installed MAX/Wio/three-servo/first-full-PCBA baseline.

Manufacturer references are placed beside the claims they support; the pack
indexes deeper records already in the umbrella. No raw research/transcript dump,
private correspondence or child hardware was added. Checked 121 local links and
section anchors across the pack and entrypoints; no missing targets found.
No CAD, pin allocation, firmware, tests or qualification status changed.

Next: Seán, Anav and Arnav can review the reasoning within the same GitHub reading
path, then raise specific circuit or evidence questions rather than reconstructing
the design rationale from old workspace reports.

## 2026-09-08 — track both board projects in the monorepo

Seán explicitly clarified that Croí2 and Foinse2 are directories in the Ogma2
monorepo and asked to publish the updated schematics. This supersedes the
earlier independent-local-repository arrangement; no submodules are used.

Both nested repositories had no commits or remotes. Their Git metadata was
moved intact to a workspace-only recovery directory, not deleted. Active CAD
stays at `hardware/croi2/` and `hardware/foinse2/`. The monorepo now includes
their native projects, schematic sheets, PCB files, local symbol/footprint/model
dependencies, provenance/licence files, reading PDFs and verification reports.
Editor state, caches, backups and scratch output remain excluded.

Source paths in provenance/export metadata were made workspace-relative for
publication. Electrical CAD and vendor model bytes were not changed. The
existing manufacturing/qualification limitations remain; publication does not
make either board ready for PCBA or flight. Root and board instructions now
describe the monorepo. Earlier log entries retain the old arrangement as history.

A clean checkout of the staged tree resolved both local library tables and all
160 recorded library asset hashes. Fresh KiCad netlist/ERC exports and each
board's schematic checker passed with the existing documented ERC baseline.
No Git submodule entries were present. Vendor model bytes are preserved and
treated as binary for review; about 36.7 MB of files is included in this import.

## 2026-09-11 — extract the 10 September joint architecture sessions

Seán requested a complete ten-hour Stream read and maximal extraction of the
Ogma2 discussions, explicitly prohibiting schematic/PCB changes until the
final stack is authorized. Read the naming discussions and both complete
technical recordings with Seán, Anav and Arnav. Created the
[source-backed session review](docs/architecture/2026-09-10-session-review.md)
with recording timestamps, source locators, observations, changing positions,
clarifications, candidate learning projects and unresolved review gates.

Recorded Burrito/Croí2, Churro/Foinse2 and Fajita/propulsion as working spoken
names. No CAD/file/net renaming. Reopened requirements include local servo
count, central versus autonomous remote actuation, CAN trunk/peers/termination,
MCU sizing by role, optional-rail purpose, operator indications and pre-trigger
logging. Existing hardware and interface contracts remain the preserved draft,
not final-stack approval. The energetic mechanism discussion was deferred,
not accepted; existing inhibits, DNPs and qualification limits remain.

Updated current-system, entrypoints, every architecture chapter and the review
procedure to expose the new review state and explain jobs/mechanisms before
part inventories. Added responsibility, power and recording diagrams. Retained
the earlier detailed research and dated implementation facts. Distinguished
reported ground-recording capability from verified implementation, current
draw from physical outcome, and interrupted-write recovery from mechanical
crash survival. Captured the separate experimental payload-carrier direction
without enlarging the flight core or assigning new people to flight-critical work.

No schematic, PCB, firmware or controlled electrical contract was changed.
No fabrication, energetic testing, flight, purchase, commit or publication was
authorized by this pass. The pre-existing AGENTS.md edit is unrelated and
preserved. Validation of the documentation is recorded in the task handoff;
the earlier CAD/ERC/DRC results were not rerun or represented as new results.

Documentation checks: whitespace/diff check passed; 170 current/new local links
and anchors resolved across the 20 touched documentation files. No hardware
diff. A wider history scan found four pre-existing broken links under
`hardware/Ogma2/`; historical entries were left untouched rather than rewritten.

## 2026-09-11 — rebuild the reading pack for iterative whole-system sessions

Seán clarified that extraction and annotations were insufficient: the next
session must read the improved whole architecture, with earlier confusion
resolved in the text and diagrams themselves. Rewrote all nine main chapters
around functions, mechanisms, ownership, failure boundaries, retained choices
and unresolved alternatives. Removed component designators from the main
reading text. Preserved complete earlier chapters, calculations and detailed
part references in the linked implementation-reference directory.

The pack now starts at its overview, not the session extraction. Updated the
entrypoints and review procedure: read the whole system, capture discussion,
rewrite the affected explanation and diagram, reconcile the whole pack, repeat.
The operating procedure distinguishes this mode from a bounded single-section
review. No technical proposal became accepted merely through this rewrite.

Checks: all 14 Mermaid diagrams rendered in a local browser preview; inspected
the power and remote-actuation comparison layouts, then improved the latter
to stack the alternatives readably. Checked 266 resolving local Markdown links
across changed/new documents; the same four pre-existing historical broken
links remain. Main chapters contain no component designators. Diff whitespace
checks pass. No hardware or firmware edits; pre-existing AGENTS.md changes
preserved. No commit or push.

Next checkpoint: begin the next joint session at chapter 0 and work through
chapter 8. Capture both architecture decisions and presentation failures for
the next revision. Final-stack authorization remains required before CAD work.

## 2026-09-11 — investigate MCU pin pressure rather than defer the question

Seán requested the actual resource investigation and visible allocations in
the MCU chapter. Exported a fresh KiCad XML netlist without changing CAD;
checked all 200 allocated physical pads against their CSV logical-to-physical
net mappings. All passed. Added a read-only audit utility, grouped source-backed
tables and two inline Mermaid allocation diagrams.

Flight uses 79 of 80 port pads, with PC13 deliberately quiet; the other 20 pads
serve supply/reference/core-capacitor/reset/boot functions. Comms has 27
externally connected port pads, two labelled-but-unused legacy radio pins,
two unfitted LSE reservations, one quiet reservation and 48 other unused ports.
The initial “29 connected” reading counted the legacy radio labels; inspecting
their single-node nets corrected that distinction before final documentation.

Recommendation, not acceptance: compare H563 LQFP64 for comms, retaining the
same peripheral choices except USART3 TX/RX moves to PC10/PC11. Desk-checked
package availability and AF mapping against ST's tables. A smaller H503-class
device raises a concrete RAM/service-buffer question. Price, actual power,
target firmware fit and timing remain unmeasured. No target firmware build was
found in this repo; no synthetic empty build substituted for the actual work.

The [audit](docs/mcu-pin-capacity-audit-2026-09-11.md) records counts, port groups,
candidate mapping, savings and remaining checks. The main reading chapter now
explains why sensor isolation and output supervision consume so many pins.
No pin CSV, schematic, PCB or firmware was edited. No commit or push in this pass.

Validation: all 16 reading-pack Mermaid diagrams render; inspected both new
allocation diagrams locally. The read-only audit passes all 200 pads and rejects
an intentionally mismatched mapping in an in-memory negative test. Local links
and diff whitespace checks pass.

## 2026-09-11 — power, recording and CAN desk analysis

Seán authorized the three follow-on analyses after the MCU audit. Updated the
same reading chapters rather than leaving the findings solely in an appendix.
The [supporting audit](docs/power-recording-can-audit-2026-09-11.md) and read-only
budget script preserve inputs, calculations, source status and limits.

Observed in the unchanged schematic/netlist: optional power also feeds CAN,
the sounder and DNP continuity-test paths. The prior simplified picture omitted
these. Local current monitoring shares AUX. NOR/CAN are not on held flight
power; processor hold-up cannot establish emergency-flush capability.

Calculated: 800 µF effective, 204 mA and an assumed 0.25 V usable fall gives
0.98 ms; actual margins remain unmeasured. At 96,672 B/s, 128 KiB is 1.356 s,
not the older ~1.38 s. After the existing mission budget and 64 MiB reserve,
20,738,816 bytes remain, roughly 214.5 full-rate seconds. Single-lane NOR
transfer is not ruled out by the simplified program/transfer budget.

Recommendations only: retain the optional rail; use continuous full-rate
prelaunch recording with a proposed ten-second lead-in and bounded pad duration;
compare central control first for a 100–200 Hz remote-actuator scenario. CAN
traffic tables explicitly assume message counts/background traffic. No average
occupancy is presented as a latency proof or accepted actuator requirement.

Checks: arithmetic assertions pass; 66 local links resolve; all 16 Mermaid
diagrams render, with revised power/recording drawings inspected locally.
Main chapters retain no component designators. Diff whitespace passes. Croí
schematic and PCB hashes match their checked native snapshot. Macronix direct
PDF retrieval failed; indexed manufacturer timing text matched the prior study,
and that evidence limitation is recorded. No hardware, firmware or interface
contract edits; existing AGENTS.md changes preserved. No commit or push.

Next checkpoint: review these recommendations during the next whole-pack pass.
Actuator age/jitter and message inventory, actual load/hold-up measurements and
implemented recording format remain the discriminating evidence. Final-stack
authorization remains a separate gate.


## 14 September 2026 — integrate 13 September architecture review

Fetched origin successfully using a clean shell and fast-forward checked
`docs/reliability-review-execution`; local and remote both at
`695b6779faa45ee62949164e82c375551da11e83`. No incoming changes were missing.
Seán authorized documentation updates after remote retrieval.

Added the [13 September source-backed review](docs/architecture/2026-09-13-session-review.md)
from preparation, both complete meeting recordings, the drive reflection and
subsequent corrections to the earlier model response. Preserved source roles,
recording times, decision status and the distinction between interest and
accepted work ownership. No raw personal transcript was copied into the repo.

Updated the reading pack, current-system, review procedure and indexes. Recorded
two local servo channels and CAN FD as review directions while preserving CAD
and electrical definitions. Corrected pin-role explanations, rail alternatives,
hold-up terminology and diagnostic inventory. Marked chapters 6–8 unreached.
Added interface reconciliation notices without changing electrical contracts.

Validation: relative file targets resolve and Markdown fences balance across
changed documentation; diff whitespace checked. Existing Mermaid bodies are
unchanged, so no new diagram render was required. No hardware or firmware test
was run: those files were not changed. Existing AGENTS.md edits preserved.
No commit or push. Next checkpoint: resolve open choices and complete chapters
6–8 before final-stack authorization and CAD/interface reconciliation.


## 18 September 2026 — correct incomplete meeting extraction

Seán identified that the prior integration missed explicit meeting requests and
requested Luna crawls of the full meeting and subsequent reflections. Completed
independent crawls of A, B (including adjacent LTS), preparation and reflections;
reconciled transcript guesses against existing pin/netlist evidence. Added the
[full change ledger](docs/architecture/2026-09-18-meeting-change-ledger.md), with
chronological findings and completed/partial/open deliverables. The previous
summary captured themes but did not complete the requested transformations.

Concrete correction: B 00:07 requested actual ordered protection elements.
Replaced chapter 2's abstract power diagram with source-entry, regulator and
load paths traced through the preserved netlist. Corrected startup-bias source,
made load switches distinct from current limiters, and showed the hold-up
capacitor as a side connection. Clarified servo back-power and local recording;
marked the narrow MCU recommendation challenged and removed the stale claim
that the energetic review was deferred. Added an evidenced understanding marker.

Validation: all three new Mermaid diagrams parse. Browser rendering was not
completed because the expected browser executable was unavailable; no visual
render claim is made. Relative file targets and Markdown fences checked in edited docs and new log
entries; `git diff --check` passed. A pre-existing historical log link to
`hardware/Ogma2/schematic-status.md` is broken and remains outside this edit. Hardware, firmware and existing AGENTS.md edits were
not changed. No commit or push. Outstanding research, external requirements,
operator-indicator mapping and physical tests remain explicitly open in the
ledger rather than being counted as completed by summarization.

## 18 September 2026 — remaining desk investigations for next design review

Seán requested remaining investigations before the next afternoon review and
asked to conserve usage. Reused retrieved meeting evidence and pin/netlist audits;
batched manufacturer research without additional agents.

Added [review investigations](docs/architecture/2026-09-18-review-investigations.md)
and linked the answers from each relevant chapter, indexes and the change ledger.
Includes MCU shortlist and selection rationale, per-function pin justification,
PC13 erratum, rail alternatives, source thresholds versus proposed operating
acceptance points, bounded comms logging, RSSI direction, GNSS limits, proposed FD
traffic/timing envelope, servo power example, partial-power behavior, indicator
connections, reset examples and a discriminating test matrix.

Material new evidence: manufacturer MAX-M10S specification includes ≤4 g and
500 m/s limits as well as 80 km; low altitude alone does not qualify boost aiding.
ST ES0565 confirms PC13/LSE crystal limitation on LQFP. TI TXU0304 supports the
stated powered-off boundary under specified conditions. Recommendations remain
proposals; no part, pin, bus rate, supply or output-circuit change was implemented.

Checked FD planning arithmetic (13.3%, 29.2%, 55.7% for declared scenarios),
logging-capacity subtraction, hold-up and stall-capacitance arithmetic. Checked
74 relative file targets in current-system/architecture documents, balanced
Markdown fences and diff whitespace. No physical tests claimed. Manufacturer
price table lacked comparable quotes; U575 direct page retrieval failed, so its
headline shortlist data uses the official indexed summary. New-family AF maps,
actual actuator/peer inputs and bench validation remain open and named.

Next review: use the decision table, resolve mission/interface assumptions,
assign accepted owners for external inputs/tests, then continue chapters 6–8.
Existing AGENTS edits and all CAD/firmware preserved. No commit or push.


## 19 September 2026 — connected component proposal for joint review

Seán authorized turning the latest architecture review into a concrete, concise
component proposal. Reworked the existing architecture index and nine chapters
in place: connected diagrams, exact retained/proposed parts, short reasons,
alternatives and named remaining checks. Updated entry points and review
procedure; marked the earlier three-rail recommendation superseded by this
proposal. These recommendations are not accepted architecture or CAD changes.

Proposed H563VIT6 flight / H563RIT6 comms, with a complete 64-pad comms map;
two 3.3 V LDO domains with the independently switched comms branch downstream;
two local servo interfaces; continuous prepared recording and streamed service
transfer; a bounded CAN FD proposal and first radio interoperability settings.
Retained the existing sensor and recorder parts. Selected a specific hold-up
capacitor candidate with explicit footprint/environment checks still outstanding.

Native-netlist tracing corrected an important detail: the comms enable gate is
a battery-dependent selector, not a simple OR. Battery operation retains flight
control even with USB connected; USB-only service forces comms power on. Checked
that the 64-pin MCU internally bonds VDDUSB to VDD. Numerical checks cover
current-limit selectivity, the downstream switch's DC voltage budget, LDO loss,
hold-up, logging capacity and ideal service-download time. Static budgets do not
prove fault-transient behavior or physical qualification.

Validation: manufacturer-source and native-netlist review; all 11 Mermaid
diagrams rendered in the local browser, with overview and power layouts visually
inspected. Added reproducible source-enable, pin-map and budget checks in
`docs/calculations/component-proposal-checks.py`; they pass. Checked edited
Markdown file targets, fences and diff whitespace. The pre-existing broken
historical log link remains outside this change.

Remaining: the recovery/staging output implementation is unresolved; actual
actuator, antenna/harness and vehicle peer inputs still constrain final choices.
Board layout, dynamic power/fault behavior, throughput and environmental
qualification require implementation and measurement. CAD, firmware, installed
interface contracts and pre-existing AGENTS.md edits preserved. No commit/push.


## 19 September 2026 — connector and arming review restored

Seán identified missing explicit treatment of FC and energetic short-to-arm
connections. Added a dedicated connector inventory and operator-boundary diagram,
linked from the review index, overview, power, output, status and servo pages.
Native netlist and power contract confirm J103 is a maintained electronic battery
enable, with USB service possible when open. The physical output-arm assembly
remains unresolved; neither arm-sense inputs nor J6601 define that assembly.
No new energetic wiring or jumper assignment introduced.

Flagged that the proposed six-contact servo connector matches the output-harness
family/contact count: mis-mating prevention must precede acceptance. CAD and
interface contracts unchanged. Markdown links/fences and diff whitespace checked.


## 19 September 2026 — review-surface and reasoning correction

Seán rejected another partial documentation fix and requested a full pass against
the actual meeting criticisms. Replaced the overview with one review surface
containing source and branch power drawings, signal map, connector inventory,
operating states and consequential choices. Supporting chapters retain pin maps,
calculations and sources. No new summary/report added to the reading path.

Corrected recommendations: withdrew the six-contact servo-harness substitution;
retain ten-contact 430451000 with two used groups. Restored remote control split
to undecided pending mechanism timing. Replaced generic power-reliability claims
with one/two/three-rail consequences for named faults, acknowledging the absence
of comparative failure-rate evidence. Corrected monitoring I2C3 label to I2C4
from the flight pin CSV. Comms cycling preserves already-enabled NOR/CAN branches.

Brought MCU workload/headroom/alternatives and control-pin purposes, receiver-owned
RSSI in both directions, shared-versus-independent comms-recording consequences,
and operator indication/readback into the active chapters. Existing understood
material remains available; no new team acceptance/comprehension is inferred.

Output circuitry and physical energetic arming remain incomplete; this revision
does not claim to have designed that assembly. Actuator/peer/antenna inputs and
physical validation remain distinct from completed desk checks.

Validation: source/pin and arithmetic checks; current Markdown target/anchor and
whitespace checks. Browser render checks recorded below after final inspection.
CAD, firmware, installed contracts and existing AGENTS edits untouched. No push.

Final validation: all 14 diagram instances render across 11 preview pages;
overview source-path layout visually inspected. 141 current file/anchor references
pass, as do proposal arithmetic/pin checks and diff whitespace.


## 19 September 2026 — visible justification links

Added opening question-to-source maps to MCU, power, servo, service, RF, sensor,
vehicle-link and connector chapters. MCU package and control-pin arguments also
link directly to the relevant audit sections beside the claims. Links distinguish
current proposals/calculations from dated rationale; the older MCU audit now
links back and flags its superseded whole-block buffering assumption. No new
technical selections. Local file/anchor validation and diff checks pass.


## 22 September 2026 — whole-system schematic-readiness audit

Seán requested a comprehensive pass intended to make the next review a closing
architecture review: test every section against schematic handoff, with special
attention to energetic outputs, Churro and whole-system dependencies. Fetched
`docs/reliability-review-execution`; HEAD and remote were both `9a8c2a2` at audit
start. No team acceptance or final-stack authorization inferred.

Updated every active chapter with handoff status and closure requirements. The
overview now joins those statuses, named failure consequences and five closing
decisions. Added linked supporting evidence in
`docs/architecture/2026-09-22-schematic-readiness.md`; it is optional supporting
material, not another sequential reading assignment.

Concrete changes:

- Included LDO/divider/leakage/switch corners and supervisor release hysteresis.
  Proposed 31.9 kΩ / 10 kΩ service divider, both 0.1%, for 3.352 V: calculated
  comms release margin at 300 mA improves from 20.5 to 75.8 mV before further
  wiring/transient loss. Flight remains 3.296 V. Added a proposed 50 mV loss
  allocation; neither load allocation nor dynamic margin is measured.
- Separated USB bootstrap/readback budgets from battery operation. Native
  preconfiguration limit is 50–100 mA; configured range about 387–491 mA.
  The full 2.4 W allocation would need about 649 mA in the stated USB example.
  Defined restricted proposed load modes, startup/inrush and permission withdrawal.
- Audited every local limiter against aggregate service protection. Conservative
  NOR-fault allocation leaves only about 23 mA against aggregate minimum. Made
  source-cycle-only aggregate recovery and simultaneous loss of comms/NOR/CAN/
  monitoring explicit. Separate regulators still share the upstream converter.
- Expanded Churro's actual two-source circuitry, protections, monitoring and
  connectors. Distinguished autonomous protection from AUX-powered telemetry;
  identified series-protection, common-return, pack/fuse/load and NTC-lead gaps.
- Bounded recording-format/footer overhead and combined-rate staging duration.
  Conservative spare beyond the 64 MiB reserve is 6,452,736 bytes; the larger
  17,918,656-byte figure requires footers to fit the original framing allowance.
- Separated directly observable rail/status signals from unavailable or inferred
  state; added package, clock/reset, service, RF and installed-harness handoffs.
- Distinguished the existing three-channel output draft from a completed
  operational subsystem. Output requirements, physical arm assembly and responsible
  engineering assessment remain a design blocker. Preserved DNP safeguards;
  supplied no firing-circuit design, component values or arming wiring.

Validation: fresh native KiCad exports match all tracked pin/net assignments and
reference/value/footprint tuples for both boards (Burrito 2,179 pins / 643
components; Churro 306 / 113). All 44 Burrito schematic hashes match the saved
check report. Updated component/pin/calculation checks pass; 188 current Markdown
file/heading references and fences pass; all 14 diagrams render across 11 preview
pages. Overview and revised voltage-margin table visually inspected. Diff
whitespace passes. Existing ERC/DRC counts are dated evidence, not rerun results.

Remaining: D1–D5 acceptance; actual output/actuator/source/installed-interface
inputs; implementation, layout and first-full-PCBA measurements. Full Macronix
PDF retrieval remained unsuccessful; indexed primary timing evidence stays
labelled as such. CAD, firmware and controlled interfaces unchanged. Pre-existing
AGENTS.md changes preserved. No commit or push.

## 22 September 2026 — concrete capture baseline and placement handoff

Seán asked the model to synthesize the remaining choices, with justification,
rather than return another list of team research tasks. He clarified the target:
after his future green light, Codex captures schematics and places components;
Seán routes. Anav retains firmware implementation. That division of work is now
explicit in the capture specification, current-system and review procedure.
It does not lift the present CAD hold.

Added `docs/architecture/schematic-capture-spec.md`, a proposed flight pin map
and a discoverable justification index with power, Churro, recording/service and
interface/installation rationale. Reconciled all active chapters and drawings.
Preserved the earlier same-day audit with an explicit supersession notice.

Recommendations and their reasons:

- Retain three LDOs. The two-rail candidate shared a comms-regulator fault with
  loss of logging/CAN, contrary to the useful FF-01 boundary. Keep U1501/U1601
  upstream of their original regulators; use 66.5 kΩ / 49.9 kΩ limits respectively.
  Reallocate only flight PD10 to SERVICE_POWER_EN, including the off-default
  pulldown; give service recovery a bounded, sequenced restart.
- Set all three TPS7A91 dividers to 31.9 kΩ / 10 kΩ, 0.1%, nominal 3.352 V.
  Calculated 3.310–3.394 V corners leave ~116 mV static supervisor release margin,
  ~66 mV after the proposed 50 mV healthy-loss allowance. Upstream switch drop
  belongs in LDO input-headroom analysis, not another output-voltage subtraction.
- Allocate 200/300/200 mA flight/comms/services. The documented conservative
  logic endurance calculation gives 29.69 Wh for 8 h + 4 h. Propose a 2S 8 Ah
  reference source with ≥30 Wh usable; usable fraction, efficiency and recovery
  load are explicit assumptions. Actuator energy is additional. USB retains
  distinct restricted bootstrap/configured/suspend behavior.
- Define Churro's AV 3 A / PROP 2 A continuous interface envelope and exact
  source-fuse/holder assembly. Select Vishay probes, REF3325 bias, ADG7421F
  protected external leads, connector TVS, filters and diagnostic windows.
  These are proposed electrical boundaries, not qualified pack/thermal/fault
  results. Protection remains autonomous and monitor loss remains observable.
- Keep two bounded raw-2S, 3.3 V PWM interfaces, 1.5 A combined normal allocation;
  retain local control, add no remote actuator node. Keep existing Classical CAN
  commissioning while documenting a coordinated FD migration separately.
- Replace the cross-sector NOR commit candidate with 15 data pages plus one
  footer per 4 KiB sector. Define footer/CRC/epoch, recording region, preparation
  and throughput target. Conservative storage leaves 5,689,344 bytes within the
  192 MiB region; its last 64 MiB remains reserved. Worst-case block-erase
  preparation is 102.4 minutes plus verification, explicitly outside flight boot.
- Define exclusive source population variants, retained harness controls, passive
  RF reference test assemblies and placement delivery criteria. Located the exact
  Molex 1053111102 sales drawing; footprint construction is now an assigned
  implementation task, not an unanswered request for the team to find the source.

Evidence: native netlists checked for divider values, limiter EN connectivity,
existing ADC filter nodes and unused 6200-series references. Primary TI, ADI,
Vishay, Molex, Littelfuse and Taoglas documents support the new choices; sources
are linked beside the rationale. The complete manufacturer-authored Macronix
Rev 1.0 mirror was inspected, while the exact Rev 1.1 source remains limited to
indexed manufacturer text; that distinction is explicit. No bench result is
inferred from component ratings or desk calculations.

Validation: proposal calculation script passes, including both complete MCU maps
and the single changed flight pad, rail/limiter/energy corners, storage/CRC and
probe-transfer checks. All 266 relative file/anchor references across 22 active
or supporting pages pass. Seventeen preview pages render, with all 15 diagrams
valid; updated three-domain power and Churro temperature drawings visually
inspected. Diff whitespace passes. Native CAD, frozen hardware pin CSVs, firmware
and controlled interfaces remain unchanged; no new ERC/DRC or hardware run.
Pre-existing AGENTS.md edits preserved. No commit or push.

Remaining boundary: the energetic-output/physical-arm design is incomplete and
excluded; DNP safeguards remain and no firing-circuit design or arming wiring
was supplied. Ordinary electronics choices now have a concrete proposal for
acceptance. Later physical qualification, owning-peer agreement and routing/
manufacturing release remain distinct from authorizing capture and placement.

## 22 September 2026 — capture-specification sanity check

Seán requested one sanity pass. Corrected documentation and checks; no capture
or placement was authorized or performed.

Found a material weakness in the previous map validation: it checked allocation
and CSV structure but retained functional shorthand from the frozen input CSVs.
That shorthand was not an exact electrical net list. Following it literally
could bypass partial-power boundaries or connect ADC pins to raw measured rails.
Corrected both proposed maps against the native Burrito netlist:

- Comms UART retains CC_COMMS_TO_FLIGHT / CC_FLIGHT_TO_COMMS at U4301;
  USB configuration, battery-valid and fault reporting retain their CC_ nodes.
- Flight ADC pins retain the actual ADC_ front-end nodes. Both processors retain
  their separate VDDA, clock, debug and status nets. Unused pads use NC as an
  instruction, never a shared electrical net.
- Only flight PD10 changes functional allocation; the comms UART migrates from
  PD8/PD9 to PC10/PC11 with the package change. Other corrected names preserve
  existing connectivity. Frozen hardware CSVs remain unchanged.

Extended the calculation checker to compare every proposed MCU connection to
native electrical nodes, including the migration and combined analog-supply
pads. The earlier log's successful map check must not be read as proof that its
old net-name aliases were safe to use directly for capture.

Other corrections:

- ADG7421FBCPZ-RL7 package is CP-10-16, not CP-10-17. Verified the official ADI
  Rev 0 ordering guide and outline, p. 30; ten signal-pin assignments unchanged.
- REF3325 input C6201 becomes 1 µF, matching TI REF33 Rev I §8.1/§8.4 bypass
  guidance. Output C6202 remains 1 µF. Both capture and rationale tables agree.
- Made third-servo removal explicit: remove R6606/R6607, disconnect the third
  connector group, ground unused U6804 A3 and leave B3Y unconnected. Other
  terminations and DNP safeguards remain as before.
- The proposed 100 ms service-off interval is a bench starting value, not proof
  of peripheral reset. Released timing requires measured discharge and restart.
- Logger extraction preserves valid sectors after gaps; restart cannot trust a
  lost RAM cursor or overwrite data speculatively. Cursor recovery is bounded
  background work; flight proceeds with recording unavailable until safe.

Validation: all 164 proposed MCU pads pass native-node comparison; the existing
rail, limiter, energy, recording and probe calculations pass. All 267 relative
file/heading references across 22 pages pass. Regenerated 17 preview pages;
inspected revised capture, MCU and Churro pages, including MCU diagram rendering.
Whitespace checks pass. Native CAD, firmware and controlled interfaces unchanged;
no new ERC/DRC or bench result. Pre-existing AGENTS.md changes preserved. No commit
or push. The separate incomplete energetic-output/physical-arm scope remains
excluded; this pass does not grant a full-platform capture green light.

## 29 September 2026 — private review-branch publication

Seán authorized pushing the latest documentation to the existing private review
branch for the departmental introduction. Repository visibility and access remain
unchanged; he will grant access individually. This is publication of a proposed
review baseline, not acceptance of its architecture or authorization to change CAD.

Included the 22 September readiness audit, concrete capture specification,
justifications, corrected proposed MCU maps, numerical checks and reconciled
reading entrypoints. Preserve the pre-existing AGENTS.md working-tree edit outside
this documentation commit. No hardware, firmware or controlled interfaces changed.

Pre-push checks: all 164 proposed MCU pads agree with native electrical nodes;
rail, current, energy, recording and probe calculations pass; all 267 active
file/heading links pass. Four broken links in older log entries already existed
at the parent commit and are retained as history. Their former hardware/Ogma2
paths refer to files now under hardware/croi2; no new active-document link uses
those old locations. No credentials, raw transcripts, private correspondence,
temporary previews or machine paths were found in the intended changes.

The branch-relative docs/architecture/00-overview.md remains the intended QR
entrypoint. Access requires permission to the private repository. Energetic-output
and physical-arm design remains incomplete and excluded from the capture proposal.


## 30 September 2026 — full-repository sanity pass and illustrated system tour

Seán requested a full sanity audit and a digestible picture of the boards, power/
data topology and connector families. He reported Anav's proposed shared low-side
switch with one high-side switch per energetic output, explicitly as a
recommendation. Recorded it as reported/unreviewed/unaccepted; no primary design
note was inspected. Existing DNP safeguards and unresolved arm assembly remain.

Fetched remote state. Review branch HEAD f18141e equals origin; main remains the
older f81e6a6 baseline. Inspected the full tracked tree, controlling documents,
interfaces, both native CAD projects, local dependencies and verification tools.
Added docs/architecture/system-tour.md and 2026-09-30-repository-sanity.md, indexed
from the current entrypoints. The tour separates September 22 proposals from
September 8 CAD, includes source-backed manufacturer connector images and makes
external Fajita/groundstation/recovery ownership explicit. Clarified the dated
firmware handoff and its nonportable historical research references.

Fixed the obsolete Foinse check_schematic_full.py copied-MCU body by delegating
to the canonical MCU-less checker while preserving native pin helpers/CLI. Both
entrypoints now return the same 113 components, 306 pins and 117 assertions;
negative merged-branch detection remains. Corrected two active manifest links.
Labelled the older budget tool's September 11 scenarios as historical rather
than silently changing their ledger.

Fresh KiCad 9.0.6 netlist/ERC/DRC exports were written to temporary audit paths,
not tracked evidence. Ref/pin/net maps equal saved native outputs. Croí: 643
components, 2,179 pins, 381 assertions, 28 DNP preserved; ERC four errors/six
warnings, DRC 61 violations plus 499 unconnected items and missing J101. Foinse:
113 components, 306 pins, 117 assertions, zero ERC; DRC 24 violations plus 262
unconnected items and missing J101. Fresh DRC categories match saved reports.
Both board identity/pad/geometry checks complete, including in-memory negative
mate-disconnection tests; headless wx emitted an initialization diagnostic, so
no interactive GUI validation is claimed. All 160 manifest-hashed dependency
files match and are tracked. All 12 tracked Python scripts parse; current
proposal checks pass 164 MCU pads and desk budgets; 12 host replay tests pass.
None is target or hardware qualification.

Material outstanding work: incomplete output/physical-arm design; absent exact
Nano-Fit footprints on both boards; Burrito USB board/library geometry mismatch;
native ERC/DRC/routing/manufacturing review; physical capacitor/source/harness
assembly; target firmware and measured source/USB/recording/RF/peer/mission tests.
CAD, frozen pin maps, controlled contracts and saved native reports unchanged.
Pre-existing AGENTS.md changes preserved. This pass grants no capture/placement,
manufacture or flight authorization; no commit or push.


## 6 October 2026 — flight-loss fixes decided; capture specification amended

Seán decided D-6.1–D-6.10 after a review of over- and under-protection
(`decisions.md`). Pyro and servo energy now tap the battery side before U101
through their own fuses; pyro passes an external arm switch (J6101). Recovery
outputs are current-limited TPS1H100 high sides (≈2.0 A); one-shots, low-side
switches and permit gates are removed; staging is DNP. Firmware holds the
battery enable on in flight (Croí, and Churro AV over Samtec pin 8); U101 and
U1001 auto-retry. Flight VBAT gets its own hold-up. Sensors run directly from
FLIGHT_3V3; the USB-compliance gate on core power is removed. The 100 km sortie
becomes an overlay. Recording starts full rate at launch detect.

Evidence: netlist values checked against TI TPS26630, TPS1H100-Q1, TPS2121 and
TPS3700 data sheets; Rev 1 closure (unexplained aloft reset, intermittent
battery connector). Not checked: H563 VBAT-mode current, TPS26630 behaviour of
Q101 under faults, servo regeneration in practice. Added a draft recovery-logic
chapter for Anav's review. CAD unchanged; the proposal pin CSVs keep 22 Sep nets.


## 6 October 2026 — documents archived; one entry path

Moved superseded reviews, audits, studies, dated decision records,
implementation reference and the earlier current-system snapshot to
`docs/archive/`, with an index. Live links were updated; the verbatim history
snapshot and older log entries keep their original paths. README, the docs
index and the chapter index now start at the system tour and `decisions.md`.
The old budget script moved to `docs/archive/tools/`. No content in archived
files changed beyond link paths.


## 6 October 2026 — two processors decided; live docs rewritten for reading

Seán decided to keep two processors, flight and comms (D-6.12). Recorded in
`decisions.md`, `current-system.md`, the processor chapter and the firmware
handoff; the "one MCU or two" open question is closed.

Found and fixed an error from the earlier 6 October commit: J6101, the pyro arm
connector, had been specified as Micro-Fit 430450200, the same part as Churro
J701 (raw 6S PROP output). A crossed harness could then put propulsion voltage on
the pyro rail. J6101 is now a 2-contact connector that must not mate J701 or the
GH enable loops, part chosen at capture; added to D-6.1's checks and the open
arm-switch row.

Rewrote the live architecture chapters, system tour, capture specification,
justifications, the four interface contracts and the hardware README in plain
language. Facts, numbers and decisions are unchanged except where a decided row
superseded older text (power-contract numbers table, servo count, 192 MiB window
now the Kármán overlay). Every Mermaid diagram rendered with mermaid-cli
(17 diagrams); long left-to-right chains were turned top-to-bottom so they stay
legible at page width. The boundary contract changed wording only; authority
and content are unchanged. Link and anchor checks
clean; proposal checks, reset replay (12 tests), MCU pin audit and both board
checkers pass. CAD unchanged.


## 7 October 2026 — three pyro channels and three servos are a core requirement

Seán: Burrito needs three pyro channels and three servos (D-7.1). This reverses
the staging-DNP part of D-6.2 and the two-servo part of D3. Channel 3 is the
staging / air-start channel and keeps the hardware reset inhibit. Servo 3 stays
on PD10 (LPTIM2, its own period) as drawn in the CAD, and the service-power
enable moves from PD10 to PE8 (freed by D-6.2).

Proposed for Sunday (D-7.2): staging energy through its own 2-contact arm
connector J6102 from F6101; latch U6001 cleared by `FLIGHT_NRST`, clocked by PD15,
D = `STAGE_ARM_INVALID` so a new flight can only be set with staging disarmed;
one gate (U6502) ANDs the latch with `PYRO3_FIRE`. Found while checking the CAD:
the native latch's disarm qualification (`STAGING_DISARM_PROOF` into U6002) has
only a pull-down, so the drawn latch could be set with staging armed;
`STAGING_ARMED_VBAT` has no source; and the SN74LVC1G97 symbol ties IN1 to GND,
so it can only make A AND NOT B. The proposal fixes all three (D = staging
disarmed; J6102 feed; a true AND gate), not the CAD.

Updated decisions, current-system, the capture specification, chapters 01–04
and 09, the system tour, the power and interface justifications, the flight
fault and power contracts and the firmware handoff. The proposal pin CSV still
holds 22 September nets; the capture specification's pad table supersedes its
PD10 row. CAD unchanged.


## 13 October 2026 — Enchilada roll-control board proposed, not decided

Seán and Arnav (Discord DM, 13 October 20:56–21:39 Irish) proposed moving roll
control to its own board, now named Enchilada, as a third CAN peer. Recorded as
Proposed D-13.1 with an Open table, revised after Seán's review notes the same
evening. Anav hasn't reviewed it. D-7.1 stands: Burrito's three servos make
bounded, event-triggered moves only. Interfaces and chapters change only if
D-13.1 is decided.

Observed:

- 500 kbit/s Classical CAN, 11-bit IDs, worst-case stuffing: streaming at 1 kHz
  takes 57–69% of the bus for the full IMU as 3 × 6 B frames, 44–54% for gyro
  and accelerometer as 2 × 8 B, and 22–27% for gyro alone. Fixed traffic (slow
  state, authorisation, roll status, Fajita reservation) is ≈7–8%.
- Burrito has no magnetometer.
- Burrito's restart targets are 100–550 ms (flight-fault contract; unmeasured).
- Croí's CAN end has fixed 120 Ω termination; the boundary contract names a
  two-node link.
- Churro's envelopes are AV 3 A and PROP 2 A (D2).
- J6602 carries all three Burrito servo triplets on contacts 1–9; contact 10 is
  unwired. Dropping to two servos would free contacts 7–9, not the connector.
- EuRoC System Requirements Document Issue 1.1 (30 April 2026), §7: active
  control only for stability augmentation, braking or guided recovery, landing
  or deployables (RQT-0650); vehicle stable with actuators removed or locked
  (0660); fail safe, surfaces to neutral and thrusters disabled (0670); boost
  dormancy to at least 1500 m AGL without flight history, 500 m default with
  limited history (0680); control electronics meet the recovery redundancy rule
  RQT-0240 and §5.4 wiring (0690); stored energy meets §6.1 (0700).
- EuRoC 2024 Rules & Requirements v05, now superseded: control algorithms
  submitted with the RocketPy simulation (§9.5); active control makes a vehicle
  eligible for selection for a design review (§8.2).
- UKRA allows active surfaces for roll control and stability; surfaces that
  guide to a specific point are prohibited.

Recommended, not decided:

- Gyro on Enchilada for the fast loop, slow state from Burrito. It costs one
  driver; Anav's call.
- STM32H563 by default; H7 only if the sims' controller misses its budget on an
  H563.
- Neutral through a path that survives hung firmware. A hung MCU's timer keeps
  sending the last pulse, and a servo that loses power holds position, so
  neither firmware centring nor a Churro fuse trip is enough.
- Enchilada CAN IDs below Burrito's and Fajita's, on an unterminated stub.
- Its own fused Churro output with local bulk. Three servos at stall may exceed
  either existing envelope.

Unknown: actuator and current (requirements meeting 14 October); what RQT-0690
requires of one roll board; which competitions apply this year (the Irish
competition and IREC unchecked); the sims' controller and its compute cost; the
propulsion owner's agreement to a third node.

Updated `decisions.md` and `current-system.md`, where D-13.1 is marked proposed
and the two-node CAN rule stands. CAD unchanged.


## 15 October 2026 — avionics inputs from the 14 October requirements meeting

Source: the HiPR requirements meeting, 14 October evening, from Seán's
recordings. Items are as said unless marked verified; only what affects the
avionics is recorded. The 11 October flight computer meeting didn't run (Seán to
Arnav, 12 October), so D1–D3, D5, D-6.11 and D-7.2 move to Sunday 18 October.

Said:

- EuRoC, October 2027: liquid, about 6 m long, 6 in diameter, may grow. Bottom
  up: engine, tanks and COPVs, av-bay (RCS at its bottom), recovery bay, grid
  fins, nose cone. Four charges, two drogue and two main, in the recovery bay.
  Every system tested by May.
- IREC: solid O motor, 152.4 mm, the same electronics without propulsion
  control. Application due 25 October.
- IRRC: a centre booster and two side boosters that separate mid-flight. The
  boosters were given as 54 mm with a 75 mm centre, then as 76 mm. They carry a
  CATS Vega or an Eggtimer. Rules not out.
- Closed loop: roll control and the grid fins (an experiment). RCS has four
  solenoids. The grid fins use servos or steppers, work under drogue and sit on
  their own board with power and CAN through a raceway. Sim Systems writes roll
  control's requirements.
- The rocket is armed on the pad before filling. Nobody is within 600 m once
  anything is pressurised. The electronics umbilical powers the rocket during
  filling and disconnects remotely at Go.
- Drogue descent at most 46 m/s (James, to check).
- Radu wants a magnetometer for the hopper, maybe the grid fins. Seán asked him
  what heading and accuracy he needs (#canards, 14 October 21:26); no answer yet.
- Jay's ask, as Seán described it: a pyro-over-CAN board for recovery. That
  conflicts with the rule that only the flight MCU commands recovery and staging
  outputs.
- Anav, first reaction to D-13.1: roll control is flight-critical, so it goes
  on the flight computer or is a separate payload; no new board. He'll bring a
  pyro-channel circuit on Sunday. He reads the docs as putting the arm switch on
  the low side; D-6.1 puts it in the battery-side feed.
- The electronics sub-team requirements in Notion are not to be relied on
  (James).

Verified, EuRoC SRD Issue 1.1 (30 April 2026): at least 6 h of battery life on
the rail (RQT-0320); no LiPo on board (0300); a CATS Vega in every stage, for
tracking (0430); fully redundant recovery electronics with their own power, one
set COTS (0240, 0250); arming features on the airframe, reachable from the
ground with the rocket vertical, opposite the rail (0260–0280, 0540–0550);
energetics safed until the rocket is in launch position (0530).

Recorded as Open rows in `decisions.md`; `current-system.md` gains the target
vehicles and next steps. Nothing decided. CAD unchanged.

## 2 November 2026 — review answers recorded: D-2Nov.1–D-2Nov.12

Seán answered the fifteen review recommendations (R1–R15) in chat on 2 November,
ahead of the Tuesday 3 November review with Anav and Arnav. All accepted as
recommended except R12, the magnetometer, where he chose to add one ("I
committed to Radion that we will"). Radion is the control-systems lead, written
"Radu" in the 15 October entry. The answers are in `decisions.md`:

- D-2Nov.1 (R1): a low-side CSD17318 per pyro channel again, on PA9 / PA10 /
  PD14, away from the port-E fire pins; four-step firing sequence; pre-arm
  low-side self-test. Continuity sensing works again.
- D-2Nov.2 (R2): staging gets F6102; F6101 is recovery only.
- D-2Nov.3 (R3): sensor supply links 0 Ω → 47 Ω; firmware parks a dead
  sensor's pins.
- D-2Nov.4 (R4): the power-hold RC holds SHDN above 2 V for ≥1 s with both
  22.1 kΩ pull-downs; assert at launch detect, re-assert within 50 ms of a reset
  in flight, release at LANDED plus a delay or a maximum flight time.
- D-2Nov.5 (R5): the energy tap stays after Q101; D-6.1's check closed with the
  netlist and TPS2663 §9.3.13 / §9.3.6. Servo regeneration still reaches the
  pack standalone; Churro-fed, the new ideal diodes block it, so the logic load
  and the servo bulk absorb it.
- D-2Nov.6 (R6): 2S Li-ion, metal-can cylindrical cells, 21700 by default;
  pad-mode target ≤150 mA; the pack alone covers six hours on the rail.
- D-2Nov.7 (R7): rail power from a ground umbilical at Churro, per-source ideal
  diodes ahead of the eFuses, no charging on the vehicle. Seán: "the whole point
  of the umbilical is that when on rail it just is alive through the umbilical,
  and then when we unplug it switches."
- R8: D1, D2, D3, D5 and D-7.2 accepted, D-7.2 amended by D-2Nov.1, D-2Nov.2 and
  the pin moves, with U6502 fixed as an SN74LVC1G08.
- D-2Nov.8 (R9): rules for closed-loop actuator nodes replace D-13.1
  (Enchilada); the board waits for Sim Systems' requirements.
- D-2Nov.9 (R10): what CAN may carry. Seán: "can should be for permissions and
  mode; slow state that survives Burrito's worst-case 550 ms restart; health;
  commands the receiver drops to safe when they go stale.. not high rate control
  loops."
- D-2Nov.10 (R11): pad datum tracked and frozen at launch detect; ground-test
  mode for EuRoC LV-0520; 1 Hz pad telemetry. D-6.11 stays proposed for Anav.
- D-2Nov.11 (R12): MMC5983MA magnetometer on I²C3 (PA8 / PC9).
- D-2Nov.12 (R13): release gates and test campaigns live again in
  `docs/architecture/11-verification.md`, with EuRoC's tests and the D-6.10
  capture assertions.
- R14 and R15 are documentation: `docs/firmware-interface.md` replaces the
  7 September handoff (moved to `docs/archive/`), and `decisions.md` now has one
  newest-first table per status with dates.

Judgment calls made while writing these up, for Tuesday's review:

- R1 first put the low sides on PA8 / PA9 / PA10. The magnetometer needs PA8
  for I²C3, so they went to PA9 / PA10 / PD14; the latch readback moved to PE14
  (with a 1 kΩ series resistor) and staging arm sense to PE15. PE10 and PE13 are
  spare.
- R7 said two ideal-diode controllers. It's four: each pack needs its own so the
  umbilical can't charge it.
- PA9 and PC9 (not PA10) are the H563's UCPD dead-battery pins, gating
  pull-downs on PB13 / PB14, the TDK IMU's SPI. Firmware sets `UCPD_DBDIS` at
  boot. Found in the KiCad symbol and confirmed against an ST community thread.
- TI gives the TPS26630 SHDN levels as 2 V rising and 0.8 V falling, with no
  guaranteed band between, so the hold RC is sized to stay above 2 V: 330 Ω and
  470 µF, ≈1.2 s at Churro's `AV_SHDN_N` with −20% capacitance.
- The magnetometer's link is 22 Ω because its minimum supply is 2.8 V; its INT
  goes to the spare PE6.
- Churro's AV divider moves to the pack side so the pack stays readable on the
  umbilical, and the live source comes from bus minus pack.
- After arming, a channel whose return node reads near the armed rail has a
  leaking high side and is never fired; the low-side self-test runs only with
  the arms open.

Also on 2 November: the EuRoC rule texts behind the open rows were checked
against the published SRD (LV-0240, 0260–0280, 0300–0320, 0480–0560,
0650–0700). The note under LV-0270 rules out ladders and stools. LV-0500
applies to N₂O, which boils below −50 °C. The pack and arm-switch access
question and the LV-0690 question go to Jay through #euroc-electronics.

The PR #2 description was corrected the same day: D-6.5 was not a brownout
weakening, and EX-10 is still cited by the flight fault contract.

CAD unchanged. Capture stays on hold until after Tuesday's review.

## 2 November 2026 — overnight check of the 2 November write-up

Every page changed in PR #2 read again end to end, with the link, table and
calculation checks re-run and the new parts checked against data. Fixed:

- Actuator-node CAN IDs. "Below Burrito's and Fajita's" could be read as
  numerically lower, which wins arbitration; D-13.1 meant lower priority. Every
  copy now says the IDs lose arbitration (numerically higher).
- Churro-fed regeneration. The sink is the logic load at the time, under 150 mA
  in pad mode, not the ≈0.6 A budget. The back-drive test runs at the lowest
  logic load and also watches U101's 8.99 V over-voltage, which is sensed at
  `VBAT_CROI_INPUT` (R1003 / R1004).
- Leak check after arming. A conducting high side shows as any rise above the
  disarmed continuity reading, not only a reading near the rail: a partial leak
  can grow once the low side takes R69x3 / R69x4 out of the path. 03 and the
  firmware interface say so.
- Recording budget with the magnetometer for the whole Kármán window:
  186,303,936 B, 198,725,632 B sector-rounded, 2,600,960 B spare in the 192 MiB
  region; staging 1.320 s. Added to `component-proposal-checks.py`.
- The capture spec's endurance row still gave only the D-6.8 path; it now
  carries D-2Nov.6. J6102's connector is rated above F6102, not F6101. The
  all-fire margin includes the low side's on-resistance.

Proposed for Anav's review of D-6.11 (not decided):

- No drogue, primary or backup timer, until the barometric altitude has passed
  100 m above the pad datum (or inertial evidence of flight with both barometers
  invalid). As written, a false launch detect on the pad with the arms closed
  would let the backup timer fire.
- A reset between launch detect and the first in-flight checkpoint boots as
  PAD, and after burnout nothing detects launch again. Write that checkpoint
  first, and consider a missed-launch backup.
- Any reset clears ground-test mode, and its checkpoint never reads as in
  flight.
- Write PE5 high every essential-loop cycle in flight. Set the hold-release
  delay knowing that, with J103's loop broken, release ends the GNSS beacon.
- Before the umbilical is pulled, the AV pack voltage is a go/no-go item. With
  R6111 still on Churro's protected PROP output, a missing PROP pack is
  invisible on the umbilical.

Checked, no change:

- PA8 / PC9 are I2C3 AF4, PB8 / PB9 I2C4 AF6, PD10 LPTIM2_CH2 AF3, PD0 / PD1
  FDCAN1 AF9; PA9 / PC9 are UCPD1 DB1 / DB2 with CC1 / CC2 on PB13 / PB14.
  Source: ST's CubeMX pin data as packaged in embassy's stm32-data. Every flight
  pad number in the docs matches.
- TPS3700 (TI SBVS187 §7.3.1): OUTA releases when INA+ rises past the
  threshold, OUTB pulls low when INB− does. So `RECOVERY_ARM_VALID` high means
  armed and `STAGE_ARM_INVALID` high means staging disarmed, as documented, and
  the latch can be set only with staging disarmed. U6001 PRE̅ is tied high and
  CLR̄ is on `FLIGHT_NRST`.
- CSD17318Q2: ≤30 mΩ at a 2.5 V gate, 0.9 V typical threshold.
- Hold RC, simulated with a BAT54-class diode model: ≈1.24 s at Churro's
  `AV_SHDN_N` and ≈1.69 s at `BAT_SHDN_N` with −20% capacitance and 15 µA of
  capacitor leakage; still ≈1.0 s at −30% and 30 µA. It has to cover about
  600 ms (550 ms restart plus 50 ms to re-assert).

CAD unchanged.

Later the same night, from three quick models kept outside the repo for now
(assumptions stated with them; models, not evidence):

- The events table as a state machine, fed a 3.6 g, 150 ms knock on the pad:
  launch detect passes, there's no burnout, and the backup timer fires the
  drogue about 25 s later. The main follows at once, since 0 m counts as at or
  below the main altitude. With the proposed 100 m gate nothing fires, and a
  modelled flight gives the same events either way. EuRoC arms before filling,
  so the crew is still at the rocket in that window.
- Pad datum over 2,000 modelled six-hour holds: captured at arming, the main
  would be 20 m off on a typical hold and 59 m at the 95th percentile; tracked
  with τ ≈ 3 min, under 1 m. Measuring the hold rate on 30 s means rather than
  single samples keeps gusts from holding the filter half the time.
- Regeneration, order of magnitude: about 1 mJ lifts 220 µF from 8.4 V to the
  8.99 V trips; a small servo rotor at speed holds 37–343 mJ. The bench test
  decides. Added to the Open table: standalone, nothing keeps a wrong (3S) pack
  off the servos since D-6.1.
- Continuity values, proposed for review: 3.9 kΩ 1% for each of R69x1–R69x4.
  Every E24 pair was checked with 1% parts, 8.4 V armed and one resistor of a
  leg shorted: ≤0.9 mA through the igniter on the self-test, ≤2.3 mA with a
  shorted high side, ≤1.3 mA back into the services rail. That keeps a tenfold
  margin for any igniter whose no-fire current is 25 mA or more. In 03 and the
  capture spec as a proposed start; the igniter choice still decides.
- MMC5983MA against MEMSIC's Rev A datasheet: VDD and CAP are shorted inside the
  part, 10 µF at CAP, VDDIO and SPI_CS as captured, address 0x30, 2.7 kΩ
  pull-ups in its application circuit, BW = 01 gives 100 Hz at 0.6 mG rms, and
  3.6 V is the absolute maximum. The capture row stands.
- Firing sequence: if a channel's current sense hasn't fallen to zero after the
  high side is switched off, opening the low side stops it; firmware reports
  the channel and doesn't use it again. Added to 03 and the firmware interface.
- Pad telemetry frame, estimated: about 28 bytes packed with sequence, time and
  CRC, inside the 64-byte 1 Hz packet the radio chapter budgets. The
  ground-test flag is held in RAM and never stored with the configuration.
- Open row added: nothing protects J6601's six pyro lines or the J6602 servo
  lines against ESD or induced transients on their harnesses; decide at capture
  between a TVS per pyro line and a written check of the part ratings.
- The continuity divider is ÷5.86, not ÷5.42: R6714 / R6724 / R6734 (100 kΩ,
  on the ADC side of U6901) sit across the 10 kΩ foot while the switch is on.
  The rail dividers have no such resistor and stay ÷5.42. Fixed in 03 and the
  firmware interface, with a sampling-time note for the unfiltered ~8 kΩ
  continuity inputs.
- Both pin maps checked against ST's CubeMX pin data (as packaged in embassy's
  stm32-data): every pad number on the LQFP64 and LQFP100, and every
  alternate-function row (11 comms, 29 flight), match. The only rows the data
  doesn't list are the AF0 debug pins (PA13, PA14, PB3), which are standard.
- PA2 measures `RECOVERY_ARMED_VBAT` only; the staging armed rail has no ADC,
  just its arm sense. The firmware interface now says so.
- Hold RC, recounted: PE5's own 100 kΩ pull-down (capture spec, flight pad
  changes) also drains the 470 µF once the pin lets go. With it, −20%
  capacitance and 15 µA of leakage: ≈1.1 s at Churro's `AV_SHDN_N` (was quoted
  as ≈1.2 s) and ≈1.5 s at Croí's; ≈0.9 s at −30% and 30 µA. Still well over the
  ≈600 ms it must cover. D-2Nov.4 and the capture row now give these figures and
  note that a 1 MΩ pull-down would win back ≈0.15 s.
- Two things move the continuity reading without a leak (TI SLVSCM2D,
  TPS1H100-Q1): disarmed, part of the test current runs back through the
  TPS1H100 body diode into the unpowered armed rail once the R6x10 links are
  fitted (≈5% low); armed, DIAG_EN is tied high, so the off-state open-load
  check lets up to 50 µA out of the output at 125 °C (≈+30 mV at the ADC hot).
  The leak margin is set on the bench across temperature, against the armed
  level. The same datasheet gives K(CS) = 500 and a linear CS range of 0–4 V;
  faults drive CS to 4.3–4.9 V.
- Pad-neighbour check of the safety pins on the LQFP100: no fire pin sits next
  to its own low-side select. PE8 (services) sits between the channel 1 and 2
  fire pins, PA9 / PA10 (two low sides) are neighbours, and PD15 (latch clock)
  neighbours PD14 and PC6. A single bridge turns one high side on alone (the
  armed check sees it), closes two low sides together (the self-test now checks
  the other channels don't move), or clocks the latch, which with staging armed
  only clears it. 03 and the firmware interface updated.
- Capture assertions 6 and 18 checked against the netlist and widened so they
  pass on a correct board: `RECOVERY_ARMED_VBAT` also feeds its rail-ADC
  divider R8007 (PA2), and USB VBUS also feeds D4401, its decoupling and the
  USB-present divider R1208 / R1209.
- `BAT_EFUSE_IN` has no capacitance in the CAD (only Q101, U101 and the INA228
  VBUS filter). Now that it feeds pulsed pyro and servo loads, the capture row
  proposes 100 nF and 10 µF (≥16 V) at Q101's drain, which assertion 4 already
  allows.
- The TPS1H100's limit at R = 1.24 kΩ is ≈2.0 A nominal, but TI gives ±14%
  above 1.6 A, so the all-fire check in D-6.2 and 03 now uses the ≈1.7 A low
  corner. D-2Nov.4 names PE5's 100 kΩ pull-down among the hold's loads.

## 2 November 2026 — Seán accepts the overnight proposals: D-2Nov.13–D-2Nov.18

Seán accepted all six recommendations from the overnight check, each put to him
with its reason, cost, alternative and check. Recorded as:

- D-2Nov.13: no deployment, primary or backup, until the barometric altitude
  has passed 100 m above the pad datum; inertial evidence of flight stands in
  if both barometers are invalid. What counts as that evidence is open, and the
  rest of D-6.11 still waits on Anav's review.
- D-2Nov.14: continuity resistors R69x1–R69x4 = 3.9 kΩ 1% 0603 on all three
  channels, for any igniter with a no-fire current of 25 mA or more. Added to
  `component-proposal-checks.py`: with one resistor shorted, 0.88 mA on the
  self-test and 2.33 mA with a shorted high side; 1.32 mA back into the
  services rail; "present" 0.260–0.272 V at the ADC; a 100 µA leak +62 mV.
- D-2Nov.15: 100 nF and 10 µF (≥16 V) at Q101's drain. Open: ringing at pack
  plug-in if the 10 µF is ceramic.
- D-2Nov.16: ground-test mode lives in RAM, any reset clears it, and a
  checkpoint written in it never reads as in flight.
- D-2Nov.17: a DNP 1000–2200 µF footprint on `SERVO_VBAT` at J6602; the ≈9.0 V
  over-voltage trips stay until the back-drive test; no clamp.
- D-2Nov.18: PE5's pull-down becomes 1 MΩ and the hold rule is restated.
  Recounting showed D-2Nov.4's ≈1.1 s assumed 0.20 V per BAT54-class diode: at
  the part's 0.24 V maximum Churro held 1.03 s, and 0.71 s at an assumed cold
  0.30 V with −30% capacitance and 30 µA. With 1 MΩ: 1.25 s typical and 0.79 s
  at that corner, against the ≈600 ms the hold has to cover. Seán accepted
  "≥0.8 s worst case"; the corner computes to 0.79 s, so the rule reads
  ≥0.75 s. The hold model is in the checks script.

Fixed in passing, in text these changes touched: the layout guide still said
R6804 and the continuity resistors stay DNP, but D-6.1 fits R6804 and D-2Nov.14
sets the continuity values. `hardware/croi2/AGENTS.md` still says four DNP
output-energy links; left for capture to reconcile with D-6.1.

## 2 November 2026 — Jay's answers on pad access and LV-0690

Seán asked in #euroc-electronics where the packs and arm switches go and
whether Jay would put LV-0690 to the EuRoC officials, and posted the electronics
requirements page for him. Jay answered the same morning:

- Pad access: the packs and switches go low, with the wiring in a raceway down
  the outside of the tanks; it won't pass through them. Not yet given: where
  exactly they sit, how high the av-bay is on the rail, and so the run length.
  The run counts twice in the all-fire margin (the pack pair and the arm-switch
  loop) and sets the logic input's dip during a firing pulse. The ESD Open row
  now covers the arm-switch loops too.
- LV-0690: Jay reads it as covering only independently controlled systems, such
  as a nosecone that steers itself after separating. Checked against the SRD on
  euroc.pt: Section 7 scopes active control as the launch vehicle's own pitch or
  roll stability augmentation, aerodynamic braking, guided recovery, precision
  landing or guided deployable loads (LV-0650); LV-0670 names cold-gas
  thrusters; LV-0690 applies LV-0240's redundancy to all of its electronics.
  The text doesn't obviously support the narrower reading, so the row stays
  open for an officials' answer. LV-0680's dormancy floors (1500 m AGL by
  default, 500 m with limited flight history) went into the roll-control row.

Seán also told the channel that the EuRoC work beyond Ogma2 (additional boards,
the propulsion controller, the umbilical) starts in earnest once Ogma2 is
ordered, with responsibilities allocated in the coming weeks.

## 18 November 2026 — the 5 November sweep decisions recorded; EuRoC SRD 1.1 trace; the active board on its own pack

Seán decided these in chat: log entries 1–6 of the
[5 November sweep](docs/reviews/2026-11-05-core-sweep/log.md) on 5 November,
the rest on 18 November. The sweep's passes never ran as passes; this entry
records the outcome.

- Confirmed, no change: three pyro channels, one e-match each, with separate
  recovery and staging arms (D-7.1, D-2Nov.1); the NOR flash stays on the flight
  MCU.
- D-5Nov.1: the active board carries its own magnetometer.
- D-5Nov.2: Burrito sends the active board Safe, Active or Abort at 10–20 Hz
  with a counter; stale means Safe; Active only after the dormancy.
- D-5Nov.3: CAN bus 2 on FDCAN2, Burrito to the active board only, which closes
  the third-node row. Pins confirmed on 18 November against Burrito's MCU symbol
  and the capture specification: PB5 RX, PA10 TX; the standby moves to PE10 for
  both transceivers; channel 2's low side moves PA10 → PC8 and the recovery arm
  sense PC8 → PE13. No flight pin is spare now. New pad neighbours: PE10 beside
  PE9, PE13 beside PE12, PA10 beside PA9, PC8 beside PC7. None pairs a fire pin
  with its own low side; the pad self-test now runs with CAN and servo 2 active.
- D-18Nov.1: the active board gets its own pack and arm key; Churro keeps two
  feeds. It replaces 5 November's third Churro branch (log 6), never recorded
  as Decided: that branch was sized for two servos off the AV pack Burrito
  shares, while controls' plan as reported from the 18 November deck (the deck
  itself not checked) is LQR on the RCS plus five grid-fin servos, and the RCS's
  four solenoids were never counted.
- D-18Nov.2: the CATS Vega is the COTS recovery set, with EuRoC's rules for it.
- D-18Nov.3: no I²C angle port or servo position evidence on Burrito for Rev A
  (closes logs 12 and 14).
- D-18Nov.4: Harwin Gecko for CAN: bus 2, and J501 too, with the Fajita owner's
  agreement.
- D-18Nov.5: the main deploys at or below 450 m AGL at EuRoC.
- Still open: the external pyro board (log 8). Seán thinks the recovery bay may
  sit well above the av-bay; James is to confirm the distance. The umbilical
  stays as D-2Nov.7 draws it; EuRoC doesn't require one, and whether to fit it
  is settled with Jay and propulsion (log 10). The capture hold stays on until
  Seán lifts it.

The architecture was traced against EuRoC SRD Issue 1.1 (30 April 2026). The SRD
was read through a summarising web fetch, because the PDF can't be downloaded
into the working session, so its numbers need a glance against the PDF. New Open
rows: the RF window (LV-0780–0820), e-matches per event (0240), the CATS Vega's
buyer, and the propulsion-side items (0030, 0110, 0130, 0150, 0190, 1020,
Appendix E1, SE-0010–0030), now listed in the boundary contract. The EuRoC table
in 11 Verification gained 0340–0380, 0440–0470, 0780–0820 and the propulsion
items. Not checked: Appendix B's Figure 2, EuRoC's separate Competition Rules
page, IREC's rules and the Irish competition's.

Older text fixed where these decisions contradicted it: the D-2Nov.1, D-2Nov.8,
D-6.6 and D2 rows; the interface justification, the layout guide and the system
tour's connector gallery.

## 19 November 2026 — architecture pass by voice; D-19Nov.1 recorded

- Seán is signing off the architecture subsystem by subsystem before the first
  build session (19 November, 18:00). Signed so far: the philosophy, the vehicle,
  power. The pass notes go into a sign-off record when it ends.
- D-19Nov.1: firmware writes the in-flight checkpoint first at launch detect, and
  PAD gets a missed-launch catch that a pad pressure transient can't turn into a
  main deployment. Required before first flight; Seán: "It has to be a must".
- Decided in the pass and to be recorded with it: one active board for the
  merged RCS and grid-fin module; no external pyro board; one USB-C per board at
  the panel; two e-matches in parallel per channel if Recovery wants two from
  Burrito. The grid fins moved below the recovery bay (Radion, #grid-fins,
  8 November); the RCS has two solenoids (Jay).

## 19 November 2026 — architecture pass signed off; D-19Nov.2–D-19Nov.9 recorded

- Seán signed off, by voice and text, the philosophy, the vehicle and all ten
  Burrito and Churro subsystems. The record, with his words and the open items,
  is in [docs/reviews/2026-11-19-architecture-signoff](docs/reviews/2026-11-19-architecture-signoff/README.md);
  the access panel brief is in [docs/briefs/access-panel.md](docs/briefs/access-panel.md).
- Recorded: D-19Nov.2 (no servos on Burrito), .3 (freed pins as test pads, a
  timing strobe and a reset memory), .4 (sounder at arming), .5 (JST to Gecko),
  .6 (one active board), .7 (no external pyro board), .8 (paired e-matches),
  .9 (USB-C per board at the panel). Open rows closed or updated: the external
  pyro board, the CATS Vega buyer, e-matches per event, which node runs the
  fins.
- Corrections to the 18 November entry: the RCS has two solenoids (Jay), not
  four, and controls' five grid-fin servos are four fin servos plus a lock
  servo.
- Still to do before the commit: 04 Servos, 02 Power, the capture
  specification, the firmware interface, the power contract and the system tour
  follow D-19Nov.2 and D-19Nov.3; the older four-solenoid text is fixed where it
  is touched.

## 19 November 2026 — D-19Nov.2 and D-19Nov.3 carried through the chapters

- 04 Servos rewritten; 02 Power, 03 Outputs, 08 Churro, 09 Connectors, 01
  Processors, the capture specification, the firmware interface, the power
  contract, the system tour, the architecture index and 11 Verification follow
  D-19Nov.2–D-19Nov.5. The firmware interface gains the strobe on PB0, the
  reset memory read at boot step 1 and the sounder at arming.
- The four-solenoid and five-grid-fin-servo text from 18 November is corrected
  in decisions.md, current-system.md and 04 (two solenoids; four fin servos and
  a lock servo).
- Older servo text in the layout guide and the interface justification is
  overridden by D-19Nov.2 and fixed when those files are next touched.

## 20 November 2026 — the packs charge on board (D-20Nov.1)

- EuRoC LV-0310 needs onboard batteries readily accessible from the ground with
  the rocket on the rail. Appendix C allows charging on board through an
  umbilical, or batteries behind service panels reachable from the ground.
  Jay won't allow a battery hatch, so Seán decided Churro gets charging; the
  umbilical becomes required.
- Replaces "charging stays external" in D-2Nov.7, and the matching lines in
  current-system.md, the power contract and the access-panel brief.
- Open: which packs and how (a charging bus through every joint, Appendix C);
  the CATS Vega's cell, since LV-0430 bans modifying it; charge/arm exclusion
  against charging until Go.

## 20 November 2026 — Fajita is ours; IREC flies the core (D-20Nov.2, D-20Nov.3)

- Seán: "Fajita is ours." The propulsion controller is now an Electronics
  project with its own owner. It still governs itself, and this repository
  still sets only its boundary with Ogma. The open rows marked "Fajita owner"
  pass to that owner.
- The IREC rocket, on a solid O motor, flies Burrito, Churro and Salsa (the
  active board) without Fajita. Jay wants our flight computer in it, and Seán
  wants the core flight-tested before EuRoC. Seán thinks Fajita can run on the
  same timeline anyway.
- current-system.md, the system tour and the boundary contract follow. Still to
  check: IREC's rules on SRAD recovery and active control; the integration date
  (James).

## 20 November 2026 — D-20Nov.1 carried through the rest

- The charging commit (7a34d03) missed six places that still said nothing
  charges on board or through the umbilical: the boundary contract's
  who-owns-what table and rail-power bullet, chapter 08's rail power, the
  capture specification's Churro changes, the system tour's switching table and
  step 9 of the layout guide. Each now follows D-20Nov.1. The load path's ideal
  diodes still can't charge a pack; the charger is its own design, still open.

## 21 November 2026 — Churro powers and charges everything; the panel, outlines and IREC (D-21Nov.1–D-21Nov.9)

- Seán's handoff listed 14 items from Friday's RTÉ shoot with Jay; he asked for a
  reconciliation, an EuRoC and IREC rules sweep, a requirement-to-mechanism
  trace and his calls. The rules sweep used EuRoC SRD Issue 1.1 and the IREC 2027
  DTEG and R&R (REV P1, 15 Oct 2026).
- He agreed with every lean in the calls brief (21 Nov: "i agree with literally
  everything you have said"):
  - Churro powers all actuation from one 6S actuator pack through PROP and ACT
    branches, with the drive voltage set at the load (D-21Nov.1).
  - One standalone charger per pack voltage on Churro Rev A (D-21Nov.2).
  - Damping and a hot-plug test at the umbilical (D-21Nov.3).
  - USB-C at the av-bay (D-21Nov.4), the low access panel's contents (D-21Nov.5)
    and an 80 mm family width (D-21Nov.6).
  - One Salsa for Ériú's canards and the EuRoC module (D-21Nov.7).
  - A proof flight before IREC (D-21Nov.8).
  - Burrito ordered before Churro, after an interface freeze (D-21Nov.9).
- Vehicle facts found:
  - Ériú is the IREC vehicle. Its av-bay must pass Ø111, so its contents fit
    Ø109 (Ø104 inside the sheath), and it is 321 mm between RADAX lug faces
    (Notion, Rev 1.3).
  - EuRoC is 7 in (Aerostructures AER-07, AER-11).
  - No IREC mission plan is written; the IREC 27 requirements database still
    cites DTEG 2026.
- Fixed on the way:
  - The capture spec's PD10 line and fuse F6801.
  - Verification assertions 9 and 20, and the Churro bench test (charging
    paths).
  - Every live "the active board has its own pack" line.
  - AGENTS.md's branch-and-PR rule (Seán pushes to main since 20 Nov).
  - The EuRoC stack and diameter in current-system.
- Still open:
  - Branch ratings (Seán's call).
  - The Churro power review.
  - Salsa's phase table.
  - The e-reg's home.
  - Each valve's unpowered state, and the vent's (ECU-06).
  - Ériú av-bay Rev 2 length.
  - The proof-flight vehicle.

## 21 November 2026 — Burrito's requirements frozen

- `docs/requirements/burrito.md`, B-01–B-38, frozen for capture (D-21Nov.9). Each
  requirement carries its source, its mechanism and its verification. B-36 fixes
  the Burrito–Churro interface: the eight Samtec contacts and I²C4, nothing more.
- `docs/requirements/churro.md` is a draft until the Churro power review; branch
  ratings wait for Seán's call (C-02).
- The rules sweep (EuRoC SRD 1.1, IREC 2027 REV P1) is kept as dated evidence.
- `docs/architecture/behaviour-map.md` shows the system as mechanisms and
  behaviours, tagged decided, proposed or open, for verification.

## 21 November 2026 — e-reg board, Churro interface rules, B-39 proposed

- Seán chose option B for the e-reg (D-21Nov.10): its own board beside the valve
  bay, on its own CAN link to Fajita. Fajita stays the overpressure protector.
  The reason is ownership ("little packets that they can own"). A DM to James is
  drafted in `~/Critical/discord/2026-11-21-ereg-james/`, not sent.
- Before signing off Burrito's order, Seán asked whether the Burrito–Churro
  interface survives the Churro changes we expect. It does, under seven rules
  now in `docs/requirements/churro.md` (IR-1–IR-7): new readings over I²C4,
  faults wire-ORed onto pin 7, no new pins, the AV window, current limit and
  hold timing kept, AUX not loaded, and actuator returns never through Burrito.
- One Burrito change is proposed, not frozen: B-39, a series part in each CAN
  reference. With D-21Nov.1 every actuator shares Churro's ground, so each CAN
  reference parallels an actuator return. Waits on Seán.
- Mechanical exposure: the Samtec pair is right-angle and mates end to end. If
  Ériú's bay stays 321 mm and the sled goes two-sided, an adapter at J102 keeps
  Burrito unchanged. Jay's answer sets J102's place before layout.
- Charge state is read explicitly from each charger (C-15), with the voltage
  trend as a cross-check. PROP's divider moves to the pack side (C-22). The CATS
  cell's charge lead is protected so no Churro fault drains it (C-23).
- Stale lines replaced: the ≈24–25 V PROP note (solenoid coils), "the charger
  design is open", "doesn't charge anything" and the 24 V converter notes, in the
  contracts, chapter 08, the tour, the layout guide and the monitoring
  justification. The firmware interface gains rows for board temperatures,
  charge state, pack voltages, no flashing on the rail and the proposed IREC
  radio behaviour. Cornstar's independence and the nose keep-out are recorded.

## 21 November 2026 — B-39 decided; first estimate of the actuator branches

- Seán agreed B-39 (D-21Nov.11): series footprints for a resistor and a
  resettable fuse in each CAN reference on Burrito. It is in the frozen list,
  the capture specification and the capture assertions (22).
- Seán couldn't estimate the branch currents (C-02), so the model did, in
  `docs/calculations/actuator-branch-estimate.py`, from published stall currents
  of 55–80 kg·cm servos (6.5–12.3 A at 7.4 V). Central figures at 6S: PROP
  ≈14 A for tens of ms when three valve servos and the e-reg start together
  (≈9 A staggered), ≈2 A averaged; ACT ≈15 A (≈10 A staggered), ≈2 A averaged.
  Confidence 2/5; the servo choices and a bench probe settle it.
- What follows for Churro: the TPS2663 eFuse (6 A at most) can't carry either
  branch; connectors size from the averaged figure; the 6S pack wants
  high-drain cells. Fajita and Salsa should stagger servo starts and protect
  each servo, so a jam trips one servo rather than the branch.

## 21 November 2026 — Burrito schematic captured

- Burrito (Croí2) was captured from the capture specification in nine steps,
  each a commit on main with Seán reviewing between them
  (`hardware/croi2/schematic-status.md`): the flight pad map, 02a, the power
  sheets, the sensors and the new magnetometer sheet, CAN bus 2 with Gecko-SL
  connectors and the B-39 reference parts, the outputs with the servos removed,
  the comms MCU in LQFP64, then the close-out.
- Observed: 643 → 581 parts. At each step the netlist change matched the
  intended change pin for pin. ERC went from four errors and six warnings to
  none, with three recorded exclusions (strap pins tied to GND). The rewritten
  board checker passes 342 checks, including the capture safety assertions
  A1–A12, A14–A16, A18, A19 and A22. Both MCU maps match ST's open pin data:
  all pads, and every AF or ADC row (40 flight, 11 comms).
- As-captured pin maps are in `hardware/croi2/libraries/inputs`. The
  8 September exports and the 7 September maps are kept in
  `hardware/croi2/history/baseline-2026-09-08`; the 22 September desk checks
  now read them there.
- JLC: parts with an MPN were checked early and every generic passive at the
  close-out. 68 of 73 passive lines match; the rest are listed in
  `hardware/croi2/jlc-stock.md`.
- Still open: J101's Nano-Fit footprint (Molex's drawing couldn't be obtained
  from this session); the J6101 / J6102 connector parts; 3D models for the NANO2
  fuse and the Gecko; the PCB update and layout. Seán's calls are listed in the
  status file: USB_CONFIG_OK, doubled pull-ups, the Gecko series, the sensor,
  monitor and flash substitutions, the X7R bulk capacitors, and the 31.9k and
  74.9k 0.1% resistors.

## 21 November 2026 — Burrito's open calls decided (delegated)

- Seán delegated the nine calls left after capture ("make a decision on each of
  them"). Claude decided them as D-21Nov.12–D-21Nov.20: the arm connectors
  (Mini-Fit Jr. and JST VH), Gecko-SL kept, USB_CONFIG_OK dropped, the doubled
  pull-ups removed, the LSM6DSV32X in for the LSM6DSV16X with the BMP390, INA228
  and NOR kept through Global Sourcing, stocked bulk capacitors, 32k and 75k
  0.1% resistors, three of each MCU to buy into JLC's private library, and a
  magnetic sounder for B-07.
- Observed: the fitted sounder is 65 dB in JLC's listing against B-07's 76 dBA
  ambient. Everything else rests on datasheets and the 21 Nov stock scrape.
- The CAD still shows the pre-decision parts; capturing these is the next step.

## 21 November 2026 — Burrito step 9: the delegated calls captured

- Step 9 drew D-21Nov.12–D-21Nov.20 into the CAD (one commit on main): J6101
  Molex Mini-Fit Jr. 39281023 and J6102 JST B2P-VH on KiCad footprints, the
  LSM6DSV32X, the stocked bulk capacitors, 32k and 75k 0.1% resistors, the seven
  doubled pull-ups and `USB_CONFIG_OK`'s three resistors removed (U4303
  channel 4 tied off, comms PA1 no-connect), and the magnetic sounder on an
  AO3400A. R9005, the piezo's bleed resistor, went; D9002, the 1N4148W already
  across the sounder, is the coil's flyback diode.
- Observed: 581 → 570 parts; the netlist change matched the intended change
  pin for pin (25 pins, 19 parts with new values or footprints); ERC unchanged,
  three recorded exclusions. The checker gained A13 (the arm connector
  families) and the sounder and `USB_CONFIG_OK` checks: 347 checks pass. All
  70 generic passive lines now match a stocked JLC part.
- Amended at capture: the sounder is PUI SMT-1028-T-2-R at 2.83 kHz, not CUI's
  CMT-8504 at 4 kHz. KiCad's CMT-8504 footprint has four numbered pads and
  CUI's datasheet wouldn't load in this session, so the coil's two couldn't be
  identified. Claude's call under the delegation, recorded in D-21Nov.20.
- KiCad's model library has no 3D model for the Mini-Fit, VH or PUI footprints
  (nor the NANO2 fuse or Gecko).
- Still open: J101's footprint (Molex's drawing), the MCU buy (Seán,
  D-21Nov.19), the sounder's level at 3.3 V and B-07's panel test, then the PCB
  update and layout.

## 21 November 2026 — Layout: scripted, placed fresh; its open points decided (delegated)

- Seán set the layout's method (D-21Nov.21): both boards are the output of scripts
  in the repo, rerunnable from a clean state, with JLC's current capabilities
  cited; Burrito first, with review stops at placement, critical nets and the
  full route. He chose to start placement fresh, not from the 8 September draft.
- He delegated the open points that affect layout ("use your judgment to approach
  each of these open points. think deeply and decide."). Claude decided them:
  - Burrito's layout doesn't wait for Churro; Churro's power review is drafted
    next, then scripted capture and layout, working to 80 × 120 mm (D-21Nov.22).
  - Eight isolated M3 holes in four rows 73 mm apart, a pair flanking J102
    (D-21Nov.23). Inferred from a beam estimate, not measured: the first mode
    rises from ≈33 Hz on end supports to ≈300 Hz.
  - J102 stays where it sits (IR-3), at the aft end; connectors sit at the end
    their harness leaves by (D-21Nov.24). Both SMAs at the forward end
    (D-21Nov.25).
  - Four layers, 1.6 mm, JLC's impedance stackup with the 0.1 mm prepreg
    (D-21Nov.26), from JLC's published stackups and capabilities, read today.
  - Every part on top (D-21Nov.27): the courtyards add up to 36% of one side.
    D4501 is the one part below JLC Economic's 0402 minimum.
- J101's footprint: Claude reads Molex's drawing in the browser before the
  placement stop; Seán attaches the PDF only if that fails.
- Next: the phase 1 test of scripting and routing approaches, then the routing
  brief (phase 2).

## 22 November 2026 — Layout phase 1 (S1): pipeline tested

- Tested on a 105-part cut of Burrito (TB1):
  - `pcbnew` Python, our S-expression pass, `kicad-cli`, Freerouting 2.5.0,
    KiCadRoutingTools, the IPC API under Xvfb, kiutils and kicad-skip.
  - Scripts are in `tools/layout/phase1`; the report is
    `docs/briefs/layout-pipeline.md`.
- Observed on TB1:
  - KiCadRoutingTools routed every connection with no KiCad DRC copper error,
    exact widths and the GND plane unbroken, and kept 172 locked scripted items.
  - Freerouting either routed across the L2 plane or, with L2 a plane, left 50
    connections open; in every run it narrowed tracks to 0.075 mm.
  - SWIG can't set the stackup; our S-expression pass can, losslessly.
- TB2, all of Burrito, was placed by a crude script that left most connectors,
  the USB-C among them, mid-board instead of on an edge facing out. Seán flagged
  it on 22 Nov. Its route is a capacity hint only, and the Freerouting run on it
  was stopped.
- D-21Nov.24 amended: every connector sits on a board edge, facing out (Seán,
  22 Nov), and its coordinates are written in the board spec before placement.
- Recommendation, waiting for Seán's pick:
  - `pcbnew` builds and places, the S-expression pass sets the stackup and
    UUIDs, and the critical copper is scripted;
  - KiCadRoutingTools routes the rest, with Freerouting as the fallback;
  - KiCad DRC is the gate.
- 22 Nov, later: Seán picked the KiCadRoutingTools hybrid (D-22Nov.1). He asked
  why Freerouting used the inner layers. In the "alone" run L2 was left a signal
  layer, so the DSN allowed it; L3 carries slow signals by design (D-21Nov.26).
  Declaring L2 a plane fences it off, but then Freerouting left GND unconnected
  until our scripted vias, and it narrowed tracks below JLC's minimum whatever
  its neck-down settings. Impedance-controlled lines and each power block's
  datasheet layout are scripted and locked before the router runs (phase 2 brief).

## 22 November 2026: layout phase 2, Burrito's routing brief (S2 draft)

- `docs/briefs/layout-brief.md` drafts Burrito's half of the routing brief:
  Seán's nine points, each line tagged [R] (requirement or decision) or [J]
  (Claude's judgement). Churro's half waits for its power review.
- Observed in JLC's impedance calculator and order form (22 Nov):
  - JLC04161H-3313 (L1–L2 prepreg 0.0994 mm, core 1.265 mm, finished 1.56 mm)
    carries no stackup fee, like 7628 and 1080; 3313A and 7628G each added
    $50.45. Economic PCBA takes "standard" stack-ups only. The PCBA tier shows
    only after a Gerber upload, so 3313 under Economic is checked at upload.
  - On 3313: 50 Ω microstrip 0.151 mm; 50 Ω coplanar 0.142 mm with a 0.203 mm
    gap; 90 Ω pair 0.154 mm with a 0.203 mm gap. IPC-2141 estimates give 49.9 Ω
    and 92.0 Ω for the first and the last.
  - Tested impedance control, vias below 0.3 mm and filled vias are paid options.
- JLC's SMD spacing table is now text (updated 9 Sep 2026); its minimums are in
  the brief.
- J102's origin on the 8 September draft is (40, 230), 0°, top: the IR-3 datum.
- Burrito's inventory (step-9 netlist): 569 footprinted parts plus J101, whose
  footprint waits for Molex's drawing; 7,186 mm² of courtyard bounding boxes.
- Proposed for S2, not yet decided: order on 3313 without paid impedance
  control (amends D-21Nov.26), keep Economic, the four-band floorplan with an L4
  pyro corridor, the net classes, 0.3 mm plugged vias, ENIG.
- Later, 22 Nov: `docs/briefs/churro-power-review.md` drafts Churro's power
  review for S2, in the design-review format. Proposals:
  - PROP and ACT: an LM5069-2 with an external 60 V FET and a 2.5 mΩ shunt
    each (≈ 19 A minimum limit, Seán's call under C-02), and an INA237 per
    branch at 0x44 / 0x45;
  - 2S and 6S chargers: a BQ25756 each, autonomous, from a 24 V charge pair,
    with a comparator gate at 45 / 40 °C;
  - CATS 1S: a BQ25185 behind a small buck;
  - per-pair electrolytic damping and a Mini-Fit Jr. 2 × 4 for J801;
  - the CATS cell lead through a fused inline adapter;
  - a TCA9535 at 0x20 and a second ADS1115 at 0x49;
  - 80 × 120 mm held until S6, with 140 mm as the fallback.

  Stock is from the 21 Nov jlcparts scrape (`tools/layout/phase2/jlc_find.py`).

## 22 November 2026: S2 accepted

- Seán accepted both S2 drafts: "how this all sounds great. go for it!! I
  believe in you". Recorded as D-22Nov.2–7:
  - Burrito's stackup and order options, amending D-21Nov.26's impedance
    control (D-22Nov.2);
  - Burrito's layout rules from the routing brief (D-22Nov.3);
  - Churro's PROP and ACT stages (D-22Nov.4), chargers (D-22Nov.5), J801 with
    its damping and the CATS lead (D-22Nov.6), and its outline (D-22Nov.7).
- One correction at recording: the review had new INA237s at 0x44 and 0x45 on
  both branches. PROP's INA228 0x41 is already in the interface contract, so
  only ACT gets one (0x44). The review's tables now say so.
- `churro.md` is frozen (D-21Nov.9). The new I²C4 devices (0x44, 0x49, 0x20) are
  in both interface files, current-system and the firmware interface.
- Next: D4501's swap (capture step 10), the footprint audit and the sensor
  layout notes, then S3, Burrito's placement. Churro's capture runs while
  Burrito waits at S3.
- Capture step 10 (22 Nov): D4501 is now Nexperia's PESD5V0F1BL,315 in SOD882
  (D-22Nov.8), which Economic PCBA can place. Symbol kept (bidirectional part);
  footprint KiCad D_SOD-882, vendored. Netlist: 570 parts, 1831 pins, 0 pin
  changes; ERC unchanged (3 recorded exclusions); the full checker's 347 checks
  pass.
- Footprint audit before placement (22 Nov), capture steps 11 and 11a:
  - C1403 is a φ8 × 10 mm can (Nichicon PCW data, May 2024), not 8 × 10.5; its
    footprint moves to KiCad's `CP_Elec_8x10`, made for Nichicon's 8 × 10.
  - The MMC5983MA pads match MEMSIC's land pattern (Rev. A p. 20), read from the
    drawing in LCSC's viewer.
  - J4401's library footprint is KiCad's GCT USB4105 footprint pad for pad, so
    the recorded "mismatch" was the September PCB's; the regenerated board
    removes it.
  - U4302 (TXU0101DCKR, SC-70-6) had lands ending at ±1.275 mm, barely past the
    leads; they move to TI's DCK0006A pattern (0.9 × 0.4 mm at ±1.1 mm).
  - Every custom footprint Burrito uses now has a recorded basis
    (`hardware/croi2/footprint-audit.md`, from `tools/layout/phase3/fp_twins.py`):
    a pad-for-pad KiCad twin or the maker's drawing.
  - J101 (Molex 105311-1102) still waits for Molex's drawing, SD-105311-100.
    The shell can't reach Molex, and the drawing wouldn't open in the browser
    pane. Its place on the board is reserved.
  - Netlist unchanged apart from C1403's footprint; 347 checks pass.

## 22 November 2026: test points in three sizes (capture step 12, D-22Nov.9)

- Seán, from a DAQ board photo: big black loops on GND at the edges, orange
  loops between, 1.0 mm round pads for the rest, and only the TP number on the
  silkscreen.
- The first pass put 108 test points on the board. Seeing them placed, he picked
  the lean set: 47 test points.
  - 4 black Keystone 5011 loops on GND.
  - 18 orange Keystone 5003 loops: each regulator or switch output, the strobe and
    GNSS PPS.
  - 25 pads: BOOT0, the reset memory, the spare pins, power status, and the pyro
    ADC and arm-sense nodes.
  - A cut test point's net already had a probe point: a bus firmware reads, a
    Tag-Connect pin, a connector, or a 47 Ω / 0 Ω link to a rail with a loop.
- Keystone 5000 (red) isn't in JLC's assembly library, so the rail loops move
  to 5003 (C238124); 5011 is C238127.
- No test point goes on a fire net or a line that drives a fire switch.
- Netlist: 559 parts, 1820 pins, 61 pin changes; ERC unchanged.
- The full checker treats a test point as a probe, not a conductor: test points
  are out of the exact-net checks and have their own (TP1–TP5). TP2 (no fire net)
  and TP3 (size by net) were negative-tested on corrupted netlists.
- Steps 11b and 11c, footprints only:
  - U101's thermal vias go to 0.3 mm drill, since JLC charges extra below that.
  - J4401's two NPTH holes now sit on `*.Cu`, as KiCad 9 writes them. The step 11
    note was wrong: the regenerated board still showed J4401 differing from its
    library, and this was why.
- The refs become TP1–TP47 fore to aft in a later step, once the board's length
  is fixed.

## 22 November 2026: S3, Burrito placed at 80 × 180 mm (D-22Nov.10, D-22Nov.11)

- Seán saw the first placement and asked for a shorter board, the same width.
  Before the sweep he called 150–170 mm at 3/5.
- The sweep placed Burrito at every 10 mm from 210 to 150 mm with the same rules
  (`build.py --length`: each band's span in proportion to its parts' area, edge
  connectors slid clear of the holes):
  - every part places down to 170 mm; at 160, three parts don't fit;
  - the densest band is 0.60 at 190, 0.66 at 180 and 0.72 at 170.
  His call is half settled: placement fits inside his band only at its top
  (170), and routing room is still S5's to show. Seán chose 180.
- At 180, all 558 parts are placed and J101's block is reserved. No JLC spacing
  breach; 4 support-to-IC exceptions; 18 parts sit 4 mm outside their region.
  Band densities are 0.57, 0.60, 0.65 and 0.63.
- DRC: 0 errors beside the 499 unrouted connections. Two warnings: J6601's silk
  outline follows its body past the forward edge, as designed. Parity: J101 has
  no footprint yet. Two builds are byte-identical.
- Mounting holes: plated, with an exposed GND ring and stitching vias. The sled
  mounts Burrito on insulating standoffs or washers, so GND never touches the
  sled (IR-6). Seán picked this over bonding to the sled.
- Silkscreen:
  - Refs appear only on test points, connectors, ICs and LEDs. Each counts as
    courtyard while placing, and a pass after placement clears it of pads,
    courtyards, other silk and the edge. Every ref is on the assembly drawing.
  - The pin-1 marks of the custom footprints are 1.0 mm and clear their pads.
  - The bottom carries BURRITO, the version and team, a burrito with sparkles and
    steam, and the test point legend. The top carries "BURRITO R1.0", small.
- Capture step 13 numbers the test points TP1–TP47 fore to aft. Their label
  boxes are sized for "TP00" and they are placed in an order set by their circuits,
  so the renumbered rebuild moved nothing. The map is `hardware/croi2/test-points.md`.
- Doubts carried to S4/S5:
  - J4201 slid 17 mm aft past a hole row, to 21 mm from U401.
  - The Keystone loops have no 3D models.
  - "R1.0" is Claude's pick for the version.
  - The connector latch directions are still to check.

## 22 November 2026: Burrito's back silkscreen and 3D models (D-22Nov.12)

- Seán reviewed the back over three renders and set its content: the name in a
  Helvetica-style bold, the subtitle "Ogma 2", an original burrito rocket, the
  IF FOUND and HOUSTON lines, the team's logo, the test point legend in one
  column, the board's parts, and waves that fade into dots near anything.
  Sparkles, "PLUS ULTRA" and a moon were drawn and deleted at his word.
- The first redraw listed only TP1–TP22. Under the logo, the legend's column was
  blocked by four loop pins (TP34, TP35, TP37, TP39) and J501, and nowhere else in
  the lower half is long enough. Seán picked "Move 4 loops, keep layout" from
  three options. Two moves were enough:
  - TP37 and TP39 go to x = 75.5 mm, the free edge strip between J501 and J103,
    after everything else is placed (`PROBE_MOVES`). Their y and numbers hold.
  - TP34 and TP35 stay: the art stage picks the legend's pitch (1.42 mm) and
    start so that only short lines (TP12–TP16) pass them.
- The logo moved up 3.4 mm, not his "couple": the column needs 68 mm above J102
  and he asked for waves between the logo and the column heads.
- Every wave is cut by distance from ink and copper, not by a box: solid beyond
  2.1 mm, dashes that shorten, then dots down to 0.2 mm, nothing inside 0.45 mm.
  Copper is taken at its real shape (rings, slots, holes), grown 0.55 mm.
- The name is drawn as polygons from TeX Gyre Heros Bold (a free Helvetica
  clone, vendored with its licence), so the board file holds no font name.
- Claude's addition, at Seán's invitation and waiting for his yes: an Ogham line
  across the top band, "BURRITO MAQI OGMA" (Burrito son of Ogma), since the Ogam
  Tract credits the script to Ogma. `ogham_text=None` in the spec drops it.
- 3D models: 17 part types had none. Seven now use KiCad 9.0.7's own files
  (two as stand-ins: BMP390 and the SMA jacks); ten are drawn from the footprint
  outlines by `tools/layout/models3d.py`. Checked heights: NANO2 2.69 mm
  (Littelfuse), MAX-M10S 2.5 mm typical (u-blox), TPSM63603 1.9 mm maximum
  (TI's drawing; the features list says 1.8). Unverified: the VH, Mini-Fit and
  Gecko headers, the buzzer, the big loop and J102's ears. The basis of each
  is in `hardware/croi2/libraries/3d/GENERATED.md`.
- Checks: DRC 0 errors beside the 499 unrouted connections, the same two J6601
  edge warnings and J101's missing footprint; three builds byte-identical;
  every spec-column part number matched against the board's MPN fields.
- Corrections to earlier text: current-system's Croí CAD row still said the PCB
  was the 8 September draft with isolated holes; it now states the S3 build.
  The library manifest's revision note had repeated itself on each run.
- Still open: J101's footprint (Molex drawing SD-105311-100 unread); J103 is
  still a JST GH in the schematic against D-19Nov.5; Samtec lists the MPT's -SD
  option for existing business only.

## 22 November 2026: sweep before S4, written as verdicts and work orders

- At Seán's request, a reasoning pass over the whole board, kept to text to save
  usage: [burrito-sweep.md](docs/briefs/burrito-sweep.md). Recommendations, not
  decisions. No requirement document was re-read, and no placed block was
  compared with its datasheet figure; the file lists those as work.
- Its calls: stay one-sided at 80 × 180 (a second side buys about 20 mm, and the
  bay needs Jay's Rev 2 either way); no shield cans, but fenced feed lines and
  scripted stitching; L3 as a second ground plane with power islands (amends
  D-21Nov.26, needs Seán's yes); keep KiCadRoutingTools for the non-critical
  nets and freeze its output as route files the build replays.
- J101: Molex drawing SD-105311-100 rev H was read on LCSC's copy. Hole sizes
  and positions are in the file's section 10. One feature, the peg's side, is
  to confirm before the footprint is built. The reserved block can shrink from
  20 × 22 mm to about 11 × 9 mm.
- Open for Seán: J102's -SD option (existing business only on Samtec's
  drawing), J103's part, the long-lead buy, the Ogham line.

## 22 November 2026: Seán accepts the sweep; execution brief written (D-22Nov.13 to D-22Nov.19)

- Seán accepted the sweep's calls ("I trust your calls on everything above") and
  made two of his own:
  - one side stays, and the board gets shorter through 0402 passives and a
    smaller J101 block ("Let's do this {...}", read as: do both now);
  - J102 drops Samtec's screw-down option ("we must be able to get it").
- Recorded as D-22Nov.13 (one side, 0402s, J101's block, length to re-pick),
  .14 (J102), .15 (L3 as ground), .16 (RF fences, no cans), .17 (router fenced,
  routes frozen), .18 (J103 as Micro-Fit, void if a 2-contact Gecko exists) and
  .19 (function names on the top silk). The Ogham line is accepted.
- The ordered work is in
  [burrito-execution-brief.md](docs/briefs/burrito-execution-brief.md): stage A
  (parts and footprints), B (re-place, stop 1: Seán picks the length), C (S4,
  stop 2), D (S5, stop 3).
- He skipped the call on GNSS loss with LoRa keyed. He starts the parts buy on
  Monday 23 November.
- Nothing was built in this entry: the board is still the 80 × 180 build of
  commit e67de42.

## 22 November 2026: execution brief, stage A, capture step 14: J103 becomes a Micro-Fit (D-22Nov.18)

- Harwin's Gecko G125 data sheet lists 6 to 50 contacts, and the jlcparts scrape
  has nothing under 6, so no 2-contact Gecko exists and D-22Nov.18 stands.
- J103 is now Molex 43650-0215: Micro-Fit 3.0 vertical header, single row, two
  circuits, polarizing peg, through-hole (JLC C293740, 2,209 stocked on 21 Nov).
  Vertical, as the GH was and as the other side-edge connectors are.
- Molex lists 43650's mates as 43645 and 171850 only (Micro-Fit 3.0 overview
  987650-5984 rev 6), so Churro J701's dual-row 43025 plug isn't a listed mate.
  Nobody has tried it by hand yet: one plug and one header settle it.
- Footprint: KiCad 9.0.7's, vendored. Model: drawn by `models3d.py`; the 9.9 mm
  height is JLC's unlabelled figure, to check against Molex's drawing.
- Checks run: 0 pin changes; ERC unchanged (3 recorded exclusions); checker
  353 checks pass, including the new A13b; manifest regenerated.
- Found on the way: Churro's J601 temperature probes were to be a 4-contact Gecko
  (D-19Nov.5), which can't exist either. That's Churro's call, for Seán.
- The board isn't rebuilt in this commit: stage B re-places everything once the
  part changes are in.

## 22 November 2026: stage A, capture step 15: J101's Nano-Fit footprint

- `Ogma2:105311-1102` is drawn by the step script from Molex drawing
  SD-105311-100 rev H: pin holes Ø1.20 at 2.50 mm, clip holes Ø1.60 C = 6.84 mm
  apart on the row, peg hole Ø1.30 unplated, 1.34 mm off the row, midway.
- The peg sits on the latch side. Two sources agree: the drawing's views (the
  sweep's reading) and KiCad 9.0.7's footprint for the non-clip sister part
  105309-xx02, whose housing numbers match. A text pull of the drawing today
  gave the same hole sizes and offsets but doesn't say the side.
- Pads are ours: pins Ø1.8, clips Ø2.1 with no net (0.22 mm from the pins), so
  no ground sits beside the pack's positive pin. `s15_check.py` checks every
  hole against the drawing and the gaps against the board minimums: copper to
  the peg hole 0.28 mm, rings 0.30 and 0.25 mm.
- The spec drops J101's 20 × 22 mm block and puts J101 on the left edge, latch
  to the edge. Courtyard 7.3 × 9.9 mm; the plug's latch arm isn't drawn, since
  no receptacle drawing was read.
- Checks run: 0 pin changes; ERC unchanged; checker 354 checks, no part without
  a footprint; manifest and PDF regenerated. The board is rebuilt in stage B.
- Settles the peg side for good: the first 105311-1102 that arrives, laid on a
  print of the footprint.

## 22 November 2026: stage A, capture step 16: the 0402 swap

- 200 of the 387 0603 resistors and capacitors move to 0402: 105 resistors and
  95 capacitors, 522 mm² of courtyard. Each swapped part carries its JLC part
  (MPN and LCSC fields): 22 types, 15 Basic (187 parts) and 7 Extended
  (13 parts).
- The script (`s16_0402.py`) classifies every 0603 part by its nets against the
  brief's rules and writes each part's reason to `passives-0402.md`. How each rule
  was read is in the script's header. Three readings are mine and stricter than
  the brief's words:
  - the whole of the 06 sheets counts as fire path (76 parts stay);
  - a capacitor's stated voltage stays a floor, so the fifteen 1 µF X7R 16 V parts
    stay: JLC's best 0402 1 µF X7R is 10 V;
  - 0 Ω links aren't in the swap list and stay.
- One assumption: the six sensor rail links (47 Ω, 22 Ω) carry under 20 mA, so
  under 19 mW. The sensor supply currents weren't re-read today.
- Checks run: 0 pin changes; ERC unchanged; checker 354 pass; the step's check
  re-asserts the rules on the result; `jlc_passives.py` still matches every
  generic value line left; manifest and PDF regenerated. The placer already
  had JLC's 0402 spacing (0.15 mm chip to chip, 0.18 mm to an 0603), cited in
  `engine/place.py`; checked, not changed.

## 22 November 2026: stage A, A5: the schematic checks (sweep §7.5–7.9)

What the sheets show, read from the step-16 netlist:

- **LoRa port:** `LORA_RF_SUBG` joins J4601 and the Wio-LR2021's RF pin, and
  nothing else: no ESD part and no DC path to ground on the board. Proposed for
  stop 1: the GNSS port's PESD5V0F1BL,315 (C45961) at J4601 too.
- **GNSS antenna supply:** none. The sheet is for a passive antenna and the
  MAX-M10S's VCC_RF is open, so there's nothing to limit.
- **Pyro outputs:** no capacitor on `OUTPUTn_HIGH` or `OUTPUTn_LOW`. Proposed for
  stop 1: 1 nF C0G to ground on each of the six (C106246). Checker A3 and A9
  would change with them.
- **USB:** USBLC6-2SC6 (D4401) on D+, D− and VBUS at J4401. CC1 and CC2 reach
  only their 5.1 kΩ Rd resistors, so no IC sits on them.
- **CAN:** ESD2CAN24 at each connector (D501 at J501, D502 at J502).
- **Safe in reset:** every pyro switch input and low-side gate has a 100 kΩ
  pull-down: the three FIRE and LS_SELECT nets, `PYRO3_HS_ENABLE` (behind the
  U6502 AND), and the three GATE nets. The checker named eight of those
  eleven. It missed the gate pull-downs (R6305, R6405, R6505). New assertion
  A1b names them, and a negative test (R6505 left open) is rejected. The
  checker is at 357 checks.
- **BOM variants:** J101 and J102 are both fitted on the schematic; nothing in
  KiCad 9 marks them exclusive (A17). Stage D writes the two variants.
- Checked and not a fault: the magnetometer's CAP pin on `MAG_3V3` is MEMSIC's
  internal tie, as the capture spec records.

## 22 November 2026: stage B to stop 1: silk names, band areas, the length sweep, the back refit

- **Top silk (D-22Nov.19).** Function names replace the connector refs, and the
  LEDs say what they mean. A board-axes mark (X to the nose) and a white S/N box
  are board-only footprints from `tools/layout/marks.py`. Each counts as
  courtyard while placing.
- **Band areas** re-measured on the 230 mm board: 2002, 1847, 1460, 3891 mm². The
  total barely moved (9200 against 9252): the names, the marks and the real J101
  and J103 took back the 522 mm² the 0402s freed.
- **The back follows the length.** The legend's window and IF FOUND move with
  the aft end. Through-hole loops keep their pins out from under the back's fixed
  blocks while placing (`art.art_skeleton`), so the spec's PROBE_MOVES is empty;
  the build still moves any loop that blocks the legend (`clear_legend`). The
  parts list now starts level with the legend (102.95 mm, was 115 mm).
- **Placer fixes:** fiducials are keep-outs, which a placed mark and J2301 had
  overlapped. FID3 moves to x = 12 mm, inboard of the left-edge column. The marks
  stay upright.
- **The sweep** (`tools/layout/sweep.py`, table in
  `hardware/croi2/output/layout/length-sweep.md`) found the following:
  - every part places at 180–165 mm, with the densest band at 0.648, 0.671,
    0.691 and 0.718;
  - at 160 mm the S/N box doesn't place;
  - at 155 mm TP19 and TP39 don't place either;
  - at 150 mm and below the left edge is full;
  - the back fits at every length that builds.
- **The 180 mm board was rebuilt** into the repository. Checks run:
  - two builds gave the same bytes;
  - DRC 0 errors, plus 2 accepted warnings for J6601's silk at the edge;
  - schematic parity clean; 499 connections unrouted;
  - test-point positions refreshed: 31 of 47 are now out of fore-to-aft order,
    and the numbers are kept.
- **Stop 1** is [burrito-stop1.md](docs/briefs/burrito-stop1.md). By the brief's
  rule the length stays at 180 mm. Four calls are waiting for Seán: the length,
  J102's -SD, the two A5 proposals, and test-point numbering.

## 22 November 2026: Seán's answers at stop 1; capture step 17 (D-22Nov.20)

- Seán, on the A5 proposals: “Yes absolutely add the esd protect and the 1nf
  caps.” Step 17 adds them:
  - D4601 (PESD5V0F1BL,315) on `LORA_RF_SUBG` at J4601;
  - C6601–C6606, 1 nF 50 V C0G 0603, on each pyro output at J6601.
- Checks run:
  - 566 parts, 14 pin changes (exactly the 7 new parts' pins);
  - ERC unchanged;
  - checker A3 and A9 amended and A23 added: 364 checks pass;
  - expected pins, manifest and PDF regenerated.
- Seán, on test points: “We are not deleting any test points so don’t worry about
  renumbering”. The numbers stay.
- J102: Seán asked for an agent to look for earlier stock at Mouser, Arrow and
  elsewhere. The interruption stopped it before it reported, so the question is
  open.
- Next: his ask to fit 80 × 160 mm, with the S/N box and the rocket moved.

## 22 November 2026: Burrito at 80 × 160 mm (D-22Nov.21); J102 stock

- Seán: “Let’s try get 80x160”, with “the serial number thing can just all be
  shifted down, the flying burrito too”. He took the S/N box to be on the back;
  it was on the top silk (MK2). It now sits in the back's art, under the parts
  list, and MARK_SERIAL stays in the library unused.
- **Band areas** re-measured on the 230 mm board after step 17 and the box's
  move: 2031, 1861, 1356, 3891 mm² (band 3 lost the box's 105 mm²).
- **IF FOUND** now sits low enough for the rocket to keep its 180 mm size
  (`art.found_at`): the first 160 mm build fitted it at 0.70, not 0.75. A
  local name in `board_art` that shadowed `found_at` is renamed.
- **TP19** (the timing strobe, an orange loop) found no room within 40 mm of
  R203 and R205: at 160 mm the back's fixed blocks cover the board's middle,
  and no loop pin goes under them. `build.py` now gives such a test point the
  nearest spot anywhere, after the others, and reports it as `probes_far`.
  TP19 sits at the left edge, 43 mm from its circuit. In the stage B sweep it
  had already gone 29 mm away at 160.
- **The 160 mm board** is in the repository. Checks run:
  - 567 of 567 placed, with the axes mark; no JLC spacing breach;
  - densest band 0.735 (power and harness); the others 0.672, 0.662, 0.625;
  - the back: no misses; the S/N box at 117.45 mm, the rocket at 0.75;
  - two builds gave the same bytes;
  - DRC 0 errors, plus J6601's 2 accepted silk warnings; schematic parity clean;
  - test-point positions refreshed: 43 of 47 are out of fore-to-aft order now.
- **Correction to stop 1:** “499 connections unrouted” was DRC's count, and
  DRC's report stops there. It was 499 at 180 before step 17 and is 499 at 160
  with 14 more pins. The netlist has about 1,376 connections, none routed.
- **Renders:** the front at 180, 170 and 165 mm (before step 17), and the
  front and back at 160 mm, sent to Seán.
- **J102 stock.** Seán had the agent rerun. It read each distributor's page on
  22 Nov (using the built-in browser where the fetcher was blocked):
  - Mouser Ireland: 706 of MPT-08-01-01-L-RA-SD, €7.02 each at 1, dispatch now;
  - Arrow: 32 in the Netherlands, 2 days;
  - Farnell Ireland: none, 16 weeks; Avnet none, 10 weeks;
  - Samtec offers it as a sample.
  Two notes it raised, not checked: Samtec's distributor table shows DigiKey
  with 469, against the zero seen earlier; Master Electronics' page says the
  part is no longer made, while Arrow lists it as active.

## 22 November 2026: C6601–C6606 sit away from J6601

- Checked after the 160 mm build: the six 1 nF capacitors landed 14–20 mm from
  their J6601 pins (C6602 nearest at 14.5 mm, C6603 furthest at 20.2 mm). The
  general placer pulls them toward each output net's centre, between the
  connector and the switches. D-22Nov.20 wants them at the connector, so S4
  anchors them there. The first 12 mm of the board keep their spec positions
  at any length, so this doesn't bear on the length.

## 22 November 2026: Seán's answers on the 160 mm board; stage B2 starts

- Fable surveyed the placed 160 mm board and wrote the stage B2 brief
  ([burrito-stage-b2-brief.md](docs/briefs/burrito-stage-b2-brief.md)): settle
  the placement before any copper, measured by a routability meter.
- Seán agreed with its calls and answered each:
  - J102 keeps -SD and he orders from Mouser (D-22Nov.22). Mouser Ireland
    holds 66 of the mate, MPS-08-01-01-L-RA-SD, with 160 due 21 Dec.
  - Surface-mount test loops: yes, without another stop.
  - MCU pin swaps: “yes you may swap any pin you want so long as it’s justified
    and verified and documented”. ST's open pin data may be cloned.
  - The S/N box goes on the top silk, in free space.
  - His bet: 160 mm doesn't route without a re-place, 1/5.
- `hardware/croi2/AGENTS.md`: J101's line updated; it has had its footprint
  since capture step 15.

## 22 November 2026: stage B2 step 1, yardsticks and a routability meter

- `tools/layout/engine/metrics.py`, in seconds, written into `build.json` and
  `output/layout/metrics.md` by every build:
  - signal wire as spanning trees, by net class, and how often they cross;
  - wrong-side pins on each IC of 16 pins or more;
  - each test point's stub, to its net's nearest pad and to its route;
  - plane pads with no legal via spot within 1.5 mm;
  - a congestion map on a 2 mm grid.
- `tools/layout/engine/fanout.py` plans a via for each surface-mount pad of a
  plane net, one each, at each net pair's real clearance (0.5 mm by fire
  copper). Plane nets: GND to L2, and each rail feeding four ICs or more to an
  L3 island (D-22Nov.15): BOOT_3V3, CAN_3V3, COMMS_3V3, FLIGHT_3V3, LORA_3V3.
  "Feeds four loads" is read as four ICs. Its vias pass KiCad DRC with no error.
- `tools/layout/meter.py`: that fanout, then KiCadRoutingTools (1577fa3) on L1
  and L4 for every other net, our own connectivity check, DRC by type, vias,
  length ratios, time and memory. It passes the router each net's clearance,
  since the router can't read the fire rule from the `.kicad_dru`, and leaves
  out the two RF lines, which stage C scripts. Nothing it routes is kept.
- `build.py --set` runs a statement in the spec for trial builds only.
- Fast yardsticks on today's 160 mm board (f7e9e695):
  - 330 signal nets;
  - 8032.5 mm of spanning trees, with 3221 crossings;
  - 81 wrong-side pins: U201 39 of 77, U401 19 of 28, U1301 10 of 20, U6404
    5 of 5;
  - test point stubs: median 12.5 mm to their route, 13.7 mm to the nearest
    pad; 28 over 10 mm and 8 over 20 mm;
  - 61 of 596 plane pads without a via spot: 28 in the flight band, ten of
    them U201's;
  - 47 congested cells, 15.6 mm of overflow.
- A first meter run, before the router had the fire clearances, left 119 of
  330 nets open and broke the 0.5 mm fire rule 463 times. The baseline is
  being run again with them and is logged when it's done.

## 22 November 2026: stage B2 step 2, the S/N box on the top silk (D-22Nov.23)

- Seán: “keep it. S/N is useful, put it in the free space up top”. `art.py`
  now draws "S/N" and a filled 10 × 3 mm box on the top silk after placing,
  under the name tag first, clear of every pad, courtyard and top silk item
  (the function names included). It never counts as courtyard. At 160 mm it
  lands at (58.5, 143.0) mm, in the bottom right.
- The back no longer carries it, and `MARK_SERIAL` is gone from `marks.py` and
  the library (the file left in step 1's commit; the manifest drops it here).
- Placement unchanged. Two builds gave the same bytes; DRC 0 errors and
  J6601's 2 accepted silk warnings; schematic parity clean.

## 22 November 2026: stage B2 step 4, surface-mount loops (capture step 18, D-22Nov.24)

- Seán: surface-mount loops, “absolutely”. Keystone's SMT Test Points page was
  read in the built-in browser (Keystone's own site refuses fetchers; Mouser's
  copy rendered): the colour-keyed 5190TR series suits “most standard probes,
  clips and hooks”, pad 3.0 × 1.5 mm. Picked 5194TR, yellow (C22388408, 486 in
  JLC's 21 Nov scrape); orange isn't in JLC's library. The micro-miniature 5015
  is for miniature probes, 5019 isn't at JLC, and 5016 needs a 4.7 × 3.4 mm pad.
  Harwin S1751 isn't in JLC's library either.
- Capture step 18: 18 parts' footprint and fields, 0 pin changes, ERC unchanged,
  checker 364 pass (TP3 follows). Footprint drawn by the step; model drawn.
- Trial against the same placement with through-hole loops:
  - test point stubs, median to route: 12.5 → 9.2 mm; over 10 mm: 28 → 21;
    over 20 mm: 8 → 6; TP19 no longer needs the far fallback;
  - wire 8032.5 → 7938.3 mm; crossings 3221 → 3149; congestion overflow
    15.6 → 14.2 mm; densest band 0.735 → 0.731.
  Kept. Two builds gave the same bytes; DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.

## 22 November 2026: stage B2 step 3, the comms MCU turned

- U401 at each of four angles (trial builds, fast yardsticks): only 180° puts
  its USB pins on the side facing J4401, and it cut U401's wrong-side pins from
  19 to 10, but BZ9001 and D9001 found no room. 7 mm left of centre (x = 33 in
  the spec) fixed that and helped everything else. Against step 4's board:
  - U401 wrong-side pins 19 of 28 → 9 of 26; all ICs 81 → 65;
  - wire 7938.3 → 7814.6 mm; crossings 3149 → 3015;
  - test points over 20 mm from their route 6 → 4; densest band 0.731 → 0.710;
  - plane pads without a via spot 61 → 58;
  - congestion overflow 14.2 → 15.6 mm. Every trial has the same 47
    over-capacity cells, so the map may be measuring fixed obstacles; the
    meter's baseline will say whether to keep it.
  x = 30 cut wire further but pushed the densest band to 0.745; x = 36 with a
  bigger indicator region was close, with more crossings.
- U201 at 90°, 180° or 270° each left BZ9001 unplaced and added 2–4% of
  wire; 180° would have cut its wrong-side pins to 27 of 78. It stays at 0°;
  pin swaps (step 7) are its lever.
- The layout brief says U401 sits near the centre line; it is now 7 mm left
  of it. Two builds gave the same bytes; DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.

## 22 November 2026: stage B2 step 1, the meter's baseline

- The router sets its clearance floor to the widest class in a call
  (KiCadRoutingTools' `routing_config`), so with the fire rule passed in, one
  call routed everything at 0.5 mm and left 260 of 328 nets open. The meter now
  routes class by class, widest copper first, each pass on the last:
  SRC_6A, PYRO_RAIL, FIRE, LOGIC_FEED, FIRE_LOGIC, USB_DIFF, CAN_DIFF,
  RAIL_3V3, Default.
- Baseline on step 1's board (f7e9e695), quick mode, the fire rule as written.
  Two runs gave the same numbers:
  - 111 of 328 signal nets open (33.8%), 169 connections; 777 router vias;
    7455.2 mm of track; length over Manhattan, median 1.02 and 90th
    percentile 1.77; about 8 minutes and 1.76 GB peak;
  - open by class: Default 87 of 273, SRC_6A 2 of 2, PYRO_RAIL 4 of 4, FIRE
    5 of 9, FIRE_LOGIC 7 of 9, LOGIC_FEED 3 of 5, USB_DIFF 2 of 4, CAN_DIFF
    0 of 4, RAIL_3V3 1 of 18; by band: RF and fire 19, flight 44, comms 18,
    power and harness 30;
  - the plane fanout placed 535 vias for 596 pads;
  - DRC: 11 clearance errors, all the fire rule at the output stage, where a
    fire track leaves a pad within 0.5 mm of the same part's other pads
    (Q6301 / Q6401 / Q6501, U6304 / U6404 / U6504). Stage C scripts that copper.
- What it says: SRC_6A (4 mm) and PYRO_RAIL (2 mm) don't route as tracks at
  all; stage C pours them. FIRE_LOGIC's nets start at U201's 0.5 mm pitch,
  where a 0.5 mm clearance can't escape: for Stop 1b. Default's 87 open nets
  are the placement's share.
- Freerouting (optimiser off, 40 passes) ran 40 minutes without finishing, so
  gave no count. The meter now takes `--fr-passes` and logs as it goes; a
  10-pass run is going.
- The congestion map is deleted, by the brief's rule: its heat doesn't sit
  where the router fails. Across the 1186 cells five or more Default nets
  cover, the rank correlation between a cell's use and the share of those
  nets left open is 0.05. Its peak over a net's box predicts an open net no
  better than the box's half-perimeter alone (AUC 0.80 against 0.81), and
  within the two longest quartiles of nets, where 74 of the 87 failures are,
  its mean separates open from routed at 0.53 and 0.55.
- `build.py --netlist` builds a trial from another netlist (step 7).
- Seán's bet (160 mm doesn't route without a re-place, 1/5) holds on this
  run, and the model's (it routes with no part moved, 1/5) fails.

## 22 November 2026: stage B2 step 7, MCU pin swaps (capture step 19, D-22Nov.25)

- The possible fault, checked first: it holds. ST's datasheet (DS14258 rev 6,
  table 14 note 7; table 58) puts a 30–50 kΩ pull-up on PA15 from reset, as
  on PA13 and PB4. Against R7002's 100 kΩ that held `FOINSE_RETURN_EN` at
  2.2–2.5 V until firmware drove it: over the TPS2553's 1.1 V enable threshold
  (TI SLVS841G) and the TMUX1511's 1.2 V select threshold (SCDS390B). So U7001
  powered Foinse's aux rail, and U7002 joined its I²C and fault lines, at every
  power-up. RM0481 itself wasn't reachable (st.com refuses the fetch); the
  datasheet states the same reset pulls.
- AN2606 rev 70 table 137: the ROM bootloader drives PA9 (USART1 TX), which
  held `PYRO1_LS_SELECT`, and PA11 / PA12 (USB), which held `NOR_EN` and
  `FLIGHT_COMMS_EN`.
- `tools/layout/pinswap.py` moves nets only where ST's pin data says the new
  pin carries the function (cloned STM32_open_pin_data 45c0459, kept in
  `libraries/inputs/st-open-pin-data`). Rules it keeps, with the checker's new
  A24–A26: no pulled-down output on PA13, PA15, PB4 or a pin the bootloader
  drives; no fire, low-side, arm-sense or staging-latch net on any bootloader
  pin; fire pins on port E and the low sides on three other ports; no fire pin
  or low side beside another, an arm sense, the staging latch, the new-flight
  request or a supply pad; none of the fire chain or arm senses on a pin with a
  trace, debug-trigger, tamper, RTC_OUT or LSCO output. As captured, channel 3's
  fire pin (PE12) sat beside the recovery arm sense and its low side (PD14)
  beside the new-flight request; a bridge there would show only when armed.
  The spare test pads take the three driven pins and are renamed `TP_PA9`,
  `TP_PA11`, `TP_PA12`.
- Search: nets that must move go first, then best single swaps until none saves
  1 mm. Two rounds with a re-place between; the second only tidied (7 flight
  and 5 comms nets). The first versions put a low side on PB2 (RTC_OUT2 and
  LSCO, which outlive a reset), the staging arm sense on a bootloader pin and
  a fire pin beside VCAP; the rules above came from those.
- Result: 36 flight and 12 comms nets moved; 56 pin changes; ERC unchanged;
  51 AF and ADC rows match ST; checker 369 pass. A24 and A25 fail on step 18's
  netlist (PA9, PA11, PA12, PA15) and pass now. Every move is in the
  [firmware interface](docs/firmware-interface.md#pin-changes-d-22nov25) for
  Anav. No peripheral instance changed.
- Against step 3's board: wire 7814.6 → 7545.1 mm; crossings 3015 → 2633;
  wrong-side pins 65 → 55 (U201 35 → 25, the gate; U401 9 → 6); test point
  stubs median 9.2 → 8.4 mm, over 10 mm 21 → 17, over 20 mm 4 → 3; densest
  band 0.710 → 0.724 (+2.0%); plane pads without a via spot 58 → 61 (+5%).
  The last breaks the brief's 2% rule. Kept: four of the moves were required
  whatever the routing, and the gains are large. Builds of the same swaps from
  netlists that differ only in net names gave 57–61 such pads and 7545–7656 mm
  of wire, so a 2% rule on small counts sits inside the placer's own scatter.
- Not done: the flash group to one side of U201. Only the bottom side has every
  OCTOSPI1 signal, and IO3's pin there (PA6) is one the bootloader drives. A
  forced bottom-left group cut its spans from about 119 to 79 mm but left an
  ADC input and a low side without a legal pin; for Stop 1b.
- BZ9001 joins the spec's placement priority: it found no room after the swaps.
- The library manifest now lists step 18's footprint, missed in that commit.
- Two builds gave the same bytes (18bdb9f9); DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.

## 22 November 2026: stage B2 step 5, test points by route

- A test point's cost is now its pad's distance to its net's route: the
  spanning tree over the net's other pads, as the yardstick draws it
  (`engine/place.py`, `probe_route`). The search starts at the point of the
  route nearest the circuit and looks 10 mm past its first fitting ring.
- The pads on the six pyro ADC nodes and `BAT_BLOCK_GATE` (TP5–TP7, TP9–TP11,
  TP43) go in with their circuit, as soon as its parts are down, and look
  20 mm past their first fit; the spec lists their nets (`PROBES_WITH_CIRCUIT`)
  and the limits (`PROBE_STUB_MAX`, 10 and 20 mm). `build.json` reports misses.
- A first trial with a 10 mm look for all left TP6 at 11.2 mm; a 20 mm look for
  all sent TP27 to 32.4 mm. The split above gave the result kept.
- Against step 7's board: stubs median 8.4 → 4.7 mm, over 10 mm 17 → 9, over
  20 mm 3 → 1; wire 7545.1 → 7432.2 mm; crossings 2633 → 2494; wrong-side pins
  55 → 54; densest band 0.724 → 0.707; plane pads without a via spot 61 → 62
  (+1.6%). Kept.
- All seven with their circuit are within 10 mm. One miss: TP37
  (`LOGIC_SELECTED`, a yellow loop) at 21.5 mm, in the full power band.
- Two builds gave the same bytes (f6f630f0); DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.

## 22 November 2026: stage B2 step 6, distance rules

- The sweep's section 5 limits are `NEAR` rows in the spec, each with its
  source: one 100 nF per MCU supply pin within 3 mm (matched one to one; the
  3 mm is a judgement), VCAP capacitors within 2 mm, crystals within 5 mm, the
  three TPS7A91s' and the TPS70933's input and output capacitors within 2 mm,
  C6601–C6606 within 3 mm of their J6601 pins, D4501 and D4601 within 1 mm of
  the line between connector and module. Gaps are pad edge to pad edge. The
  yardsticks report every miss (`metrics.near`).
- The build places each rule's parts as soon as what they're measured from is
  down, before the general parts, pulled hard to the pads the rule names; the
  ESD parts aim for their line.
- Misses: 16 → 9. Fixed: both VCAP pairs (7.2 and 7.0 mm before), U1801's,
  U1901's and U1102's capacitors. Left:
  - U1701's output capacitor, 6.0 mm;
  - C6601–C6606, 6.7–9.7 mm. J6601's top row of pins sits 4.3 mm inside its
    courtyard, so 3 mm can't be met for the three HIGH capacitors with every
    part on top; the LOW row could. A template below the connector is next;
  - D4501 and D4601, 2.6 and 2.9 mm off their lines, at the module end.
- Not done: stamping pyro channels 2 and 3 from channel 1.
- Against step 5's board: wire 7432.2 → 7467.6 mm (+0.5%); crossings 2494 →
  2437; wrong-side pins 54 → 52 (U201 25 → 26); plane pads without a via spot
  62 → 59; stubs median 4.7 → 4.2 mm, one over 20 mm (TP36, 22.1 mm, where TP37
  was); densest band 0.707 → 0.708. Kept.
- Two builds gave the same bytes (bbab4a1a); DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.

## 22 November 2026: stage B2 steps 8 and 9, not kept

- Step 9, the bands: six rounds of trial builds, each scaling every band's
  `BAND_AREA` by its density over the mean. The spread between the densest and
  sparsest band went 0.074 → 0.039 → 0.032 → 0.037 → 0.018 → 0.023, never the
  brief's 0.01: each re-place moves the densities by about as much as the
  correction. The round with the narrowest spread cost 3.5% more wire and 6%
  more crossings; the last cost 2.3% more crossings and a second test point
  over 20 mm. By the brief's 2% rule, reverted: `BAND_AREA` stays
  [2031, 1861, 1356, 3891], densities 0.684 / 0.634 / 0.702 / 0.708.
- Step 8, the refinement pass (swapping like parts and flipping two-pin parts):
  not written. For Stop 1b.

## 22 November 2026: stage B2 step 10 and Stop 1b

- Final checks on bbab4a1a: two builds the same bytes; DRC 0 errors and the 2
  accepted warnings; schematic parity, ERC and the checker (369) clean.
- The meter, twice on the final board: 108 of 328 signal nets open (32.9%),
  164 connections, 748 vias, 7596 mm, the same both times; 9 DRC errors, all the
  fire rule at the output stage. Baseline was 111.
- The length rule fired (over 5% open): 165 mm leaves 105 open, 170 mm 103.
  Length isn't what holds the router back.
- Freerouting gave no count in two tries (40 passes, 40 minutes; 10 passes,
  stopped at 42 minutes inside its first routing pass); its fanout escaped 1518
  of 1802 SMD pins.
- Renders: front 3D, front copper and silk, back.
- Report and calls: [Stop 1b](docs/briefs/burrito-stop1b.md).

## 22 November 2026: Seán's answers at Stop 1b

- Seán: “1.yes. 2.yes. 3.yes 4yes. 5.what is stage c?”
- 160 mm stays (noted on D-22Nov.21). `FIRE_LOGIC` keeps 0.5 mm and stage C
  scripts its escape from U201; U201's pads are 0.5 mm apart, so the rule is
  waived only inside its courtyard (D-22Nov.26). The pyro channels are stamped
  in stage C and the refinement pass is dropped (D-22Nov.27). Both are in the
  execution brief's stage C.
- C6601–C6606 to J6601's courtyard: next commit.
- Stage C was explained in chat; it waits for his go.
- Before any of this, everything was copied to Seán's Mac: the repo into his
  clone as `origin/main`, and the session's scratch, the layout lab and the
  transcript to `Claude outputs/2026-11-22-burrito/stop1b-backup/` beside it,
  checksums verified there.

## 22 November 2026: C6601–C6606 at J6601 (Stop 1b call 3)

- J6601's name filled the strip behind the connector, so the capacitors had
  gone to its sides, 6.7–9.7 mm from their pins. The name now sits 1.6 mm
  further aft (`spec.SILK_NAME_GAP`), and the placer keeps it clear as a box
  of its own instead of folding it into J6601's courtyard. The three high-side
  switches move 0.32 mm aft (anchor y 24.0 → 24.35 in the 230 mm frame) so
  their refs clear the name.
- The capacitors go in HIGH first, searched at 0.05 mm (`step` on their
  `NEAR` rows): their centres have 0.1 mm of play in the strip, which the
  usual 0.25 mm search kept missing.
- Gaps, pad edge to pad edge: HIGH 3.7 / 3.9 / 3.7 mm (C6601 and C6605 beside
  the connector, C6603 behind it), LOW 0.9 / 2.1 / 2.1 mm. Rules: 5 mm HIGH,
  3 mm LOW (D-22Nov.28). Distance-rule misses 9 → 3: U1701's output capacitor
  (6.0 mm), D4601 (2.9 mm off its line), D4501 (1.7 mm, was 2.6).
- Band density now counts a set-off name's own box. Before, J6601's whole
  union box was counted; band 1 reads 0.660 against 0.684.
- Against bbab4a1a: wire 7467.6 → 7478.6 mm (+0.15%); crossings 2437 → 2470
  (+1.4%); wrong-side pins 52 → 48; plane pads without a via 59 → 59; stubs
  median 4.2 → 4.2 mm, over 10 mm 6 → 4, over 20 mm 1 → 1 (TP36, 22.1 mm);
  densest band 0.708 → 0.708.
- Tried and not kept: anchors at 24.5 (crossings +3.1%, TP19 out to 25.7 mm);
  a 1.55 mm gap (too thin: four capacitors missed).
- Three builds gave the same bytes (7451d7d4); DRC 0 errors and the 2 accepted
  warnings; schematic parity clean.
- Correction to the first point: the name sits 1.6 mm behind J6601's
  courtyard, where it was 0.25 mm, so it moved 1.35 mm aft, not 1.6 mm.

## 22 November 2026: two notes from Seán's evening message

- Seán: “Make sure to take note of that one thing left for stage c.” C6603's
  join to J6601 pin 2 is now a line in the execution brief's stage C, as well
  as D-22Nov.28's last column.
- Seán: “Do we need to add more layers?” Not answered: an open row in
  `decisions.md`, and a layer test written into the execution brief, to run
  before stage C on his go. No model verdict is recorded; his call comes first.
- Read from `tools/layout/meter.py` for that brief section: Stop 1b's meter
  routed on L1 and L4 only, one pass with no rescue laps, widest classes first.

## 22 November 2026: Seán's call on layers

- Seán: “We need 6 layers. Intuition. 4/5. Second yes.” His bet and the
  model's three (written before his) are in the taste ledger. The open row in
  `decisions.md` now proposes six; it isn't decided until the layer test's
  table is read. The test is approved and waits for Opus.
- Claude Fable's view, asked for: six, at 3/5. There is no copper yet, so the
  change is cheap now and rework after stage C; L3's island plan is the
  four-layer board's weakest part; a four-layer route that fails late costs
  days. Four layers could probably be forced to close, at a bad price.
- Read on JLC's site, 22 Nov: the notice of 2 November 2022 makes via-in-pad
  free by default on 6 to 20 layers and an extra on 4. To confirm it holds.
- Not read: the six-layer stackup's dielectric heights. From memory its
  layers couple in close pairs (1–2, 3–4, 5–6), so signals on L3 over islands
  on L4 would repeat D-22Nov.15's problem. The test reads the stackup first.

## 22 November 2026: layer test tooling

- Seán: “Ok go. Plus ultra” (the layer test in the execution brief).
- `tools/layout/meter.py` gains `--layers` (the router's layers), `--classes`
  (route only some net classes), `--via-in-pad` (each plane pad's via in the
  pad where its copper clears), `--krt-minutes` (a time cap; a pass cut off
  leaves its nets open) and `--rails-as-tracks` (GND the only plane). Its
  connectivity check reads every copper layer the board has. Without the new
  options a run is the Stop 1b run: on board 7451d7d4 the old and new code
  gave the same result, twice.
- `engine/fanout.py`: `plan(..., in_pad=True)`.
- `tools/layout/six_layer.py`: a six-layer copy of a placed board on JLC's
  six-layer stackup, for trials only.

## 22 November 2026: public, and the third-party images removed

- Seán made the repository public so new members need no access, and asked
  for what didn't fit a public repository to be fixed: "Fix all of the ogma2
  weirdness. Delete them."
- Removed `sources/inspiration/`: four CATS Vega and Fluctus photographs and
  seven CATS Configurator screens, whose reuse rights were never established
  (the old `sources/README.md` said so and kept them only because the
  repository was private). The observations drawn from them stay in the
  documents that cite them; `docs/archive/` and this log keep their dead links
  as history.
- `AGENTS.md`: the private-repository rule for reference images becomes a
  public-repository rule.
- The images remain in git history. Removing them from history means
  rewriting main and force-pushing; not done.
- Scanned the tree for keys, tokens and email addresses: none found.

## 22 November 2026: the layer test

- Seán: “Ok go. Plus ultra”. Report: [burrito-layer-test.md](docs/briefs/burrito-layer-test.md).
- 15 meter runs on board 7451d7d4 and a six-layer copy on JLC06161H-3313's
  stackup, plus the fanout counted with via in pad. Ordinary (Default) nets
  open, of 273, four layers → six:
  - as Stop 1b: 100 → 60;
  - via in pad: 79 → 60;
  - alone: 60 → 41;
  - alone at full effort: 41 → 26 (43 → 26 with via in pad).
  Six layers with four signal layers: 50. Six layers with the rails as tracks:
  74.
- The same board gave the same result twice. Four nearly identical placements
  left 84, 100, 92 and 91 open, so gaps under about 10 are noise.
- Run 3 was meant as every class at full effort with a two-hour cap. Its first
  ten minutes went on the six power nets, so it was stopped and run on the
  ordinary nets alone (10 minutes).
- Read on JLC's quote page, nothing ordered:
  - 18 six-layer stackups; only JLC06161H-3313 keeps economic assembly.
  - Its inner layers pair up 0.1 mm apart (1–2, 3–4, 5–6). It finishes at
    1.5384 mm.
  - 5 boards: $59.40 on six layers against $51.00 on four; 7–8 days against
    3–4.
  - Via in pad is free on six layers and $21.60 more on four.
- Plane pads with no via spot: 59 → 48 with a 0.5 mm via in the pad, → 17
  with a 0.25 mm via (that hole costs about $57 more per order).
- The layer row in decisions.md now proposes six on JLC06161H-3313, plan P1.
  Not decided: three calls wait for Seán.
- Ledger: the model's six-layer bet (42 or fewer) missed at 60; its
  full-effort bet (20 or more on four layers) held at 41.

## 22 November 2026: six layers decided

- Seán: “I agree with all your calls.” D-22Nov.29: six layers on
  JLC06161H-3313, plan P1 (L1 signals, L2 GND, L3 signals, L4 GND, L5 power
  islands in GND fill, L6 signals), standard 7–8-day build. The open row
  leaves the Open table. Notes go on D-21Nov.26, D-22Nov.2, D-22Nov.15,
  D-22Nov.3 and D-22Nov.16. The execution brief's stage C now starts with the
  six-layer spec and rebuild.
- The board file is still four layers until stage C rebuilds it.
- Ledger: his six-layer bet graded ok (the test favoured six at every effort
  level; it didn't show four couldn't close), with a dec line; the model's
  "ends on six" ok; a new model bet on stage D's first pass.

## 22 November 2026: the go for stages C and D, and the handoff

- Seán: “please look at Opus’ plan and write the handoff. I agree with its
  general direction. Let’s go phase C 6 layers and then run phase D full
  effort.”
- [Handoff](docs/briefs/burrito-stage-cd-handoff.md), by Claude Fable. What it
  adds to the plan: freeze the placement as data before any copper; fan the
  MCUs' signal pins inward under the body and serve their supply pins through
  their capacitors; draw the island rule as L6 keep-out rings; meter after
  every step; via in pad only where both pads go to planes; two kill lines.
- Read from the layer test's six-layer full-effort run for it: of the 26
  ordinary nets left open, 20 touch U201 and 2 touch U401.
- Stop 2 becomes a report, not a wait: Fable's reading of “and then run phase
  D”, stated in the handoff for Seán to correct.

## 22 November 2026: stage C step 0, the placement as data

- Seán, on the stage C and D handoff: “Go. I believe in you. Do your best”.
- D-22Nov.30: `layout/placement.json` holds every part's position, written by
  `build.py --replace` from the placer at full precision. Every other build
  reads it and places nothing itself.
- The placer's build and the build from the file both give 7451d7d4. A build
  from the file takes 23 s against about 80 s.

## 22 November 2026: stage C step 1, six layers in the spec

- `spec.py`: JLC06161H-3313's stackup as JLC's quote page gives it (3313
  0.0994, core 0.55, 2116 0.1088, core 0.55, 3313 0.0994 mm);
  `COPPER_LAYERS = 6`; the router's layers L1, L3, L6; GND on L2 and L4;
  islands on L5; the no-track rule on L2 and L4.
- `build.py` makes the board with the spec's layer count, and the hole
  washers' keep-outs cover every copper layer. The meter takes its default
  layers from the spec.
- Two builds give the same bytes (9d89841f). No part moved. DRC: 0 errors,
  the 2 accepted warnings, schematic parity clean.

## 22 November 2026: stage C step 2, the rules before copper

- The fire-logic waiver (D-22Nov.26) is in `spec.DRU`: fire logic keeps its
  class's 0.2 mm only while it lies inside `U201_ESCAPE`. That is a rule area
  on U201's courtyard, L1 to L6, restricting nothing itself, drawn by the
  build's new copper stage (`engine/copper.py`). Outside it, and on any item
  crossing its edge, the 0.5 mm fire rule holds.
- `tools/layout/rules_check.py` plants one violation per custom rule on a copy
  of the board and reads KiCad's DRC. All seven pass: a track on L2, a track
  on L4, fire logic 0.3 mm from another net on L3 outside U201 (0.5 mm rule),
  fire logic 0.25 mm from another net under U201 (no error), the same at
  0.15 mm (the waiver's 0.2 mm), fire logic crossing the courtyard edge at
  0.25 mm (0.5 mm rule), an RF via. An earlier probe put a LoRa RF via at
  (40, 125) and KiCad reported only the unconnected via; at two other spots it
  reported the rule. Not understood. RF copper is scripted with no via, so no
  route depends on it.
- `meter.py --plane-rails`: with `--rails-as-tracks`, the named rails stay
  planes.
- Not done: the L5 island outlines as L6 keep-out rings. P1's islands can't
  each sit under the pads they feed: FLIGHT_3V3 has 98 pads across the whole
  board, mixed in with COMMS_3V3's round U401 and BOOT_3V3's round the power
  stage. Changing the plan is Seán's call (it amends D-22Nov.29). Quick meter,
  every class, via in pad, on 9d89841f: every rail a plane, 75 nets open;
  FLIGHT_3V3, COMMS_3V3, CAN_3V3 and LORA_3V3 planes and BOOT_3V3 as tracks,
  83; FLIGHT_3V3 the only plane, 90.
- Two builds give the same bytes (b507a62c). DRC: 0 errors, the 2 accepted
  warnings, schematic parity clean.

## 22 November 2026: stage C step 3, the MCU fanout, stopped at kill line 1

- [Report](docs/briefs/burrito-stage-c-step3.md). Ordinary nets open at full effort, six layers, via in pad,
  the fire-logic waiver modelled: every MCU pin fanned inward to a via under the body, 34, against 17 for the same
  board without it. Kill line 1 is 26, so the step stopped. Nothing of it is on the board: two builds still give
  b507a62c.
- With the fire-logic waiver modelled exactly, the board as it stands leaves 17; with only the GND, supply and
  fire-logic pins' vias moved under the bodies, 19. About nine of the layer test's 26 came from the meter telling
  the router fire logic keeps 0.5 mm at U201's pins.
- Why the signal fanout lost: the router crosses under U201 a lot, 553 mm of track without the fanout and 204 mm
  with it, and it took only 35 of the 89 inward vias.
- `engine/copper.py`: `mcu_fanout` (both versions, off: `MCU_FANOUT = {}`), the clearance model it shares, and a
  small grid path finder for scripted L1 runs. `engine/fanout.py`: the meter's plane fanout skips pads that
  scripted copper serves and keeps clear of it. `meter.py`: `--waive-fire-logic`, `--net-clearance`,
  `--krt-args`.
- With fire logic at 0.2 mm everywhere instead (too loose outside U201), the same three boards left 19, 34 and
  15.
- Two full-effort router runs at once ran out of memory (about 3.5 GB each): one run was killed and is discarded.
  Runs go one at a time now.
- Found for stage C's later steps: FLIGHT_HSE_IN can't reach Y201 on L1 while GND keeps 0.2 mm from its pads;
  the USB and both CAN pairs each have to cross themselves once. A router trial with GND at 0.15 mm left 17 too,
  so GND's clearance costs the router nothing. Four calls for Seán, in decisions.md's Open table.

## 23 November 2026: stage D's knobs, and the plan from here

- One router run at a time on step 1's board (9d89841f), Default class, full effort, fire-logic waiver modelled
  (17 open as it stands): one harmless via added in a corner, the same 17 nets; equal layer costs, 16; 0.05 mm
  grid, 18; rip-up 5, 19; router vias 0.5 mm with a 0.3 mm hole, 9 (7 at U201, 2 at U401). GND at 0.15 mm for the
  router, 17. Without the waiver modelled, 23.
- The RF trial: the GNSS line routes, 8.5 mm with its ESD stub; the LoRa line's only path ran 30 mm under
  U4606's body. `engine/copper.py`'s `rf_lines` now keeps a line out from under any part but its own ESD part and
  connector, and reports the LoRa hop as having no path. It's committed off (`RF_LINES` unset): the board is
  still b507a62c.
- [Plan](docs/briefs/burrito-stage-cd-plan.md), with the model's calls. Two need Seán: L5 as FLIGHT_3V3 over the
  whole layer with GND under the corridor (amends D-22Nov.29), and turning U4606 90°.

## 23 November 2026: Fable's review of the plan

- [Review and plan](docs/briefs/burrito-stage-cd-review.md), at Seán's ask. It agrees with Opus's plan on step 3
  off, 0.5 mm signal vias, FLIGHT_HSE_IN's two vias, the USB and CAN via pairs and L5 as one FLIGHT_3V3 plane.
- Found: the MCUs' capacitors aren't at their pins. Nearest capacitor on the same net, pad centre to pad centre:
  U201 VCAP pin 98, 19.3 mm; VDD pin 100, 13.6 mm; pins 11 and 28, 6.8 and 5.9 mm; VDDA, about 7 mm. U401 VCAP
  pin 62, 13.8 mm; VDD pin 48, 12.4 mm; VDDA, 13.2 mm. The build's near check reports no misses for either MCU,
  so it isn't measuring each pin.
- The order it returns: the near check per pin; placement fixes in two batches (capacitors and U4606, then the
  pyro stamp), with the baseline run again after each; a budget run with the hard copper as keep-outs, gated at 25
  nets open; then copper, biggest first; then stage D by seeds.
- Three more rows in decisions.md's Open table for Seán (the capacitors, U4606's turn, the signal via), and the
  L5 row now gives both models' pick.

## 23 November 2026: Seán's four yeses on the review

- “Yes to 1, 5, 7, I nod at 3 indicating yes.” Recorded as D-23Nov.1 (the MCUs' capacitors to their pins before
  any copper), D-23Nov.2 (L5 one FLIGHT_3V3 plane, GND under the corridor, four rails as tracks; amends
  D-22Nov.29), D-23Nov.3 (U4606 turns to face J4601) and D-23Nov.4 (signal vias 0.5 mm with a 0.3 mm hole).
- Nothing is built yet for any of them: the board is still b507a62c, and the spec still gives the Default class a
  0.6 mm via and calls L5 the island layer. The [review](docs/briefs/burrito-stage-cd-review.md)'s order of work
  starts at step 0, the near check per pin.
- Step 3 off, FLIGHT_HSE_IN's two vias and the USB and CAN via pairs go ahead unless Seán says no; they stay in
  the Open table until he does or they're built.

## 23 November 2026: the near check measures each MCU supply pin (the review's step 0)

- The check's `supply_caps` rule found an IC's supply pins by pin type, and the board's pads carry none, so it
  found no pins and couldn't miss: it measured nothing on either MCU before today. Rows now name their nets, and
  VCAP and VDDA are measured per pin like VDD (D-23Nov.1).
- Today's misses, copper gap to the nearest capacitor of the value the pin needs, one capacitor to one pin:
  U201 VDD pins 11, 28, 50, 75 and 100 at 6.0, 5.2, 3.1, 2.3 and 12.5 mm (3 mm allowed), VBAT 12.5 mm, VDDA and
  VREF+ 5.9 and 6.4 mm, VCAP pin 98 18.0 mm (2 mm allowed); U401 VDD pins 1, 19, 32, 48 and 64 at 5.0, 3.1, 4.7,
  11.3 and 7.5 mm, VDDA 12.2 mm, VCAP pin 62 12.5 mm. 16 at the MCUs, 19 in all.
- Board unchanged (b507a62c); only the build's report changes.

## 23 November 2026: signal vias 0.5 mm (D-23Nov.4)

- The spec's Default class now gives a 0.5 mm via with a 0.3 mm hole; the power classes keep 0.6 mm. It reaches
  the board through the project file's net classes, which the router reads, so the meter needs no flag for it.
  Board unchanged (b507a62c). Teardrops come with stage D's finishing.

## 23 November 2026: the MCUs' names apart, and a tool to bring capacitors to their pins (tooling for D-23Nov.1)

- The meter with the via coming from the net class (D-23Nov.4), full effort on 9d89841f: 9 of 273 ordinary nets
  open in 7 min, as with the router's own flag: CAN_TX, CC_COMMS_TO_FLIGHT, FLIGHT_VBAT, FOINSE_SDA, LORA_EN,
  NEW_FLIGHT_CLEAR_REQUEST, SERVICE_POWER_EN, TDK_MOSI, TE_SDA.
- The near check gains rows for VDDA's 1 µF capacitors (ST's pairing with each 100 nF): U201's pins 21 and 22 at
  8.5 and 8.0 mm, U401's pin 13 at 12.0 mm. 19 misses at the MCUs, 22 in all.
- The placer merged each MCU's silk ref into its courtyard's box, which made the box 1.9 mm deeper along the whole
  side the ref sits on: no capacitor could reach U201's pins 98 and 100 or U401's pins 62 and 64. The spec's
  `REFS_APART` keeps those refs as boxes of their own, still clear of every courtyard (D-22Nov.9), as J6601's name
  already was. Board unchanged (b507a62c).
- `tools/layout/caps_to_pins.py` moves an MCU's capacitors to their pins as edits to `placement.json`: per pin,
  the spot beyond its tip that disturbs least, moving what's in its way. The MCU's own capacitors and its crystals
  with their load capacitors may move as far as needed (D-23Nov.1), a crystal staying within its 5 mm rule; any
  other part 1 mm at most (the handoff's stop list), unless a plan for Seán allows more. Nothing it moves, but the
  crystal parts, may sit in front of a crystal pin within 2.5 mm of its tip, and each capacitor sits between the
  crystal lanes either side of its own pin, so every pin reaches its capacitor on L1. `spec.DECOUPLING_SHEETS`
  names each MCU's capacitor sheet.

## 23 November 2026: U4606 turned 90° to face J4601 (D-23Nov.3; the review's step 1, batch 1b)

- `tools/layout/turn_part.py` tries a part's turns as edits to `placement.json`: centres on a 0.25 mm grid within
  7 mm, the shortest straight line from its pin to the connector's pad first, what's in the way moved by
  caps_to_pins.py's machinery (passives and test points up to 4 mm), and the ESD part placed on the line with its
  pad within 1 mm of it, between the two pads (spec.NEAR's on_line row). A centre where the ESD part can't go is
  passed over.
- 270° (a 90° turn) fits: U4606 at (7.65, 22.5), 5.3 mm down and left, its pins 1–11 on its right side and the RF
  pin second from the top; D4601 at (12.25, 12.05), between the module and J4601. Displaced by the turn: R4617
  3.9 mm, R4618 4.0, R4621 2.8, R4614 1.1 (the module's SPI resistors), C4613 0.55, R4616 0.05.
- 0° (180°) doesn't: the twenty centres with the shortest line (9 mm straight) each had 14 to 17 parts in the way,
  more than could move 4 mm. It would also have put the SPI pins on the side facing the board's edge.
- Trial build with both RF lines drawn (rf_lines, RF50's 0.151 mm and 0.203 mm gap): LoRa 12.9 mm (U4606 to D4601
  6.1 mm, D4601 to J4601 6.8 mm), 10 fence vias; GNSS 8.5 mm, as before. DRC clean. The lines stay undrawn on the
  board until the small copper (the review's step 4).
- U4606's ref is a box of its own too (`REFS_APART`), else it would have spanned the side the RF pin faces.
- Board 88c9b948: two builds the same bytes, DRC 0 errors. Near check: D4601 now on its line; D4501 1.7 mm off its
  line and U1701's output capacitor 6.0 mm stay, as at Stop 1b.

## 23 November 2026: the MCUs' capacitors to their pins (D-23Nov.1, D-23Nov.5; the review's step 1, batch 1a)

- Inside D-23Nov.1 (the MCUs' capacitors, the crystals with their load capacitors, other parts 1 mm at most), 18 of
  the 22 capacitor slots reached their pins. Seán let TP4, TP5, TP11, R2303, R2311, R4406 and R4407 move up to 8 mm
  for the rest: “yes to all the above you ask” (D-23Nov.5, `spec.DECOUPLING_ROOM`). That brought one more.
- Built: 19 of 22 slots within their distance (VCAP 2 mm, the rest 3 mm). Near misses 22 → 5: the three slots below,
  U1701's output capacitor and D4501, as at Stop 1b. 27 parts moved: 23 capacitors, the LSE crystal Y202 1.3 mm,
  TP11 1.6 mm, TP4 0.67 mm and R2303 0.5 mm. VCAP: AN5711 section 2.2, “each pin must be connected to a 2.2 μF
  (typical) capacitor”; ST's reference schematics there pair a 1 µF with the 100 nF at VDDA.
- Three slots have no room on this board, now in decisions.md's Open table for Seán:
  - U201 pin 11 (VDD) sits between the LSE and HSE crystals' lanes. Its capacitor needs the HSE crystal 1.6 mm further
    out with its load capacitors below it, where TP5 is; TP5 has no free spot within 20 mm (a scan found none).
  - U201's second 1 µF at VDDA and VREF+ (pins 21 and 22, one net, 0.5 mm apart), while TP5 stays.
  - U401 pin 48 (VDD): its only spots sit in front of the USB pins (PA11, PA12), with R4406 moved 6.8 mm, or under
    U4201. Left open rather than put a capacitor in the USB pair's way.
- The mover (`caps_to_pins.py`) now counts the allowances of D-23Nov.5, keeps a test point beside its net's route,
  lets a part stay where it is, and can leave the room parts out (`--no-room`, as for U401 here).
- Board f33aa2c0: two builds the same bytes, DRC 0 errors, the same two silk warnings as before. The silk pass now
  can't clear four labels (TP4, TP13, TP28, U4301), each within 0.15 mm of a neighbour's silk; finishing tidies them.

## 23 November 2026: the pyro band and both MCUs re-placed as a region (D-23Nov.6, D-23Nov.7; batch 2)

- After batch 1 the baseline meter left 5 of 273 ordinary nets open (was 9): ADC_PYRO2_CONTINUITY, CAN2_TX,
  FOINSE_SDA, GNSS_RX, ST_NCS.
- Measured before, copper gap pad to pad: each pyro channel's supply capacitor sat 23 to 27 mm from its high side's
  supply pins, the current-limit resistors 10 to 15 mm from pin 13, the IN pull-downs 9 to 24 mm from pin 3, and the
  gate parts up to 30 mm from their FETs' gates. The space under the three high sides held continuity and
  diagnostics resistors and test points, and the board had no free room to push them into; the three MCU capacitor
  slots still short had the same problem.
- Seán: “Yes you may” (D-23Nov.6), and for all future work “I permit you to move things however you like. We have
  to make this work.” (D-23Nov.7).
- `tools/layout/replace_region.py` lifts every movable small part whose courtyard centre lies in the boxes given
  (ICs, connectors, the spec's fixed parts, anchors, edge-region parts and J6601's output capacitors stay), then sets
  them down in order: the stamp, the MCUs' capacitors (caps_to_pins.py's rules), the crystals and their load
  capacitors, everything else in the placer's order and by its pulls with the crystal lanes closed, test points on
  sensitive nodes with their circuits and the rest last, and finally any part under a distance rule still out of
  reach. `caps_to_pins.py` is split into steps the new tool reuses, and checks crystal lanes against pads, not
  courtyards, so a 0402 fits between two lanes 1 mm apart.
- `spec.PYRO_STAMP` (D-22Nov.27): one row of 0603s 5.5 mm below each high side's centre: energy link, supply
  capacitor, limit resistor, sense resistor, IN pull-down. New near rows check it: the supply capacitor, limit and
  sense resistors within 1 mm of their pins, the gate resistor and gate pull-down within 2 mm of the FET's gate.
- Run on the pyro band (x 21–62 mm, y 0–42) and 6 mm round each MCU: 164 parts lifted, 148 moved, none left
  without a spot. Now, on all three channels: supply capacitor 0.6 mm from its pins, link 0.9, limit 0.6, sense 0.7,
  IN pull-down 7.2 (on the FIRE line below the chip); low-side FETs 6.1, 7.2 and 6.5 mm from their J6601 pins.
- Checks, against the board before: DRC 0 errors, the same two silk warnings; near misses 5 → 3: every MCU slot
  served, U1701's output capacitor and D4501 as at Stop 1b, and the new rule's one miss, R6505, channel 3's gate
  pull-down, 4.8 mm from Q6501's gate (Q6501 sits between J6601, C6605 and U4504 with no room by its gate). Probe
  stubs unchanged (TP36 only). Wire 7470 → 7461 mm, crossings 2460 → 2459, wrong-side pins 45 → 46, plane pads
  without a via 58 → 59. Meter at full effort: 4 of 273 open (5 before): ADC_PYRO3_CURRENT, FOINSE_SDA, HG_NCS,
  NOR_IO3.
- Board 5b85ff73: two builds the same bytes, and the same as the trial build. The silk pass's stuck labels change
  (TP18, TP7, TP9, U3104 in; TP12, TP13, TP15, TP17, TP28, TP4 out); finishing tidies them.
- Open: channel 3's low side (R6505), and where the three FETs sit for their fire paths: channel 2's LOW pin is the
  middle one of J6601's back row, so its 1 mm path leaves on L3 or L6 wherever its FET goes. Both come with the
  pyro copper.

## 23 November 2026: the budget run (stage C/D review, call 9)

- The hard copper's floor plan as keep-outs, `spec.BUDGET`, from the brief's list: the armed rails' corridor on L6
  (x 9–16 from the arm plugs up the left edge, then across under band 1's aft edge, y 30–37, to the three energy
  links); the 6 A copper on L1 (J102 and the umbilical J101 to Q101's drain, Q101's tab to U101 and the two arm
  fuses); the fire-logic lanes on L3 (6 mm wide from under U201 up to the output stages, and across above them); the
  two RF lines on L1; and each channel's fire copper: the supply between link, capacitor and pins, HIGH 1 and 3 round
  the ends of J6601's LOW row on L1, HIGH 2 round it on L6 (its pin sits behind the LOW row, and J6601's
  through-hole pins block every layer: 1.5 mm between pads, where a 1.0 mm fire track needs 2.0), and the LOW pins
  down to the FETs. Not modelled: the arm feeds, the logic feeds, the USB and CAN pairs, the crystals.
- `meter.py --budget` makes each area a keep-out for tracks and vias on its layers, for the router, and the fanout
  places no via in one (`fanout.plan(no_via=...)`).
- Run on ae1642b's board (5b85ff73), L5 as one FLIGHT_3V3 plane and the other rails as tracks (D-23Nov.2), via in
  pad: the router draws RAIL_3V3 (the four rails of D-23Nov.2 and the small rails), then Default at full effort.
- **The run is void.** The router's Default pass was killed for memory (6.0 GB, the container's limit) after 955 s,
  in its rescue laps, and the meter reported rc 0: it took the largest return code, and a kill is −9. Its count (271
  of 273 open) is the rails-only board, not a result. The meter now reports the first pass that didn't finish
  cleanly, so a killed pass reads as one.
- What the pass did show: its main pass left 56 nets for the rescue laps, against 19 on the baseline (which ended
  at 4 open). 12 of the 56 are the baseline's own. Of the 44 new ones, near the areas that block them:
  - 9 at the fire-logic lanes under U201: the budget ran them 6 mm wide through U201's middle at the 0.5 mm rule,
    where the scripted escape keeps 0.2 mm inside the courtyard (D-22Nov.26) and needs about 2 mm;
  - 15 at the corridor and its crossing under band 1 (y 30–37): the LoRa supply and level-shifter parts
    (U4601–U4604) and the pyro diagnostics sit in the crossing, and U3604 sits astride the corridor;
  - 3 at the 6 A copper, which the budget drew up to U101's left pins;
  - 7 pyro diagnostics in the fire paths or the crossing;
  - 10 near none of them: the congestion the rest pushes on.
- So the floor plan's cost is mostly parts standing where the hard copper goes and areas drawn wider than the
  copper. Next: the floor plan to the copper's real size, the parts it displaces moved (D-23Nov.7), and the run
  again; the gate (25 open) applies to that run.

## 23 November 2026: Fable's midpoint review

- [Midpoint review](docs/briefs/burrito-midpoint-review.md), at Seán's ask: where the work stuck, what worked,
  and the method from here. It changes no decision.
- Its reading: placement is right for the first time; no copper is on the board; for two days the steering number
  (wrong-side pins and wire length, then the router's count with no hard copper) answered an easier question than
  the one that decides the board. Four instruments failed open: the near check per part, the meter's 0.5 mm at
  U201, and a killed router run printing a count on 22 and again on 23 November.
- The method it returns: floor plan before placement; distance rules per pin before placing; parts down in order of
  constraint, a region at a time; the budget run in the router's quick mode as the steering number, with the noise
  measured first; a region finished (placement, hard copper, DRC, budget run) before the next starts; instruments
  that fail closed; a trial and a kill line for every lever; exceptions to Seán as rules, batched at the stage
  boundary. Churro starts from its current-path floor plan.
- Flagged for stage D: the router peaks at 3.1 to 4.8 GB on the empty board and the container stops a process at
  about 6 GB; one trial of routing by band before stage D.
- Three rows in decisions.md's Open table for Seán: the fire-logic waiver as one rule for the output stage's
  fine-pitch parts; OUTPUT2_HIGH through a 0.5 mm neck between J6601's LOW pins, with C6603 on it; and
  PYRO3_HS_ENABLE, which is in class Default.

## 23 November 2026: Seán's answers on the midpoint review (D-23Nov.8 to D-23Nov.11); the router on his Mac

- Seán: “A. Yes.” “B. Your option fable, i prefer it:” “C, yes.” “D, yup. Assuming the edge connectors remain at
  edges and the holes remain lying on a rectangle”.
- D-23Nov.8: fire logic keeps 0.2 mm inside the courtyard of any part whose own pads sit closer than the fire rule
  allows (U201, the three high sides, the three low-side FETs, U6502); 0.5 mm everywhere else. D-23Nov.9:
  OUTPUT2_HIGH on L1 through a 0.5 mm neck between J6601's LOW pins 4 and 5, C6603 on the trace before it.
  D-23Nov.10: PYRO3_HS_ENABLE joins FIRE_LOGIC. D-23Nov.11: the edge connectors, holes and J102 may move, the
  connectors staying on an edge and the holes on a rectangle. The spec is unchanged: stage C writes them in.
- Checked for D-23Nov.10: U6502 is an SN74LVC1G08 (AND of PYRO3_FIRE and STAGE_ELIGIBLE). STAGE_ELIGIBLE, the staging
  latch's Q, is in class Default as well; a new Open row asks Seán whether it joins FIRE_LOGIC.
- He asked: “Why don’t we run the router on my Mac? Would that make any difference?” Looked at: the sandbox the
  session reaches on his Mac has 3.9 GB and 4 cores (aarch64, Python 3.10, no Rust toolchain), less than a
  finished full-effort run's 3.1 to 4.8 GB, and the laptop itself has no more memory than the container. Run
  natively it would swap where the container kills, and be faster per core. The router ran for 33 minutes of
  today's work (four runs), so its speed isn't where the day goes. Not taken up: quick mode for steering (1.3 GB,
  2 minutes) and the by-band trial come first; if that trial fails, the need is a machine with 16 GB or more.

## 23 November 2026: a void run prints no count; the quick baseline three times (midpoint review, step 1)

- `meter.py`: when a router pass doesn't finish (a timeout, an error, a kill for memory), meter.json drops every
  count and says VOID, and the printout's counts are null. Planted: a run cut off after 12 s (`--krt-minutes 0.2`)
  printed `"rc": "timeout"`, `VOID`, `nets_open: null`.
- The quick baseline (the router's main pass only) on board 5b85ff73, three times: 19 of 271 ordinary nets open each
  time, the same 19 nets, 83–88 s, 1.32 GB at peak. The router is deterministic on one board, so a re-run's spread is
  nil; the noise that matters is a placement's (the quick meter moved about 10 nets between near-identical
  placements on 22 November). 271, not 273: PYRO3_HS_ENABLE and STAGE_ELIGIBLE are fire logic now (D-23Nov.10,
  D-23Nov.12).

## 23 November 2026: the pyro output stage drawn, and the region round it re-placed (D-23Nov.8 to D-23Nov.14)

- Seán's answers: “Yes add to fire logic” (STAGE_ELIGIBLE, D-23Nov.12) and, asked whether each waiver area should be
  the courtyard plus 0.2 mm, “Yes” (D-23Nov.13). The DRU rule now names nine areas (U201, the three high sides, the
  three FETs, U6502, U6001) and applies whichever item of a pair is the fire logic: with only A tested, a gate track
  beside its own FET's drain pad kept the 0.5 mm fire rule. `rules_check.py` plants fire logic 0.1 mm inside and 0.3 mm
  past U6304's margin: 9 of 9 tests pass.
- The copper (`spec.PYRO_COPPER`, drawn by `engine/copper.py`): per channel the supply (VS pins 8–10, the energy link's
  pad, the supply capacitor) and the OUT stub (pins 7, 6 and the outer 0.15 mm of 5, 0.5 mm from NC pin 4), stamped;
  HIGH 1 and 3 round the ends of J6601's LOW row on L1, 18.9 mm each, no via; HIGH 2 through a 0.5 mm neck 1.9 mm
  long between LOW pins 4 and 5, 14.4 mm, no via; the LOW pins through their barrels on L6 to the FETs (8.4, 16.1 and
  10.4 mm), each drain by three vias; each gate to its resistor and pull-down at 0.15 mm, inside the FET's escape area
  where it leaves the pin.
- Why the FETs sit beside J6601 and not behind its LOW row (D-23Nov.14): 6.9 mm between the LOW pads and the high
  sides' pins couldn't take three FETs, four capacitors and six gate parts with their gaps. The high sides and stamp
  moved 1.7 mm aft and J6601's name 3.3 mm behind its courtyard (1.6 before), so the four capacitors fit at the pins
  in two rows: C6602 and C6606 2.1 mm from their pins, C6604 3.8, C6603 5.3, C6601 and C6605 4.9 (centre to centre).
  Channel 3's FET sits in the 3.5 mm strip between J6601 and U4504, its gate parts above it, which also clears last
  Stop's R6505 miss.
- The region (x 9–58, y 0–43) re-placed with `replace_region.py --block --stamp`: the output stage's parts first at
  their spots, its L1 copper closed to other parts with the fire rule round it, then the rest; the armed rails'
  crossing (x 9–48.5, y 32.3–38.8) and corridor (x 9–16) closed to the pads of any part with a GND or FLIGHT_3V3 pad,
  which would need a via there. U4601, U4602, U6502, U6701, U6901, U6001, U4603 and U4604 moved out of the crossing
  with 95 small parts. Two placer bugs fixed on the way: a part committed twice left a stale entry in the placer's
  grid (now refused), and a list naming a part twice placed it twice.
- Checks: DRC 0 errors; two builds the same bytes (7b1fd46a); near misses 3 → 2 (U1701's output cap and D4501, as at
  Stop 1b; R6505 fixed); a new rule keeps U6502 within 18 mm of channel 3's IN pin (17.6 today; nearer is the fire
  logic's); probe stubs unchanged (TP36); JLC spacing 0; silk labels stuck 16 (the finish tidies them).
- Counts. The plain quick meter (no hard copper modelled): 19 → 26 of 271, the parts closed out of the crossing
  standing further from their routes. The budget run (quick; the floor plan as keep-outs, FLIGHT_3V3 the only
  plane): 37 of 271 ordinary nets open, 1 of 22 rail nets, 154 s, 1.8 GB; the same run on the region placed with only
  the crossing closed left 43 (U4601 then stood in the corridor). The gate is 25; a quick count above it is
  inconclusive, so the full-effort budget run decides.

## 23 November 2026: the budget gate passed; the block's current paths checked; the meter's fanout made its own errors

- The budget run at full effort (the floor plan as keep-outs, FLIGHT_3V3 the only plane, the rails routed as tracks)
  on board 7b1fd46a: 21 of 271 ordinary nets open, 0 of 22 rail nets, 635 s, peak 5.2 GB. The gate is 25, so step 2
  of the midpoint review passes. It settles the ledger's bet of 15 to 30 open.
- Checking the output stage path by path for Seán's current-path table found two faults in the copper drawn at
  D-23Nov.14. Channel 3's L6 track stopped at the first of its two column vias, and no drain's via in pad 8 was
  joined on L6, so channel 3's drain current had one 0.3 mm via, channels 1 and 2 two. Each drain's column now spans
  both vias on L6 and reaches the one in the pad: three vias each, as the decision says. The FETs' sources (pins 7
  and 4) had no copper: the fanout found no via spot 0.5 mm from the drain pads, and the meter listed them among its
  misses. Each source now has two 0.2 mm tracks to two GND vias beside the pins, drawn with the block: the tracks end
  0.52 mm from the drain pads, the vias sit 0.57 mm from the gate parts. Board e897779c: DRC 0, two builds the same
  bytes, near misses 2, `rules_check.py` 9 of 9.
- Modelled from the measured copper (35 µm outer copper, 20 µm via plating assumed, 20 °C): the supply stub 1.3 mΩ,
  HIGH 8.2, 7.7 and 8.2 mΩ (the neck 1.8 of channel 2's), LOW 4.1, 7.8 and 5.9 mΩ, each source to GND 1.3 mΩ; the
  loop's copper 15, 18 and 17 mΩ, 30 to 36 mV at the 2 A pulse and 81 to 98 mV at D-19Nov.8's 5.4 A.
- The meter's fanout saw only L1 copper and only the budget's keep-outs. Every budget run's routed board held 25 DRC
  errors of the meter's own: GND vias on the LOW tracks on L6 (4 shorts and clearances), fanout stubs in the budget's
  L1 keep-outs (7), vias in J2301's and J4201's keep-outs (3), and the fire-logic waiver renaming the FETs' gate pads
  under their drawn gate tracks (12). Nothing voided a run for them, so instrument rule 7 failed. Fixed: the fanout
  keeps clear of scripted copper on every layer and of every rule area on the board or in a footprint; the waiver
  leaves alone a pad whose net's drawn copper leaves the part; and the board must pass DRC after the fanout or the run
  is void before the router starts. Planted test: a GND via 0.15 mm from OUTPUT1_LOW on L6 voids the run (rc 3). The
  first plant, a via on the track itself, didn't test anything: KiCad gives a free via the net of the track under it
  when it saves the board.
- Rerun with the fixed meter on e897779c: the board passes DRC after the fanout and after routing (0 errors, was 25).
  Quick: 40 of 271 open, 1 of 22. Full effort: 21 of 271, 0 of 22, 725 s, peak 4.5 GB. The same count with a
  different set of open nets.

## 23 November 2026: the fire logic from U201 drawn (D-23Nov.15); the meter's waiver modelled by area

- The ends by hand, each inside its part's escape area (0.2 mm): U201's pins 36, 38, 40 and 46 inward from the bottom
  row to vias under the body, pin 85 inward and west of PYRO1_FIRE's run (its first via, east of it, boxed it in:
  the router left PYRO1_LS_SELECT open), pin 63 inward from the right side; each high side's IN pin north off its tip,
  along the tips of pins 2 and 1, and out east to a via. Straight off the tip didn't fit: the track needs 0.39 mm past
  the tips and its own half width (0.075) before it is 0.5 mm from pins 2 and 4, and the area gives 0.44. My sum for
  D-23Nov.13 left the half width out. The resistors (R6303, R6403, R6503, R6502, R6504, R6304, R6302, R6402/R6404) each
  have a via beside the fire-logic pad.
- The runs: KiCadRoutingTools on L3 alone between those vias, 0.5 mm from everything, frozen in `spec.FIRE_LOGIC_L3`.
  Trials fl1 to fl5: STAGE_ELIGIBLE's run on L3 between vias under the latch and the gate walled off the trunk and
  pushed PYRO2_FIRE through the gate's pins, so it runs on L1 straight from the latch to the gate, 0.54 mm from the
  latch's pin 6 where it leaves the area. 307 mm of fire logic on L3; PYRO1/2_LS_SELECT run up the left side at
  x 23 to 27, PYRO3_LS_SELECT up the right to R6502 and R6504. Each FET's drain pins (1, 2, 5, 6) now join its pad
  on L1 (they were islands of the drain net).
- The budget's fire-logic boxes give way to the copper. The first budget run on it voided at the fanout's DRC (rule 7
  working): PYRO3_FIRE's via north of the AND gate sat in the armed rails' crossing on L6. The via moved under the
  gate's body, R6501 on L1 across the crossing, and the router redrew PYRO2_FIRE and PYRO3_FIRE (fl5).
- The meter's waiver had stopped modelling the rule: with the fire logic drawn, its pads (whose copper leaves the part)
  were no longer renamed, so the router kept 0.5 mm at U201's pins where DRC asks 0.2. Quick: 54 of 271. Now the
  waiver is modelled as DRC applies it: fire logic wholly inside an escape area moves to a twin net at 0.2 mm, the rest
  keeps 0.5 mm, the twins stay FIRE_LOGIC for DRC, and DRC's errors between a net and its own twin are dropped and
  counted. STAGE_ELIGIBLE keeps its own name throughout (both its pads are inside areas, and KiCad would give the copper
  between them the twin's net on saving). Quick: 43 of 271 (40 with the boxes on e897779c).
- Two KiCad behaviours found on the way: DRC's report listed exactly 499 unconnected items on every board today, routed
  or not, and missed a fire-logic net the router had left open, so the list looks capped and the meter's own
  connectivity check is the one to trust until the count is near zero. And a track or via whose pads all move to
  another net takes that net when the board is saved.
- `rules_check.py`'s courtyard-edge test planted its tracks on top of PYRO3_LS_SELECT's run and failed; moved to
  U201's bottom edge, 9 of 9 pass.
- Board 957f7273: DRC 0, two builds the same bytes, every fire-logic net one piece, near misses 2, JLC spacing 0,
  silk labels stuck 17. The budget run at full effort with it drawn leaves 27 of 271 ordinary nets open (0 of 22 rails, 669 s, peak 5.2 GB), over the gate of 25 (21 with the fire logic as the budget's boxes, quick 43 against 40): stopped there for Seán's call on the lever. The drain-pin bridges came after that run, inside the FETs' footprints; board 353763ea.

## 23 November 2026: the standing rules file (D-23Nov.16 to D-23Nov.18)

- Seán asked for `standing-rules.md` at the repo root, read first by every session (AGENTS.md's read order), each
  standing rule in his words with its date and number, to fold into the hipr-avionics skill in one go when Burrito
  closes. The first three: pin functions may change once the check passes, the firmware interface no constraint
  (D-23Nov.16); JLC's published capabilities are the rule set, the fire copper's widths and gaps excepted
  (D-23Nov.17); Claude picks levers inside the rules and stops only for a fire or safety rule or a stage boundary
  (D-23Nov.18). The board's AGENTS.md pin line follows D-23Nov.16.

## 23 November 2026: every earlier standing rule into the file (D-23Nov.19 to D-23Nov.24)

- Seán asked for all his earlier standing rules in `standing-rules.md` too, and for "our entire philosophy of one sub
  circuit at a time", with the file growing by appended entries that can supersede older ones. His messages in this
  chat since 18 Nov (and two to Fable on 23 Nov) were searched in his Stream for rules he set for the work, and each
  was copied in his words. Rules that already had a decision keep their numbers: one and done (D-21Nov.2), the board
  as script output (D-21Nov.21), connectors at the edge facing out (D-21Nov.24), pin swaps (D-22Nov.25, widened by
  D-23Nov.16), moving parts (D-23Nov.7) and its two conditions (D-23Nov.11). New rows record the rest: commits,
  posting, checkpoints and sunk cost (D-23Nov.19); the 21 Nov layout ground rules (D-23Nov.20); no test point deleted
  (D-23Nov.21); learning from every stop (D-23Nov.22); one sub-circuit at a time (D-23Nov.23); and how the file works
  (D-23Nov.24). The file now runs in the order the rules were given.
- Left out as decisions rather than standing rules: the board's size, layers and one side, the router choice, and the
  requirements calls. AGENTS.md's public-repository rule stays there; it isn't in Seán's words.

## 23 November 2026: take 2, the fire-logic pins re-dealt (D-23Nov.25)

- Seán's take 2: swap U201's pins so the fire pins face the output stage, check them against ST's pin data, redraw the
  fire logic inside the budget's lanes with R6502 next to R6504, one full-effort run, kill line 25.
- The fire pins can't face the output stage. A26 keeps them on port E, and U201's top row has one port-E pin, PE0
  (pad 98 is VCAP on this package, not PE1; PE2-PE6 carry trace outputs). PE0 sits beside VCAP, and D-22Nov.25's
  neighbour rule bars a fire pin beside a supply pad. A first deal put `PYRO1_FIRE` on PE0 and passed the checker,
  because A26 held only the fire-to-fire part of that rule; caught against 03-energetic-outputs.md before any commit,
  and that deal's full run was stopped. A26 now holds the whole rule; a planted case (channel 1's fire pin on PE0)
  fails it.
- What can face north does: channel 3's low side takes PD4. Capture step 20 moves six flight nets so that, west to
  east on L3, no fire-logic run crosses another: channels 1 and 2's low sides from PC4 and PB1, `PYRO1_FIRE` up the
  lane under U201 from PE7, `PYRO3_LS_SELECT` north from PD4, `PYRO2_FIRE` from PE9 and `PYRO3_FIRE` from PE15 under
  U201 to its east side. `ADC_FLIGHT_3V3` goes to PB0 (ADC1 input 9) and `FLIGHT_COMMS_EN` to PC6. Checker 370 of 370;
  ERC unchanged; step 20's check holds A24, A25 and A26 and the six pin changes exactly.
- R6502 can't sit beside R6504: J6601's courtyard ends at R6504's west side and Q6501 is below it. It goes past R6505,
  4 mm east on the top edge, joined to R6504's pad by a track 0.5 mm in from the edge.
- The runs, routed on L3 in two stages so the fire pins and channel 3's low side go first: KiCadRoutingTools between
  the escapes (trials fl9, fl10), frozen in spec.FIRE_LOGIC_L3. For the two west low sides, straight north beside
  `PYRO1_FIRE` beat crossing under U201 to its west side on the quick budget run (trial fl11 for the other), so it
  stays.
- Board b80b5012: DRC 0, rules check 9 of 9, every fire-logic net one piece.
- The one full-effort budget run on b80b5012 is done (run fb-b80b5012); its count waits for Seán's call on it.

## 23 November 2026: the taps trial (D-23Nov.26)

- The nine taps on the fire outputs (R69x2, R69x3, R69x5) moved beside their own copper, from a search over the band:
  each fire pad on its track or stubbed to its copper on L1 (0.3 mm, at most 1.2 mm), each sense pad 0.5 mm clear of
  all fire copper, its own included (the search's first pass missed that, and DRC caught two: R6922's sense pad on
  OUTPUT2_HIGH's track, R6933's 0.3 mm from OUTPUT3_LOW). Every fire net is now one piece; before, each output's
  taps were islands.
- Board 0f9363d1: DRC 0, rules check 9 of 9. Its full-effort budget run is done (fb-0f9363d1); the count waits with
  take 2's for Seán's call.

## 23 November 2026: take 3, JLC's table as the rule set (D-23Nov.27)

- spec.JLC holds JLC's multilayer table as read on 23 Nov (jlcpcb.com/capabilities/pcb-capabilities and the order
  page); the board's minimums, the DRU and the Default class come from it: 0.09 mm track and space, pad to track 0.1,
  SMD pad to pad 0.15, plated hole to track 0.28, unplated 0.2, plated hole to hole 0.45, a plated ring 0.15, via
  ring 0.05, hole gaps 0.2, copper to edge 0.2, silk 0.15. The signal via is 0.45 / 0.2, free on six layers (amends
  D-23Nov.4). Fire copper, impedance widths and the scripted vias don't change.
- Rule order matters in KiCad's DRU, the later rule winning: JLC's minimums go ahead of the fire rules, and the
  one-part pad rule goes last. The first build had the JLC pad rule after the escape-area rule and DRC flagged
  U6001's pins 5 and 6 (fire logic beside the reset line, 0.2 mm asked inside the area). A price-warning rule for
  costly vias didn't evaluate as written (it flagged 0.5 / 0.3 vias), so it's gone; no via here costs extra.
- DRC 0 errors; three new silk warnings at JLC's 0.15 mm silk rules, for the silkscreen pass. Rules check 9 of 9.
- Price: the order page's text shows no option or surcharge for 3.5 mil track and space; no priced quote yet.
- The first full-effort run routed at 0.09 mm clearance and its copper broke JLC's pad-to-track rule in 19 places
  (0.091-0.097 mm from a pad): it doesn't count. The router keeps one clearance per net, so the Default class and the
  3.3 V rails now route at 0.1, JLC's pad-to-track figure, with 0.09 mm tracks; track to track 0.09 stays the board's
  minimum. The fanout follows. Rerun (fb-t3b): its routed copper is DRC-clean but for the waiver model's own twins;
  the count waits with the others for Seán's call.

## 23 November 2026: the three budget runs' counts, and the VCAP call

- Seán skipped his calls on the counts. Full-effort budget runs, ordinary nets open of 271 (gate 25), 0 of 22 rails
  open in each: take 2 (fb-b80b5012) 19; the taps trial on top of it (fb-0f9363d1) 25; take 3 on top of that
  (fb-t3b) 6. Before take 2 it was 27. Take 2 and the taps trial are at or under the gate, so the pyro band freezes.
- A fire pin beside VCAP: Seán, "I think it should be a no." D-22Nov.25's neighbour rule stands as A26 holds it.

## 23 November 2026: power, part 1 (D-23Nov.28)

- Seán, 23 Nov: "Okay, start power." The midpoint review's step 4: the 6 A copper, the feeds, L5's plane, the
  corridor, the same way as the pyro band.
- Drawn and locked in spec.POWER_COPPER, built by the same routine as the pyro copper: the 6 A path on L1 (J101 and
  J102 to Q101, Q101's tab to the fuses and U101), both arm feeds, the corridor's two armed rails and the GND strip
  between them on L6, the three links' vias and the three divider taps. Each item was checked for clearance against
  the board before the build (a scratch checker), then by KiCad's DRC.
- The two GND loops on the left edge stood in the corridor's path. TP23 already sat on the strip's line; TP16 moves
  2.45 mm east onto it, and the rails step out round both. TP42 (VBAT_CROI_INPUT) stood in the recovery feed's way and
  now sits on J101's run. R8007, the pyro-rail divider's top, moves from the power band's east side to beside the
  recovery rail.
- The links: the fire logic's L3 runs pass under the stamp row, so each link's vias sit 0.5 mm from them. Channel 2
  has room for two vias between them, none in its pad; channels 1 and 3 have one in the pad and three below.
- Board 16fdde24: DRC 0 errors, rules check 9 of 9, every SRC_6A, PYRO_RAIL and fire net one piece. New warnings:
  three silk overlaps from TP16's move, twelve GND vias on the strip dangling until the planes go in, and the
  strip's east end (it can't take a via there, over the fire logic). Full-effort budget run (pw1-16fdde24): 7 of 271
  ordinary nets open, 0 of 22 rails, 434 s, peak 5.2 GB (gate 25; take 3 left 6).
- Found for part 2: no distance rule held the logic regulators' own parts, and the placer put them 12-22 mm from
  their chips. The buck (U1301): input capacitors 15-19 mm from its VIN pins, output capacitors 12-17 mm, VCC
  capacitor 18 mm, RT and feedback resistors 16-18 mm. The held core (U1401) and the input mux (U1101) are the same.
  The brief's block templates (section 4) want them at the pins. Part 2 places those blocks to their datasheets
  first, then draws the logic feeds and L5's plane.

## 23 November 2026: power, part 2, the regulators' parts and the planes (D-23Nov.29, D-23Nov.30)

- The logic regulators' own parts now sit at their pins. The buck (U1301) has an input capacitor at each pair of VIN
  and PGND pins, its two 47 uF output capacitors under the VOUT row, and the feedback divider and VCC capacitor over
  its top row, all 1.0 mm off its pins, JLC's spacing to a QFN. To make that room, the held core (U1401) and the
  flight LDO (U1701) step west and the input mux (U1101) east. The held core's input capacitor, current-monitor
  resistor and slew capacitor sit below it; the mux's input, soft-start and current-limit parts sit at their pins.
- How: spec.POWER_PARTS holds the spots, and replace_region.py --block now places them (and the power copper's
  parts) first, closes the L1 power copper and every scripted via to other parts, and re-places the region round
  them. 113 parts lifted, 77 moved. The regulators' refs no longer count as courtyard for the placer; the silk pass
  places them.
- Not yet at their pins: the buck's RT resistor (4 mm, across the top row, reached by L3), the held core's and the
  mux's threshold dividers (8-15 mm, DC), and U101's ILIM, IMON and slew parts (5-10 mm). TP41 found no spot within
  9 mm of its net; it sits 15 mm from R1010.
- The planes: L2 and L4 GND whole; L5 FLIGHT_3V3 1 mm in from the edge, with GND under the corridor's L6 copper
  grown 0.5 mm. The first fill, in the build's own process, kept 0.2 mm from fire and armed-rail vias where the fire
  rule asks 0.5: DRC flagged 158 clearance errors. KiCad loads the DRU only when it runs DRC on a board loaded with its
  project, so tools/layout/refill.py fills the planes in a process of its own, and DRC is clean. The meter takes the
  planes off its scratch copy (KiCad 9's Remove() leaves a dead object in the zone list, so RemoveNative; the first
  run crashed on it and printed no count).
- Board e59a26f6: DRC 0 errors, rules check 9 of 9, every SRC_6A, PYRO_RAIL and fire net one piece. Warnings: the
  silk pass's overlaps (23) and eight plane islands, which stage D's vias join. Full-effort budget run
  (pw2-e59a26f6): 5 of 271 ordinary nets open and 1 of 22 rails (ST_3V3, in the flight band), 306 s, peak 3.7 GB
  (gate 25; part 1 left 7).

## 23 November 2026: power, part 3, the logic feeds and the flight LDO's block (D-23Nov.31)

- The logic feeds are drawn and locked (spec._logic_feeds, in POWER_COPPER). The shunt R7101 takes U101's two OUT
  pins on L1. Its Kelvin pair leaves each pad's inner edge at the middle, drops under the body and runs on L3, between
  the GND planes, to R7102 and R7103. The protected feed leaves the shunt's far pad at its top and climbs to the input
  mux on L6 at 1.0 mm, two vias each end, into IN1 and C1102; R1007 takes the pad's bottom.
- The mux's two OUT pins are joined and reach C1303 and the buck's VIN2 pins on L1; a 1.0 mm L3 link under the buck
  reaches C1304, the VIN1 pins and EN/SYNC. Each input capacitor closes its loop to the next PGND pins on L1, and the
  buck's PGND centre pads take two vias each.
- The buck's VOUT pins drop into C1305 and C1306 either side of the SW pin, which stays bare. 4V_PRE runs west on L1
  to C1302, C1401 and the held core's IN bar, and north-east on L6 to two vias beside the branch switches' IN pins. A
  thin L6 branch takes it to VLDOIN and the feedback divider's top.
- The buck's small pins: FB short to its divider; VCC's capacitor to pin 23, its GND pad on a plane via of its own (TI
  puts it on PGND); AGND (pins 24 and 27, the divider's and RT's GND pads) joined on L1 and tied to PGND at one point,
  pad 27 to pad 28; RT by L3 to pin 1.
- Found on the way: the flight LDO's own parts were far from it (output capacitor 12 mm, divider 12-15 mm, link
  32 mm, NR/SS capacitor 5 mm), and the 1000 uF filled the only room by it. The 1000 uF moves 8 mm north and turns,
  and the LDO turns so OUT faces C1706, 1.0 mm off. The link R1704 sits beside C1706 and feeds L5 by two vias. The
  divider and feed-forward capacitor sit west of FB (2.1-3.1 mm), the divider's top sensed at C1706 by a line of its
  own; the NR/SS capacitor is 1.0 mm under NR, the 100 nF 1.2 mm east of IN and the 47 uF 3.0 mm off, on the held
  core's feed. EN, between NR and GND, joins CORE_HELD_4V by two vias. U1102's ref joins the ones the silk pass
  places, which frees the 1000 uF's corner. 13 parts moved; every distance rule holds, eight new ones included.
- Not at their pins yet: the branch switches' 100 nF input capacitors (C1501, C1601), 11-12 mm off, with no spot
  within 3 mm; the comms and optional LDOs' NR/SS capacitors, 5-7 mm off.
- Board 10464c7d: DRC 0 errors, rules check 9 of 9. Each logic feed is one piece but for its thin taps, which the
  router takes; FLIGHT_3V3_PRELINK, the buck's FB, VCC and RT, and the LDO's FB and NR are whole. Warnings: silk
  overlaps (30, the silk pass's), seven plane islands, and the LDO's PG via, which the router joins. Full-effort budget
  run (pw3-10464c7d): 5 of 271 ordinary nets open and 1 of 22 rails (ST_3V3), 366 s, peak 5.0 GB (gate 25; part 2
  left 5 and 1). None of the six is in the power block.

## 24 November 2026: every passive at the pin it serves (D-24Nov.1)

- The re-check Fable asked for found most of Burrito's chip capacitors far from their chips: 82 of 118 more than
  3 mm off, some 20-39 mm (the CAN transceivers', the flash's, the TDK IMU's, the arm logic's, the eFuse's input).
  Nothing checked them: a net_caps row let any capacitor on the net answer, and most passives had no rule. Seán made
  it a standing rule (standing-rules.md, D-24Nov.1): every passive that serves a chip gets a rule naming the part and
  the pin, at the distance its job needs, and whatever can't get inside comes to him batched.
- The rules: 421 rows, one per passive (spec.CAP_PINS, spec.PASSIVE_PINS and the earlier rows, each now with its
  pin). 3 mm where the job depends on distance, 5 mm for bulk decoupling, 10 mm where the part works anywhere on its
  net, and worked limits for the branch switches' input capacitors (15 mm), U101's input capacitors (10 mm) and the two
  stores (20 mm). Each row's reason is in spec._WHY. The near check measures to the named pin; the build lists any
  passive without a row (none) and reports the misses in metrics.md.
- Every chip a passive serves has its ref out of the placer's courtyard, as the logic regulators' had; so do the
  parts round U101's bottom pins. The silk pass places those refs.
- tools/layout/caps_to_chips.py moves each part still out of reach to its pin, tightest rule first, pushing
  neighbours aside only within their own rules; --apply writes a saved plan without searching again. 166 parts moved:
  79 capacitors, 79 resistors, six test points kept beside their nets' routes, D1003 and F502. The comms and optional
  LDOs' NR/SS capacitors are now at their pins.
- VBAT_CROI_INPUT's line to D1002 now starts at the end of J101's 4 mm run and runs at 149.9, 0.9 mm lower under
  U101, which opens a strip under U101's bottom pins: C1006 (SHDN) and R1009 (IMON) took it.
- Learned on the way (the mover's own faults, each fixed): it searched only outward from a pin's tip, so a corner pin
  had no spots; it blocked each bent scripted track by its whole bounding box, which closed U7101's side; it counted
  every part's silk ref as courtyard; it searched only 3.5 mm for a 10 mm rule; and one part's room-making could run
  for minutes, so the first full run hit the shell's 30 min limit and was lost. Each part now has a 60 s budget and
  the plan is written as it goes.
- Still out of reach, batched for Seán (why, then what it would take):
  - U101's own parts, 9: C1001 (dV/dt, 9.6 mm, rule 3), R1001-R1005 (UVLO, OVP, ILIM; 6.4-10.0 mm), R1008 (PGTH,
    4.5 mm), C1004 and C1002 (input and IN_SYS, 10.8 and 10.7 mm, rule 10). Its signal pins face its own 6 A copper on three sides: Q101 and the
    input west, the shunt east, the battery line and J102 south. The strip under its bottom pins holds two parts.
    Would take moving U101 about 2 mm north, onto its NC side (pins 19-24), and redrawing its 6 A copper (part 1).
  - The source mux U1101, 6: R1101-R1104 and R1106 (PR1, OV1, OV2 dividers; 8.3-17.3 mm, rule 3), C1104 (its output
    capacitor, 14.4 mm). Its divider pins face U7001 and the protected feed's vias 0.5-1 mm away; its OUT pins face
    the buck's input capacitors. Would take moving U7001 and its parts about 5 mm out of the block, or turning
    U1101 and redrawing its feeds (part 3).
  - The held core U1401, 3: R1210 (EN/UVLO, 22.5 mm), R1401 (OVLO, 18.4 mm), R1403 (PGTH, 9.1 mm). Its set pins face
    its own capacitors and the buck's C1304; R1204 got in. Would take re-placing the held core's small parts as one
    block, as the flight LDO's were.
  - The pyro current-sense mux U6701, 2: C6701 (supply, 10.9 mm), C6731 (channel 3's filter, 19.1 mm). Pins 9 and
    10 face its channel resistors and R2303, with no spot inside 3 mm even with neighbours allowed 6 mm. Would take
    re-placing U6701's group as a block.
  - R6103, the staging arm divider's top, 4.3 mm (rule 3), on the drawn staging armed rail: moving it changes the
    frozen pyro band. Its bottom resistor R6104 sits at the comparator input.
  - R7104, the battery monitor's Vbus filter resistor, 17.5 mm (rule 10), on the drawn ENERGY_TAP tap; its
    capacitor C7102 is at the pin. Would take redrawing that tap to end at U7101.
  - C2301 (the supervisor's supply, 3.4 mm, rule 3): its pin faces TP16 and U2302; would take moving TP16 a few mm.
    C4612 (the LoRa module's bulk, 8.6 mm, rule 5): its pin faces C4611, R4618 and U4603; would take moving U4603's
    group.
  - Not batched: the crystals' load capacitors (C215 3.2 mm, C216 3.6 mm, rule 2) and D4501 move in step 4.
- Board 239c6bd5: DRC 0 errors, rules check 9 of 9. Connectivity as before: the fire copper, fire logic, pyro
  rails and 6 A path whole, the four logic feeds in the same pieces as at part 3 (their taps, which the router takes).
  Warnings: silk overlaps 82 (30 before, from the refs the silk pass now places), silk over copper 31, seven plane
  islands, and the three dangling items from before. Full-effort budget run (d24-239c6bd5): 9 of 271 ordinary nets
  open and 0 of 22 rails, 510 s, peak 3.6 GB (gate 25; part 3 left 5 and 1). Open: BAT_SLEW, BMP_SCL, CC_BAT_VALID,
  COMMS_SWDIO, CORE_INPUT_PG, CORE_OV_DIV, FLIGHT_LSE_OUT, FLIGHT_NRST, GNSS_TX.

## 24 November 2026: the review of the batch, and the rules drawn from it (D-24Nov.2 to D-24Nov.4)

- Seán asked Fable to reason through the 24 passives out of reach and agreed with every point ("I agree with all the
  points above."). The verdicts are D-24Nov.2. Records only: nothing on the board has changed, and 239c6bd5 stands.
- Of the 24: 13 move, nine were out only because their rule was wrong or tighter than their job, and two stay as
  written exceptions. U101 does not move: Q102, R1001, the gate-drive copper and R7104's tap all sit in the 2 mm
  north of it, so moving it is a re-layout of its north side on the 6 A path, about the size of the flight LDO job.
- Placed right, ruled to the wrong pin (4): R1001, R1003, R6103, R7104. Each is the first resistor off a high-energy
  rail and belongs at the rail, as R8007 does; the trace that crosses the board is then limited to under 100 mA.
  R7104 is not moved to the monitor: that would run unfused battery down a long thin trace.
- Rule tighter than the job (5), each to get its own worked limit in the spec: C1001 (the capacitor dominates its own
  node over a millisecond ramp), C1002 and C1004 (0.7-0.8 mm over a 10 mm figure whose argument holds well past it),
  R1008 (PGOOD reaches only a test point), C4612 (it feeds millisecond bursts; the 100 nF is at the pin).
- The work, in order. Before the RF lines, one pass in the power block: U1101's six, by moving U7001's group toward
  J102 and not turning the mux; U1401's three with it; U101's strip set by hand, C1006 and R1005 side by side under
  the bottom pins, ILIM taking the spot if only one fits and C1006 then going to J103. Before stage D: U6701's two
  capacitors (re-place its group, starting with R2303) and C2301 (move TP16). R1002 and R1004 stay about 10 mm out,
  their nodes routed on L3.
- The review's estimates (inferred, not measured): on L1 a stray 0.05 pF from the buck's switch node couples about
  100 mV per edge onto the mux's threshold near 1 V; U1401's EN node is 67 kΩ over 22.5 mm; the battery copper
  induces about 0.1 mV in U101's UVLO and OVP nodes, against about 80 mV of OVP margin at the pin.
- Not verified, for Opus before the work closes: TI's layout wording, the mux's switching speed and the eFuse's
  1.2 V reference were recalled, not read; PGOOD reaching only TP41 is from the morning's netlist dump; that C1006 and
  R1005 both fit the strip is arithmetic from a render. Nine re-rules that turn misses into passes is the pattern to
  distrust: the test for each was whether a clean-sheet layout would put the part there, and each working goes in
  the spec for Seán to veto.
- Left as it is and noted for Churro: the shunt's Kelvin pair has no resistor at the shunt end (R7102 and R7103 sit
  at the monitor). It runs between ground planes and the eFuse limits a fault. Churro's sense lines are drawn the
  other way round.
- The meta rule (D-24Nov.3): learnings from a reasoning turn become standing rules once Seán approves them. The
  first eight are logged as written (D-24Nov.4).
- Still to build from D-24Nov.4: the checks do not yet print how many things they measured, the placement rules have
  no planted-miss test, and the rule rows do not cite the chips' datasheets.

## 24 November 2026: D-24Nov.2 carried out, and the three checks built (D-24Nov.5)

- Read before placing: TI SLVSE94G (TPS2663, U101), SLVSEA3F (TPS2120/1, U1101), SNOSDC0A (LM7310/LM73100, U1401).
  What they changed: U101's OVP and UVLO turn it off 8.5-16 us after a crossing, so R1002 and R1004 stay out as
  written exceptions (Fable's test). LM73100's OVLO acts in 1.1 us, so its divider gets 3 mm, not the 15 mm the block
  template gave it as "DC". TI wants U101's IN_SYS capacitor as close as possible; C1002's path is the 4 mm battery
  copper then the 2.7 mm stub any spot would need, so it keeps a worked 15 mm. TPS2121 says nothing about its
  dividers. U101's PGOOD reaches only R1010 and TP41; U1401's PG reaches only R1405.
- The checks: each distance row now counts what it measured, and a row that measured nothing is a miss; written
  exceptions are reported apart; the build lists the chips a rule serves that have no layout section cited (56 of
  59). tools/layout/near_check_test.py plants a miss for each kind of rule, a pin that doesn't exist and a dropped
  row: 6 of 6 caught.
- The mover (caps_to_chips.py): --first places parts in a given order of consequence, even where already in reach;
  a ranked part that can't get inside its rule takes the nearest spot it can (--fallback); --along widens the search
  along a connector's row.
- Placed: U7001 moved 6 mm south with its parts, which opened U1101's threshold pins. U1101's three threshold pins
  hold four 0603s, given to PR1's pair (battery or USB first), OV1's bottom and OV1's top (3.1 mm). OV2 watches USB,
  absent in flight, so its pair sits 7-8 mm out. R1005 (ILIM) has U101's one strip; C1006 filters the master-enable
  line by J103, where it enters; R1210 is at U1401. U6701's whole group was re-placed by consequence: its four
  capacitors inside 3 mm, its six resistors inside 10 mm. C2301 is in.
- The first routing trial (15ec0dcd: 6 of 271 open) left BAT_ILIM open, the 1 mm hop from U101's pin 10 into R1005
  between two pins. It is drawn now: 0.15 mm on L1, straight down (TI: as short as possible).
- Board 0954dd75: DRC 0 errors, rules check 9 of 9, planted-miss test 6 of 6. Distance rules: 464 distances in 440
  rows, 3 misses (C215, C216 and D4501, all step 4) and 9 written exceptions. Connectivity as before. Warnings: silk
  overlaps 89 (82 before), silk over copper 33, seven plane islands, the three dangling items from before.
  Full-effort routing trial (d25-0954dd75): 5 of 271 ordinary nets open and 0 of 22 rails, 346 s, peak 4.7 GB (gate
  25; 239c6bd5 left 9 and 0). Open: CORE_INPUT_PG, CORE_OV_DIV, FLIGHT_LSE_IN, FLIGHT_NRST, NOR_RESET_REQUEST.
- For Seán: U1101's dividers are 0603 at 0.1 %; 0402 parts at 0.1 % would let all six sit at its pins (a BOM change).

## 24 November 2026: Fable's review approved, three nodes drawn on L3, exceptions checked (D-24Nov.6, D-24Nov.7)

- Seán approved Fable's review of D-24Nov.5 on all fronts (D-24Nov.7) and the candidate rule (D-24Nov.6, in
  standing-rules.md): a written exception counts as a miss until he approves it, and its mitigation is drawn or
  checked, not only written.
- Each exception now carries its approval and a check the build runs: R1002, R1004, R1401 and R1402 need their node
  drawn on L3 touching every pad; R1103 and R6103 need their bottom resistor's rule to hold; C1104 needs C1303 within
  3 mm of an OUT pin; OV2's pair needs only the approval. The first build after the change reported the four
  node-dependent exceptions as misses, as it should, until the nodes were drawn.
- The three threshold nodes are drawn on In2.Cu between the GND planes (spec._threshold_nodes): U1401's OVLO (9.8 mm),
  U101's UVLO (two runs, 11.7 and 7.4 mm) and OVP (10.4 mm). Each pin and resistor drops by an L1 stub to a 0.45 mm via
  kept 0.1 mm off every pad. Routed by a grid A* round other nets' copper at their clearances (capture/pw/
  node_route.py) and checked by cucheck2.py (0 violations) before the build.
- Citations: the layout brief's block table (section 4) already held TI's sections for the regulators, the shunt
  monitor, the output channels and the CAN transceivers; they are now in spec.LAYOUT_REFS. 46 chips a rule serves
  have none yet.
- near_check_test.py now also takes an accepted exception's approval, then its mitigation, away: 8 of 8 caught.
- Board e0df9c2d: DRC 0 errors, rules check 9 of 9, planted-miss test 8 of 8. Distance rules: 464 distances in 440
  rows, 3 misses (C215, C216, D4501: step 4), 9 written exceptions, all approved and mitigated. Connectivity as
  before. Full-effort routing trial (d25-e0df9c2d): 4 of 271 ordinary nets open and 0 of 22 rails, 341 s, peak 4.1 GB
  (0954dd75 left 5 and 0). Open: BRANCH_FAULT_N, FLIGHT_HSE_IN, FLIGHT_LSE_OUT, FLIGHT_NRST.


## 24 November 2026: Step 5, the RF lines, the crystals and the USB pair (D-24Nov.8 to D-24Nov.10)

- Read first, as D-24Nov.7 asked: u-blox's MAX-M10S integration manual (UBX-20053088 R01, 3.3), Seeed's Wio-LR2021
  PCB design guide and ST AN2867 Rev 25 (7.1, 7.2). Cited in spec.LAYOUT_REFS for U4504, U4606, U201 and U401.
- RF lines (spec._rf_lines): grounded coplanar on L1, 0.142 mm (JLC's calculator for 3313, the width D-22Nov.16 left
  open) with the RF class's 0.203 mm gap to a local L1 GND pour per line. GNSS 8.0 mm, LoRa 13.1 mm, no via, 45°
  bends. GND vias 0.6 mm off each line; tools/layout/rf_check.py walks both sides of each line (860 points): no gap
  over 2 mm outside a part's own footprint, and taking one fence via away is reported. Keep-aways, all met: the buck
  module 107 mm or more, crystals 35 mm, USB parts 59 mm, the other radio 38 mm.
- Other nets keep 1 mm from RF copper, ground apart: a DRC rule (spec.DRU), proven by a planted track 0.5 mm from the
  LoRa line (rules check 11 of 11, with a ground track at 0.5 mm passing), and the router's clearances
  (engine/fanout.clearances). The RF budget boxes came out: with the copper drawn they flagged it.
- The LoRa module's parts, by Seeed's guide: C4612 (10 uF at VCC_IN) 3 mm, was 10 mm under D-24Nov.2's burst rule;
  R4614-R4617 (470 ohm on SPI) 3 mm, were 10 mm. Placed (caps_to_chips, 100 nF first): C4611 0.5 mm, C4612 1.3 mm,
  the four resistors 0.5 mm each, R4621 0.6 mm; C4613, C6901 and R4604 moved within their rules. It took U4606's
  name moving: kept apart (D-23Nov.3), it held the one strip within 3 mm of VCC_IN. caps_to_chips now keeps parts
  1 mm off RF copper and re-places any part in an RF line's corridor (R4621, C4612).
- Crystals (spec._crystals): pin to crystal and load capacitor to crystal on L1, 0.1 mm, no via, routed by a grid
  A* round other nets' copper (capture/pw/l1_route.py) and pre-checked by cucheck2.py. Y201 5.7 and 4.1 mm, Y202 3.6
  and 6.0 mm, Y401 4.7 and 3.0 mm. C215 and C216 moved to 0.5 mm of their crystal pins. A via by every crystal and
  load-capacitor GND pad; L2's GND is 0.1 mm under every trace. An L1 GND pour round each group was tried and
  taken out: it flanked 0 to 59 % of each trace on both sides (capture/pw/guard.py; no room by the pin rows, the
  neighbouring pads or between each IN/OUT pair). The routing trial lost ground with the crystal and USB copper,
  and not from the pour: the same 8 nets failed with it (a run stopped at 7 minutes, so void) and without it.
  FLIGHT_LSE_IN runs along U201's pin row in front of pins 5 to 7 (FLIGHT_VBAT, NOR_RESET_REQUEST); USB D+ crosses
  in front of U401's SWDIO pin. Next pass: route them round their neighbours' escapes. The first
  route ran FLIGHT_LSE_OUT between C207's pads and DRC found it 0.0987 mm from one (the router's pad outlines are
  drawn 0.005 mm inside): the router now keeps 0.11 mm and goes round C207.
- USB (spec._usb_pair): on L1, no via. R4405 and R4406 swapped places, so each faces its U401 pin and the pair no
  longer crosses there. D- leaves both USB-C pins to D4401; D+'s A6 and B6 join round A7's outer end, under the
  receptacle's rear. Call 6 planned a via pair; none was needed. D4401 to the resistors the two lines run apart
  (11.7 and 14.0 mm): fine at 12 Mbit/s.
- CAN, tried on L1 for the record: as placed, each pair wraps round a connector pin's outer end at the board edge.
  Turned 180° in place, R510 takes away bus 1's crossing at U503; every leg routed on L1 but CAN_H's last, to
  J501, whose only L1 path ran inside the board edge's 0.2 mm. Bus 2 keeps one crossing whichever way R515 and
  D502 turn, so it gets call 6's via pair. Next.
- Board 5f80a180: DRC 0 errors, rules check 11 of 11, planted-miss test 8 of 8, RF check passes. Distance rules: 464
  distances in 440 rows, 1 miss (D4501), 9 written exceptions, all approved and mitigated. RF nets whole; connectivity
  otherwise as before. Full-effort routing trial (d25-5f80a180), the router's retry summaries: 8 of 271 ordinary nets failing (NEW_FLIGHT_CLEAR_REQUEST, FLIGHT_VBAT, COMMS_SWDIO, GNSS_TX, NOR_RESET_REQUEST, FOINSE_SCL, NOR_EN, FLIGHT_NRST) and 0 of 22 rails; its final count was still running at commit. 796829c8, with only the RF lines, left 1 and 0; e0df9c2d 4 and 0. Under the gate of 25, but 7 worse than the RF board.
- For Seán: D4501's rule (decisions.md, Open). And C4612's rule is tighter than the one you approved in D-24Nov.2.

## 24 November 2026: Step 5's routing trial, final count

- d25-5f80a180 finished after the commit: 9 of 271 ordinary nets open and 1 of 22 rails, 510 s, peak 4.0 GB.
  Open: COMMS_SWDIO, FLIGHT_NRST, FLIGHT_VBAT, FOINSE_SCL, GNSS_TX, HG_INT1, NOR_EN, NOR_RESET_REQUEST,
  PYRO3_CS_HALF; rail USB_VBUS. The board with only the RF lines (796829c8) left 1 and 0.
- USB_VBUS is new: J4401's two VBUS pin pairs (A4/B9 above the data pins, A9/B4 below) can't meet on L1 across the
  data lines, and D+'s join round A7's outer end closes the way under the receptacle. Next: D+'s join by call 6's
  via pair, then the crystal and USB traces rerouted round their neighbours' escapes.

## 24 November 2026: Fable's review of step 5 approved; the LSE lines rerouted; the lane count (D-24Nov.11, D-24Nov.12)

- Seán approved Fable's review on all fronts (D-24Nov.11): D4501 measured from the drawn line, the 16 MHz crystals
  without an L1 ring, the 32 kHz pair's ground track where it fits, and three rules in standing-rules.md (a cause
  goes in only once a log or a measurement shows it; scripted copper stays out of other fine-pitch pins' lanes;
  one block, one trial, alone, nothing reported or committed before it finishes).
- Corrections to the last two entries and D-24Nov.9/10: USB D+ does not cross U401's SWDIO lane (measured), and
  "D+'s join closes USB_VBUS's way" was a guess. The router's log names the open terminal: D4401's VBUS pin (5).
- The lane count (engine/metrics.pin_lanes, lanes_crossed): a lane is the strip 1.5 mm straight out from a
  fine-pitch pin's end (pitch 0.65 mm or less), as wide as the pad; GND and unconnected pins have none. 427 lanes on
  the board. Before this pass 17 were crossed, 7 of them U201's by FLIGHT_LSE_IN (NOR_EN, NOR_RESET_REQUEST and
  FLIGHT_VBAT among them). near_check_test.py plants a track across one and catches it (10 of 10 pass).
- LSE rerouted by tools/layout/l1_route.py (moved into the repo) with the lanes closed: both lines leave their pins
  straight, pass south and west of C207 and end at Y202.1's west edge (the pad itself reaches into pins 1 to 5's
  lanes: Y202 sits in them). A GND track from U201's GND pin 10 runs between the LSE and HSE pairs to Y201's ground.
  U201's lanes are now all clear. 10 lanes stay crossed: 3 by the USB copper (U401's GNSS_TX and USB_DM pins, J4401
  A6) and 7 by older blocks' copper (U101.6 by the 6 A input, U1301.1/7/26 and U1701.5 by their own feedback
  copper, U6001.6/7 by STAGE_ELIGIBLE, which crosses FLIGHT_NRST's lane).
- USB_VBUS, measured: D- and D+ run under D4401 from pin 4 to 3 and 6 to 1, and D+ enters pin 6 below pin 5, so
  pin 5 is closed in on L1. No via fits near it: the armed corridor (RECOVERY and STAGING_ARMED_VBAT, 2 mm) and the
  1 mm GND strip run under D4401 on L6, which leaves no via site from x 8.7 to 16.3 mm. The connector's two VBUS
  groups did join in the trial. Fable's via pair for them would fix nothing, so it wasn't drawn.
- USB at U401, measured: R4405's DP pad sits in pins 42 and 43's lanes and C402 in pins 44 and 45's, so the pair
  can't leave U401 square and crosses GNSS_TX's lane. A placement pass is the fix.
- D4501 now passes, measured from the drawn GNSS line: no distance misses (9 approved exceptions).
- Board 9e6b6d05: DRC 0 errors, rules check 11 of 11, planted-miss test 10 of 10, RF check passes.
  Routing trial (d25-9e6b6d05, alone): 6 of 271 open and 1 of 22 rails (USB_VBUS), 421 s, peak 3.9 GB: ADC_PYRO1_CONTINUITY, BMP_SDA, COMMS_SWDIO, FLIGHT_NRST, GNSS_TX, STAGE_ARM_INVALID. FLIGHT_VBAT, NOR_RESET_REQUEST, NOR_EN and three others now route (9 open before). Over the stop line (4 and no rail): to Seán. Router's reasons where it gives one: no via room at U201.18, U201.93 and U4503.2, beside the fire logic and its own tracks; D4401's VBUS pin; COMMS_SWDIO's nearest copper is USB D+, 0.42 mm away, with a via site free.

## 24 November 2026: Fable's second review approved; D4401 east of the corridor, the USB pair redrawn, the lane count's exemption (D-24Nov.13)

- Seán approved Fable's calls, two rules and the order of work (D-24Nov.13; the rules in standing-rules.md: judge a
  trial by its nets, the count only against the gate of 25; a check passes at zero).
- Call 1, placement: D4401 to (19.1, 76.6), turned 180°, so the pair runs straight through its pad rows on L1 (pins
  4 to 3, 6 to 1); its west pins sit at x 17.96, east of the corridor's via-free band (x 8.7 to 16.3). VBUS (pin 5)
  goes 1.1 mm west to a via at (16.85, 76.6), GND (pin 2) 1.1 mm east to one at (21.35, 76.6). TP20 moved north to
  (18.4, 72.6) to make the room. R4406 and R4405 to (23.3, 76.25) and (23.3, 77.9), turned 180°, north-west of U401's
  pins 44 and 45 and out of its lanes. ST's USBLC6-2 datasheet (2.3) read before placing: the part as close as
  possible to the connector, short GND and VBUS tracks. D4401 sits 10.6 mm from J4401's data pins, the nearest the
  corridor allows with vias.
- Call 1, the pair, redrawn on L1 with no via by l1_route.py with the lanes closed (spec._usb_pair). C402 stays and
  fills pin 45's lane, so D+ can reach pin 45 only from the north past C402's corner, with D- beside it: the pair
  has to cross pin 42's lane (GNSS_TX). So GNSS_TX's escape is drawn first, call 3's first piece
  (spec._scripted_nets): pin 42 straight out to a via at its tip, (26.3, 80.955). The pair passes it at 0.2 mm, the
  USB class's clearance. The lane count lists U401.42 as crossed until GNSS_TX is drawn whole.
- Call 2, the lane count: a pin whose own net is drawn whole (its pads joined by drawn tracks and vias, zones aside;
  engine/metrics.nets_drawn_whole) has no lane. 367 lanes (427 before). near_check_test.py adds a test: J4401.A6
  (USB_DP_CONN, drawn whole) has no lane, and moving D4401 30 mm breaks the net and brings the lane back.
- Board 1927e4ad: DRC 0 errors, rules check 11 of 11, planted-miss test 11 of 11, RF check passes, the four USB nets
  each in one piece. 6 of 367 lanes crossed: U401.42 GNSS_TX by the USB pair (until call 3); U6001.6 FLIGHT_NRST and
  U6001.7 FLIGHT_3V3 by STAGE_ELIGIBLE (frozen fire logic); U1301.7 4V_PRE by GND, U1301.26 BUCK_PG by BUCK_FB and
  U1701.5 FLIGHT_LDO_PG by FLIGHT_LDO_FB (each regulator's own copper, drawn in stage C).
- The routing trial was void twice (d25-1927e4ad, d25-1927e4ad-2): the kernel killed the router for memory (6.0 GB
  resident against the session's 5.8 GB) both times at the same step, its last lap, which maps the whole board again
  at half the grid (0.05 mm, 31M cells) for the nets still boxed in. In the three complete trials before, that lap
  rescued one net once (NEW_FLIGHT_CLEAR_REQUEST, 5f80a180) and none otherwise. meter.py --no-finer-lap now skips it
  (tools/layout/krt_wrap.py sets its cell budget to 0, and the router logs it as skipped). Open, for Seán.
- Routing trial with the lap skipped (d25-1927e4ad-nf, alone): 5 of 271 open and 0 of 22 rails, 337 s, peak 5.85 GB
  (0.13 GB under the limit): ADC_PYRO1_CONTINUITY (U201.18), BMP_SCL, FLIGHT_NRST (U6001.6), STAGE_ARM_INVALID,
  SUPERVISOR_WDI (U201.3). USB_VBUS, GNSS_TX, COMMS_SWDIO and BMP_SDA now route. Open two runs running, so findings
  (D-24Nov.13): ADC_PYRO1_CONTINUITY at U201.18, FLIGHT_NRST at U6001.6 and STAGE_ARM_INVALID. The router's log
  calls each failure boxed in by static obstacles. For STAGE_ARM_INVALID it names STAGING_ARMED_VBAT, GND and
  COMMS_SWO as blockers, with FLIGHT_3V3, PYRO1_FIRE and PYRO3_LS_SELECT protected within 3 mm. For BMP_SCL
  (U201.92) it names BMP_3V3, PYRO1_LS_SELECT and COMMS_3V3, and lists GNSS_TX among the protected (locked) nets
  within 3 mm; GNSS_TX's escape is drawn copper now.

## 24 November 2026: D-24Nov.13's third call: GNSS_TX, COMMS_SWDIO and FLIGHT_NRST drawn round the fire logic

- GNSS_TX and COMMS_SWDIO routed in the last trial, so their routes are frozen as data (spec.SCRIPTED_RUNS), as the
  fire logic's runs were: the router's own routes from d25-1927e4ad-nf, measured to cross no other pin's lane and
  to keep the fire rule (DRC). GNSS_TX: U401.42's via, L3 under U201's west side, a hop on L1 under U201's body, L6
  north-east to a via under U4503 (TSSOP, 0.65 mm); there it now leaves pin 2 square out of the pin's inner end (the
  router came in at 45°). COMMS_SWDIO: U401.46 straight out to a via at its tip, then L3 to J4201.
- FLIGHT_NRST: the router's route for its first five pads, frozen the same way, and U6001.6 by hand. Measured over a
  0.05 mm grid, pin 6 has no legal via site outward or in its pad: STAGE_ELIGIBLE's track crosses its lane, PYRO2_FIRE
  runs on L3 1.3 mm east, and a 0.45 mm via in the pad can't keep both 0.2 mm from pin 5 (fire logic) and 0.1 mm
  from pin 7. The 57 legal sites within 1.2 mm are all inward, under the body. So pin 6 leaves inward along its axis
  to a via at (43.6, 40.1), joined to U201.14's in-pad via on L6 (route_scoped.py --layers B.Cu: 19.9 mm, two runs).
- tools/layout/route_scoped.py: the router on a few nets, on a trial's fanned board (so the fan-out's vias stay
  clear), with every other net's lanes as L1 keep-outs; its copper comes out as spec items.
- The rules check's two planted fire-logic pairs under U201 sat on GNSS_TX's new runs: a planted track that touches a
  run takes its net, and DRC then saw nothing. They moved clear (x 42 on L1, x 46 on L3); 11 of 11 again.
- Board 4c8c5ec1: DRC 0 errors, rules check 11 of 11, planted-miss test 11 of 11, RF check passes. 362 lanes, 4
  crossed: U401.42 and U6001.6 cleared, their nets drawn whole; U6001.7 FLIGHT_3V3 by STAGE_ELIGIBLE and U1301.7,
  U1301.26 and U1701.5 by their regulators' own copper remain.
- Routing trial (d25-4c8c5ec1, alone, the router's last half-grid lap skipped): 3 of 271 open and 0 of 22 rails,
  276 s, peak 3.5 GB (5.85 GB before: the router no longer searches the board for GNSS_TX and COMMS_SWDIO):
  ADC_PYRO1_CONTINUITY, NEW_FLIGHT_CLEAR_REQUEST, TE_SDA. BMP_SCL, FLIGHT_NRST, STAGE_ARM_INVALID and SUPERVISOR_WDI
  now route. Open three runs running, so a finding: ADC_PYRO1_CONTINUITY at U201.18. The router's log names
  COMMS_3V3, FLIGHT_NRST and ADC_PYRO3_CONTINUITY as blockers, with FLIGHT_NRST, FLIGHT_HSE_OUT and GNSS_TX
  protected within 3 mm. Measured: FLIGHT_NRST's drawn L6 run passes 0.43 mm from U201.18's in-pad via site. For NEW_FLIGHT_CLEAR_REQUEST and TE_SDA it names fire copper (PYRO1_FIRE) among the
  blockers, with FLIGHT_NRST and GNSS_TX protected within 3 mm.

## 24 November 2026: D-24Nov.13's last two calls: the CAN pairs drawn; U201's pins under L3 fire copper counted

- The CAN pairs (call 4), by route_scoped.py on L1 and L3 together, L3 at ten times L1's cost, on trial
  d25-4c8c5ec1's fanned board with other pins' lanes kept out, frozen as data (spec.CAN_RUNS), 0.2 mm (the CAN
  class). Each bus takes one via pair, where H passes under L: bus 1's H drops through a via in U503's pin 7 and comes
  up 1.9 mm south, beside R510; bus 2's H crosses under L between U505 and R515, 2.2 mm on L3. No part moved: with
  the via pair at the transceiver, R510 needn't turn (D-24Nov.10), and J501's pins are reached from the north gap
  (CAN_L) and from the south (CAN_H), away from the board edge. Each transceiver pin leaves square.
- Board 409f3371: DRC 0 errors, rules check 11 of 11, planted-miss test 11 of 11, RF check passes, each CAN net in
  one piece (4 pads). 358 lanes, 4 crossed, the same 4 as before.
- Routing trial (d25-409f3371, alone, the last half-grid lap skipped): 3 of 271 open and 0 of 22 rails, 318 s, peak
  3.7 GB: ADC_PYRO1_CONTINUITY, HG_NCS, TE_SDA. NEW_FLIGHT_CLEAR_REQUEST now routes. Findings, open two runs running
  or more: ADC_PYRO1_CONTINUITY (four runs; at U201.18) and TE_SDA (two runs; U201.89). For TE_SDA the router's log
  names NEW_FLIGHT_CLEAR_REQUEST, PYRO1_FIRE and FLIGHT_NRST as blockers, with FLIGHT_NRST, GNSS_TX and the fire
  logic protected within 3 mm; and U201.89's in-pad via site lies 0.2 mm from PYRO1_FIRE on L3 (next bullet).
- The count (call 5, tools/layout/inpad_fire.py): 11 of U201's 99 connected pins have their in-pad via site under L3
  fire copper, closer than the DRU's 0.5 mm, all signals on the top row (pins 76 to 95): FLIGHT_SWCLK and TDK_DRDY
  (PYRO2_FIRE), MAG_INT and BUZZER_DRIVE (PYRO3_LS_SELECT), STAGING_ARM_SENSE, NEW_FLIGHT_CLEAR_REQUEST and TE_SDA
  (PYRO1_FIRE), BMP_SCL and BMP_SDA (PYRO1_LS_SELECT), FLIGHT_BOOT0 and FOINSE_SCL (PYRO2_LS_SELECT). Each has to
  escape on L1 past its fire run before it can take a via. One or two of the eleven were open in each of the last
  five complete trials (FOINSE_SCL, BMP_SDA, BMP_SCL, NEW_FLIGHT_CLEAR_REQUEST, TE_SDA).

## 24 November 2026: Fable's third review approved (D-24Nov.15); two causes on record corrected

- Seán approved Fable's third review of step 5: the trials keep skipping the router's last half-grid lap, U6001.7
  leaves the lane check, a regulator's feedback copper stays where its maker asks for it, the fire logic stays
  frozen, two rules (standing-rules.md: count what a router's route closes before freezing it; a trial's result
  includes the plane pads) and the order of work (D-24Nov.15).
- Corrections, under D-24Nov.11's first rule (a cause goes in only once a log or a measurement shows it):
  - The two killed trials of board 1927e4ad (5,861 and 5,865 MB) ended at the router's last half-grid lap, and the
    entries above, D-24Nov.14 and krt_wrap.py called that lap the cause. But with the lap skipped the same board
    still peaked at 5,847 MB, against 3.9 and 4.1 GB on the two boards before it, where the lap ran. What put
    1927e4ad at the limit isn't known; the trial now records the router's memory to find it.
  - The entry for board 4c8c5ec1 put its drop to 3.5 GB down to the router no longer searching the board for GNSS_TX
    and COMMS_SWDIO. Nothing shows that; the cause of the drop is unknown.
  - Claude's report to Seán on call 3 said the two planted rules-check pairs under U201 had passed without testing
    anything. They had failed (9 of 11), which is how they were caught, as the entry above says.

## 24 November 2026: the router's memory traced; plane pads counted (D-24Nov.15, items 2 and 3)

- meter.py now samples the router's resident memory (the process and its children) each second against the line
  its log has reached, writes mem-pass{k}.tsv beside the log and reports each pass's peak with its step.
- Board 1927e4ad rerun once with it (d25-1927e4ad-trace, the last lap skipped): 5 of 271 open (the same five as
  d25-1927e4ad-nf), peak 5,810 MB at 273 s, during the third of the router's three reconciliation laps. Measured,
  the router's memory climbs lap by lap and isn't given back: 2.0 GB at the end of the main pass, then 3.6, 4.9 and
  5.8 GB at the ends of reconciliation laps 1, 2 and 3. The last half-grid lap would start at the next line (5,349),
  so board 1927e4ad was at the limit before it began: Fable's [model] bet (4/5) settles ok. The other boards also
  ran three reconciliation laps and peaked at 3.5 to 4.1 GB; why this board's laps took about 1.3 GB each is unknown.
- The trial now counts plane pads (meter.plane_pads_open): per plane net, pads, tracks, vias and the board's own
  outer-layer fills are joined where they touch on a shared layer, and a pad whose group holds no via and no
  through-hole pad is open. tools/layout/plane_pads_test.py takes one pad's in-pad via away and catches it
  (C1001.2).
- Board 409f3371 had 53 of 623 plane pads open: 40 GND and 13 FLIGHT_3V3, on 25 parts. U201 has 12 (supply pins on
  all four sides) and U401 5; the rest are on sensors, supervisors, the pyro high sides, regulators and a few
  capacitor and resistor pads. Each is 1.5 to 3 mm from its own decoupling capacitor, and the fan-out finds no via
  site in or beside it: at 0.5 mm pitch, a VSS pin beside a VDD pin can't both take a via. This is the Open "MCU
  fanout" question from stage C step 3; it goes to Seán. None of the trials before counted these pads.
- U2301.2's GND via restored by script (spec._plane_vias): straight out of the pin and east to the nearest legal
  site, (17.05, 67.287); the armed rail runs under the pin's south-west on L6.
- Board 54ba53cd: DRC 0 errors, rules check 11 of 11, planted-miss test 11 of 11, RF check passes, 4 of 358 lanes
  crossed. Routing trial (d25-54ba53cd, alone): 3 of 271 open and 0 of 22 rails, 52 of 623 plane pads open, 304 s,
  router peak 3.5 GB. Open: ADC_PYRO1_CONTINUITY (five trials running, U201.18), TE_SDA (three, U201.89) and HG_NCS
  (two, U201.83, a top-row pin; the router names BUZZER_DRIVE, CAN2_RX and TDK_NCS as blockers, other top-row nets).

## 24 November 2026: the open plane pads joined (D-24Nov.16)

- Seán approved Fable's calls on the 52 open plane pads (D-24Nov.16; two rules in standing-rules.md: a trial counts
  every kind of connection the board needs, naming any it doesn't count yet; a proposal that goes ahead by default is
  written as steps in the plan when it's made).
- The table (docs/briefs/burrito-plane-pads.md, tools/layout/plane_pad_table.py): for each of the 52, what rejects a
  via at the pad's centre, whether an in-pad site along the pad clears, whether GND at JLC's 0.1 mm would clear it,
  and its own capacitor. GND's class clearance (0.2 mm) is what rejects the centre via at the fine-pitch GND pins:
  25 of the 39 GND pads would take a via at JLC's 0.1 mm. Fire copper rejects it at 12 (the armed rails on L6, the
  fire logic on L3).
- The fan-out (engine/fanout.py), widened; most of its misses were its own:
  - an in-pad via is tried along the pad's long axis, not only at its centre;
  - drawn copper is checked at its own width (every drawn track was modelled as a 0.3 mm stub);
  - a stub is the pad's width where it clears, else 0.2 mm (at 0.3 mm a stub can't leave a 0.5 mm pitch pad at
    GND's 0.2 mm);
  - pads joined by drawn copper count as joined only if their group reaches the plane, and the first via the plan
    gives a group serves all its pads, so a supply pin drawn to its capacitor gets its via in the capacitor's pad.
  These alone close 31 of the 52.
- Drawn (spec._plane_joins, l1_route.py with other pins' lanes and the fan-out's via sites kept clear):
  - 8 supply pins to their own capacitors at the pad's width (U201's six, U2301.6, U4301.3), 1.6 to 4.1 mm; two
    were straightened to enter their capacitors clear of the next pin's lane (U201.28, U201.73);
  - 11 pads with fire copper over or beside their via sites, to the nearest pad of their net that reaches the plane:
    the three pyro high sides' GND pins to their own exposed pads (3.4 mm), the watchdog's pins to its own pads,
    U101.11 to its exposed pad, and five passives (1.7 to 5.8 mm);
  - U1101.12 and U6404.12 take a via at the nearest legal site, found on a 0.05 mm grid; the fan-out's 16 directions
    miss it.
- l1_route.py now keeps the fire rule from fire pads (0.5 mm, or 0.2 mm for fire logic inside an escape area): its
  first joins came within that of PYRO*_FIRE and OUTPUT2_LOW pads, which DRC caught (4 errors). It also takes keep
  areas, several targets and widths in order, and an independent mode for feasibility tables.
- Board e532c976: DRC 0 errors, rules check 11 of 11, planted-miss test 11 of 11, RF check passes, the plane-pad
  test catches its planted miss, 4 of 358 lanes crossed (the same 4). 0 of 623 plane pads open, the fan-out with no
  misses.
- Routing trial (d25-e532c976, alone): 3 of 271 open, 0 of 22 rails, 0 of 623 plane pads, 274 s, router peak
  4.0 GB: ADC_PYRO1_CONTINUITY (six trials running, U201.18), TE_SDA (four, U201.89) and FLIGHT_BOOT0 (U201.94),
  all U201 pins; TE_SDA and FLIGHT_BOOT0 are two of the eleven top-row pins whose in-pad via site lies under L3 fire
  copper. HG_NCS now routes. The router names fire logic (PYRO1_LS_SELECT, PYRO2_LS_SELECT, PYRO1_FIRE) among the
  blockers of FLIGHT_BOOT0 and TE_SDA, and COMMS_3V3, ADC_PYRO3_CONTINUITY and FLIGHT_NRST for ADC_PYRO1_CONTINUITY.
- Fable's [model] bets settle ok: all 52 closed without moving a part (was 4/5: at least 40), and the trial has 3
  of 271 nets open and no rail (was 3/5: 8 or fewer).

## 25 November 2026: Fable's fourth review approved (D-24Nov.17)

- Fable read board e532c976: the 0 of 623 open plane pads held only in the trial's copy, which adds 438 plane vias
  each run and plans them again each time; the repo's board has the 19 drawn joins and 3 vias, and the build's own
  plane-pad figure (15 of 601 with no via) still ran the old fan-out. Seán approved: the build counts plane pads with
  the trial's fan-out, U201's and U401's plane vias are frozen into the spec (the rest wait for stage D's own step),
  GND stays at 0.2 mm, supply pins that already have their own via keep it, C2303 stays; then items 4 to 7.
- Step 1, the build's plane-pad check on the trial's fan-out: meter.fan_out() now holds the trial's fan-out and its
  count (the planes go with their outer fills kept, the waiver's twins, the budget's keep-outs, the fan-out,
  plane_pads_open). meter.py, build.py and metrics.py's own entry all call it; the build with spec.TRIAL_FANOUT, the
  trial's flags. The build reports 0 of 623 plane pads open, as trial e532c976 does; the fan-out run alone on the
  rebuilt board matches that trial's meter.json in its fan-out (462 pads, 438 vias, 375 in pad, 24 by group), plane
  pads, scripted copper and fanned DRC. A run's meter.json says whether its settings are the build's
  (fanout_as_build). Board e532c976 unchanged; rules check 11 of 11, planted-miss test 11 of 11, the plane-pad
  planted test passes, 4 of 358 lanes crossed (as before).
- Step 2, U201's and U401's plane vias frozen (spec.MCU_PLANE_VIAS, tools/layout/freeze_fanout.py): the trial's
  fan-out on board e532c976 serves 17 of the two MCUs' plane pins: U201's six GND pins and U401's five each take a
  via beside the pad on a 0.2 mm stub, and U201's six supply pins, drawn to their capacitors, take the via the
  fan-out puts in the capacitor's pad (C201, C202, C203, C204, C205, C208): 17 vias, 11 stubs. Counted before they
  were frozen (D-24Nov.15, rule 1): plane pads 0 of 623 open with them as without, no other pad's via moves, and
  C202.2 is now joined by U201.74's stub (2.35 mm, east) and takes no via of its own (fan-out vias 438 to 420); no
  in-pad via site that was clear closes (14 already closed by other copper are also within reach of the GND stubs);
  of the trial's three open nets only ADC_PYRO1_CONTINUITY has frozen copper near its pin, U201.19's stub and via
  under the body, none in its lane. The lane check with them in: 6 of 358 crossed, 2 new, both vias in capacitor
  pads: C208.1's in U201.29's lane (RESET_MEMORY) and C202.1's in U201.72's (FLIGHT_SWDIO), each overlapping it by
  0.05 mm². They join the four for item 6. Board 1d7320d5: DRC 0, rules check 11 of 11, planted-miss test 11 of 11,
  plane pads 0 of 623 open by the build's check.
- Fable's [model] bet settles x: two new crossings, but by fan-out vias, none by a stub (was 3/5).
- Item 4, U201's west side (pins 14 to 18). ST AN5711 rev 5 read: section 2.4.4 and figure 10 describe the reset
  circuit (the internal pull-up, a filter, a 20 µs pulse generator); it gives no capacitor, distance or routing
  guidance for NRST, and its routing guidelines (section 9) don't mention reset. FLIGHT_NRST's leg under pins 15 to
  17 (L6 along the row, then L1) is gone: from pin 14's in-pad via it runs west on L6, round pins 15 to 18's pads and
  lanes, to its via at (25.875, 59.925) (route_scoped.py --layers B.Cu --keep). ADC_PYRO1_CONTINUITY is drawn whole
  on L1: out of pin 18's inner end, under the body along x = 33.4 to the north-west corner, then north past U6701 to
  U6901.3, R6714.1 and TP6.1 (route_scoped.py, pins 15 to 17 and 21 to 24's pads and lanes kept out on every layer);
  the router left U201.18 and U6901.3 at 45°, so both exits are squared by hand. Counted before freezing (closes.py,
  D-24Nov.15 rule 1): neither closes a plane-pad via, an in-pad via site or a lane, and no plane pad opens. In-pad
  via sites: pins 16 and 17 are clear now (the old leg closed 15, 16 and 17); pin 15's stays closed by pin 14's own
  via (0.5 mm pitch), pin 18's by pin 19's GND pad at GND's 0.2 mm. Board 3610724b: DRC 0, rules check 11 of 11,
  planted-miss test 11 of 11, plane pads 0 of 623 open, 6 of 356 lanes crossed (both nets are drawn whole, so their
  pins have no lane).
- Routing trial (d25-3610724b, alone): 2 of 271 open, 0 of 22 rails, 0 of 623 plane pads, 231 s, router peak
  2.7 GB: BMP_SCL and FLIGHT_SWCLK, both top-row pins among the eleven under L3 fire copper. ADC_PYRO1_CONTINUITY,
  open six trials running, is drawn; TE_SDA and FLIGHT_BOOT0 now route. The router names BMP_3V3, PYRO1_LS_SELECT
  and GND as BMP_SCL's blockers, and LORA_NCS, LORA_RESET_N, LORA_EN, PYRO2_FIRE and PYRO3_FIRE as FLIGHT_SWCLK's.
- Tools: closes.py, rule 1's count for any copper before it's frozen (freeze_fanout.py now uses it);
  route_scoped.py --keep, keep-outs on chosen layers.
- Item 5, U201's top-row escapes as one pattern (spec.U201_TOP_ESCAPES): the eleven pins whose in-pad via site lies
  under L3 fire copper leave square out of their inner ends, south under the body on L1, each to a via at least
  0.8 mm from every L3 fire run (0.5 mm edge to edge) and clear of FLIGHT_NRST's and GNSS_TX's L6 legs: FOINSE_SCL
  and FLIGHT_BOOT0 west of PYRO2_LS_SELECT (x 35.75); BMP_SDA, BMP_SCL and TE_SDA between PYRO1_LS_SELECT and
  PYRO1_FIRE (x 38.75); NEW_FLIGHT_CLEAR_REQUEST, STAGING_ARM_SENSE, BUZZER_DRIVE and MAG_INT between PYRO1_FIRE and
  PYRO2_FIRE (x 40.85 to 42.0); TDK_DRDY and FLIGHT_SWCLK west of PYRO2_FIRE (x 44.95). The jogs nest, so none
  crosses another, and the other top-row pins keep the outer side and their lanes. Routed alone, the router had
  taken four of the eleven under the body too (MAG_INT, STAGING_ARM_SENSE, FOINSE_SCL, BMP_SDA). Counted before
  freezing (closes.py): no plane-pad via, in-pad via site or lane closed. Board a584d338: DRC 0, rules check 11 of
  11, planted-miss test 11 of 11, plane pads 0 of 623 open, 6 of 356 lanes crossed (as before).
- Routing trial (d25-a584d338, alone): 1 of 271 open, 0 of 22 rails, 0 of 623 plane pads, 206 s, router peak
  2.4 GB: STAGE_ARM_INVALID, at U6001.2, the staging latch's input. No U201 pin is open. The router names
  PYRO3_LS_SELECT, COMMS_SWO, the latch's Q net and NEW_FLIGHT_CLEAR_REQUEST as blockers; PYRO3_LS_SELECT runs
  under U6001's west pins on L3.
- Fable's [model] bet from D-24Nov.15 settles ok: with pins 14 to 18 and the eleven top-row escapes drawn, the
  trial has 1 net open, none of the sixteen pins (was 3/5).
- Item 6, the lane check to zero (D-24Nov.15): 0 of 322 lanes crossed, from 6 of 356. A plane pin whose via is in
  place, the fan-out's or the spec's, has no lane, as a GND pin hasn't (engine/metrics.served_plane_pins; U6001.7
  and the other FLIGHT_3V3 pins leave the check; the planted test takes one pin's via away and its lane comes back,
  12 of 12). TI's layout sections read first: SLVSFS5A (TPSM63603) 10.1 and table 5-1, RFBT and RFBB as close as
  possible to FB and the FB trace short; SBVS282A (TPS7A91) 7.4.1, no vias or long traces in the LDO circuit; neither
  says anything about PG. Both dividers pass their distance rows, so the feedback copper stays and BUCK_PG and
  FLIGHT_LDO_PG are drawn whole (route_scoped.py; BUCK_PG's exit squared by hand). Counted before freezing
  (closes.py): no plane-pad via or lane; FLIGHT_LDO_PG's L3 run closes the in-pad via sites of U1701.2 and C1706.1,
  whose net, FLIGHT_3V3_PRELINK, is drawn whole and takes no via. U1301.7's lane was crossed by the buck's input
  loop return (TI: input capacitors tight between VIN and PGND), so pins 5 and 6's return now runs west and drops into
  C1304's GND pad west of the lane, its via with it; drawing 4V_PRE whole instead would have frozen five long routes.
  C208.1's and C202.1's frozen vias each move inside their pads, 0.18 and 0.17 mm, out of U201.29's and U201.72's
  lanes; no neighbour's in-pad via site changes. Board 524fc7d1: DRC 0, rules check 11 of 11, plane pads 0 of 623.
- Item 7: TI's CAN layout sections read: SLLSFS8A (TCAN3413) 8.5.1, the protection close to the bus connector and in
  the direction of the signal path, decoupling as close as possible to VCC and VIO, at least two vias on the supply
  and ground of bypass capacitors and protection devices; SLVSFW5D (ESD2CAN24-Q1) 9.1, as close to the connector as
  possible, protected traces straight. Cited in spec.LAYOUT_REFS, with U1301's and U1701's. New distance rows: D501,
  D502 and D4401 within 5 mm [J] of their connectors' pins (neither maker gives a number), and each on its drawn line
  within 1 mm [J]. The line rows pass. D4401's misses (9.4 to 12.1 mm) are accepted as the exception D-24Nov.13
  approved, its mitigation checked on the board: a via within 1.5 mm of its GND and VBUS pins, each joined by a drawn
  track (a new check kind). D501 (8.3 and 8.7 mm) and D502 (6.6 and 8.4 mm) miss: Open, Seán's call. TCAN3413's two
  vias per protection and bypass pad: Open. 42 chips served by a distance rule still have no layout section cited, as
  before this block.
- Routing trial (d25-524fc7d1, alone): 2 of 271 open, 0 of 22 rails, 0 of 623 plane pads, 248 s, router peak
  3.3 GB; by band, one in 3 Comms and one in 4 Power and harness: STAGE_ARM_INVALID (two trials running, U6001.2;
  the router names PYRO3_LS_SELECT) and BRANCH_FAULT_N (U201.4 and U1501.4 left; it was open before the rescue in
  d25-a584d338 too; the router names FOINSE_SCL, now frozen at the top row, as its top blocker, near U201.4).

## 25 November 2026: Fable's fifth review approved; boxed pins, U6001's west pins (D-24Nov.17, fifth review)

- Seán approved Fable's fifth review: judge trials by boxed pins, not the open count; U6001's west pins as one
  pattern; second vias at the CAN protection and bypass parts; D501 and D502 moved to their connectors; the 42 layout
  sections read before any route is kept. He dropped the five datasheets cited on 25 Nov, then the 22 for the 42
  chips, into Claude outputs on his Mac (ti.com and st.com are blocked from both shells); none goes in the repo.
- The five, read directly: every section, document number and revision cited matches (TPS7A91: SBVS282A, revised
  September 2026, as the summary had it). Two asks the summaries missed: TPS7A91 7.4.1.1, the GND pin straight to
  the thermal pad and not to an external plane; TCAN3413 8.5.1, split termination (an example, not an ask).
- Step 1, the pockets in trial d25-524fc7d1's routed board, by tools/layout/pockets.py (a 0.09 mm track on L1, L3
  and L6 at the router's 0.1 mm grid and the trial's clearances, changing layer where a 0.45 mm via fits). U1501.4
  is boxed on L1 (168 cells, no via site) by FOINSE_SCL's L1 track, U1501.5's pad and COMMS_LDO_IN_PRELINK's L1
  track; FOINSE_SDA (L3), MUX_OV_USB and COMMS_BRANCH_EN (L6) close its via sites. All of it is router copper but
  the pad. d25-a584d338 reached it on L1, and in 524fc7d1 FOINSE_SCL sits on that path at (41.9 to 42.0, 125.7).
  U201.4 is not boxed in the routed board: 5,536 cells and 306 via sites within 3 mm, and a584d338's way out (an
  in-pad via, then L6 north) is free there. ADC_PYRO1_CONTINUITY's frozen L1 run bounds it on L1's inner side and
  closes the most via sites (885), but L3 and L6 pass. The router's 104-cell pocket was its state mid-run.
- Fable's [model] bet on U201.4 settles x: no pocket there in the routed board (was 3/5).
- Step 2, U6001's west pins round PYRO3_LS_SELECT. The L3 run lies under the west pads, no via fits between it
  and PYRO1_FIRE, and the armed rail under C6001 closes every site north of y 39.1: the only via sites near are a
  strip under U6001's body (x 42.65 to 43.23) and west of x 39.2.
  - First pattern (board 9e2309a6): pin 2 (STAGE_ARM_INVALID) straight out of its outer end, between R6735's pads, to
    a via at (39.0, 39.6); pins 1 and 3 drawn to R6001 and R6005, square and out of the lanes, pin 3 by its inner end
    (a first try took C6001.1's only via site and was moved). Counted: nothing closed. Trial d25-9e2309a6 (alone):
    1 of 271 open, PYRO3_CS_MID. R6735.1 boxed on L1 (159 cells, no via site) by frozen pins 1 and 2 and the router's
    NEW_FLIGHT_CLEAR_REQUEST, which, the inner side walled by pin 3, came round R6735.1's west to reach pin 1.
  - Second (board 832b743a): pins 1 and 3 back to the router; pin 2 square out of its inner end to a via in the strip
    at (42.75, 39.6), C6001's supply pad's via frozen beside it at (43.2, 39.2) on a 0.3 mm stub (pin 2's via alone
    took C6001.1's site). Counted: no plane pad opens, U6001.8's fan-out via moves 0.2 mm. DRC 0, plane pads 0 of
    623, lanes 0 of 322. Trial d25-832b743a (alone): 1 of 271 open, 0 of 22 rails, 0 of 623 plane pads, 161 s, peak
    1.9 GB: PYRO3_CS_HALF. R6733.1 boxed on L1 (583 cells, no via site) by the router's NEW_FLIGHT_CLEAR_REQUEST,
    U6001.8's and C6001.1's pads and PYRO3_FIRE's and STAGE_ELIGIBLE's frozen tracks. STAGE_ARM_INVALID,
    PYRO3_CS_MID and BRANCH_FAULT_N route.
  - Counted, not frozen: NEW_FLIGHT_CLEAR_REQUEST designed out of R6001's east side to a via past the armed rail,
    then on L3 to U201.88's escape. It takes R6001.2's plane via and closes U201.79's in-pad via site.
  - U6001, R6001, R6005, R6735, R6733 and C6001 sit where no via fits, so six nets leave them on L1 alone and the
    router boxes whichever it reaches last. Moving those parts, or the armed rail: Open.
- Tools: pockets.py, the pocket measure (read only); closes.py counts a fourth thing, a neighbour that loses its last
  via site or its way out to the frozen copper. It sees frozen copper only: it found nothing for the first pattern,
  whose box the router's copper closed.

## 25 November 2026: the hand-off: the routed board kept, Seán takes Burrito by hand (D-25Nov.1)

- Seán, 25 Nov: "I want it such that after the next opus turn I should be able to open the kicad files for burrito
  and do the final cleaning of everything up myself"; "I the human am taking over from here on out". Fable's close-out
  plan, approved: "I agree with all above. GO".
- Before it, the same day: fifth review step 4 measured both CAN buses (13.1, 10.9, 9.7 and 13.3 mm of trace from
  each connector pin to its TVS, no vias on those stretches, nothing else within 6 mm of the bus pins) and found free
  spots for D501 and D502 within 5 mm. Seán found both blocks poor and asked for one arrangement copied to both,
  placed and routed nearly by hand, with his first flight computer's CAN block as the model. He stopped the redesign
  before anything changed and took the CAN blocks on himself. The 22 datasheets for the 42 chips were read on the Mac
  (text only); the asks not yet checked on the board are in HANDOFF.md. Fable's bet on the 42 reads stays open.
- Tag `burrito-scripted-final` on ebf6bb5 (board 832b743a): the last board build.py can rebuild. The cloud session's
  push of the tag was refused (HTTP 403); the tag goes to the Mac in the bundle.
- `tools/layout/keep_routes.py`: 3,827 tracks and 1,142 vias carried from d25-832b743a's routed board (the router's
  routes and the fan-out's plane vias), waiver twins back to their own nets, no rule areas, no zones; the board's
  zones refilled under the project rules. No net unmatched; none of the board's copper missing from the trial. The
  router's copper is unlocked; the 967 scripted items stay locked.
- Board de46421a, KiCad 9.0.8 DRC under the project rules: 0 errors, 20 unconnected items. PYRO3_CS_HALF (R6733.1,
  boxed in by the router's NEW_FLIGHT_CLEAR_REQUEST); FLIGHT_3V3, one track to a via at (111.49, 116.03); and 18 on
  the logic feeds (VBAT_PROTECTED 6, 4V_PRE 5, LOGIC_SELECTED 5, CORE_HELD_4V 2), which no trial routed.
- build.py refuses to write Burrito's board without `--overwrite-hand-edits` (HAND_EDITED). HANDOFF.md at the root;
  the layout Open rows are Seán's, by hand; standing-rules.md marks D-21Nov.21 ended for Burrito.


## 27 November 2026: pair net names and board names out of the nets (proposed D-27Nov.1, branch diffpair-names)

- Seán's Burrito to-do list (from his own message that evening): check USB and CAN trace thickness and spacing, give
  both a custom rule so X routes with the right values, relabel the data lines to end in + and - so KiCad detects the
  pairs, list the parts that need particular arrangement with their layout datasheets, update the netlists to drop
  Croi and Foinse, renumber the test points after the island layout (not done: it waits for the layout).
- Measured on the committed board (b4e9841, from the file, no KiCad): CAN_H/CAN_L and CAN2_H/CAN2_L are 0.2 mm wide with
  a 0.2 mm gap; USB_DP_CONN/USB_DM_CONN 0.154 mm wide, 0.200 mm gap (class 0.203 mm); legs 10.84/10.68 mm (CAN),
  10.76/10.76 mm (CAN2), 8.36/7.34 mm (USB, 1.02 mm apart against the brief's 1 mm). USB_DP and USB_DM (MCU side of
  R4405 and R4406) have no tracks in the file.
- `tools/rename_nets.py` (dry run by default, `--apply`): the renames in proposed D-27Nov.1 across the two boards'
  schematics, PCBs, netlists, checks and the live docs. It leaves history/, archive/, libraries/ (the STM32 USB_DP
  alternate function stays), this log, decisions.md and HANDOFF.md. Net sets before and after match on both boards.
- Two sheet files renamed: `07-foinse-aux.kicad_sch` → `07-churro-aux.kicad_sch`, `f03-croi-interface.kicad_sch` →
  `f03-burrito-interface.kicad_sch`. `Croi2` and `Foinse2` (project and file names) are unchanged.
- `Croi2.kicad_dru`: USB_DIFF and CAN_DIFF track width, pair gap and 1 mm skew rules, before the last rule.
- `docs/briefs/burrito-layout-checks.md`: the parts with datasheet layout rules, and the three LDOs measured.
- Not run: KiCad ERC and DRC (no KiCad in the cloud session). Run both after applying.

## 27 November 2026 (evening): the power architecture questioned, plan written, nothing applied (proposed D-27Nov.2)

- Seán paused routing to question the architecture after the 4 V buck and the pyro chain; "i nearly fucked it by just routing and not questioning the architecture". Gut calls by Opus 5.5 and Sonnet 5.5, recorded as proposed D-27Nov.2 and in docs/briefs/power-squash-plan.md (branch power-squash-plan).
- Sonnet's first reading kept the GNSS and LoRa gates (RF off on USB). Opus: that is a budget, not a safety rule (U4401 already limits USB), so the gates and their isolators go. Seán sided with Opus.
- Pyro: kept whole except the 06c current sense. 06f is kept: its reason is an unpowered flight ADC, not the services rail.
- Not applied: the sheets are KiCad 10; the cloud's KiCad is 9.0.8 and loads zero components from them. Apply on the Mac, then ERC.
- 27 Nov, later: the three checks before applying D-27Nov.2 are answered in the plan (LM73100 5.5 A, trips 21.9 A; hold-up about 2.25 ms to about 1.1 ms at the ceilings, computed; U6701 gates only the pyro current sense; the NOR bus connects only the flight MCU). The first plan wrongly listed the NOR pull-ups R3605-R3608 for deletion; they stay. Part count revised from about 40 to about 65.

## 27 November 2026 (night): D-27Nov.2 applied to the sheets on branch power-squash-applied, not yet checked in KiCad

- `hardware/croi2/tools/apply_power_squash.py` removed 67 parts (the services domain, 19; the NOR limiter and isolators, 9; the GNSS and LoRa gates and isolators, 15; the pyro current sense, 17; seven test points: TP2, TP3, TP5, TP8, TP9, TP10, TP32) and folded `3V3_OPTIONAL` and `NOR_3V3` into `FLIGHT_3V3`, `GNSS_3V3` and `LORA_3V3` into `COMMS_3V3`, the `*_ISO` nets into their plain names. 16 sheets changed; sheets `01optional-ldo` and `01optional-limit` are gone.
- Checked with `tools/netcheck.py` (a reader of the sheets' connectivity written for this, not KiCad): before and after, every surviving pin keeps its net apart from the intended renames; the only changes are the ten freed pins (NOR_EN, SERVICE_POWER_EN, GNSS_EN, LORA_EN, ADC_PYRO1-3_CURRENT, and the three TPS1H100 sense pins), which now carry no-connect flags. No new single-pin nets. The reader disagreed with KiCad's netlist on 28 nets on the untouched sheets (it merges some 47 ohm-link rails), so this is a before/after comparison only.
- Not done: KiCad ERC (the cloud has no KiCad 10), Update PCB from Schematic, the pin CSVs and maps, `full-checks.json` and the other checks (their part counts are stale), the docs, TP renumbering. The firmware's fire step 3 still mentions the current sense. The two edited sheets are re-emitted in the capture tools' formatting, so their diffs are whole-file.

## 27 November 2026 (late): ERC fixes and checks follow the power squash

- First ERC on `power-squash-applied` gave 13 findings. Four were the squash's: a second PWR_FLAG on `FLIGHT_3V3` (`#FLG016` removed), C3603 pin 1 floating (rail wire restored, `FLIGHT_3V3` label), two dangling wire chains from C3602. Nine were J501's `(mirror y)` already in the committed sheet (unmirrored; pins 1–3 now CAN+, CAN-, CAN_REF, 4–6 no-connect). Fixed in the apply script and re-run from clean sheets: bdbd1c3.
- Checks updated, not run on a KiCad export: `full-expected-pins.json` patched by `tools/patch_expected_squash.py` (67 parts out, nets renamed, freed pins None); `tools/check_schematic_full.py` assertions follow (rail names, GNSS and radio nets, services and gate parts gone, R1901 out of A19, CAN nets now `CAN+` / `CAN-` which the earlier rename had left stale); flight and comms pinout CSVs (five pads now NC; `FOINSE_*`, `USB_DM/DP` names the rename missed). The checker passes, 369 architecture checks, on a netlist rebuilt from the old KiCad export and the squash differential. `full-checks.json` carries that, with a note. `board-checks.json` is untouched: it describes the PCB, which still has the 67 old footprints until Update PCB from Schematic.
- Docs: test-points.md (47 → 39), schematic-status.md (step 21), firmware-interface.md (pin tables, removed signals, fire step 3), 01-mcus, 02-power, power-domains (banner), 03-energetic-outputs, 06-gnss-radio, 07-sensors-logging, power-contract.
- Open: how firmware detects a stuck high side now that the current sense is gone (owner Seán); B-19 is still marked Met but its bench short was run before the services merge; passives-0402.md and jlc-stock.md carry the removed parts and counts and need regenerating from a fresh BOM; archived docs left as history.

## 27 November 2026 (late): real pin-1 marks in the footprints

- Seán: footprints without a pin-1 indicator must get one in the footprint, not a loose "1" beside the part. `hardware/croi2/tools/add_pin1_marks.py` drew a filled silkscreen dot beside pad 1 (0.15 mm radius under 4 mm across, else 0.25 mm; 0.25 mm clear of every pad, outside the pad array) in 15 footprints and deleted the "1" text they carried (eight): BMP390, CSD17318Q2, ECS-160-10-36Q-ES-TR, LM73100RPWR, MPT-08-01-01-L-RA-SD, TPS1H100BQPWPRQ1, TPSM63603RDHR, TC2030-NL-FP, Wio-LR2021, BM03B-GHS-TBT, 430450600 / 800 / 1000 (Micro-Fit headers), and the unused E22-900M22S and SAM-M10Q-00B. It reads the pads in the footprint file, so the position is geometric and unchecked against the datasheet drawings and the 3D models.
- Left alone on purpose: SMA, U.FL (no pin order), test points, fiducials, ABS07 and TPD1E0B04 (not polarised), 105311-1102 (has its tick outside the housing), USB4105 (no pin 1). Owner to confirm: CPT-9019S buzzer polarity (unused on the board).
- The same script with `--pcb Croi2.kicad_pcb --write` puts the dot on the 16 placed instances (B.SilkS if on the back) and removes the three loose silkscreen "1" text items and the instances' own "1" texts. Not applied to the committed PCB, because the Mac's working copy has unsaved-to-git edits.

## 28 November 2026: J102 becomes a 6-pin GH external port (D-27Nov.3, proposed)

- Seán found J102 (Samtec MPT-08) using the whole bottom edge for two power lines. Churro's battery feed moves to J101 (the bench-battery Micro-Fit), and J102 becomes a 6-pin JST GH: `EXT_3V3`, `EXT_SCL`, `EXT_SDA`, GND, `EXT_IO1` (power hold to Churro), `EXT_IO2` (fault from Churro); also usable as an I²C sensor port. Pyros stay at the top (D-27Nov.4).
- `hardware/croi2/tools/apply_j102_gh.py` swapped J102's symbol and footprint (KiCad standard `JST_GH_BM06B-GHS-TBT_1x06-1MP`, copied into the local Connector_JST library), relabelled its pins, removed the VBAT and second GND rows, and renamed the five nets on every sheet (`CHURRO_AUX_3V3_PRELINK` and `_ILIM` too). The MPT symbol in Ogma2.kicad_sym is replaced. netcheck: only the renames and J102's pins change. Checker updated (J102 pinout, J101-only feed, A14 hold now J102.5, A17 retired); passes on a netlist rebuilt from expected pins, not a KiCad export. Docs: current-system, boundary, power-contract, 09-connectors-arming, core-parts.csv, test-points, passives.
- Not done: Churro's side (J301 and its lead), 08-foinse-can, churro.md IR-2/IR-3, burrito.md B-36, system-tour and the layout guide still describe the Samtec pair; layout/spec.py still places the old J102; capture steps (tools/capture/steps) are history and keep the old names.

## 1 December 2026: Fable's architecture review, decided and logged

- Seán asked for one last architecture look at Burrito before routing more of it. Fable, at the reasoning layer,
  read decisions.md, current-system.md, both schematics and PR #3: the two-MCU split, the protection chain and the
  pyro chain stand. Its calls: the comms branch on by default (A1); five boundary parts and the radio's 470 Ω out
  (A2–A6); two reopens, USB data only (R1) and channel 3 a plain recovery-armed channel (R2); POWER_HOLD kept with
  three fixes; "peer heard" CAN LEDs; five placement zones, pyro alone forward and RF mid-board; no length matching;
  the order route.
- Seán, 1 Dec: "I’ve read through all of fables architecture calls here and I agree with each. I have no notes. Both
  the issues with fixes and reopened ones." "I also agree with the zoning." On the BMP390: "will keep in mind."
- Size. Asked first, Seán called it: "Yes it fits but hella tight. 3/5 conf." The model's count (Opus), after the
  cuts: 427 parts, 4,497 mm² of courtyard plus 384 mm² of washer keep-outs, 54% of 60 × 150. The scripted 80 × 160
  board (tag burrito-scripted-final), which the router took to 292 of 293 nets, was at 53% (566 parts, 6,296 mm²
  plus 512). About 136 mm long at 60% packing and 148 mm at 55%. The same call, 3/5; both bets are in the taste
  ledger.
- Logged: D-1Dec.1–.13 decided (Fable's .1–.8 keep their numbers; R1 is .9, R2 .10, the pyro calls .11, test points
  and file names .12, the USB plug .13); D-27Nov.1–.4 decided; 18 older rows annotated. Open rows added: Churro
  Rev A's scope and date, the BMP390 above 9.2 km, ACT and PROP sharing the 6S pack, the reads before the schematic
  script. Closed: J6601's TVS, U6001's via-less cluster. Standing rules: D-1Dec.12 supersedes D-23Nov.21.
- Fixed where the repo disagreed: current-system (size, the power path with two LDO domains, CAN, outputs,
  interfaces, state, next); decisions.md's header; requirements B-03, B-11, B-14, B-24, B-31, B-33, B-35, B-36 and
  Churro IR-2 to IR-4 and C-20; the power contract and the boundary (J102's pins, USB, the hold); banners on 02, 03,
  06, 08, 09, the system tour, power-domains and the layout guide; HANDOFF.md. In the sheets, text only (netcheck:
  connectivity unchanged): 01-power's hold note and notes (PE5 → PE14, J102.8 → J102.5, the Samtec ground note),
  07-churro-aux's note, 01a's label, and the root sheet's page labels (P8 and P11, orphaned since D-27Nov.2, gone;
  P27, P38; 44 → 42 pages).
- Corrected: J101 is a Molex Nano-Fit 1053111102, not a Micro-Fit, in D-27Nov.3 and in the docs of 28 Nov, so its
  6 A rating is the Nano-Fit's to check; 43650-0215 is J103.
- Found: the PCB's eight `HOLE*_WASHER` keep-outs still sit at the 80 mm hole positions (x 104 and 176) and no
  longer match the six holes. Seán's board; not touched.
- Not yet done: D-1Dec.2, .3, .5, .6, .9 and .10 in the sheets (one script, after the reads); D-1Dec.7 in the project
  files and D-1Dec.12's rename, both after Seán pushes his board. PR #3 now conflicts in more files.

## 2 December 2026: the reads, and the 1 December decisions in the sheets

- Seán: "Merge is done. Execute 2 and 3": the datasheet reads, then one script for D-1Dec.2, .3, .5, .6, .9 and .10,
  dry run first, on a branch.
- Reads (observed): TI SLLSFS8A, the TCAN3413's bus and logic pins are high impedance unpowered, TXD and STB 6 V
  absolute to GND. TI SLVSCM2D, the TPS1H100's DIAG_EN goes to GND if unused, CS floats, and the current limit doesn't
  depend on DIAG_EN. TI SLVSE94G, SHDN 2 V rising, 0.8 V falling, nothing on slow edges: C1006 at 4.7 µF stands.
  u-blox, MAX-M10S V_BCKP left open with no backup supply. TI INA228 and TCA4307: bus pins safe unpowered. ST DS14258
  rev 6 table 17: an FT pin takes VDD + 4.0 V at most, so PC6 pulled to `4V_PRE` would sit at the limit while
  `FLIGHT_3V3` is down. Seeed's Wio-LR2021 PCB guide asks for 470 Ω on the four SPI lines.
- Two rows met their own conditions: D-1Dec.3 keeps R4614–R4617 (Seeed names them) and drops R4618–R4620; D-1Dec.2's
  pull-up goes to `FLIGHT_3V3`, the fallback the row names. That rail is an open row for Seán, against a divider
  from `4V_PRE`.
- `tools/apply_1dec.py` on branch `apply-1dec`: 66 parts out, 4 in (the CAN peer LEDs). Choices inside the
  decisions, each in the script's header: `EXT_IO2` on PC0 (pad 15); the CAN pull-ups to `CAN_3V3` go with the
  translators, so a driven line can't feed the switched rail; the PG pull-ups left on `BOOT_3V3` go to `FLIGHT_3V3`;
  TPS1H100 DIAG_EN to GND on all three channels (D-1Dec.11's check).
- Checked: `tools/netcheck.py --diff` shows every pin change is one of these (netcheck no longer names a net after
  PWR_FLAG, which had merged the rails in its report); `full-expected-pins.json` by `tools/patch_expected_1dec.py`;
  checker and pinout CSVs updated; 378 checks pass on a netlist rebuilt from the expected pins. The checker's A24 now
  ignores an ADC divider's bottom leg: PA2's divider is on the pin directly since U8001 went, and a pull-down there
  enables nothing.
- Found: F6101 now feeds all three channels; two firing at once is 4 A, its rating, three would exceed it.
- Not yet done: KiCad ERC and a fresh export on the Mac; Update PCB from Schematic; `layout/spec.py` and
  `layout/placement.json` still name the removed parts until placement is redone for 60 × 150 (D-1Dec.4).

## 2 December 2026: Fable's two calls, decided

- Fable on the two calls left by the apply: the comms enable from a divider on `4V_PRE`, not `FLIGHT_3V3`, so a
  dead flight rail still leaves a beacon (4/5); F6101 stays 4 A and firmware energises one channel at a time (4/5).
  Seán, 2 Dec: "i agree with fables calls here." D-2Dec.1 and D-2Dec.2.
- Reads (observed): TI SLVS841, the TPS2553's EN is high above 1.1 V and low below 0.66 V, ±0.5 µA, 7 V absolute.
  ST DS14258 table 14: PC6 is FT_h. Littelfuse 451 series 4 A: melting I²t 3.152 A²s at 8 ms; 4 h minimum at 100%,
  5 s maximum at 200%.
- `tools/apply_2dec.py`: R1205 to `4V_PRE`, R1211 220 kΩ (C25767) to GND, about 2.75 V. Seán's KiCad export of
  `apply-1dec` before it: ERC 0, 378 checks, 437 parts (49cdf55). With R1211: 378 checks on a rebuilt netlist, 438
  parts; ERC on the Mac still to run. The fire sequence's one-slot invariant is in the firmware interface.

## 2 December 2026, evening: step 0 and a rough arrangement for hand routing

- Seán asked for a routing brief, then step 0 (without parking parts), then: "can you please roughly arrange the
  components you state in the diagram ... keep subcircuits arranged the way they are preferrably."
- Step 0 (b2e875d): 60 × 150 outline; old tracks, vias and stale rule areas out; planes reshaped; rules for today's
  nets (D-1Dec.7). The fire-logic escape rule reads the parts' courtyards.
- The arrangement: 116 islands (each of Seán's packed subcircuits, kept whole and unrotated; parts left from the
  scripted board grouped by sheet) placed zone by zone, forward to aft, by script. The zones came out 18, 39, 29, 21
  and 43 mm long (pyro, flight, comms, CAN and port, power). Anchored: J6601 on the forward edge, the Wio on the
  left edge, the MAX-M10S and the USB-C island on the right, J101 and J103 on the aft edge. Six holes: two at the top
  of the flight zone, two at the top of the CAN zone, two at the aft corners. Test points, fiducials and the logo wait
  in a row under the board. No courtyard overlap was added.
- On staging, Seán, 2 Dec: "cats will do staging"; "this fc is so big, we aint using it for no ... 2 stage launches.
  it is for our core competitions, question every requirement."

## 2 December 2026, night: every connector on an edge, a tighter pack, 60 × 138.4 mm

- Seán: "please hide the silkscreen text for this D504and any resistors visible ... tentatively redo the numbering of
  the test points ... indicate where each of the connectors ought to go, and what sort of spacing is needed between
  each of them. i dislike having any connector not at the edge of the board"; "pack them tighter. there is a lot of
  unused space"; "just make the board less long please".
- Re-pack by script: islands moved rigidly, packed band by band on a 0.1 mm raster at their courtyards with 0.3 mm
  between islands, each band as short as it would go. Every harness connector on an edge: J6601 forward; J4601 and
  the Wio, J502 over J501 (turned to lie across the edge, 3 mm apart) on the left; J4501, the MAX-M10S, J4401 (its
  PCB-edge line on the edge), J102 (turned, pins inboard, pin 1 fore) and J6101 on the right; J101 and J103 aft. Peer
  LEDs at their connectors, R1205 / R1211 at U1501, U1501 by U1801, the VBUS divider at the USB-C, F6101 under J6101.
  The 14 sheet-10 test points placed beside their nets. No courtyard overlap added; 13 inside islands remain.
- The pack fitted in 138.4 mm; the aft edge, H7 and H8 came forward 11.6 mm (D-2Dec.3).
- Top silk: test-point numbers and the connector and LED labels only. Test points renumbered TP1–TP35, fore to aft,
  in the sheets and the board (D-1Dec.12, tentative); `test-points.md` maps the old numbers. The sheets' netlist is
  unchanged apart from the TP names (1,385 pins).
- Measured and dropped: turning zone 2 by 180° shortens the total ratsnest 2.5% and lengthens the fire nets 4%.
- Next, Fable's plan (`docs/briefs/burrito-placement-plan.md`): each island solved on its own from the schematic,
  with its own local copper, then the islands tessellated band by band. Seán's call on the final length: 130 mm, 2/5.

## 3 December 2026: pyro and power bands solved island by island; main's board put right

- d784faa's board file was still the 150 mm one: the shorten step's write never reached the working copy, so that
  commit did not match its message, the entry above or D-2Dec.3. This commit's board is 60 × 138.4 mm (Edge.Cuts
  y 50 → 188.4, H7 and H8 forward 11.6 mm). Board writes are now checked by checksum against the file written.
- Fable's plan (`docs/briefs/burrito-placement-plan.md`) with Seán's answers: each island solved on its own, with
  its own copper and vias placed by script ("opus may place the copper traces for individual subcircuits ... but
  nothing global. i will attack that"); band borders may interlock; tessellated band by band.
- Pyro band (forward): J6601, the three channel cells and the arm block, each a KiCad group. Depth 16.3 mm at most,
  11.7 mm on average; no ratsnest crossings inside a cell. The continuity mux (U6901 and its parts, TP1–TP3) waits
  under the board for the flight band (Seán: "put this in the flight band yes"). Seán: "pyro band looks lovely".
- Fire rule: inside the U201, TPS1H100 and CSD17318 courtyards, FIRE copper now keeps 0.2 mm, as FIRE_LOGIC already
  did; the TPS1H100's OUT and VS pins sit 0.65 mm from NC, GND and IN pins, so 0.5 mm could not be met there.
  Seán: "fire rule ok".
- Power band (aft): 11 islands, each a KiCad group (source path, shunt and INA228, buck, held core, flight and comms
  LDOs, comms limiter, arm connector and fuse, arm sense, J103 enable, power hold). Depth 36.2 mm at most, 31.0 mm on
  average, against 37.5 mm before; the big parts set it (C1403, C1007, the two 2010 resistors, J101, J103, J6101).
  35 island nets routed on L1 with 81 vias, exposed-pad via arrays included. Left for Seán: BURRITO_MON_3V3,
  BAT_SOURCE_PG, BAT_OV_DIV, BAT_BLOCK_GATE, and six ratsnest crossings in the source path. Fire, 6 A and 4 V feed
  copper waits for the safety pass. Seán: "it looks lovely".
- Test-point numbers in the two bands are out of order; they get renumbered after the last band. Next: comms band.

## 3 December 2026, evening: comms, flight and CAN·port bands; the board closed up to 60 × 126.95 mm

- Comms band (seven islands: LoRa, GNSS, USB-C, MCU, reset and Tag-Connect, UART translator, reset-request translator):
  24.2 mm deep, was 29.2. The MAX-M10S sits inboard of J4501 (D-3Dec.2). Seeed's keep-clears measured pad to pad:
  USB to RF 12.3 mm, crystal to RF 18.0 mm. 14 island nets routed, both RF lines short and without vias; the USB pair
  is Seán's (it crosses over at the USB-C). Seán: "it looks lovely".
- Flight band (MCU core, reset and Tag-Connect, NOR, six sensors, rail dividers, the continuity mux from the pyro band,
  four small groups): U201 turned 180° so its fire pins face the pyro band; the sensors keep ST's spacing (D-3Dec.3);
  IMUs share one turn; the magnetometer is on the left, away from the corridor; the pyro-rail divider sits by the
  corridor (D-3Dec.4). No copper under any LGA sensor. Not routed: the sensors' own 3V3 rails, three damping links,
  the 32 kHz crystal; U201's GND pins 10, 27, 49, 73, 99 have no via room (tie each to its cap).
- CAN·port band (CAN bus 1 and 2 as strips beside J501/J502, CAN power switch, external port, sounder, status LEDs):
  H5/H6 ride with it, one row. Both CAN pairs are Seán's. Sounder 58 mm from the magnetometer.
- Silk: each indicator LED has its label beside it (PWR, READY, NOT RDY, COMMS; CAN1 and CAN2 at the peer LEDs),
  placed as part of its island; J102's pin names moved with J102. Seán asked for the LED labels on 3 Dec.
- Closing up (D-3Dec.5): comms 1.2 mm forward, CAN·port 1.1, power 11.45, courtyards allowed to touch across bands
  as inside one; the aft edge 138.4 → 126.95, the planes' outlines with it. Back-silk art past the new edge removed
  (1,458 items; the back silk is redrawn in its own pass). Half-routed tracks of nets that failed to route removed.
- Checks by script: no courtyard overlaps anywhere on the board (the four inherited in comms and the indicators are
  gone); no clearance breaks on L1 (pads, tracks, vias, by the DRU's classes); every footprint's pad nets unchanged.
- Test points renumbered TP1–TP35 fore to aft in rows of 6 mm, in the sheets and the board (D-1Dec.12, tentative);
  `hardware/croi2/test-points.md` maps them to the 2 December numbers.
- Seán's call on the final length: 130 mm, 2/5. Result: 126.95 mm.

## 3 December 2026, late: front silk, two GND loops, the power band off the left edge

- Seán's list after the 3D view: the LED labels clashed, two GND loops out and TP23 inboard (D-3Dec.6), CAN 2's name
  above its connector, BURRITO and its ID box in the open space left of centre below halfway, the HiPR logo in the
  empty space on the right, the pyro text and the test point numbers tidied, a visible name on every edge connector,
  and the power band's left side off the edge.
- LED labels: the evening's PWR, READY, NOT RDY and COMMS doubled the labels the LEDs carry in their own footprints
  (POWER, CHECKS OK, NOT READY, COMMS: the board's words since stop 1). The doubles are gone; the footprint labels sit
  beside their LEDs. CAN1 and CAN2 stay at the peer LEDs.
- Edge connectors: CAN 2 above J502, CAN 1 below J501, LORA above J4601, GNSS below J4501, USB below J4401, 2S PACK
  above J101, ENABLE above J103, ARM beside J6101 ("RECOVERY ARM" has no room there), PYRO 1 2 3 under J6601's pins
  with the polarity beside the housing as "+1-3 -4-6" (the 2 Dec "+ PINS 1-3, - PINS 4-6" has no room left), and
  J102's pin names, unchanged.
- Test point numbers: 1.0 mm, each beside its own test point and at least 0.8 mm nearer it than any other. Nine test
  points without copper moved up to 10 mm so their number fits: TP3, TP4, TP7, TP8, TP11, TP12, TP17, TP34, TP35.
  `hardware/croi2/test-points.md` has the new positions.
- BURRITO R1.0 and the ID box sit by H5; the ULAS HiPR logo (`layout/art`), 19 mm long and upright, by H6.
- An up arrow with THIS WAY UP in the top-right corner, pointing to the forward edge (Seán asked for it).
- Power band (D-3Dec.6): the comms LDO, limiter, arm sense and buck islands moved, rigidly with their copper; the
  name block's space by H5 was kept free.
- Checks by script: no courtyard overlaps, washer circles included; no L1 clearance breaks; no new dangling track
  ends; every footprint's pad nets unchanged; every front-silk text 0.15 mm or more from pads and other texts and
  clear of bodies and washers (J102's pin names sit inside its courtyard, as before). Not run here: KiCad's ERC and DRC.
- Open: J102's pin names are 0.8 mm text, under the 1.0 mm the layout tools hold for JLC. The board-axes mark (MK1)
  and the fiducials are still parked off the board.

## 3 December 2026, night: test points renumbered TP1–TP33

- Seán, on the open calls: two GND loops stay ("keep it at 2"); renumber ("renumber go"); J102's 0.8 mm pin names
  are accepted ("i accept that"), with 1.0 mm as the rule elsewhere and no shortened names. They can't reach 1.0 mm
  as they are: the pins are 1.25 mm apart and 1.0 mm lines need 1.4 mm to keep 0.15 mm between them.
- Renumbered fore to aft (rows of 6 mm, left to right, by courtyard centre) in the sheets, the board and
  `full-expected-pins.json`; `hardware/croi2/test-points.md` gives each one's number in de08e1a. The GND loops are
  now TP12 and TP22. TP30's number moved to fit its wider digits.
- Seán, 3 Dec: "please rename the files also", the files and the folder. `hardware/croi2` is now `hardware/burrito`,
  `Croi2.kicad_*` are `Burrito.kicad_*`, the sheets' project name is Burrito, and every path, file name and code name
  that pointed at them follows (docs, tools, Foinse2's shared layout tools). This log, `docs/archive` and the board's
  `history` folder keep the old names as written.

## 3 December 2026, late: every group packed tighter; routing tried off the board

- Seán, 3 Dec: "go through each little subsystem and make sure that they're like grouped tighter", courtyards nearly
  touching, no passives jutting out of their group, the three pyro channels laid out the same.
- `compact.py` (session scratch, not in the repo) moved 252 resistors and capacitors within their groups, each
  searched over ±4 mm at four turns: courtyards clear of every other courtyard, the washer circles, visible silk and
  the edge; their own copper clear of other nets by the DRU. The pyro channels' parts moved as one with their twins.
  Tracks between parts that moved were re-routed on L1; none had to be put back.
- Checks by script against the 3 Dec night board: no courtyard overlaps; every net's pads joined by copper exactly as
  before (898 tracks and vias, was 899). Not run here: KiCad's ERC and DRC.
- Routing (Seán: "tentatively route each of these bands", "dont make traces that look like that"): tried band by band
  on copies in the cloud session, not on this board. 53 of the board's 244 nets still need copper, among them U201's
  fire logic (PYRO1/2/3_FIRE, PYRO1_LS_SELECT), the USB and CAN pairs, the logic feeds and several flight MCU lines;
  five track pieces sit under 0.2 mm from J4201's and J103's holes. None of it is on the board.

## 4 December 2026, early: routed to 7 open; L4 carries signals; three U201 pins moved

- Seán, 3 Dec: "You can move whatever you need to get it working, brother. You are okay to move the sensor passives."
  Then, on hand escapes and a fourth routing layer: "Go 3 now. Plus 1. Allez". On the drafted pin moves: "I approve
  the 3 but I wish to keep TP A9".
- The routed board, from 37 open nets (3 Dec, late) to 7, each one boxed pin; 0 clearance problems by the session's
  checker (the DRU's rules, item by item); no courtyard overlaps. Routed in the cloud session by its own scripts, then
  written over the working tree's Burrito.kicad_pcb (uncommitted); the pours are unfilled.
- Parts nudged: C1301 −0.1 mm in x; C1804 0.3 mm up; C3102, C3108 and R3101 0.25 mm up; R3205 −0.35 mm and R3208
  +0.35 mm in x.
- A router bug found and fixed: beside a fire pad inside U201's courtyard it kept 0.5 mm, where the DRU's fine-pitch
  rule gives 0.2 mm; that alone boxed in every U201 pin next to a fire pin.
- L4 carries signals (D-4Dec.1): 194 mm on 17 nets, priced at 2.5× L3 so the router uses it only where it must.
- Three U201 pins moved (D-4Dec.2, capture step 23): `ADC_VEHICLE_VBAT` PC5 → PC2, `CAN2_PEER_LED` PE8 → PC1,
  `COMMS_RESET_REQUEST` PB2 → PD7; sheet 02, the flight pin map, the firmware interface. netcheck's netlist: exactly
  those six pins change. KiCad's export, ERC and DRC not run here: the sheets are KiCad 10 and the cloud runner is
  kicad-cli 9.0.8.
- The board's copper had five nets under short names where their pads carry sheet paths (`CAN_REF`, `CAN2_REF`,
  `POWER_HOLD_RC`, `TP_STROBE_PAD`, `RECOVERY_ARM_FEED`); renamed to the pads' names, as KiCad does on save.
- Open: `RECOVERY_ARM_SENSE` (PE13), `FLIGHT_COMMS_EN` (PC6), `TDK_NCS` (PC8), `TP_PA9` (PA9), `FLIGHT_VBAT` (VBAT,
  pad 6), `FLIGHT_LSE_OUT` (PC15) and U101's `BAT_SOURCE_PG`: each pin's escape, by hand. Y201 about 1 mm right would
  give the LSE pair room. Odd joins left: 48, mostly on pyro nets the session didn't touch.

## 4 December 2026, morning: every signal net joined; the first KiCad DRC

- Seán, 4 Dec: "I want you to solve the 7 open. Even if that means just looking at shit."
- `beb9f6a`'s board carried two trial pad moves Seán never approved: U201 pads 87 and 97 had `FLIGHT_COMMS_EN` and
  `RECOVERY_ARM_SENSE`, which belong on 63 and 44. Put back: U201's 100 pads and U401's 64 match the pin maps.
- The seven joined, each by its pin's escape:
  - `TP_PA9`, `TDK_NCS`: their neighbours rerouted round a via at the pin.
  - `FLIGHT_VBAT` (pad 6), `FLIGHT_LSE_OUT` (PC15): Y201 and C215 0.55 mm right (Y201 also 0.03 mm up, off R6927's
    courtyard), one `PYRO2_CONT_MID` track 0.1 mm right. `FLIGHT_HSE_IN` no longer loops 12 mm round the inside of
    U201's pin row: about 5 mm on L3 with two vias.
  - `FLIGHT_COMMS_EN` (PC6): a via inside the pin row; `COMMS_TO_FLIGHT` and `NOR_NCS` rerouted.
  - `RECOVERY_ARM_SENSE` (PE13): a via at pin 44's tip; `NOR_NCS` to a via on pin 42's tip; `ST_MISO` re-joined.
  - `BAT_SOURCE_PG`: a via 2 mm out from U101.16; `BAT_PG_DIV` (placement-stage copper) rerouted round it.
- The first real DRC: kicad-cli 9.0.8 on a KiCad 9 copy of the board, pours filled, with the project's rules (the L4
  rule left out). On `beb9f6a` it found what the session's own checker had missed: 41 unconnected items, 25
  hole-to-hole and 15 co-located drills (duplicate vias from the router), 22 dangling vias, 16 dangling tracks, 8 vias
  inside the two TC2030 keep-outs, three of them in Tag-Connect pads.
- Fixed: duplicate copies of routes and vias taken out using KiCad's own connectivity; near misses joined (J103's oval
  pad, C406, U4504, R6107); plane pads given vias (U201 GND and 3V3 pins, Y201, U401, U4301); the TC2030 keep-outs
  now known to the router, and the vias moved out of them.
- DRC now, same rules: 20 unconnected, 17 of them the copper below the board's bottom edge (also in `e8ee75b`);
  3 hole-to-hole and 7 co-located drills, all placement-stage GND vias; 14 dangling vias and 8 dangling tracks, all
  off the board but a 0.05 mm `RECOVERY_ARM_VALID` stub (placement stage); 1 clearance, the `GNSS_RF` pad 0.200 mm
  from a GND via where RF50 asks 0.203 mm (placement stage); 4 diff-pair gaps at the USB and CAN pins. Silkscreen
  not looked at.
- Still open: GND on U3104 pin 7, U3204 pin 7 and U3701 pin 11, each hemmed in by its sensor's 3V3 copper. The layout
  brief wants no L1 copper under an LGA package and GND by trace, so a link under the package is out; under U3104 and
  U3204 it also cut the pour off. The pour still runs under the LGA packages, and `TE_SCL` crosses under U3503.
- DRU: the L4 no-track rule goes (D-4Dec.1).
- Not run: KiCad 10's own DRC, ERC.

## 4 December 2026, later: the LGA GND pins joined; keep-outs under four sensors

- Seán, 4 Dec: "complete your recommendation. Let's finish this thing."
- KiCad DRC (kicad-cli 9, pours filled, same rules) now has nothing unconnected on the board. The 17 left are the
  copper below the bottom edge.
- GND by trace (layout brief 3a):
  - U3104 pins 6/7 and U3204 pins 6/7: C3108 and C3209 turned 180 degrees in place, so each decoupling cap's GND pad
    sits over its sensor's GND pins, with a via in that pad. ST_3V3, TDK_3V3 and ST_MISO rerouted round it.
  - U3701 pin 11: R3701 and C3701 0.25 mm left; GND runs out between R3701 and the package to a via. The MAG_3V3
    loop was redrawn by hand, and pin 9's GND via moved 0.2 mm (placement-stage copper).
- Rule areas on F.Cu between the pad rows of U3204, U3403, U3503 and U3701: no track, via or pour (ST TN0018, brief
  3a). TE_SCL no longer crosses under U3503: it takes a via at R3505 (MAG_SDA, TE_SDA and MAG_SCL rerouted for it).
  BMP_3V3 no longer cuts the U3403 corner.
- Not done: U3104 and U3304 have no keep-out yet. U3104 pins 2/3 and U3304 pin 11 still reach GND through the pour
  under the package, against the brief. Each is boxed in by its sensor's own signals (U3104: ST_DRDY, ST_MOSI into
  R3108, ST_MISO; U3304: HG_INT1's via, HG_MISO, MAG_SCL). A keep-out there disconnects them until R3108 and HG_INT1's
  via move.
- Still from the morning: 3 hole-to-hole and 7 co-located drills (placement-stage GND vias), the `GNSS_RF` 0.200 mm
  clearance, 4 diff-pair gaps. Not run: KiCad 10 DRC, ERC.

## 4 December 2026, afternoon: checkpoint; rules logged, the PCB scripts in the repo, U3304 pin 11 open

- Seán, 4 Dec: "Pause before the next step and save everything that only lives in this session."
- His standing rules from 2 to 4 Dec, in his words: D-4Dec.4 to D-4Dec.11. D-4Dec.7 (Opus places vias and each
  subcircuit's copper, nothing global; on 4 Dec the open nets too) supersedes D-25Nov.1 in part.
- Fourteen rules the solver and checks apply that were written nowhere, and his own candidate on width step-downs,
  listed in standing-rules.md as candidates under D-24Nov.3. None is a rule until he approves it.
- `hardware/burrito/tools/pcb/`: the placement, routing, tidy and check scripts that ran from session scratch from 2
  to 4 Dec (156 scripts, 165 data files: island and band results, plans, hand-edit specs), with `setup.sh`
  (BASE is the board at `e8ee75b`), a README, and the commands run since 12:49 UTC today. Earlier command lines
  weren't kept.
- D-4Dec.3, capture step 24: U3304 (ADXL375) pin 11, RESERVED, left open in the symbol, in the library and in sheet
  03hg's copy. netcheck's netlist: only U3304.11 changes. The board still has the pad on GND; that change goes in with
  the U3104 re-place.
- In hand, not committed: U3104 0.55 mm right (2.1 mm clear of H3's pad), R3105, R3107 and R3108 in a row under its
  bottom pins, GND by trace from pins 2/3 to a via in the gap to U3204, keep-outs under U3104 and U3304. All nets
  joined, but the rerouted `PYRO2_FIRE` runs 67 mm round the north edge and breaks fire clearance at U201 pin 25
  (DRC: 2 clearance errors). Being reworked.
- May be relevant, not touched: on sheets 02a and 04a the wire from crystal pin 2 to pin 4 (both GND) runs through
  pin 3, `FLIGHT_HSE_OUT` on Y201 and `COMMS_HSE_OUT` on Y401, so netcheck reads both HSE outputs as joined to GND.
  The board has them as separate nets, from KiCad's last export. KiCad 10's ERC and netlist would settle it.

## 4 December 2026, evening: keep-outs under all six LGA sensors

- Seán, 4 Dec: "Execute on both step 1 and 2b"; on H3: "Fix this also".
- U3304 (D-4Dec.3): pad 11 unconnected on the board too; its keep-out goes in.
- U3104 (D-4Dec.12): 0.55 mm right with C3102, C3107, C3108 and R3101, so its body is 2.1 mm from H3's 6.4 mm pad. R3105,
  R3107 and R3108 in a row under pins 12 to 14; R3108 leaves the gap to U3204. Pins 2 and 3 each take an identical
  0.2 mm stub east to a 0.2 mm joiner and a GND via in the gap; pins 6 and 7 to C3108's GND via as before. `ST_3V3`
  drawn by hand: pads 8 and 10 out west, the two halves joined on L3. `ST_NCS` straight down from pin 12 through R3105.2
  (R3105 0.06 mm left to open the lane) instead of round R3105.
- `PYRO2_FIRE` lost its L6 diagonal through the gap. The router's first answer went 70 mm round the north edge and broke
  fire clearance at U201 pin 25; the route kept runs north on L6 and L4 to a via inside U201's courtyard: 37.3 mm, 3
  vias (was 37.6 mm, 2). `ST_MOSI` escapes R3108.1 by a via between its pads and U201.32 by the via it had; `TE_SCL`
  rerouted round the new `PYRO2_FIRE`.
- Six keep-outs now (TN0018, brief 3a). GND pour under U3104's body: 1.32 mm² before; now 0.01 mm² beyond its GND pads
  and traces, slivers at the body's edge.
- Checks: KiCad DRC (kicad-cli 9, pours filled, the project's rules) as before: nothing unconnected on the board (the 17
  are the copper below the bottom edge), one clearance (the `GNSS_RF` pad, placement stage), 3 hole-to-hole and 7
  co-located drills (placement-stage GND vias). No copper in the keep-outs, no via in the Tag-Connect keep-outs; U201 and
  U401 pads match the pin maps. Changed nets: `FLIGHT_3V3`, `GND`, `PYRO2_FIRE`, `ST_3V3`, `ST_DRDY`, `ST_MISO`,
  `ST_MOSI`, `ST_MOSI_DAMP`, `ST_NCS`, `ST_SCK`, `ST_SCK_DAMP`, `TE_SCL`.
- Not run: KiCad 10 DRC and ERC.

## 4 December 2026, evening: DRC leftovers cleared but the pairs

- Seán, 4 Dec: "Fix the leftover DRC items above (I'd start here). Start here"; on the copper below the bottom edge:
  "Your call?"
- Deleted, my call: the 28 tracks and vias below the bottom edge (y 132 to 141 mm), left from the 138.4 mm board.
  None reached the board; git keeps them. FID1 to FID3 and MK1 are still parked down there: the silk pass places them.
- Drills: one of each pair of stacked GND vias at (52.62, 53.11) and (52.62, 46.71) out; both board vias on U101's
  exposed pad at (27.33, 119.58) out, where the footprint's own thermal via sits; one of the close GND pairs at
  (34.91, 95.07) and (42.83, 22.80) out; the U3304 GND via at (20.53, 22.95) 0.07 mm right, with its track.
- The `GNSS_RF` clearance: the GND via by D4501 pin 1 0.02 mm down, 0.22 mm clear. The 0.05 mm `RECOVERY_ARM_VALID`
  stub out.
- Starved thermal reliefs (19): D-4Dec.14.
- KiCad DRC (kicad-cli 9, pours filled, the project's rules): 0 unconnected, 0 clearance, no drill or dangling items.
  Left: 4 diff-pair gaps (USB and CAN; the pairs aren't routed as coupled pairs, so the check catches the few places
  their legs run parallel) and the silk warnings. 199 "library footprint" warnings are kicad-cli here not finding the
  project's libraries.
- Silk, started: FID1 to FID3 onto the board at (3.85, 7.6), (47.1, 3.85) and (3.85, 117.6), clear of courtyards,
  silk and copper (the pads keep 0.6 mm), 3.85 mm or more from the edges. `SWD FLIGHT` 1.0 mm, 0.19 mm further out.


## 4 December 2026, late: the four pairs coupled, the back redrawn, the front silk cleared

- Seán, 4 Dec: "Route the 4 diff pairs as coupled pairs please. Put the board axes mark on the back and flip it
  appropriately. 4:Make them 0.8mm. 5:fix it. I agree with your calls go."
- CAN and CAN2: each pair runs coupled on L1 from its ESD diode (D501, D502) to its Gecko (J501, J502), 0.2 mm wide with
  a 0.205 mm gap, between the connector's pin row and the next connector's. The two blocks are the same copper 7.4 mm
  apart. The diode's pins (+ above -) and the connector's (+ left of -) cross over, so the + leg hops to L4 at the
  diode end, to the via between R51x.1 and D50x.1 that was already there. CAN2+ leaves U505 pin 7 by one 45° leg to a
  via 0.07 mm from the old one; its old stub ran 0.55 mm beside CAN2-'s, one of the four DRC flags.
- USB_D: coupled on L4 from under U401 to the series resistors, 0.154 mm wide with a 0.203 mm gap (19.6 mm), and on L1
  for 2.6 mm at the resistor end. At U401 both legs neck in from inside pins 44 and 45 to the pair's pitch at the pad
  edge, so no legs run parallel at the pins' 0.5 mm pitch; the via pairs sit under U401's body and between the
  resistors and TP12. D- runs 4 mm alone from R4406, which sits above R4405: D+ 23.6 mm, D- 27.6 mm.
- USB_CONN: not coupled. The Type-C pins alternate D+, D-, D+, D- and the ESD part's flow-through pins are 1.9 mm
  apart, so between the connector and the resistors there's no room for a pair. The D+ tie behind the connector is two
  45° legs instead of a vertical one, and D-'s L3 hop one 45° leg, so no two legs of the pair run parallel there.
- Checked with `tools/pcb/dpcheck.py`, KiCad's diff-pair gap test done offline: legs of a pair that run parallel on one
  layer, with overlapping projections and no pad or via between their ends, must sit at the pair's gap. KiCad's own
  test, run on the 4 Dec board, matched it flag for flag.
- MK1 on the back (D-4Dec.15) at (19, 12), beside the sensor band: X to the nose and Y to the board's left as on top
  (from below Y points right), Z as a cross in a circle, the labels mirrored to read from below.
- Back art: the 22 Nov art (7,675 items, drawn for 80 x 160 mm) out; `tools/pcb/kicad/art60.py` lays the same blocks
  out again for 60 x 126.95 mm, each at the first place top to bottom clear of the back's exposed copper and the blocks
  before it: the Ogham line (44.7 mm, was 66), BURRITO, "OGMA 2 FLIGHT COMPUTER   R1.0   2026-12", IF FOUND on two
  lines, HOUSTON, the burrito rocket at 0.375 scale over the logo, the logo 48 mm wide (was 58), the parts list, and
  TP1-TP33 in two columns. Parts list as agreed: 2x TPS7A91, no TPS2121 or TPS70933, and "6 LAYERS, 1.54 mm, 60 x
  126.95 mm" on one row. Its rows are 1.5 mm apart because a comma's tail comes within the 0.15 mm silk clearance of the
  next row at 1.4; the legend keeps 1.42.
- Front silk: 16 silk items on another part's pad, and 66 overlaps.
  - 19 pin-1 marks moved up to 1.25 mm (12 clipped by a neighbour's pad, 7 touching other silk), each still nearest
    pin 1 and no more than 0.6 mm from it; U1701's mark is 0.75 of its size.
  - ARM and +1-3 -4-6 moved clear of R6101's and R6504's pads. SWD COMMS keeps its place and 1.0 mm height, with 0.8 mm
    wide letters, to fit between TP8's number and C410.
  - 40 outline lines trimmed back 0.17 mm from other parts' silk and pads, the smaller part's line giving way; 30 of
    them went whole, one side of a passive's outline each, and two sides of D9001's.
  - PYRO 1 2 3, CAN1 and CAN2 nudged 0.1 to 0.15 mm; ENABLE stays and the lines under it are trimmed.
  - These parts' silk now differs from the library, so KiCad 10's library check will list them.
- KiCad DRC (kicad-cli 9, pours filled, the project's rules): 0 unconnected, 0 clearance, 0 diff-pair gaps, no silk
  warnings but J102's 0.8 mm names (D-4Dec.15). Keep-outs, pin maps and LGA checks as before.
- Not run: KiCad 10 DRC and ERC.

## 7 December 2026: the weird-trace pass, five rules from Seán's catches, L4 stitched, a STEP for Alex

Branch `burrito-island-pack`. The base is the Mac's KiCad 10 resave of b41f1fd (30 files, saved Fri 4 Dec by KiCad 10,
the 02a and 04a crystal-wire fix among them; copper identical to b41f1fd) with 990b995's zone setting.

- Weird-trace pass, read-only first. `tools/pcb/weird.py` lists 90° bends and V dips, acute bends, width steps and
  branches off a pad or via, segments off 0/45/90° and jogs under 0.25 mm. 128 hits in 94 clusters on Friday's board,
  shown to Seán as W1–W16 with crops. Most of the power-trace oddities (W4–W9, W12) sat under their own net's F.Cu pour,
  so the fills hid them on the copper; the tracks still showed them in the editor.
- HSE: FLIGHT_HSE_OUT and COMMS_HSE_OUT don't touch GND in the Mac's 02a and 04a (checked by geometry; KiCad 10's
  ERC still to run).
- Rules: Seán approved five (D-7Dec.1–.5, standing-rules.md): pairs coupled, no 90°, how widths step and branch, pad
  rows joined straight, no off-angle stubs or tiny jogs. The flight IMU keep-out and TN0018's 2 mm were already rules
  (D-4Dec.12, D-4Dec.13 rules 11 and 12; U3104's pads sit 2.21 mm from H3's pad).
- Fixes (D-7Dec.6, `tools/pcb/wtrace/`: `fix1.py` W1–W3, `fix2.py` W4–W12, `tidy.py` the automatic chamfers, jog folds
  and off-angle splits, `fix3.py` the rest, each new track checked against other nets by the DRU's clearances):
  - W1: CAN+ and CAN2+ enter J501/J502 pin 1 by a 45° chamfer.
  - W2: each low-side FET's drain pads joined by two straight 0.3 mm bars, no X; ch1 and ch3 reach their 1.0 mm runs
    through a 0.3 mm neck; ch2's L3 run now ends at a via beside the FET.
  - W3: the three high-side switches alike: one 0.4 mm bar per pad row (the input bar runs on to C6x04.1), C6x04.1 to
    R6x10.2 one straight 0.8 mm run at the pads' width, the divider tap from pin 7 at 0.3 mm; 0.41, 0.43 and 0.45 mm
    gone. The outputs still leave by three different routes, as their harnesses do.
  - W4–W12: VBAT_PROTECTED's beads, ENERGY_TAP's blob (and its L3 rail now continuous past R7104), CORE_HELD_4V's
    snake, 4V_PRE's pin stitching on U1301, VBAT_BURRITO_INPUT's via stubs, COMMS_LDO_IN and COMMS_3V3_PRELINK pad
    to pad, RECOVERY_ARMED_VBAT's hook: each one straight run at one width.
  - By the final checker, before → after: 90° bends 23 → 2, acute bends 1 → 0, T joints off a pad 7 → 2 (the two
    neck roots), off-angle segments 34 → 0, jogs 42 → 18, mid-run width steps 3 → 0; 110 → 22 in all. What's kept
    and why is in D-7Dec.6.
- Zones: L4 GND and L5 FLIGHT_3V3 Remove islands = Always (990b995, now in the KiCad 10 file).
- L4 stitching (D-7Dec.7): 117 GND vias, 4.5 mm pitch; 85% of L4 within 3.2 mm of a GND via (61% before). L4's 15
  islands (11 mm²) took no via and are removed by the fill.
- Checks: KiCad 9.0.8 DRC (pours refilled, the project's rules): 0 unconnected, 0 clearance, 0 diff-pair gap. Same 199
  library-mismatch notes and J102's 0.8 mm text as before. `dpcheck.py` 0. `conncmp.py`: no net's pad joins changed.
  The committed board carries KiCad 9's refill (`tools/pcb/kicad/fillback.py`); KiCad 10 refills the same way.
- `kicad/conv9.py` now drops zone fills: pcbnew 9 wouldn't load the KiCad 10 resave with them.
- STEP (D-7Dec.8): `hardware/burrito/cad/Burrito.step`, 414 models. J102's GH model (KiCad 9.0.7's
  `kicad-packages3d`, unchanged) is vendored now; it was the one model missing.
- Not run: KiCad 10 DRC and ERC (no KiCad 10 in the cloud).
- Found on the way: D-7Dec.3 (e) as written also catches 79 ordinary T joins on signal nets (99 before); not fixed.

## 7 December 2026, evening: KiCad 10 DRC and ERC

Run by Seán on the Mac, KiCad 10.0.7, on 2c3de94.

- ERC: 0 errors, 25 warnings: 22 for the symbol library `Ogma2_Readable_Core` not found at its library-table path, and
  3 PWR_FLAG pin conflicts (U3104 pins 2/3, U3403 pin 5). Nothing on 02a or 04a: the crystal-wire fix holds.
- DRC as committed: 201 items, 0 unconnected. 110 of them were the GND pour 0.20 mm from fire copper where the zone
  asks 0.30: the fills in 2c3de94 were KiCad 9's, copied in by `fillback.py`.
- Seán refilled in KiCad 10 (B) and saved: 92 items, 0 unconnected, no fill errors. This commit is that file; its
  copper is unchanged.
- Against Friday's board in KiCad 10 (333 items): the 38 errors left were all there on Friday. 25 clearances between
  pads of one part (U101's thermal pad 25, U3104, U3204, U4301) and a GND stub at U1401 pin 7 (netclass 0.2 mm), 4
  hole clearances inside J4401's footprint, and 9 starved thermals (8 on Friday; the ninth, Y201 pad 2, has no
  copper changed within 3 mm). KiCad 9 passed all of them under the DRU's pads-of-one-part 0.15 mm rule and D-4Dec.14's
  one spoke. 37 isolated-copper warnings on Friday are gone with Remove islands = Always.
- `kicad/fillback.py` should not be used again: KiCad 10 fills differently. The board is refilled in KiCad 10.

## 7 December 2026, night: D-7Dec.3 (e) scoped (D-7Dec.9), its T joins moved

Seán, on what (e) should cover: "3c". So a T join off a pad or via is moved onto the pad when either leg is 0.4 mm or
wider, or a same-net pad is within 1 mm; other signal Ts stay.

- `tools/pcb/wtrace/run3c.sh` from bed12f0's board: `gstub.py` (U1401 pin 7's GND stub at 0.25 mm, not 0.3, for KiCad
  10's netclass clearance), `tees.py` (the joins in scope: 29 at 21 places on bed12f0), `tfix.py` (moves a thin T onto
  its pad where a clean 0/45/90° path exists), `tfix2.py` (the rest by hand: COMMS_3V3 at U4301 and R4303, CORE_INPUT_EN,
  COMMS_HSE_OUT, FLIGHT_VDDA, MAG_3V3, EXT_IO2, RECOVERY_ARM_VALID, TE_3V3, VBAT_BURRITO_INPUT and
  RECOVERY_ARMED_VBAT's overlapping ends), `nofill.py` (drops the zone fills).
- Kept: BMP_3V3's T at U3403 pin 10 (moving it crosses the LGA's via keep-out, D-4Dec.13 rule 11).
- Two of RECOVERY_ARMED_VBAT's overlap joins are drawn as real nodes now, so `weird.py` sees them (22 → 24 hits): the
  R8007 divider tap leaves the 0.8 mm rail at (56.2, 13.6), 1.2 mm from its via, and the 2.0 mm corridor rail steps
  to 0.8 mm at (50.0, 19.4), with no pad or via at either. Same copper as before. Open: Seán's call (D-7Dec.9).
- MAG_3V3's new run passes U3701's NC pin 3 at 0.12 mm (the router's 0.2 mm NC margin; KiCad's NC clearance is 0.1 mm),
  as the old one did.
- Checks: `conncmp.py` no net's pad joins changed; `dpcheck.py` 0; `tees.py` 1 (the kept one); `junctions.py` 81 → 64
  odd joins in all. KiCad 9.0.8 DRC with the pours refilled and the project's rules: 0 errors, 0 unconnected, the same
  199 library-mismatch notes and J102's text height.
- The committed board has no zone fills: KiCad 10 refills it (B) and saves. Not yet run: KiCad 10 DRC on this copper.

## 7 December 2026, night: rules for KiCad 10 (D-7Dec.10)

Seán ran three rule sets on the Mac in KiCad 10.0.7 (`hardware/burrito/drc-trial/`, the bed12f0 board with U1401's
stub at 0.25 mm):

- v0, the rules as committed: 37 errors (38 before the stub). 24 pad clearances inside U101, U3104, U3204 and U4301,
  4 hole clearances inside J4401, 9 starved thermals.
- v1, the custom rules rewritten (footprint names in the pads-of-one-part rule, a J4401 hole rule, the spoke rule on
  the zone-to-pad pair): the same 37. So the custom rules weren't the problem.
- v2, v1 plus the GND, SRC_6A and LOGIC_FEED netclass clearances at 0.1 mm and the board's hole minimum at 0.19 mm,
  their old values restored as the first custom rules: 9, the starved thermals, each reported against "zone min
  spoke count 2", the board's own minimum.
- Inferred: KiCad 10 holds netclass clearances and board minimums as a floor under every custom rule; KiCad 9 let a
  later custom rule go below them.
- Committed: v2 plus the board's thermal-spoke minimum at 1, with two spokes restored as a first custom rule, so
  D-4Dec.14's one-spoke rule for GND pads, later in the file, overrides it. KiCad 9.0.8 on 55bb1bd with these rules:
  0 errors, 0 unconnected. KiCad 10 still to run after the refill.

## 7 December 2026, night: the two armed-rail joins kept, R8007's dead via dropped (D-7Dec.11)

- Seán approved Claude's calls: the R8007 tap and the 2.0 to 0.8 mm step on RECOVERY_ARMED_VBAT stay as written
  exceptions to D-7Dec.3 (reasons in D-7Dec.11). Checked first with `wf.py`: a via on the rail at the tap, or an F.Cu
  tap, lands on R8007's PYRO_RAIL_MID pad (0.0 mm against 0.5).
- Found on the way and dropped: a via at (55.0, 12.65), joined to R8007's via-in-pad by stubs on F.Cu and B.Cu and to
  nothing else. One fewer armed-rail via through the planes.
- KiCad 10 on 735ed74 before any refill (Seán, the Mac): 0 violations, 499 unconnected, all GND and FLIGHT_3V3 pads:
  the committed board has no fills since 55bb1bd. The refill is still to do.
- Checks on this board: `conncmp.py` 0 nets changed; `dpcheck.py` 0; `weird.py` 24 (the two exceptions among them);
  `tees.py` 1 (BMP_3V3, kept). KiCad 9.0.8, pours refilled: 0 errors, 0 unconnected.

## 8 December 2026: refilled in KiCad 10, DRC clean

- Seán refilled 9d2bc65's board in KiCad 10.0.7 (B) and saved it. Compared with 9d2bc65 after dropping the fills
  again: the same tracks, vias, footprints, zones and graphics (KiCad rewrote a few numbers, `157.0` as `157`);
  `conncmp.py` 0 nets changed.
- KiCad 10.0.7 DRC on it, errors only: 0 violations, 0 unconnected. So D-7Dec.10's rules, the one-spoke thermals
  included, pass in KiCad 10. The ERC of 7 December (0 errors) still stands: no schematic change since.

## 8 December 2026: docs brought up to date

Seán: "Fix all out of date readme content and docs." Two commits (dfda9db, 6a90cd3):

- Status everywhere it's stated: README, current-system (header, state table, Next), the decisions header, the
  hardware READMEs and Burrito's AGENTS, schematic status, the system tour, the docs index, the capture spec and the
  firmware interface. Burrito is 60 × 126.95 mm, placed and routed, KiCad 10 DRC 0 errors and ERC 0 errors;
  `apply-1dec` is merged; Churro is still the 8 September draft.
- Chapter bodies: D-27Nov.2, D-1Dec.2, .3, .5, .9, .10, D-2Dec.1 and D-4Dec.2 written into 01, 02, 03, 05–11, the
  behaviour map, the firmware interface and the flight-fault and reset contracts, in place of the "not yet in the
  sheets" banners. The behaviour map's E5 is tagged replaced, not deleted.
- Left as history, on purpose: HANDOFF.md and the September layout guide (each with a banner saying so), the capture
  specification's deltas, the justifications, the dated briefs, `docs/archive/`, the boards' `history/` folders and
  the 8 September baseline in schematic status. Requirement B-06 still says "latch"; a frozen requirement changes
  only through a decision row.
- B-06 no longer lists the latch, citing D-1Dec.10, the same way B-11 was retired. The decision row already
  existed; the 8 Dec entry above was wrong to say a new one was needed.

## 8 December 2026: PR #3's four calls on main, branches retired

PR #3 (`docs/stale-connectors-and-euroc-24nov`) had held four of Seán's 24 Nov evening calls since 24 Nov, unmerged;
main later used D-24Nov.15–17 for other rows. Seán, 8 Dec, on Claude's calls that all four stand: "go".

- Recorded by hand against today's text, not merged (the branch's other edits were two weeks stale): D-24Nov.18
  (test mode stored until the configurator ends it, guard G1; USB extension to the panel; nothing flashed on the
  rail by protocol), D-24Nov.19 (Ériú's sled two-sided, the stack fits the 321 mm bay; was .15), D-24Nov.20 (at IREC
  the CATS Vega is primary, Burrito the redundant chain; was .16), D-24Nov.21 (Ériú's panel on the av-bay, EuRoC's
  low; was .17). Carried over with two fixes: BOOT0's pad is TP11 since the renumber, and the row's "a laptop at the
  panel powers Burrito's logic" went with D-1Dec.9. The PR's two open rows were overtaken (J102 a lead since
  D-27Nov.3; J6102 gone with D-1Dec.10) and aren't carried.
- Amendment notes on D-21Nov.4, .5, .6, .8, D-2Nov.10 and D-2Nov.16 (replaced); current-system, requirements B-12,
  B-32, B-37, the behaviour map, the rules sweep, 10 Recovery logic and the firmware interface follow.
- Branches retired, from Seán's Mac (this session's proxy refused tag pushes and branch deletes): the five old
  histories tagged `archive/design-2026-10-06-flight-loss-fixes`, `archive/docs-provisional-workhorse-envelope`,
  `archive/docs-reliability-review-execution`, `archive/review-ogma2-2026-11-03` and
  `archive/docs-stale-connectors-and-euroc-24nov`, and `burrito-scripted-final` pushed; every branch but `main`
  deleted; his local branches and both stashes gone.

## 8 December 2026, evening: Burrito's BOM ready for JLC, apart from 15 lines

Seán: "please redo those 3 steps, all are important." Bet before the quote, in the ledger: five assembled, €900, 4/5.

- STEP for the av-bay team: `hardware/burrito/cad/Burrito.step` copied to Seán's Downloads as
  `Burrito-R1.0-2026-12-08.step`. Still current: no footprint or outline has moved since its export (2c3de94).
- LCSC numbers: a fresh jlcparts scrape (8 Dec, 15:06 UTC) matched 124 of the 139 fitted BOM lines; 393 of 411
  fitted parts now carry an LCSC number in the schematic and on the board (`tools/jlc/`). The 15 unmatched lines are
  listed in [jlc-stock.md](hardware/burrito/jlc-stock.md) with their options.
- LEDs: D-8Dec.1.
- The 20 bare test pads and the two Tag-Connect footprints are out of the BOM and the position files; KiCad 9's
  position export now lists 414 parts and no bare pad. Copper unchanged (`conncmp.py`: 0 nets).
- Stock: J102's BM06B-GHS-TBT has 1 at JLC against 5 needed; the MCUs have 43 (H563VIT6) and 12 (H563RIT6).
- Not checked here: the KiCad 10 BOM and position export (Seán's Mac), JLC's part rotations in the position file.
- Seán's order rule (D-8Dec.2): no redesign; JLC places what it stocks; same-footprint, same-function swaps only;
  the rest bought from DigiKey or Mouser and fitted by hand. The swap list goes to Fable:
  [docs/briefs/burrito-bom-swaps-fable.md](docs/briefs/burrito-bom-swaps-fable.md). The BMP580's pin functions
  match the BMP390's pads (datasheet table 28, third-party mirror); its land pattern isn't checked.

## 8 December 2026, late: Fable's swap review applied (D-8Dec.3)

Fable reviewed the swap brief. Its three corrections stood up: JLC's help page says unplaced parts get no stencil
apertures (so the hand-fit pads arrive bare and need paste); the INA228 and the MX66L go on by iron, so neither
function-losing swap is needed; and the TPSM63603 could have been pre-ordered through LCSC, but C5219327 is out of
stock today.

- Checked here: the BMP580 against Bosch's own datasheet (BST-BMP580-DS004-02 rev 1.2, a copy on GitHub whose PDF
  metadata name Bosch Sensortec): figure 25's outline is the BMP390's land, figure 18's pin 1 corner and order match
  `Ogma2:BMP390`, and EasyEDA's C22391138 footprint agrees (0.3 mm square pads at ±0.78 mm, same order). The AISHI
  SVZ's φ8 terminals (AiSHi VZ datasheet, read in the browser pane) sit inside C1403's lands. The ESD2CANFD24-Q1
  and TXU0202-Q1 pin tables match the pads.
- Written in (fields only, `tools/jlc/apply_swaps.py`): six swapped lines, an `Assembly` field on the eleven
  hand-fit parts. JLC places 400 of 411 fitted parts; KiCad 9's position export and `tools/jlc/jlc_files.py`
  produce 128 BOM lines, 400 CPL rows and the hand-fit list with no part lacking an LCSC number.
- STEP re-exported (C1403 now 11.5 mm). The copy in Seán's Downloads is out of date by C1403's height.
- Not done here: the KiCad 10 export of Gerbers, drill and positions (Seán's Mac), JLC's rotation preview, the quote.
- For Anav: the BMP580 is a new driver at 0x46, and with INT unconnected Bosch asks for int_en = 1, int_od = 0.

## 8 December 2026, night: the fab set for JLC

Seán ran the KiCad 10.0.7 export on his Mac. DRC: 0 errors, 0 unconnected, 0 parity; 54 warnings (53 footprints
that differ from their library copies, expected since capture edited them; J102's 0.8 mm pin legend under the 1 mm
silk minimum). The KiCad 10 position file gives the same JLC BOM and CPL as the KiCad 9 test, part for part. The
set JLC gets is committed in `hardware/burrito/output/fab-2026-12-08/`: `Burrito-R1.0-gerbers.zip` (Gerbers, drill,
job file; flat, without an empty bottom-paste layer left from an earlier export), `jlc/` (BOM 128 lines, CPL 400
parts, hand-fit list), the position export and the DRC report.
- Seán, on U1301 (TPSM63603) after Claude suggested JLC Global Sourcing for it alone: "no jlc global sourcing
  please. i can hand fit with hot plate no problem. trust me." U1301 stays hand-fit, as D-8Dec.3 has it; the JLC
  files don't change.

## 9 December 2026: JLC's BOM check, and five more hand-fit lines (D-9Dec.1)

Seán uploaded the fab set to JLC. Its BOM check showed five lines short: both MCUs, the three TPS1H100 pyro switches,
Q101 and one C1403. He chose to buy them from DigiKey or Mouser and fit them himself. They carry the `Assembly` field
now and the JLC files are regenerated: JLC places 393 of 411 parts. Impedance control stays off (D-22Nov.2): both RF
lines are under a tenth of a wavelength. JLC's 0.2 mm via option is the one the board needs (537 vias at 0.2 mm).
Earlier the same day the DigiKey and Mouser check of the first hand-fit list found the TPSM63603, INA228, MX66L2G45,
Gecko connectors and Wio-LR2021 without stock at either, most back between February and May 2027.

## 9 December 2026, evening: the hand-fit order (D-9Dec.2)

JLC quoted €900 for the five boards with 393 parts placed. Seán's cost bet of 8 December (€900 for five fully
assembled) is graded a miss in his ledger: the JLC figure was exact, but the 18 hand-fit parts per board add about
€600 ex VAT (MCUs left out, as the bet set them apart). Mouser and DigiKey were read line by line; no 2 Gbit NOR in the
MX66's footprint could be bought from either. Seán accepted four changes on stock (D-9Dec.2): the 1 Gbit W25Q01JVSFIQ,
the STM32H573VIT6 (pin data compared against the H563, identical), the spread-spectrum TPSM63603SRDHR and the
INA228-Q1. C1403 is the Nichicon again. The earliest dates now: U1301 25 Jan, MCUs 22–25 Feb, CAN connectors 2 Mar,
pyro switches 1 Apr 2027. Still open: whether JLC pastes the unplaced pads (its help page says no), the rotations in
JLC's placement preview, and which sensor showed no pin-1 mark.
- Seán chose to let JLC place U3604 (W25Q01JVSFIQ, C2962013) rather than buy it at Mouser (D-9Dec.3): JLC now places
  394 parts, 17 are fitted by hand. He also turned down JLC Global Sourcing as too slow: it buys from the same
  distributors, which have none of the gating parts before late January.

## 9 December 2026, late: alternates for the short parts (proposal, `hardware/burrito/alternates.md`)

Opus ran the brief in `docs/briefs/burrito-shortfall-alternates-opus.md`, reading JLC's own part search live
(16:40–16:50 UTC) instead of the jlcparts scrape, whose stock was days old (TPS1H100B: 273 in the scrape, 1 at JLC).
JLC stocks a same-footprint alternate for four of the five lines its BOM check showed short: STM32H563VGT6 (2,100) and
STM32H563RGT6 (23), the same die with 1 MB of flash; TPS1H100AQPWPRQ1 (1,766), a drop-in here because DIAG_EN is
grounded and pin 14 is unconnected (Claude's earlier "not a swap" was wrong); CSD18532Q5B (1,858). C1403 stays the
Nichicon by hand. Of D-9Dec.2's four swaps, two would be overturned (the H573 by the H563VGT6, the TPSM63603S by the
in-stock TPSM63603EXTRDHR) and two stand (INA228-Q1, still backordered to 8 Mar; W25Q01JV, whose BOM listing at JLC
fell to 13, with 767 under C5830874). `tools/jlc/pin_check.py` checks each alternate pin by pin; all pass. Nothing is
decided and no CAD field has changed: Seán accepts rows, Anav says whether 1 MB of flash is enough.
- Seán accepted every row the same evening (D-9Dec.4): "i accept all", and on the MCUs' flash, "1mb sholud be fine".
  The fields are written and JLC's files regenerated: JLC places 400 parts in 128 lines, 11 are fitted by hand. He wants
  five boards complete by the end of January; the Gecko CAN connectors (Mouser, 2 Mar) miss that, and he chose to buy
  them rather than ask Harwin for samples. Still his: U7101 (INA228-Q1 in March or the INA237 at JLC now) and C1403
  (the Nichicon by hand or the Lelon at JLC). `check_schematic_full.py` now expects the Rev A MCUs and NOR; the
  netlist, ERC, DRC and `full-checks.json` need re-running in KiCad 10.
- Seán said yes to both of Claude's calls (D-9Dec.5): U7101 is the INA237AIDGSR at JLC, C1403 stays the Nichicon by hand.
  JLC places 401 parts in 129 lines; 10 are fitted by hand. The Gecko CAN connectors were looked for beyond Mouser and
  DigiKey on 9 Dec: none in stock at Farnell (20 weeks), TME, Genalog or JLC; the reel version G125-MS10605M2R exists
  (Harwin) but no stock was found. RS, Arrow, Avnet and Octopart could not be read from here.
- J501 and J502 change to the through-hole Harwin G125-MV10605M2P (D-9Dec.6), Seán's call against D-8Dec.2's
  no-footprint rule: he didn't want SMT pads to carry a locking connector's abuse, and the SMT part had no stock before
  March. Same Gecko-SL screw-lok interface and cable. `tools/pcb/swap_gecko_mv.py` draws `Ogma2:G125-MV10605M2P`
  (Harwin DRG-02638 and C125XX, KiCad's 0.95 mm pads; the two 5 mm stud holes stay), swaps it in and re-routes: CAN±
  coupled to the pins, the REF lines between the pins and the studs, FLIGHT_COMMS_EN (L3) round both pin fields;
  `clip_backsilk.py` cuts the back art off the new pads (the first DRC found 29 overlaps). KiCad 9 DRC with pours
  filled then matches the board before the change; connectivity and the weird-trace count are unchanged; the drill file
  gains exactly twelve 0.55 mm holes. Pours written back with `kicad/fillback.py`. The fab set in
  `output/fab-2026-12-08` is stale until Seán re-exports it in KiCad 10. Not yet checked against a real part: the
  land is inferred from Harwin's text and KiCad's latched MV footprint. The order adds 20 board nuts (G125-4500000B),
  which no list had.
- Correction, same evening: Seán's KiCad 10 export of D-9Dec.6's board reported 499 clearance errors, every one a
  track or via against a GND pour (0.2005 mm against KiCad 10's 0.3 mm pour clearance). The pours written back from
  KiCad 9 (`kicad/fillback.py`) were filled to KiCad 9's reading of the rules; KiCad 9's DRC passed them. That export
  is not for JLC: the pours must be refilled in KiCad 10 (B, save) and the fab set exported again. Also fixed: the
  library copy of `Ogma2:G125-MV10605M2P` kept two short silk lines the board copy had dropped, so KiCad 10 listed two
  more footprint mismatches.
- Seán refilled the pours in KiCad 10 and exported the fab set again: KiCad 10.0.7 DRC, 0 unconnected, no clearance
  errors, the 53 footprint mismatches and one text-height note of 8 Dec. The drill file has the twelve 0.55 mm holes.
  This board, zip and DRC report are the ones for JLC.
- Front silk pin-1 and cathode marks, from Seán's check of JLC's placement preview (9 Dec, evening): U3701's and
  U3604's pin-1 triangles sat under the part ("hidden beneath"), and the diodes' open-bracket cathode marks were not
  clear enough ("i just want silkscreen indicators so no ambiguity ... do it for all the diodes"). The JLC order also
  switched on stencil openings for unpopulated pads, so the hand-fit SMD pads arrive tinned; the through-hole pads
  have no paste layer. `tools/pcb/add_pin1_marks.py` adds a filled mark outside each body: a 0.25–0.3 mm bar beyond
  the cathode pad of D202, D503, D504, D1003, D1004, D4601, D9001, D9201 and D9301; a triangle pointing at pad 1 for
  D201, D4501, D9002 and D9101 (no room for a bar) and at U3701's pin-1 corner. Each keeps 0.2 mm from every pad, off
  other parts' silk and text, and off their courtyards, except D1004 and D4601, whose bars sit in a neighbour's
  courtyard but clear of its body. D501, D502, D1002 and D4401 already had a triangle outside the body and are
  unchanged. U3604 got none: its pin-1 corner is boxed in by R3608 (0.46 mm below pad 1) and C3606 (0.46 mm to its
  right), and the nearest legal spot reads as theirs. D4501 and D4601 are bidirectional, so either way round works.
  Silk only: no copper, pours or placement change; the board copies of these footprints now differ from the library
  (KiCad will list them as footprint mismatches, and updating them from the library would drop the marks). The fab
  set must be exported again in KiCad 10 before the Gerbers go to JLC.
- Seán's KiCad 10 export of the marked board (9 Dec, 19:41): 0 unconnected, 62 footprint mismatches, the old
  text-height note, and three new silk-clearance warnings. D4601's bar sat 0.146 mm from J4601's outline (rule
  0.15 mm); D9201's and D9301's bars touched their own COMMS and POWER labels, because `add_pin1_marks.py` skipped a
  part's own text and kept only 0.05 mm from other silk. Fixed: 0.2 mm from all silk, a part's own text included;
  the COMMS and POWER labels move 0.25 mm away from their LEDs so 0.25 mm bars fit; D4601's bar is re-placed. The
  board is now his KiCad save (same content, KiCad's ordering) plus these changes. That export is superseded: the
  fab set has to be exported again.
- Docs brought up to date for the Rev A order (9 Dec, evening): D-9Dec.7 records the order set-up (stencil openings
  for unpopulated pads, ENIG, DHL DDP, placement confirmation) and the pin-1 marks; current-system.md, the READMEs,
  the architecture index and tour, `01-mcus.md` and `02-power.md` (the Rev A parts), `jlc-stock.md` (the order as set
  up, with how each hand-fit part goes on), `footprint-audit.md` and the tools README follow. The branch
  `burrito-island-pack` no longer holds anything `main` lacks; the docs now say `main`. A KiCad 9 DRC of a converted
  copy (`tools/pcb/kicad/conv9.py`) finds no silk issues on the board at 637cbfb and finds exactly the three
  warnings on e592962, so it stands in for KiCad 10's silk checks. `output/fab-2026-12-08` still holds the export
  from before the marks until Seán exports again.
- The back silk's "THIS BOARD" table named the design parts, not the ones the Rev A boards carry: it now reads FLIGHT
  STM32H563VGT6, COMMS STM32H563RGT6, BARO BMP580, LOG W25Q01JV 1 Gbit NOR and MONITOR INA237 (found in the new back
  render, fixed on Seán's go, 9 Dec). The five `gr_text` items on the board change, each the same length or shorter, and
  `tools/pcb/kicad/art60.py`'s table follows so a re-run prints the same. KiCad 9 DRC on a converted copy: no silk
  findings. The README renders were made again (the copper view cropped to the board, as the renders are) with
  full-resolution copies linked from each image. The fab set needs one more KiCad 10 export for the new back silk.
- Seán's re-export after the back-table fix (5a45ce0): KiCad 10.0.7 DRC, 62 footprint mismatches and the text-height
  note, 0 unconnected; this zip is the one for the fresh JLC order (the 9 Dec cart was cancelled to wait for the
  review). Four agents now review Burrito in parallel before the order, one per lens of
  [the adversarial review prompts](docs/briefs/burrito-adversarial-review.md): power and protection; processors,
  clocks, resets and buses; pyro and arming safety; manufacture and assembly. Each S1 or S2 finding goes to a second
  model to confirm before anything changes.
- The four review agents are each Opus 5.5 on extra (Seán, 9 Dec).

## 9 December 2026, night: the Rev A review reports, and the second check

- The four lens reports and lens D's pin-1 checklist are in
  [docs/reviews/2026-12-09-burrito-revA](docs/reviews/2026-12-09-burrito-revA/README.md), unedited, at Seán's
  request: model output, an exception to AGENTS.md's rule. No lens found an S1. Lens A found one S2 and nine S3s,
  B one and seven, C one and six, D three and five.
- Second check of the six S2s, in Seán's working session (Claude Opus 5.5, not one of the four), on a KiCad 9 copy of
  the board:
  - A1, the 0.3 mm inner-layer feed from U101 to the shunt: confirmed as drawn. Its only load is the buck, and the
    4 V loads are all limited, so about 1.8 A at most flows in an overload: S3. Widening it in place clashes with
    In2.Cu neighbours at 0.6, 0.8 and 1.0 mm, so a fix is a hand re-route.
  - B-1, the TPS3430 can't be disabled: confirmed against TI SBVS366. U2302 is hand-fit, so it goes on once the
    heartbeat firmware runs; TP9 at 20–80 Hz for SWD after that; Rev B gets a SET0 jumper.
  - C1, FLIGHT_3V3 0.60 mm from each OUTPUTn_HIGH at the 3.9 kΩ test resistors: confirmed. A meter check on every
    board before first power and a firmware pre-arm rule; no layout change proposed.
  - D1, every pour 0.20 mm from the edge against standing rule 4's 0.3 mm: confirmed. At 0.3 and 0.4 mm the KiCad 9
    refill pulls the pours back to exactly that with no new DRC item and nothing unconnected.
  - D2, the CPL's rotations are KiCad's: confirmed. The checklist matches the board (60 of 64 rows to the footprint
    origin, the four connectors to their pad centre; every diode's pad 1 is its cathode).
  - D3, a hot plate for U1301 reheats three wave-only Molex headers: accepted without re-reading Molex; `jlc-stock.md`
    now says hot air.
- Text fixed from the S3s: `02-power.md` (R1701/R1801 32 kΩ, 3.360 V; NOR and CAN ride a short dip),
  `firmware-interface.md` (one falling edge per heartbeat; comms PC5, PB1, PC2 no-connect and PC1 undriven; DIAG_EN on
  GND; MS5607 at 0x77). The bench, firmware and Rev B items are listed in the review's README.
- The README renders link to full-resolution copies, about 64 px/mm (d50fe0a).

## 10 December 2026: the review's changes go into Rev A (D-10Dec.1)

- Fable read the four reports and the second check and proposed more than Opus had: three re-routes (the pyro test
  resistors, the power feeds' single vias, SET0) and four value changes. Opus checked each against TI's datasheets and
  the board and wrote [the brief](docs/briefs/burrito-revA-changes.md); Fable agreed with Opus's three refinements
  (SET0 to J2301 pin 6 instead of a test pad, 0.6 mm for the shunt feed, R502's reason). Seán approved the lot.
- `tools/pcb/bridge_scan.py` (new) lists pad pairs one solder bridge could join to harm. On the board before the
  re-route: 5 broken (C1 three times, C2, and C6605 against C6603, which no lens had flagged), 4 accepted with an arrival
  check.
- Applied on 10 Dec, to the schematic and board: R1401 30 kΩ 0.1%, R1406 0 Ω, R502 113 kΩ, C1402 10 nF
  (`tools/jlc/apply_swaps.py`); copper-to-edge 0.4 mm in `Burrito.kicad_pro`; no F.Paste on R6310, R6410, R6510.
  KiCad 9 copy refilled: no new DRC item, 0 unconnected. The three link footprints now differ from the library, so
  KiCad 10 may count up to three more `lib_footprint_mismatch`; don't update them from the library.
- Next, Seán in KiCad 10: pull first, then SET0 in the schematic, update the PCB, the copper by hand, refill, DRC,
  bridge scan, push. Then Opus checks the pushed board and regenerates the BOM and CPL.

## 10 December 2026: the review's copper changes, done while Seán was away

- Seán said go and that he wouldn't pull for a while, so Opus made the D-10Dec.1 copper and SET0 changes itself, as
  text edits to the KiCad 10 board (`tools/pcb/revA_reroute.py`, with `k10edit.py` and `route_one.py`), one subcircuit
  at a time, each checked on a KiCad 9 copy (refill, DRC, `bridge_scan.py`) and looked at in a plot.
- C1 as planned (R69n2 turned; OUT up a 0.18 mm track beside the TPS1H100's pad; TEST_MID round R69n1 on F.Cu, or
  through In3 on channel 2). C2 by moving R8007 0.3 mm, not turning it. C6605 0.25 mm east, with J6601's label.
- The shunt feed is 0.6 mm on In2, the most that fits; no second via fits at its ends. Q101 to U101: the weak point was
  U101's input sitting on its own F.Cu island, split from Q101's drain by BAT_BLOCK_GATE's branch to Q102; that branch
  now runs on In2 and the pours join. Seven second vias on the other feeds.
- SET0: schematic (U2302's readable symbol gives pin 3 its own place; R2312 10 kΩ; labels to J2301 pin 6) and board
  (R2312 left of U2302, In3 to J2301 pin 6; TP8's label moved).
- KiCad 9 copy, refilled: DRC no new item, 0 unconnected; bridge scan 0 broken, 4 accepted. JLC places 402 parts in
  129 lines; BOM and CPL regenerated. The stored pours are stale until Seán refills in KiCad 10.

## 10 December 2026: Rev A closed out in KiCad 10

- Seán pulled 239b4a9 and, in KiCad 10.0.7: refilled, DRC, bridge scan in the scripting console (`0 broken, 4
  accepted`), saved, exported the fab set, pushed 27c7540. Update PCB from Schematic changed nothing (no schematic in
  the commit).
- KiCad 10 DRC: 0 errors, 0 unconnected; 65 `lib_footprint_mismatch` warnings (62 before, plus R6310, R6410 and R6510,
  whose paste-less pads differ from the library on purpose) and the one silk text-height warning (the 0.8 mm pin legend "3v3 SCL SDA GND IO2 IO1" at 156.95, 125.73), as
  before.
- Opus checked the push: KiCad 9 copy refilled, DRC 0 and 0 unconnected, bridge scan 0 broken and 4 accepted. In the
  gerbers every copper layer's nearest feature is 0.400 mm from the board edge; F.Paste has nothing on the three links
  and paste on R8007 and R2312 as a control. KiCad's save only reformatted three footprints' coordinates, so the BOM
  and CPL from 10 Dec stand (402 placed, 129 lines).
- README renders redone from the pushed board (front, back, copper plot). 1541 pads, 1088 vias, 362 nets.
- Next: the JLC order (pad 1 against `pin1-check.csv`), the hand-fit orders, the flight debug cable.

## 10 December 2026: probe points left as they are; Churro at 60 mm

- Anav asked for logic-analyser headers. Of Burrito's 47 bus lines, 36 have no probe point; 29 of those have an 0402
  resistor pad for a tacked wire, 7 only IC pins. Seán skipped the guess and agreed with Opus's call: no new pads or
  header for Rev A; firmware logs on TP4 (PA9, USART1 TX); a bench board gets wires on the series resistors (D-10Dec.3).
- Churro stays the power board, worked at 60 mm wide with its length from placement (D-10Dec.2), as Seán told Alex
  Thompson on 8 Dec. Burrito's STEP is not re-exported for now (Seán, 10 Dec).
- README: the Rev A list reads "as designed (10 December 2026)", since the order was cancelled (b319a23).

## 10 December 2026: the Rev A order waits for Churro

- Jay wants one combined order to cut shipping and import tax and customs cost, so Burrito waits for Churro and goes
  to JLC with it (D-10Dec.4). The liquid test stand's PCBs join only if their files are ready within one to two weeks
  of Burrito and Churro; otherwise the flight boards go without them, since the flight computer is the critical path.
- Seán's calls: Churro ready to order on 20 Dec (4/5); five Burritos complete by about 15 Jan (3/5); the test stand
  not ready for a PCB order before 20 Jan at least (2/5), so he will monitor it closely; Anav ready to order next
  week, 1/5. The target moves from the end of January to mid-January.
- Pre-order protocol (D-10Dec.5, standing rule): one JLC basket for every board in an order; Seán and Claude pick
  same-footprint, same-function drop-ins against JLC stock; each board's owner approves them; then the order goes.
  Seán expects Anav's boards to need drop-ins (4/5).

## 14 December 2026: hardware/foinse2 renamed to hardware/churro

- D-1Dec.12's rename, on Seán's go-ahead (14 Dec): `hardware/foinse2` is now `hardware/churro`, and its project files
  are `Churro.kicad_pro`, `.kicad_pcb` and `.kicad_sch`. The sheets' `(project "Foinse2"` instances and the project's
  filename follow; the renamed project exports the same 113 references, none unannotated (KiCad 9 netlist, before
  and after). Paths changed in 12 docs and scripts and in the moved files' own text. project-log.md and decisions.md
  keep their old paths as history; the 8 September board's silk and the output file names are unchanged.

## 14 December 2026: Churro in the new av-bay

- The av-bay changed on 13 Dec (RADAX lugs): Burrito and the CATS Vega face outwards, Churro and Salsa slide into
  rails in one printed structure. Seán chose 4 mm of bare PCB along both short edges (he had said 5 on the call and
  3 to Rose), connectors horizontal on the long edges (D-14Dec.1). Churro has no mounting holes; the structure
  retains it (D-14Dec.3).
- Churro keeps U1001 and is captured with the 22 Nov working values where inputs are missing; Rev A's scope stays
  open (D-14Dec.2). The actuator power stays one shared 6S behind two LM5069 limits, after the four options were
  laid out (D-14Dec.4).
- Burrito's envelope STEP (outline, holes, ten connectors, Gecko studs) is in `hardware/burrito/cad/` for Rose,
  Alex and Jay (c2ad3b3).
- Churro's length: Seán's call 80 mm (2/5); Opus's estimate about 125 mm (110–145, 2/5), from the 8 September
  draft's courtyards less the Samtec plus about 2,700 mm² decided since, at Burrito's density. Placement settles it.

## 14 December 2026: Churro after the Elon pass, every pack 2S

- Seán asked to step back and run Elon's algorithm on the whole of Churro. Questioning each requirement's owner:
  the 6S came from solenoid actuation, now servos; on-board charging comes from LV-0310 with Jay's no-hatch, so it
  stays; PROP stays on Churro; the Vega's pack is charged too (EuRoC SRD v1.1 Appendix C: "if even a single battery
  is left out"). Fable then took out the umbilical's rail pair and the AV ideal diodes, since a charger now holds
  each pack, and U1001 became a fuse. Recorded as D-14Dec.5 to D-14Dec.8.
- Churro is now three identical 2S charge channels plus PROP and ACT. The 6S, its ideal diodes, both LM5069s, the
  BQ25185 and its buck, and U1001 go.
- [actuator-2s.py](docs/calculations/actuator-2s.py): ACT at 2S holds with 2S2P; PROP to Fajita holds only with
  2S2P, 12 AWG and staggered starts, so PROP at 2S is provisional. Seán called 20 A total stall (2/5); the model
  says about 43 A with staggered starts, 67 A together.
- The [14 Dec pass](docs/briefs/churro-2s-pass.md) has the mode table and the single-fault analysis: no single fault
  takes both recovery chains if each pack has its own charger, each charger blocks reverse current, each lead is
  fused at its pack and the bus input has over-voltage protection. Size: about 85 mm long with boost chargers,
  115 mm with BQ25756 (MODEL, 2/5), against Seán's 80 mm call.

## 14 December 2026: Churro's charger and charge bus (D-14Dec.9)

- Data sheets read (TI: BQ25887, BQ25886, TPS25985, TPS25990, TPS25984, TPS24770). Seán said "Oui" to three
  BQ25887s on a 5 V bus, then asked for what that left open to be resolved and recorded.
- Decided, D-14Dec.9: a 5 V charge bus and one standalone BQ25886 per 2S pack, set by resistors, load and pack on
  BAT. It replaces the BQ25887 Seán had approved (I²C part, mid-point wire for its balancing, 97 at LCSC against
  4,608), so his word on the swap is the open item. D-22Nov.5's BQ25756 and 24 V pair are replaced.
- The chargers hold full packs for the 6 h on the rail; they do not balance.
- PROP and ACT protection stays open until the servo list: no stocked eFuse works at 2S without programming. The
  shared actuator pack couples the branches through its own 15 mΩ: about 0.45 V off PROP for a 30 A stall on ACT
  (MODEL). Candidates and the proposed requirement are in the [14 Dec pass](docs/briefs/churro-2s-pass.md), section 6.
- Seán's call on the umbilical: about 2 m (2/5).

## 14 December 2026: PROP and ACT leave Churro (D-14Dec.10)

- Seán confirmed the BQ25886 ("Oui") and said nothing on Churro has to switch PROP off ("Non."), then "oui" to
  recording the consequence: PROP and ACT leave the actuator pack through their own fuses in the harness; Churro
  keeps a small fused lead to that pack for its charger. Churro is three charge channels and their measurement.
- Lost: Churro no longer measures the branch currents, since they no longer flow through it. Fajita and Salsa can
  report their own over CAN, or a sensor can sit on the harness.
- Seán's call on Churro's length now: 60 mm (2/5).

## 14 December 2026: second Elon pass, status LEDs, the servo (D-14Dec.11 to D-14Dec.13)

- A second pass proposed charging-only Churro with no link to Burrito; Seán kept the AV path, the monitoring and
  J102, and took a fuse and TVS in place of the active input cut-off (D-14Dec.11).
- Three status LEDs on the TCA9535, the one write Burrito makes on Churro; IR-7 amended. Checked: J102 is I2C4,
  apart from the flight sensors, but shared with U7101 (D-14Dec.12).
- The servo: DFRobot SER0064 for fins and valves; branch fuses 20 A and 25 A. Rerun of actuator-2s.py: PROP at 2S
  holds. Seán's 20 A call settled near; the model's 43 A was about twice too high (D-14Dec.13).
- The [capture spec](docs/briefs/churro-capture-spec.md) and its [diagram](docs/briefs/churro-capture-diagram.mmd)
  added as the draft the KiCad sheets follow. Antennas proposed there (Molex 211140-0100, Taoglas FXP611), not decided.

## 14 December 2026: current-system brought in line with D-14Dec.5 to D-14Dec.13

- Seán said yes to fixing `current-system.md` where it still described the
  pre-2S Churro. Salsa's power, in the summary and in the actuator bullet, now
  comes from the actuator pack's ACT feed, fused at the pack, not through Churro
  (D-14Dec.10).
- In the parts table, the Churro current row now has three INA237s, one per pack,
  with addresses set at capture (D-14Dec.11). The rail-power row has become
  Churro's 5 V input and its three chargers (D-14Dec.9, D-14Dec.11).
- In the interfaces, J6101 no longer names Churro's J701, and the umbilical
  carries the charge pair only (D-14Dec.7).
- The "servo supply OK" health state Seán asked to record was already in
  D-14Dec.12, so it has no new row.

## 14 December 2026: Churro's layout plan, Fable's review (D-14Dec.14, D-14Dec.15)

- Seán asked where Burrito's learning was and whether the skill existed. It was in standing-rules.md, never folded
  into a skill; the first Churro placement had been made without it and was withdrawn. Two skills now exist on his
  account, pcb-layout (his method) and hipr-board (HiPR's rules), from standing-rules.md as of today.
- docs/briefs/churro-layout-plan.md: TI's layout sections read and cited, the hard copper, one row per passive, the
  floor plan. Fable reviewed it; Seán approved all four corrections: the SYS capacitors' rule measures the loop, J601
  and J604 side by side, F601 removed (D-14Dec.14), no distance rule on the pull-ups. Approved as a standing rule:
  a power passive's rule names the pins of both its pads (D-14Dec.15).

## 14 December 2026: Churro's first charger block, second pass (D-14Dec.16, D-14Dec.17)

- Seán supplied TI's BQ25886 data sheet (not committed). Figure 20 confirms the inductor runs from PMID to SW and
  marks the second PMID capacitor (30 µF) optional. Figure 35, TI's layout example, stacks the PMID capacitors above
  the chip, puts the inductor above the SW corner and the SYS capacitors along the SW and SYS side: the placement
  below has the same shape.
- Approved by Seán: D-14Dec.16 (no part names on the silkscreen by default; the block placer hides them),
  D-14Dec.17 (45° for a part whose row names both its pads), Ln01 at 2.0 mm, Cn08's BTST pad at 1.5 mm and its SW
  pad at 2.5 mm.
- The placer took its order from the rows, which put the second SYS capacitor before the first PMID capacitor and
  the inductor, against D-24Nov.4 rule 5. With 45° in the old order: 6 misses in 20 distances. Rows reordered by
  consequence: 4 misses, planted miss caught.
- Probe of the C104 miss (rule 3, tool first): the courtyards touch, and its ground pad reads 1.50005 mm against
  1.5 mm. The check draws each pad as a polygon up to 0.01 mm inside its outline, so 52 nm is below what it can
  resolve.
- Open, Seán's call: a 0.02 mm allowance in the shared check; Cn03 (the optional second PMID capacitor) at 3.0 mm;
  Cn05's ground pad at 4.0 mm; Ln01 back to 1.5 mm, which it now meets at 1.1 mm. Tried together in a scratch copy:
  0 misses in 20 distances, planted miss caught.
- Seán approved all four ("J'approve merci"). The shared check now allows 0.02 mm on a pad-to-pad gap (GAP_TOL in
  tools/layout/engine/metrics.py); misses print to 0.01 mm. A part whose rows together name both its pads counts
  for D-14Dec.17, so the bootstrap capacitor, now on two rows, may turn 45°, and did. Block 1 rerun: 0 misses in
  20 distances, planted miss caught. Burrito's planted-miss test (tools/layout/near_check_test.py) couldn't run here:
  its board is saved by a newer KiCad than the cloud's 9.0.8.

## 14 December 2026: Churro's channel strips; the chargers' capacitors against TI's minimum

- `hardware/churro/layout/place_strip.py` places a channel strip: the pack connector's mating face on the board
  edge, the shunt where the floor plan puts it (R501 across under J601 and J604, side by side, D-14Dec.14; R502 and
  R503 upright under their connector's right-hand column), then the INA237 and its capacitor searched inside the
  connectors' width; among passing spots the shallowest strip wins. Strip 1 is 19.3 × 20.7 mm, strips 2 and 3
  11.2 × 17.6 mm and identical. Each: 0 misses in 3 distances, planted miss caught.
- Seán skipped his call on the 22 µF's derating and asked for another route when the manufacturers' files were
  blocked. Murata's SimSurfing exports, found copied in two public GitHub repositories (CDFER/Ceramic-Capacitor-
  Derating, grkidwell/pdis_2or3lvl_bb), agree: GRM21BR61E226ME44 (22 µF 25 V X5R 0805) keeps 5.7 µF at 8.4 V,
  GRM21BR61E106KA73 (10 µF 25 V 0805) 2.5 µF. TI's pin table asks for 2 × 22 µF on SYS and 10 µF on BAT after
  derating (44 µF minimum on SYS up to 2.2 A, 9.2.2.3); the capture gives 11.4 µF and 2.5 µF. PMID at 5 V gets
  about 20 µF against TI's 10 µF minimum. Proposed to Seán: five 1206 22 µF 25 V X6S on SYS (GRM31CC81E226ME11,
  9.8 µF each at 8.4 V) and two 1206 10 µF 50 V X7T on BAT (GRM31CD71H106KE11, 8.4 µF each; a 1206 50 V X5R keeps
  4.8 µF); JLC stock not checked; open.
- Antennas for Rose: Seán wants them to end in SMA and likes patch antennas. The flexible patches are sold with
  U.FL; proposed: keep them with a short U.FL-to-SMA plug lead each; open.

## 15 December 2026: the CATS Vega's input range

- From Seán's other chat, which read the CATS manual: the Vega's battery port takes 7–24 V (§5.1.1; §5.4: 2–5 cell
  LiPo or Li-ion, reverse-polarity protected, about 100 mA). Its 2S1P P45B pack stays: 8.4 V full, 7.0 V floor, so it
  flies fully charged. A 1S cell, as D-21Nov.2 and D-22Nov.5 once said, could
  not run it. Capture spec section 6 and current-system updated; D-21Nov.2 annotated.

## 15 December 2026: Churro's charger block, by hand template (D-14Dec.18, D-14Dec.19)

- Seven 1206s a channel (five on SYS, two on BAT) failed the block placer: 9 to 14 misses in 28 distances over four
  part orders, with the search widened, bulk capacitors chained to their first one, and later parts' pins kept free.
  The cause was geometry, not the tool: a 1206 between SYS and GND covers the whole SW side of the BQ25886, so the
  inductor (1.57 mm against 1.5) or the bootstrap capacitor (over 3 mm against 2.5) misses. And a file of capacitors
  paired by both pads can only be a straight line, which Fable's "two rows" had missed.
- Seán, 15 Dec, to Fable's review: an 0805 22 µF at the SYS pins and at the BAT pins, the 1206s behind (four on SYS,
  one on BAT: 44.9 µF and 15.5 µF at 8.4 V), measured by their SYS or BAT pad only, each ground pad with its own
  plane via. LoRa antenna: the C&T RF blade (D-14Dec.18).
- `hardware/churro/layout/template_block.py` places each charger block from a hand template in `spec.py`
  (`CHARGER_TEMPLATE`, after TI's figure 35) and checks it. All three channels: 0 misses in 26 distances, planted
  miss caught; the block is 16.4 × 14.6 mm.
- `place_block.py` keeps what was added on the way (rows chained to a block part, a part order to try, later parts'
  pins kept free, a 10 mm search); the monitor and input blocks still use it.
- Lesson Fable drew: compute each power capacitor's real capacitance at its working voltage at capture, before any
  distance rule.

## 15 December 2026: Churro's first full placement, 60 × 46 mm

- Floor plan as Seán approved: three channel columns along the top long edge (AV, actuator, CATS), each strip at the
  edge and its charger block below, turned 90° so the BAT side faces the shunt; J401 and J605 on the bottom long
  edge, the rest placed greedily in the free board. `spec.py` records the strips (`STRIP_TEMPLATE`, from
  place_strip.py) and the floor (`FLOOR`, `BLOCK_TURN`); `layout/place_board.py` places and checks the whole board.
- Seán's call before placement: "60x40-50mm conf 3". Result: 60 × 46 mm, all 100 parts, 0 misses in 101 distances
  over 86 rows, planted miss caught; J401's Micro-Fit (13.4 mm deep) under the CATS column sets the length; 45 mm has
  no room for it. Unrouted.
- Row fixed: D401 (the TVS) sits on VBUS_5V after F401, so its row to J401 measured nothing; it now measures to
  F401's output pad, 5 mm, same intent.
- Not yet blocked: the TCA9535, its pull-ups, the LED drivers and the LEDs were placed one by one and are scattered;
  the LEDs aren't grouped or at an edge.
- The bottom band blocked as Seán approved ("1. Défaut", "2. Oui"): the three LEDs in a row on the bottom edge right of
  J605; the TCA9535 by J605 (new row: within 6 mm of J605's I²C pins); J401, F401, D401, C401 and the TCA9535 by hand
  (`BAND_TEMPLATE`), the rest greedy. The greedy placer had kept giving the TCA9535's place to the input
  capacitor. With them in place the board grows to 60 × 47 mm: 0 misses in 103 distances over 87 rows, planted miss
  caught.
- KiCad's DRC counts courtyards that touch as overlapping, which the layout check didn't: the placer now keeps
  greedy parts 0.02 mm apart and pulls any touching pair 0.01 mm apart at the end. Churro.kicad_pro still had the
  8 September rules (0.3 mm minimum drill, so the BQ25886's 0.2 mm thermal vias failed); it now takes Burrito's JLC
  rules (D-23Nov.17: 0.15 mm drill, 0.25 mm via, 0.4 mm copper to edge). J605 sits 0.6 mm in from the edge so its
  mounting pads keep that 0.4 mm. DRC: no errors but the 264 unconnected items of an unrouted board; silkscreen
  warnings left for the silk pass.
- `hardware/churro/Churro.kicad_pcb` is now this placement, written by `layout/place_board.py`; the 8 September
  draft board moved to `history/2026-09-08-draft-board/` (Seán, "3. Oui"). Unrouted.
- Still loose: two of the three LED drivers (Q502, Q503) aren't beside their LEDs (no row holds them); the LED
  labels aren't on the silkscreen yet.

## 15 December 2026: Churro's LED block (60 × 48 mm)

- Seán, "1. Défaut", "2. Oui": the LEDs' colours on the silkscreen beside them ("G", "W", "A", 1 mm, `LED_LABELS`),
  and each LED driver beside its LED (new rows: the drain within 3 mm of the cathode).
- The greedy placer couldn't keep the drivers there (12–15 mm misses), so `place_board.py` now builds an LED block
  right of J605: one column per LED, the LED at the edge with its cathode up and its 2N7002 right above it, drain
  down. J605 and the TCA9535 moved 2 mm left to make room; the input chain went back to the greedy placer.
- 60 × 48 mm (47 mm leaves the input capacitor 15.9 mm from the TVS against 10): 0 misses in 106 distances over
  90 rows, planted miss caught; DRC no errors but the unrouted nets; the labels clear the silkscreen.

## 15 December 2026: Churro routing, stage 1: the hard copper

- Seán, "2. Oui": routing band by band as on Burrito, the hard copper first (layout plan section 2), then each
  subcircuit; Seán does the final pass. `layout/hard_copper.py` draws `spec.py`'s new copper section on the placed
  board and fills it with KiCad's filler; no part moved.
- Rules: Churro's Default net class takes Burrito's (0.15 mm track, 0.1 mm clearance, 0.45/0.2 mm via) and a new
  `Churro.kicad_dru` carries Burrito's JLC minimums (D-23Nov.17) and keeps L2 free of tracks. JLC's 4-layer boards
  are 1 oz outside and 0.5 oz inside by default (JLC copper-weight page), so the current stays on L1 and L4.
- Drawn: L2 one GND plane; no copper in the rail bands (rule areas); per charger block, identical three times, the
  SYS, PMID, SW and BAT pours in TI's order with the ground joins at the thermal pad and two vias in each capacitor's
  ground pad; the AV pours both ways from R501; 0.4 mm charge legs for ACT and CATS; the 5 V input pour, F401's
  output pour with six vias to an L4 bus (1.5 mm to C401 and charger 2, 1.0 mm on to charger 1).
- Three places where the charger template leaves no room on L1, each drawn and flagged: PMID reaches the inductor
  through 0.34 mm between the two PMID capacitors' ground pads, so an L3 patch with six vias runs beside it; pin 23
  (VBUS) is boxed in by Cn02 and pin 24, so it leaves through a 0.35/0.2 mm via and meets its 1 µF on L4; BAT reaches
  Cn06 through a 0.35 mm slot between Cn04 and Cn08.
- Found: pcbnew keeps the first project it loads for the whole process, so the first fill used the placed board's
  old 0.2 mm clearance and cut BAT off its pins. The fill now runs in a fresh process under the project's rules.
- Checks: KiCad DRC no errors, 145 unconnected items (264 before), all of them subcircuit work; ERC 0. Burrito's
  weird.py, junctions.py, wtrace/tees.py and dupvia.py read a copy with named nets (`layout/netnames.py`): 0 hits
  over 56 segments and 97 vias, each shown catching a planted miss first.

## 15 December 2026: Churro test points and connector silkscreen

- Seán agreed with Fable's read of the stage-1 decisions ("1-5 : je suis d'accord"): the three tight spots, Cn04's
  ground through L2 and the solid THT joins stay; the next routing stage takes charger block 1's subcircuits alone
  first, then copies them to blocks 2 and 3, then the Kelvin lines, I²C and LEDs.
- Seán, "1. oui": eight test points, 1.0 mm pads on L4 (`TestPoint_Pad_D1.0mm`, already in the board library, out
  of the BOM and placement files). In the schematic: SYS on the charger sheet (TP101, TP201, TP301), VBUS_5V on the
  input sheet (TP401), EXT_3V3, SCL, SDA and GND on the connector sheet (TP601 to TP604). ERC 0. Each SYS point sits
  under its block's SYS pour with a via in its pad; TP401 on the L4 bus; TP601 to TP604 under J605 in its pin order,
  3.5 mm apart; each is named on the bottom silkscreen. The I²C three join in the I²C stage.
- Seán, "2. oui": each connector's name on the top silkscreen, 1 mm (AV, ACT, CATS, AV OUT, 5V IN, I2C), a filled
  triangle at each pin 1, and "CHURRO R1.0" in Burrito's form. No part moved: 0 misses in 106 distances, planted miss
  caught.
- Checks: KiCad DRC with the board's libraries and schematic parity: no errors; 148 unconnected (the three I²C
  points add three); the 15 silkscreen-to-edge warnings (the Micro-Fit bodies' own outlines at the edge) and 3
  overlaps between charger resistors are unchanged, for the silkscreen pass. Parity flags only U504's unused
  ALERT/RDY pin, whose net name KiCad writes two ways. Burrito's copper checks: 0 hits over 56 segments and 101 vias.

## 15 December 2026: Churro routing, stage 2: charger block 1's subcircuits

- Seán, "1. allez !": block 1 alone, then a stop before copying to blocks 2 and 3; the silkscreen pass at the end
  ("2. a la fin"). `spec.CHARGER_SUB`, in the block frame, drawn by `hard_copper.py` on `spec.SUB_BLOCKS` (now 1).
- On L1: BTST (pin 12 out and up to C108), REGN (pin 11 to C107, C107 to R104 under C107's body), ILIM (pin 8 to
  R101), TS (pin 7 to its via, on under R101's and R104's bodies to R104, down to R105), VSET (pin 6 to R103), DPDM
  (pin 24 round the corner to pin 1). Two pins boxed in go through L3: C108's SW pad to a via in the SW pour beside
  pin 18, and ICHGSET from a via beside pin 10 up into R102's pad. STAT, PG and TS end at their own via, where the
  routes between blocks start. Every 0402 ground pad and C107's has its own via.
- Checks: DRC no errors; 133 unconnected (148 before), none inside block 1 but STAT, PG and TS on to the TCA9535,
  the pack NTC and the ADS1115; 3 "via dangling" warnings are those three vias. Burrito's weird.py first found six
  0.21 mm corners (under its 0.25 mm least jog); corners now have 0.2 mm legs, and weird.py, junctions.py, tees.py
  and dupvia.py give 0 over 84 segments and 113 vias. A hole beside C107 sat 0.175 mm from its pad against JLC's
  0.19 mm; the three fan-out vias now line up at x 15.36.
- Schematic parity now clean: the placer writes an unused pin's net name with KiCad's {slash}, as the schematic does
  (U504's ALERT/RDY).

## 15 December 2026: DPDM shortened; the subcircuits on all three blocks; Claude routes between blocks

- Seán: "DPDM fil est trop long, tu as un solution?" Round the chip's corner, D+ (pin 1) to D− (pin 24) took 3.5 mm,
  the shortest path that leaves both pins straight. Now one 45° diagonal across the corner, 1.3 mm, clear of the
  thermal pad by 0.58 mm; it meets the two corner pins at 45°, an exception to "enters a pad straight" for Seán to
  approve.
- Seán, "1. Oui": block 1's subcircuits copied to blocks 2 and 3 (`spec.SUB_BLOCKS`): DRC no errors, nothing in
  either block in the way. "3. Droit": VSET stays the straight line into R n03's pad edge.
- Seán, "2. Toi. Je ne route pas entre les blocs." Recorded as D-15Dec.1 (standing-rules.md, decisions.md); it
  supersedes D-4Dec.7's "nothing global" in part. The routes between blocks are Claude's, one at a time.
- Checks: DRC with libraries and parity: no errors, parity clean; 103 unconnected (133 before); the 9 "via
  dangling" warnings are the STAT, PG and TS vias of the three blocks, waiting for their routes. Burrito's weird.py,
  junctions.py, tees.py and dupvia.py: 0 over 122 segments and 137 vias.
- Seán, "1. Oui": the DPDM diagonal's exception to "enters a pad straight" approved; "2. Cet ordre": the routes
  between blocks go STAT, PG and TS first, then the Kelvin lines, EXT_3V3 and I²C, the LEDs, the VBUS divider and
  the last ground vias, with a stop after each.

## 15 December 2026: Churro routing, stage 3 (a), STAT and PG to the TCA9535

- The six STAT and PG pull-ups (R506–R511, no distance row) had been placed by the greedy pass, scattered round the
  TCA9535; routed as they stood, the charger signals crossed. They now sit level with their pins (pins 4–9), signal
  pad towards the pin, in two staggered columns (`spec.PULLUP_TEMPLATE`), moved after the greedy pass so no other
  part's place changed; 0 misses in 106 distances. The board's name drops to 1 mm to clear them.
- On L1 each pull-up's signal pad runs straight to its pin. On L3 (`spec.BETWEEN_COPPER`) each charger's STAT and PG
  come in to a via in that pad: the AV pair round each other east of the pull-ups, the ACT and CATS pairs down and
  west under the TCA9535 in pin order, so nothing crosses. Both PG routes leave west of their block's via column,
  between the thermal vias and C401's ground vias, so each TS via can leave east next.
- Checks: DRC no errors, parity clean; 91 unconnected (103 before); the 3 "via dangling" warnings are the TS vias,
  next. Burrito's weird.py, junctions.py, tees.py and dupvia.py: 0 over 159 segments and 143 vias.
- Seán, "1. Oui": the pull-ups stay level with their TCA9535 pins; "1. Défaut … Faire ton mieux !": TS next, as
  planned.

## 15 December 2026: Churro routing, stage 3 (a), TS to the connectors and the ADS1115

- Each pack NTC's line now joins its connector's pin 3, its charger's TS via and its ADS1115 input
  (`spec.TS_COPPER`). The long runs are on L4, the far layer, and stay off the chargers' switching areas: TS_AV down
  the gap west of charger 2 to block 1's via, TS_ACT down the gap east of charger 2, TS_CATS down the right of
  charger 3. Taps are at a pad or a via: TS_AV at its via beside U504 pin 4, TS_ACT and TS_CATS at their connector
  pins.
- U504 has TS_ACT (pin 5) and TS_CATS (pin 6) on opposite sides and both go east, so one had to cross the other:
  TS_ACT's tap crosses on L3 above U504, and TS_CATS leaves pin 6 under the chip's body and runs on L4 between
  J602's two pin rows, north of TS_ACT's pin. Nothing runs in the 0.7 mm gap between U504's and U502's pins, which the
  I²C of stage (c) needs.
- Checks: DRC no errors, parity clean, no dangling vias; 85 unconnected (91 before). Burrito's weird.py,
  junctions.py, tees.py and dupvia.py: 0 over 187 segments and 146 vias. Distance rows: 0 misses in 106.
- Seán, "1. Oui": TS between blocks on L4; "2. Oui": TS_ACT across on L3 above U504 and TS_CATS out under its body
  and between J602's pin rows; "3 continue": stage (b), the INA237 Kelvin lines, next.

## 15 December 2026: Churro routing, stage 3 (b), the INA237 Kelvin lines

- Each INA237's IN+ and IN- now run from its shunt on L1, 0.15 mm (`spec.KELVIN_COPPER`). AV: R501 lies across
  the strip above U501; each line leaves its pad's inner edge at the middle and the pair turns down under the
  shunt's body, IN+ into the top of pin 10 and IN- past pin 10 into pin 9. ACT and CATS: the shunt stands beside the
  chip with its PACK pad level with pin 10, so IN+ is one straight 0.6 mm run into the side of that pad; IN- leaves
  pin 8 between the shunt's pads and drops into the CHG pad's inner edge.
- VBUS (pin 8) and IN- (pin 9) are one net and join by a bar at the chip. On ACT and CATS the sense line lands on
  pin 8, since pin 9 sits level with the PACK pad's edge; the bar then carries only VBUS's input current.
- Checks: DRC no errors, parity clean; 76 unconnected (85 before). Burrito's weird.py, junctions.py, tees.py and
  dupvia.py: 0 over 206 segments and 146 vias. Distance rows: 0 misses in 106.
- Seán, "1. Oui": IN+ on ACT and CATS straight into the side of the PACK pad; "2. Oui": IN- on pin 8 with the bar to
  pin 9; "3 continue": stage (c), EXT_3V3 and I²C, next.

## 15 December 2026: Churro routing, stage 3 (c), EXT_3V3 and I²C

- EXT_3V3, SDA and SCL now reach every pin on them from J605 (`spec.I2C_COPPER`), 0.15 mm. At the bottom, J605
  feeds U505, C601 and the three test points (TP601 and TP602 by a via in the pad, TP603 on L4), and C505 feeds the
  six STAT and PG pull-ups: their 3V3 pads join on L1 down the left column and on L4 down the right one, as the left
  column's signal lines cross the right.
- J605 orders its pins 3V3, SCL, SDA and U505 orders them 3V3, SDA, SCL, so SDA and SCL reach U505's vias on L4.
  From those vias the trunk runs on L3 over the L4 5 V band, then up the gap west of charger 2 on L4, to three vias
  that tee it into L3 lines running west to U501 and C501 and east to U502 and U503 and their capacitors.
- U504 orders SCL above SDA and U502 the reverse, so U504's two lines come off U502's vias on L4, SCL round SDA's
  vias. On L1, C504 feeds U504's VDD with no via between them (TI ADS1115 11.1) and also takes U502's A1 strap; each
  INA237's VS pin joins its 3V3 address strap under the chip's body; U503's A0 and A1 join by a bar.
- Signal vias sit in the I²C pads of U502, U503 and U504 and in the 3V3 pads of C501, C502, C503 and the right
  pull-up column (filled and capped, D-22Nov.29); U501's and U505's sit beside their pins.
- Checks: DRC no errors, parity clean; 42 unconnected (76 before): 25 GND, the LEDs and the VBUS divider. Burrito's
  weird.py, junctions.py, tees.py and dupvia.py: 0 over 308 segments and 173 vias. Distance rows: 0 misses in 106.
- For stage (f): C505's ground via goes beside its pad, not in it, since the L3 3V3 trunk passes over the pad.
- Seán, "1. Oui": the three tee vias west of charger 2; "2. Oui": the I²C vias in the pads of U502, U503 and U504;
  "Continue": stage (d), the LEDs, next.

## 15 December 2026: Churro routing, stage 3 (d), the LEDs

- The three LED channels are routed (`spec.LED_COPPER`), 0.15 mm. Gates: U505 pins 15, 14 and 13 drop by vias
  beside them to L3, run east under J605 below the STAT and PG lines, and come up by a via in each gap between the
  LEDs to the FET's gate on L1, where each gate's pull-down already sits. Drains go straight down to the cathodes.
- Anodes: a via in each anode resistor's LED pad (off the pad's centre, to clear TS_ACT on L4 and each other), L3 down
  the gap east of charger 2, between D401's ground vias, to a via west of each LED, and L1 into the anode. R512 and
  R513 take CHG_ACT from C212's pad on L1.
- Checks: DRC no errors, parity clean; 28 unconnected (42 before): 25 GND and the VBUS divider. Burrito's weird.py,
  junctions.py, tees.py and dupvia.py: 0 over 354 segments and 185 vias. Distance rows: 0 misses in 106.
- Seán, "1. Oui": the LED gates on L3 under J605 and the anodes on L3 east of charger 2; "2. Continue": stage (e), the
  VBUS divider, next.

## 15 December 2026: Churro routing, stage 3 (e), the VBUS divider

- The divider that lets U504 read the 5 V input is routed (`spec.DIVIDER_COPPER`), 0.15 mm. Its top, R504, sits at
  charger 2's VBUS capacitor C201 and takes 5 V straight from C201's pad; its bottom, R505, sits at U504's pin 7. The
  half-voltage node runs on L4 from a via in R504's pad, up the gap west of charger 2 east of the I²C trunk, to a via
  under R505, then on L1 round the inside of pin 6 to pin 7.
- Checks: DRC no errors, parity clean; 25 unconnected (28 before), all GND, for stage (f). Burrito's weird.py,
  junctions.py, tees.py and dupvia.py: 0 over 364 segments and 187 vias. Distance rows: 0 misses in 106.
- Seán, "1. Oui": the divider's half-voltage node on L4 west of charger 2 and round the inside of U504's pin 6;
  "Continue": stage (f), the last ground connections, next.

## 15 December 2026: Churro routing, stage 3 (f), the last ground pads; every connection made

- The 25 ground pads left open now reach the L2 plane (`spec.GND_COPPER`): 21 new 0.45 mm vias, each in its pad
  where the pad takes one and nothing on L3 or L4 passes over it, else beside it (D-22Nov.29). The address straps
  go to ground the same way. Each INA237's GND pin joins its VS capacitor's ground pad, which carries the via, so
  the bypass loop closes on L1; R505's ground pad joins C210's, which already has two.
- U504's two ground pins and U502's A0 strap take 0.45 mm vias in their 0.3 mm pads at 0.5 mm pitch: 0.125 mm to
  the neighbouring pads (JLC 0.1 mm).
- Checks: DRC no errors, parity clean, 0 unconnected (25 before). Burrito's weird.py, junctions.py, tees.py and
  dupvia.py: 0 over 384 segments and 208 vias. Distance rows: 0 misses in 106. Left: the silkscreen pass (15
  silkscreen-to-edge and 3 silkscreen-overlap warnings, all from footprint silk).
- Seán, "1. Oui": the ground vias as placed; "2. Oui, avec fable dans un moment": Fable reviews the whole routing
  before the silkscreen pass; "3. Oui": the silkscreen pass after that review.

## 15 December 2026: Churro routing, Fable's review before the silkscreen pass

- Fable reviewed the routing from the record and the spec's coordinates, switched into the routing session (so it had
  seen the work: not a cold read). Verdict: nothing blocks electrically; three copper fixes before the silkscreen and
  one schematic check before ordering. Its verdict on the router's soft spots: keep the tight clearances (all at or
  over JLC's minimums, and no margin of our own, D-23Nov.17), the 0.35 mm I²C vias in pads, the tee vias, the
  ACT/CATS Kelvin arrangement (the pad's error calibrates out per channel in firmware), TS_CATS under U504, the SW
  links on L3 and the long LED anode lines; the router's claim that L3 is referenced to L2 was wrong (on JLC's four-
  layer stacks L3 sits 0.1 to 0.2 mm from L4), but nothing on the board needs a close reference.
- Seán, to each: "1. Oui": U504's two GND vias and U502's A0 via in 0.3 mm pads go from 0.45 to 0.35 mm; "2. Oui":
  track ends off their pads' centres are re-centred (Q503 to R517 worst, 0.06 mm from R517's pad edge; R515 to Q501,
  R516 to Q502, the CHG_ACT links to R512 and R513, R505 to C210, R504 to C201, U502's A1 strap); "3. Oui": the
  stack-up is set to JLC's 7628 four-layer stack, with an L4 keep-out under the chargers' L3 SW links; "4. Oui": check
  on the data sheets that TS never exceeds what the ADS1115's inputs take (TS is biased from REGN, the ADC runs on
  3.3 V); "5. Oui": the silkscreen pass after fixes 1 to 3.
- Notes from the review, no action yet: no I²C pull-ups on Churro (confirm they are on Burrito in the interface);
  VBUS_HALF runs 11 mm beside charger 2's PMID patch on L3/L4 (look at it with a scope at bring-up); U501 closes its
  bypass loop through the L2 plane while U502 and U503 close theirs on L1.

## 15 December 2026: Churro, the review's fixes 1 to 3, and the TS check

- Fix 1: U504's two GND vias and U502's A0 via, in 0.3 mm pads, are now 0.35 mm (0.175 mm to the neighbouring
  pads, as the I²C vias).
- Fix 2: the eight links the review named now run pad centre to pad centre (R515 to Q501, R516 to Q502, Q503 to
  R517, the CHG_ACT links to R512 and R513, R505 to C210, R504 to C201, U502's A1 strap to C504). A scan of every
  free track end inside a pad (295 ends) found all 14 off-centre ends of those links before the fix and none after,
  but for R504 to C201, whose pad centres differ by 0.055 mm in y. The other off-centre ends it lists are stage 1
  and 2 copper as approved (the chargers' thermal-pad stubs, the 0.4 mm power legs, DPDM, the Kelvin ends).
- Fix 3: the board's stack-up is JLC's four-layer "JLC7628" (`spec.STACKUP`: prepreg 0.2 mm, core 1.065 mm, per
  JLC's PCB Stackup help page; outer copper 1.6 mil and inner 15.2 µm, per JLC's impedance calculator guide;
  dielectric constants left at KiCad's defaults, nothing being impedance-controlled), and L4 keeps tracks and pours
  out from under each charger's L3 SW link (three rule areas, proven on a planted L4 track under charger 2's link).
- Checks: DRC no errors, parity clean, 0 unconnected. Burrito's weird.py, junctions.py, tees.py and dupvia.py: 0 over
  392 segments and 208 vias. Distance rows: 0 misses in 106.
- The TS check (item 4), from TI's data sheets and the charger sheet's values: TS is biased from REGN through RT1
  (5.23 kΩ) with RT2 (30.1 kΩ) and the pack's 103AT to ground. REGN is 4.7 to 5.15 V (4.8 V typical, BQ25886 data
  sheet), and on only while VBUS is present. The charger's cold limit VT1 is 73.25 % of REGN (3.44 to 3.77 V); with
  the pack unplugged TS sits at 85 % of REGN (4.0 to 4.4 V). The ADS1115, on 3.3 V, takes at most VDD + 0.3 V
  (3.6 V) on an input (ADS1115 data sheet, absolute maximum ratings), and its input diodes clamp above that. So
  each TS input is overdriven whenever its pack is near or below 0 °C or unplugged with the umbilical in, and with
  Burrito off the TS nodes back-feed EXT_3V3 through those diodes. Inferred, not measured: the clamp could hold TS a
  few tens of millivolts below VT1 at the top of REGN's range, so a cold pack might not be suspended. Open: a fix
  in the schematic (proposed: a series resistor of about 100 kΩ from each TS node to its ADS1115 input), Seán's
  call.
- The review's first note is answered by the monitor sheet: SDA and SCL pull up on Burrito (R7005, R7006 to
  EXT_3V3).
- Seán, "1. oui": a series resistor of about 100 kΩ from each TS node to its ADS1115 input, in the schematic;
  "2. oui": the silkscreen pass after that fix.

## 15 December 2026: Churro, a series resistor on each TS input (D-15Dec.2)

- Seán, "1. oui": R518, R519 and R520, 100 kΩ 1 % 0402, between TS_AV, TS_ACT, TS_CATS and U504's AIN0 to AIN2,
  on new nets TS_AV_ADC, TS_ACT_ADC, TS_CATS_ADC (`tools/build_monitor_sheet.py`, c03 regenerated). ERC 0; the
  netlist gives each TS net its connector pin, charger pin, divider and resistor pad 1, and each ADC net its
  resistor pad 2 and U504 pin.
- Effect, calculated from the data sheets' values, not measured: with Burrito on, a pack at the cold limit moves
  its TS node about 6 mV (1.6 µA into the clamp at most); with no pack, about 34 mV (7.6 µA). With Burrito off, the
  clamp at about 0.5 V draws about 23 µA from a pack at 25 °C and moves TS about 70 mV, about 2 °C near 25 °C;
  without the resistor that clamp would hold TS near 0.5 V, below the charger's hot limit, if EXT_3V3 sits near 0 V
  with Burrito off (inferred). Cost: against the ADS1115's input (±4.096 V range, data sheet 5.5: 6 MΩ common-mode,
  15 MΩ differential, typical; a ground-referred input sees both) each reading is 1.6 to 2.3 % low, 1 to 1.5 °C at
  25 °C; TI advises input resistors under 1 kΩ for this reason (9.2.2.6).
  REGN's own spread (±4.6 %) moves the reading more, since the ADC sees TS in volts and not as a share of REGN
  (inferred).
- Placement (`spec.TS_SERIES_TEMPLATE`, after the greedy pass): R518 upright in the gap west of U504, a via in its
  pad 1 joining J601's line and charger 1's on L4, its pad 2 straight to pin 4 on L1; R519 and R520 flat in the free
  pocket above U504 between J604's and J602's pins. ACT: pin 5's via climbs on L3 to R519's pad 2, and pad 1's via
  runs on L3 to J602's pin 3. CATS: pin 6's via runs north on L4 to R520's pad 2, and pad 1's via joins the L4 line
  to J603's pin 3. U504 is pinned where the greedy pass had put it (`spec.PINNED`), since its TS pins now reach only
  the resistors, placed later; no other part moved (every position compared with the last board).
- Each resistor has a distance row to its U504 pin, 5 mm [J]: the protection works anywhere on the line; near the
  input keeps the 100 kΩ node short.
- Checks: DRC no errors, parity clean, 0 unconnected; the 15 silkscreen-to-edge and 3 silkscreen-overlap warnings
  unchanged. Burrito's weird.py, junctions.py, tees.py and dupvia.py: 0 over 395 segments and 212 vias. Distance
  rows: 0 misses in 109, the planted miss caught. Tightest new copper: 0.206 mm from pin 5's via to R518's pad 2, and
  pin 6's via 0.2 mm from the VBUS_HALF track as before, against JLC's 0.1 mm.
- Fable's read (switched into this session, so not a cold read): the fix holds. The ADS1115 reads nothing above its
  3.3 V supply, and TS passes 3.3 V with the pack below about 7 to 17 °C (by REGN, 4.7 to 5.15 V; 103AT B 3435), so
  Burrito sees full scale there; the chargers keep their own cold cut-off. With Burrito off, the 70 mV shift reads the
  pack about 2 °C warm, so the charger's cold cut-off falls about 2 °C lower; bench check. Seán, "1. Accepter et
  committer": the full-scale limit stands, noted for Anav (D-15Dec.2); "2. Oui": the gain cost written as 1.6 to 2.3 %
  (the differential impedance loads a ground-referred input too, Fable 3/5, a bench reading settles it); "3. Oui":
  every part pinned at its place in the spec, in its own commit before the silkscreen pass, so a later schematic
  change can't move a routed part.

## 15 December 2026: Churro, every routed part pinned

- Seán, "3. Oui": every top-side part is pinned where the routed board has it, so a later schematic change can't move
  a routed part through the greedy placement. `layout/pinned.py` holds the 103 places (board mm and degrees, to the
  nanometre), read from `Churro.kicad_pcb` at 27b564c; `spec.PINNED` loads it (it held U504 alone before). In
  `place_board.py` a pinned part skips the greedy search, and after every pass each pinned part goes back to its row;
  the test points stay with `spec.TP_TEMPLATE`, and a part with no row is placed by the passes as before.
- Rebuilt from the scripts: every footprint position equal to the committed board's, tracks, vias, pads and zone
  fills equal; DRC no errors, 0 unconnected; 0 misses in 109 distances. The passes alone put 10 parts elsewhere, the
  ones the courtyard separation used to nudge 0.01 mm (C102, C104, C107 and their copies in blocks 2 and 3, and R501);
  their rows hold the nudged places, so the separation now moves nothing.
- Proof on a planted row: C111's x moved 0.5 mm in a copy of the table; the placer put C111 there and listed it among
  the parts the passes had put elsewhere.
- Seán, "1. Garder", "2. Garder": the table in its own file, and a part with no row placed by the passes as before;
  "3. Oui": the silkscreen pass after this commit. Then the order he approved ("1. Oui"): silkscreen, the docs'
  stale lines in their own commit, the pre-order pass (JLC stock and drop-ins, the Murata inductor's land pattern,
  the fab files), and ("2. Oui") a cold read of the whole board by a fresh agent after the silkscreen pass, before
  the fab files.

## 15 December 2026: Churro silkscreen pass

- New check, `layout/silkcheck.py` (Burrito's rules, standing rules 1 Dec list, 3 and 9): every silk item 0.3 mm
  inside the edge and 0.15 mm from other parts' silk; the board's own texts and marks also 0.15 mm from pads and
  0.1 mm from vias. A footprint's own lines are the library's, as on Burrito, and KiCad's DRC keeps them off exposed
  copper. Proven on a planted line at the edge and one over a pad (both caught). Before the pass: 26 misses in 334
  items, the 18 DRC warnings and 8 texts on vias added by the routing stages.
- Texts: J605's "I2C" moves over its unused pins 5 and 6 (over pins 2 and 3 it sat on their vias); the LED labels sit
  level with each LED's upper pad (lower down, W and A sat on the gate vias); the four names under J605's test points
  start 1.55 mm below the pad centre instead of 0.95 (SCL and GND sat on vias).
- Footprint lines (`place_board.py`, `tidy_silk`): each is cut to stay 0.3 mm inside the edge, round ends included,
  so the connectors' outlines stop short of the edge their faces sit on (J601 to J604 and J401: 10 lines cut, 5
  dropped); where two parts' lines are closer than 0.15 mm the later reference's line goes (R104, R204, R304, each
  beside its R n01).
- Checks: silkscreen 0 misses in 326 items; DRC no errors, parity clean, 0 unconnected; tracks, vias, pads and fills
  equal to the last build. DRC's warnings are now 8 `lib_footprint_mismatch` (those eight footprints' silk differs
  from the library on purpose; don't update them from the library, as on Burrito), against 18 silkscreen warnings
  before.
- Seán, "1. Accepteer": the 8 `lib_footprint_mismatch` warnings stand (silk-only edits, never updated from the
  library); "2 garder": a footprint's own lines are checked against the edge and other parts' silk only, as on
  Burrito.

## 15 December 2026: Churro's 3D models in the repo, and waves on the silkscreen

- A 3D render of the board (KiCad 9's raytracer) showed eleven model files the board called that weren't in the repo
  (Churro's rule: every active dependency in the repo), two of them through `${KISYS3DMOD}`, outside it. Seán, "1. Oui
  maintenant": ten from KiCad's library (the GitHub mirror `KiCad/kicad-packages3D`, master) now sit in
  `libraries/3d/` (0402, 0805, 1206 and the electrolytic capacitors, 0402 and 0805 resistors, the 0603 LED, the GH
  connector, the 1008 inductor, and TSSOP-24 for the TCA9535, whose footprint had no model); the GH connector's and
  the inductor's footprints now point there. "Oui maintenant" to the fuse: KiCad has no model for the NANO2 451/453,
  and Littelfuse's site is out of this session's reach, so F401 gets a plain 6.10 × 2.69 × 2.69 mm box
  (`tools/make_fuse_model.py`; length and width from the data sheet's drawing, which the footprint's fab outline
  matches, height inferred from the drawing's other 2.69 mm figure). Hashes and sources in
  `board-library-manifest.json`. Every model on the board now resolves inside the repo.
- Seán, "Pourrais-tu dessiner sur la carte? Des ondes?": three sine waves under the board's name, one per charge
  channel, a third of a period apart, 0.15 mm lines in the free patch below "CHURRO R1.0" (`spec.BOARD_WAVES`).
  `silkcheck.py` now joins the board's touching lines into one mark, so a wave is one item.
- Checks: silkscreen 0 misses in 329 items (the planted pair caught); DRC no errors, parity clean, 0 unconnected,
  the same 8 accepted `lib_footprint_mismatch`; tracks, vias, pads and fills equal to the last build; 0 misses in
  109 distances.

## 15 December 2026: Churro, mounting holes and test points on the top (D-15Dec.3)

- Seán asked for the silkscreen filled as on Burrito, plated mounting holes with copper round them, the test points on
  the top, and a legend and the name on the back. Asked first whether that reopened D-14Dec.3 (no holes), he circled
  two corners on a render: "Tu peux mettre les trous ici." The back's art, "Oui exactement !", is the next stage.
- Holes (D-15Dec.3, replacing D-14Dec.3): H1 at (53.0, 6.5) mm beside J603, H2 at (7.0, 42.6) mm, KiCad's ISO 14580 M3
  footprint (5.5 mm GND ring both sides, courtyard 3.0 mm), vendored and converted to KiCad 9's format; board-only, so
  the schematic has no symbol. A search over both corners found the spots free of parts, tracks and vias; Burrito's
  6.4 mm ring would have reached 0.085 mm into the right rail band.
- Test points, Seán's "3. Les autres numéroter": on the top, numbered TP1 to TP8 as on Burrito (the sheet builder maps
  TP101, 201, 301, 401 and 601 to 604 onto them; c01, c02 and c04 regenerated, ERC 0). TP1 to TP3 sit in each charger
  block's SYS pour on L1; TP5 to TP7 (3V3, SCL, SDA) in a column in the gap west of charger 2, each fed by an L1 stub
  from a via on its L4 trunk line; TP4 (5V) and TP8 (GND) as a pair under charger 1, each on a via in its pad, to the
  L4 VBUS_5V pour and the L2 plane. The bottom-side copper they used goes: the three SYS vias, TP8's old via, 3V3's
  via under J605, SCL's tail to its old pad and SDA's L4 run to TP7's old pad. Each number sits beside its pad,
  placed by the box silkcheck.py measures.
- The front's "CHURRO R1.0" and its waves move to the free strip right of U503, under CATS, since H2 took their place.
- Checks: DRC no errors, parity clean, 0 unconnected, the 8 accepted `lib_footprint_mismatch`; silkscreen 0 misses in
  329 items; Burrito's weird, junctions, tees and dupvia 0 over 394 segments and 211 vias; distance rows 0 misses in
  109, the planted miss caught.
- Seán, "1. Oui": the 5.5 mm ring; "2. Garder": all eight test points numbered, the legend on the back.
- Seán, "Les trois images comme le readme de Ogma2": Churro's front and back renders and its copper plot (the four
  copper layers and the front silk, pours hidden), cropped to the board like Burrito's, at about 64 px/mm with 700 px
  previews, in `docs/assets/churro-*`, and a "Churro, laid out" section in the README; its intro no longer says
  Churro's CAD is the 8 September draft.

## 16 December 2026: Churro's back silkscreen

- Seán, 15 Dec: "Oú est le sérigraphie à l'arrière?" The back's art, approved on 15 Dec ("Oui exactement !"), was the
  stage after the holes and test points; now drawn.
- `hardware/churro/layout/art_back.py` lays it out from `spec.BACK_ART` with `tools/layout/engine/art.py` unchanged,
  the font and logo from `hardware/burrito/layout/art`; `churro_art.py` draws the churro. Burrito's top-to-bottom
  scan has no room on a 60 x 48 mm back, so each block goes to the spot nearest its anchor that clears, on a 0.1 mm
  raster, largest form first: IF FOUND in one line along the top edge above the connectors' pins; CHURRO (TeX Gyre
  Heros Bold, 5.5 mm caps) over "OGMA 2 POWER BOARD R1.0 2026-12", right of centre; a churro rocket (chocolate
  nose, ridges, sugar, a grin, fins, flame), 23 mm, standing up the left beside the name; the ULAS HiPR logo, 26 mm,
  under the name, with HOUSTON, WE HAVE A CHURRO beside it; THIS BOARD (the parts) under that; TEST POINTS across the
  bottom in three columns (chargers' SYS, the rails, the bus), TP1 to TP8 with their nets; waves over the rest,
  breaking into dashes and dots near ink and copper as on Burrito.
- Kept out: the rail bands (D-14Dec.1) and 0.3 mm of the edge; each hole's 4 mm washer (D-4Dec.13, 3); the exposed
  pads (the connectors' pins, the holes' rings) by Burrito's 0.55 mm, the chargers' thermal pads under mask by
  0.2 mm. Silk to silk 0.15 mm: text rows are spaced on KiCad's own text outline (commas included), the churro's
  pieces touch or keep 0.15 mm, and of the waves' dashes and dots 105 that came closer than that went. The logo's
  trace at 26 mm draws the rocket in 0.05 to 0.1 mm strokes, under JLC's 0.15 mm, and cuts U from L and the H in
  0.10 to 0.12 mm: the rocket is filled solid and the three cuts widened to 0.175 mm.
- Vias, open for Seán: the 0.1 mm silk-to-via rule (D-4Dec.13, 10) leaves no room for the name, legend, parts list
  or churro (the board's 211 vias are spread over the back). Burrito's back art crosses its vias: about 720 of its
  4,643 back items lie within 0.1 mm of 481 of its 1,088 vias (counted from the board file). The board here is built
  that way (`--over-vias`): 127 back items within 0.1 mm of 119 vias, all filled and capped and tented, which KiCad's
  DRC does not flag. The silk check lists them as its only misses.
- `silkcheck.py` now also checks the washers and the rail bands (all silk but the hole's own), proven on two more
  planted misses. It found two from the hole stage (15 Dec): the front's "CHURRO R1.0" 0.15 mm into the right rail
  band (now 0.2 mm left, `BOARD_TEXT` left 49.8 mm), and J603's outline 0.1 mm inside H1's washer (`tidy_silk` now cuts
  footprint silk out of the washers). J603's courtyard is 3.54 mm from H1's centre, inside the 4 mm: the 15 Dec search
  checked the ring, not the washer. No spot on that edge clears both J603 and the rail band. Open for Seán.
- The copper pass fills zones under the project files beside its output; writing to another name filled with
  KiCad's 0.2 mm default and opened four connections. DRC caught it; the build writes beside the project again.
- Checks: DRC no errors, parity clean, 0 unconnected, the 8 accepted `lib_footprint_mismatch`; tracks, vias, pads,
  zones and fills equal to 15 Dec's board; silkscreen 858 items, 127 misses, all back art near vias (the planted
  edge, pad, washer and rail misses caught).
- README: the three Churro images rendered again from this board (the back now carries its art; the front's name and
  J603's outline moved), same size and crop; the caption says what the back carries.

## 16 December 2026: Seán's answers on Churro's back

- "1: oui": the back's art crosses the filled, capped vias, as Burrito's does. D-16Dec.1, in standing-rules.md (rule
  10 of D-4Dec.13 marked as amended) and decisions.md. `spec.BACK_ART['over_vias']` is now the default in
  `art_back.py`; `silkcheck.py` skips the via test for the board's back silk only, and its `--plant` run adds a line
  over a via on the front, which it catches.
- "2. L'exception": H1 takes no washer; J603's courtyard stays 3.54 mm from H1's centre. D-16Dec.2 in decisions.md,
  current-system.md updated.
- "3 garder": the logo keeps its solid rocket and widened cuts.
- Seán, on the render: "Je l'adore: Encroyable !!"
- Rebuilt from the netlist with no flags: silk, tracks, vias, pads, zones and fills equal to the board shown; the silk
  check 858 items, 0 misses; with `--plant` 6 misses from the 5 planted lines (the via line also crosses a pad).

## 16 December 2026: Churro's cold read, and its fixes

- A fresh agent read the whole board cold (Seán's "2. Oui" of 15 Dec). No DRC or fab blocker; seven findings for a
  fix or a decision, and nits. Claude re-checked the main ones against the netlist and the board before relaying them.
  Fable then gave a verdict on each decision. Seán, 16 Dec: "1. Défaut svp. 2. Je n'ai pas la cellule, recherche sur
  le gh 3. Défaut svp. 4. Défaut svp. 5. Accepter 6. Défaut svp."
- D-16Dec.3: the pack cell named in the repository is the Molicel INR21700-P45B; its data sheet allows charging from
  0 to 60 °C, so C-12 is met by the BQ25886's own window and stays as drawn. C-12 rewritten.
- D-16Dec.4: U505's INT drives J605 pin 5 (`EXT_IO2`), meaning "read 0x20", not "fault"; IR-2, the boundary's J102
  table, current-system, the firmware interface and two architecture chapters say so.
- D-16Dec.5: no ground supply is named anywhere, so F401 stays 5 A and each ILIM resistor goes from 909 Ω to 1.10 kΩ:
  1.01 A each, 3.0 A in all.
- D-16Dec.6: the pack-side ceramics stay, no fuse on Churro.
- D-16Dec.7: C602, a DNP EIA 3528 footprint for a polymer capacitor on the AV pack's node. No spot on CHG_AV clears
  the courtyards, so it sits on PACK_AV under J601, on the pack side of the 5 mΩ shunt. Footprint and model from
  KiCad's library, in the manifest.
- Fixes with no decision: R521, one 10 kΩ pull-down for U505's seven unused inputs, joined under the chip's body
  (the TCA9535 has no pull-ups; with all seven inputs, one resistor does the job of seven); each charger's VBUS via
  goes from 0.35/0.2 to 0.45/0.25 (C n02's pad leaves room for neither a second via nor a bigger one at 0.2 mm
  drill); J601, J604 and J401's GND pins join the L2 plane solid; "AV OUT" in two lines beside J604's own pins; the
  0.155 mm jog at C505 gone; stale sheet notes (F1, U1 to U4, "probed from the bottom", "on L4") put right.
- Pipeline: a part listed in spec.PINNED that the passes leave out is now put down by the pin loop; the placer copies
  the DNP flag onto the footprint, so parity holds for C602. The INT route was found by a small grid router
  (0.05 mm, three layers) and written into spec.FIX_COPPER by hand.
- Decision 1 (connectors that take each other's leads) is not done. Fable's default, J601 with six circuits, assumes
  a Micro-Fit plug can't enter a larger Micro-Fit header; neither Molex's text nor KiCad says so, and the drawings
  are images. Open for Seán.
- Checks: ERC 0; DRC no errors, parity clean, 0 unconnected (the 8 accepted `lib_footprint_mismatch`); distance rows
  110 in 94, 0 misses; silkscreen 863 items, 0 misses (planted misses caught); weird 0, junctions 0, tees none,
  dupvia 0 over 407 segments and 215 vias. Board: 405 pads, 215 vias, 68 nets.
- Seán, 16 Dec, on decision 1: "1.a": the connector question waits for a test with real Micro-Fit 2, 4 and 6 circuit
  parts, every wrong plug in every wrong header; the board's connectors stay as they are until then.

## 17 December 2026: pre-order pass, steps 1 to 4 (D-17Dec.1 to D-17Dec.4)

- Pre-order pass, step 1. Seán's call first: "30 en stock jlc conf 3/5". The jlcparts copy of JLC's parts library
  (deployed 17 Dec 10:26 UTC) holds all 33 fitted lines (104 parts; C602 is DNP and the test points are off the BOM).
  None needs Global Sourcing; the lowest stock is 3,141, the Littelfuse SMBJ6.0A. Burrito's `match_lcsc.py` matched
  27 lines; the rest were looked up by MPN or picked.
- Picks, approved by Seán on 17 Dec ("1. Oui 2. Little fuse 3. Oui 4. Oui"): the ACT and CATS shunts become a metal
  film Yageo instead of the ±800 ppm/K thick film the value match found; D401 is Littelfuse's; C401 is a 35 V can
  with a stated ESR; the green and amber LEDs are Burrito's XINGLIGHT parts, the white one their sibling.
- `tools/bom_fields.py` holds the 33 lines; the sheet generator writes LCSC, MPN and Manufacturer onto every fitted
  symbol, and the placer copies them onto the footprints (hidden, F.Fab). The rebuilt board matches the committed one
  item for item apart from those fields (one zone-fill vertex moves 0.04 mm).
- Checks: ERC 0; DRC no errors, parity clean, 0 unconnected (the 8 accepted `lib_footprint_mismatch`); silkscreen
  863 items, 0 misses.
- Step 2, the Murata DFE252012F land (D-17Dec.2): neither this session nor Seán's Mac could reach Murata's or Mouser's
  servers, so Seán chose to read the drawing himself ("1. B") and sent page 5 of Murata's reference specification
  J(E)TE243A-0017D-01: lands 2.0 mm tall, 1.2 mm apart, 2.8 mm overall, so 0.8 × 2.0 mm each. KiCad's generic 1008
  had 1.25 × 2.2 mm lands 0.9 mm apart. New footprint `Ogma2:L_Murata_DFE252012F` (KiCad's 1008 with Murata's lands,
  rectangular, courtyard 0.25 mm round lands and body); the three inductors use it; the manifest records it.
- The rebuilt board differs from the step 1 board only in the three inductor footprints: same centres and nets, the
  PMID vias in pad 1 inside the new land, the PMID and SW pours and their fills unchanged.
- Checks after both steps: ERC 0; DRC no errors, parity clean, 0 unconnected (the 8 accepted
  `lib_footprint_mismatch`); distance rows 110 in 94, 0 misses (planted miss caught); silkscreen 863 items, 0 misses;
  weird 0, junctions 0, tees none, dupvia 0 over 215 vias.
- Step 3, the Micro-Fit numbering: Molex's and EasyEDA's servers refuse this session, and the drawings are images.
  Churro's pads follow KiCad's numbering (1 and 2 in the row by the edge, 3 and 4 behind; on the two circuit part, 1
  by the edge). Seán will send Molex's drawing ("1. Oui"); open until then.
- Step 4, the BQ25886 thermal vias (D-17Dec.3): JLC's via-covering page says the via finish does not apply to pads, and
  the nine 0.2 mm thermal holes were pads of the footprint. They are now 27 board vias in the same places (GND,
  0.45/0.2 mm), so they get the filled-and-capped finish. The rebuilt board differs from step 2's only in the three
  footprints and the 27 vias (and one fill vertex by under 0.02 mm). Burrito's U101 (TPS26630RGER) has the same nine
  pad holes; flagged to Seán, not changed.
- Checks after step 4: ERC 0; DRC no errors, parity clean, 0 unconnected (the 8 accepted `lib_footprint_mismatch`);
  110 distances in 94 rows, 0 misses (planted miss caught); silkscreen 863 items, 0 misses; weird 0, junctions 0, tees
  none, dupvia 0 over 242 vias. Board: 378 pads, 242 vias.
- Burrito's U101 (D-17Dec.4): the TPS26630RGER footprint had the same nine plated thermal pads. Seán: "1. Corriger
  burrito". `hardware/burrito/tools/pcb/u101_thermal_vias.py` replaces them on the committed board and in the library
  with nine GND vias of the same size (0.6/0.3 mm) in the same places; a second run changes nothing. KiCad 9 can't open
  the KiCad 10 board, so the zones are not refilled and DRC has not run: both wait for Seán in KiCad 10, with a fresh
  fab export (`output/fab-2026-12-08` predates it). Burrito's dupvia (one old GND pair) and junctions read as before.
- Step 5, the fab set (`hardware/churro/output/fab-2026-12-17`): Gerbers for the four copper layers, paste, silk,
  mask and outline, Excellon drills with plated and unplated holes apart, the position file and DRC, all from KiCad
  9.0.8; JLC's BOM and CPL from `tools/jlc_files.py`, a copy of Burrito's. JLC places 104 parts in 33 lines; C602
  (DNP) stays off the CPL. The drill file names the 0.2, 0.25 and 0.3 mm holes `ViaDrill` (242) and the Micro-Fit
  and M3 holes `ComponentDrill`, so the thermal vias reach JLC as vias.
- Making the BOM file caught one line: C105 to C312 keep the schematic's Murata GRM31CC81E226KE11L (C521069, 5,289 in
  stock), whose DC-bias curve the note quotes; the table had the Samsung part the value match found. The sheet
  generators now name a part only through `tools/bom_fields.py`, and stop if a symbol names one any other way. The
  board changed in those fields only.

## 17 December 2026: Churro's docs brought up to Rev A

- The docs cleanup approved with the cold read (Seán, 16 Dec, "3. Oui"). Churro's README, AGENTS and
  schematic-status still described the 8 September Foinse2 draft; they now describe Rev A, and the draft's check
  files stay as history.
- The second ADS1115 at 0x49 (D-22Nov.4) was still listed in current-system.md, the firmware interface and both
  interface files; neither of its jobs is left (D-14Dec.6, D-14Dec.10). Churro's I²C4 addresses everywhere: INA237
  0x41 (AV), 0x44 (actuator), 0x45 (CATS), ADS1115 0x48, TCA9535 0x20. The firmware interface's TCA9535 bit map now
  matches the capture (P00 to P05 the chargers' STAT and PG, P10 to P12 the LEDs) and names INT.
- Requirements IR-1, C-15, C-20 and C-23 rewritten to Rev A: C-20 is the 60 × 48 mm outline on rails with two M3
  holes (met in the layout); C-23 is the CATS Vega's 2S pack on its own charger channel (D-14Dec.6), read by the
  INA237 at 0x45.
- current-system.md: Churro's CAD row, its size, the known CAD gaps and the next steps now describe Rev A.
- README renders and copper plot redone from the board as committed in e2f550e.

## 17 December 2026: Churro's adversarial review and its fixes (D-17Dec.5 to D-17Dec.7)

- Three lenses read e2f550e from [the brief](docs/briefs/churro-adversarial-review.md): A (power, charging,
  protection), B (monitoring, link), C (manufacture, assembly). No S1; four S2: A-1, A-3/B-1 (found by two lenses
  apart), C1, C2. Seán's calls, 17 Dec: "1-3 oui", "5. Oui", "6. Oui", "7. Oui"; on A-1 he asked why the input
  should be sacrificial rather than something that resets.
- D-17Dec.5, the board: R518–R520 at 1 MΩ; two rules in `Churro.kicad_dru` (outer pours 0.3 mm from through-hole
  pins, unplated holes 0.25 mm from all copper). Proven on the old fill first: the committed board under the new
  rules gave 6 clearance and 5 hole-clearance findings, all the review's. Board s24: DRC 0 errors, parity 0,
  0 unconnected; the six pin-to-pour pairs within 1 mm at 0.304 mm, the six peg-to-copper pairs at 0.25 mm or more;
  distances, silk and the copper checks unchanged at 0 misses. The PACK_AV pour keeps about 1 mm beside J601's
  TS pin, as before.
- D-17Dec.6, the docs: firmware's Monitoring section rewritten for Rev A with INA237 settings, the charger status
  decode (TI: PG and STAT active low, STAT toggling at 1 Hz on a fault), the ADS1115's channels and calibration, and
  a start-up order; IR-1 without the buffer; the September monitoring page marked superseded; the README's bench
  list. Correction to the triage reply of the same day: 1 MΩ costs about 19 % of U504's reading at ±4.096 V, not
  14 %.
- D-17Dec.7, the order: [jlc-order.md](hardware/churro/jlc-order.md); ENIG in the stack-up (the job file said
  `Finish: None`); JLC's BOM grouped by LCSC number with MPNs as comments, 31 lines; C401 and R501's values now
  name the parts ordered; `tools/pin1_check.py` writes `jlc/Churro-pin1-check.csv`, which matches the reviewer's
  on all 17 rows. Fab set re-exported over `output/fab-2026-12-17`.
- A-1 stays open. BQ25886 VBUS is rated −0.3 V at least (TI); a reversed umbilical on a current-limited supply
  holds it near −0.8 to −1 V through D401 and never opens F401. Candidate: a P-MOSFET in series (AONR21357,
  −30 V, ±25 V gate, 12.3 mΩ at −4.5 V, AOS data sheet; 57,813 in JLC's stock), which needs room in the input block.

## 19 December 2026: Churro, reverse protection on the umbilical input (D-19Dec.1)

- Seán's yes to adding the series P-MOSFET now ("1. Oui", 19 Dec). The AONR21357 proposed on 17 Dec was dropped: AOS
  publishes several DFN 3 × 3 land drawings and its data sheet names none of them. The Vishay Si7129DN uses KiCad's
  PowerPAK 1212-8 footprint, whose lands match the figures in Vishay's 72597 (0.990 × 0.405 mm leads at 0.660 mm,
  drain pad 1.725 × 2.235 mm). JLC stock in the 17 Dec scrape: 11,365.
- Q401 sits in the empty corner north-east of J401, clear of the right rail band. J401 pin 1 reaches the drain pad by
  an L4 pour and six vias in the pad; the source pins feed an L1 pour down the gap between F401 and J401's pins to F401
  pin 1, where the J401-to-F401 pour was. R401 sits at the gate with its own ground via.
- First build missed one distance row: F401 to J401 measured nothing once Q401 came between them. The row now measures
  F401 to Q401. The L1 pour's first outline left a 1.3 mm neck by J401 pin 2; widened to 1.7 mm over 0.3 mm.
- Board s25: ERC 0, DRC 0 errors, parity 0, 0 unconnected; 112 distances, 0 misses; silk 870 items, 0 misses; copper
  checks 0. Fab set re-exported over `output/fab-2026-12-17`: JLC places 106 parts in 32 lines; the pin-1 check has
  18 rows.

## 19 December 2026: pre-order review and the basket sheet

- Seán's plan for the order (his messages of 18 Dec): two more adversarial review cycles on both boards, then the
  order sheet and an estimate for Jay. Two passes by Opus, not independent:
  [docs/reviews/2026-12-19-pre-order.md](docs/reviews/2026-12-19-pre-order.md). No S1. Two S2, both Burrito's files:
  the fab set predates D-17Dec.4, and three LCSC numbers were absent from the 17 Dec stock scrape.
- [docs/orders/2026-12-19-jlc-basket.md](docs/orders/2026-12-19-jlc-basket.md): quantities, Burrito's settings, the
  hand-fit carts and the estimate, about €2,300 with VAT (Seán's bet of 18 Dec: 2.3K, in his ledger).

## 21 December 2026: live JLC stock, a corrected estimate, silkscreen lines proposed

- No order before UL finance approves it. The aim is now to be ready to order the day it does, by about 15 January
  (China's new year holiday runs 5 to 13 February).
- All 135 LCSC numbers of both boards read live from JLC's parts library. At 0: U401 STM32H563RGT6, U3701 MMC5983MA,
  and Churro's R502 and R503. Thin: J4401, U3304, Y201 and Y401, Q101. The swaps proposed on 19 Dec were wrong: they
  rested on an incomplete scrape, U201 and U3604 are in stock, and the parts proposed for them were not. Candidate for
  U401: STM32H562RGT6 (C19711662), same pins, without FDCAN2 and Ethernet. No swap is decided.
- The estimate is now €2,358 with VAT and delivery (€2,200–2,700), built on JLC's 9 Dec checkout instead of its first
  quote: [docs/orders/2026-12-19-jlc-basket.md](docs/orders/2026-12-19-jlc-basket.md).
- Seán wants "In Claude we trust" on the back of both boards, and room for HiPR in-jokes. Places proposed on images,
  over the wave pattern only; neither board has changed.

## 21 December 2026, night: the swaps and the back silk, applied

- Seán, 21 Dec: "1. Oui le changer. 2. Oui. 3 Oui 4. Avant Noël 5. Oui. Je poserai le question à Jay", to U401, R502 and
  R503, U3701 by hand if needed, the KiCad 10 export before Christmas, and the silkscreen places (D-21Dec.1 to .4).
- Burrito, as text edits to the KiCad 10 board: U401's fields on sheet 04 and the board, COMMS on the back's parts list,
  and "In Claude we trust". `add_back_line.py` first redrew the untouched waves in that zone as a control (68.7 mm of
  line against the board's 69.1 mm), then drew them round the text. Everything else on the board is byte for byte the same.
- Refilling a KiCad 9 copy gave eight clearance errors, all in the copy from before today's edits too: D-17Dec.4's nine
  vias at U101. Their rings go from 0.6 to 0.5 mm (D-21Dec.5). After it: DRC 0 errors, 0 unconnected, bridge scan 0
  broken and 4 accepted; JLC's BOM differs from the 8 Dec set in U401's line only.
- `hardware/burrito/tools/export_fab.sh` makes the KiCad 10 step one command. Its KiCad 10 options (`--refill-zones`,
  `--save-board`) are from KiCad's manual; the rest ran here on KiCad 9.
- Churro s26: R502 and R503's fields and the back silk are the only differences from s25 (parts, tracks, vias, zones and
  front silk compared). ERC 0, DRC 0 errors, parity 0, 0 unconnected; 112 distances, 0 misses; silk 848 items, 0 misses;
  copper checks 0. Fab set re-exported over `output/fab-2026-12-17`; the pin-1 list is unchanged.
- The place first shown for Churro's line crossed U101's thermal pad, which the image left out because solder mask covers
  it. The line moved 2.7 mm down and its letters went from 1.5 to 1.3 mm. The free places for HiPR's jokes shrink for the
  same reason where U101 (Burrito) and U301 (Churro) have theirs.
- Still to redo once the jokes are in: the README renders of both backs, and Churro's STEP (it predates Q401).

## 22 December 2026: Burrito's battery path against Rev 1's in-flight power loss

- The raw capture of 15 August shows all four Rev 1 boards restarting, Croí and Teachtaire twice, about 0.3 s apart. The
  dated correction is in the Rev 1 record (dc6eb1e, Seán's "2. Oui").
- Checked against Burrito before the order: [battery path](docs/reviews/2026-12-22-battery-path.md), with a
  [model](docs/calculations/battery-cut.py). A cut at J101 over about 0.2 ms restarts both MCUs; the checkpoint survives
  for seconds; flying again about 0.15 s after the contact closes, if firmware meets its 100 ms target. Calculated, not
  measured.
- `02-power.md` said a supply dip under about 1 ms is ridden through. That holds for C1403 alone, not for a cut at J101:
  corrected there and in the power contract.
- No change to either board or to the fab files. The bench test for the first board is in the same document.
- Open: the re-fire rule after a cut in the middle of a pulse (EX-07), and the harness rule with Jay.

## 26 December 2026: the J101 and J102 leads never share a bundle (D-26Dec.1)

- The question came from reviewing the servo-angle circuit in ULAS-HiPR/shared-circuits (PR #3). It feeds a sensor
  through a TPS2553, as Burrito feeds J102, and the pack's 8.4 V could touch that 3.3 V wire.
- U7001 (TPS2553-1) takes 3 to 7 ms to switch off when its output goes above its input (TI SLVS841, p. 7), and
  `FLIGHT_3V3` sees the pack until then. That is the best case: 8.4 V is over U7001's 7 V limit, so it can fail for
  good. Read from the data sheet, not measured.
- On the boards as committed in 27e2fc2, J101 is at Burrito's aft edge on the left and J102 on its right edge, 61.6 mm
  apart. On Churro, J604 and J605 sit on opposite edges. No change to either board or to the fab files: the harness
  keeps the two leads apart.
- D-27Nov.3 still said "Both connectors sit bottom-left", which misled Claude here. J102 has been on the right edge
  since D-2Dec.3, and the row now says so.
- Seán, 26 Dec: "the J101 and J102 leads never share a bundle"; "Yes to D-26Dec.1."
- Open: Jay confirms the rule, together with tying each power lead to the sled
  ([battery path](docs/reviews/2026-12-22-battery-path.md)).

## 26 December 2026: power leads tied to the sled, and no repaired contact flies (D-22Dec.1)

- Seán decided the rule on 22 December ("1. Oui"), after the [battery path](docs/reviews/2026-12-22-battery-path.md)
  review. It goes in today, on his "Yes to D-22Dec.1".
- Every power lead is tied to the sled right beside J101, J601 and J604, and no contact that was pressed, glued or
  repaired ever flies.
- Jay hasn't confirmed this rule or D-26Dec.1. Seán asks him about both on Monday 28 December. Until then the review's
  row still waits for Jay; it now names both rules, and D-26Dec.1 names this one.
- No change to either board or to the fab files. The harness drawing and the sled need a tie point beside each of the
  three connectors.

## 27 December 2026: a new rocket on Churro's back (D-27Dec.1)

- At real size the first drawing (15 December) read as something else: a smooth straight tube, a round white cap, thin
  lines below. On 22 December Seán chose one of three redraws ("j'aime c") and had its white caps taken off for flat
  ends. On 27 December: "Oui, mets la fusée C à bouts plats sur Churro, en local et sans commit."
- `layout/churro_art.py` draws it, 6.9 × 22.6 mm. Its place is fixed in `layout/spec.py`: the first drawing's centre,
  8.98, 22.34 mm seen from the back. `art_back.py` stops if it comes within 0.8 mm of another block, meets a pad or
  leaves the silk area; four wrong places tried, four stops.
- The board: the back silk taken off the committed one and drawn again, so every other item keeps its UUID. 435 marks
  went and 109 came, all within 14 × 27 mm round the drawing. No other block moved. A full rebuild from the scripts
  gives the same items and the same copper.
- DRC 0 errors, parity 0, 0 unconnected, the same eight accepted warnings. Silk: 804 items, 0 misses, planted marks
  caught.
- Fab set exported again over `output/fab-2026-12-17`. The same command on the committed board first gave back the
  21 December set. Dates aside, only the back silkscreen Gerber differs; BOM, CPL, position file and pin-1 list are
  identical.
- README: Churro's back is rendered again. The front, the copper view and the figures beside them still date from
  17 December, before Q401.
- Open: HiPR's joke for the back waits for Jay; Churro's STEP still predates Q401.

## 28 December 2026: ACT sized for the lab's solenoids (D-28Dec.1)

- The solenoids in the lab are 24 V, 80 W to open and 4 W to hold, on their label, and the RCS has two (D-19Nov.6).
  The ACT figures of D-14Dec.13 assumed 12 W each.
- [actuator-2s.py](docs/calculations/actuator-2s.py) now counts them through a boost on Salsa, 90 % efficient
  (assumed). With four fin servos stalled: 27 A with one solenoid opening and 38 A with both at 7.8 V; with the pack's
  sag, up to 45 A late in a mission. Everything it printed before is unchanged.
- The first figure given today, 27 A, was for one solenoid opening and didn't say so. Seán caught it against the
  script.
- Nothing stops both solenoids from opening at once: the pipes allow it, and Salsa has no schematic or firmware yet.
  It is open on Salsa (O-7).
- Seán: ACT's connector is sized for 40 A, and the 25 A time-delay fuse stays at the pack. Proposed to Salsa's owner:
  a four-way Molex Mega-Fit on tinned 12 AWG wire.
- The power contract's line on PROP and ACT still said 6S; it says 2S now (D-14Dec.5, D-14Dec.10).
- Open, as a separate cleanup: the power contract's diagram, the propulsion boundary and chapter 04 still describe 6S
  branches on Churro.
- No change to Burrito, Churro or their fab files.

## 28 December 2026: the pages catch up with 14 December

- Since 14 December every pack is 2S and feeds its own load all the time, the umbilical only charges, and PROP and ACT
  leave the actuator pack in the harness, not through Churro (D-14Dec.5, D-14Dec.7, D-14Dec.10). current-system.md and
  Churro's README said so. The two contracts, the chapters, the system tour and the access-panel brief still described
  a 6S pack and protected branches on Churro.
- Brought in line, with no new decision: the power contract, the propulsion boundary, chapters 02 to 05 and 08 to 11, the
  system tour, the firmware interface, the access-panel brief and hardware/README.md. Chapter 08's half on Churro is
  rewritten for Rev A, with a new diagram.
- Pad telemetry has no "live source" to report any more, because every pack feeds its load whether the umbilical is in
  or not. It reports whether the umbilical is in.
- Marked as history: the capture specification's Churro changes, the September layout guide, the 21 November
  behaviour map and the 22 November power review.
- Open rows in decisions.md: two closed (PROP's eFuse, Churro Rev A), five reworded.
- No change to a board, a schematic or a fab file.

## 28 December 2026: Salsa's key at the low panel, open

- Found while bringing the access-panel brief in line. ACT's current goes through Salsa's arm key, and at EuRoC the key
  is on the low panel (D-21Nov.5). The 14 December pass counted 0.5 m of harness to Salsa and not that run.
- [actuator-2s.py](docs/calculations/actuator-2s.py) now adds it: about 6 m of 12 AWG, the length the 22 November review
  inferred. With one of the lab's solenoids opening, Salsa sees 6.4 V at launch and 5.4 V late in a mission. With both,
  5.1 V at launch, and late the feed collapses, because a boost draws more current as its input falls. The SER0064 needs
  5.0 V.
- Open in decisions.md for Salsa's owner and Jay: one solenoid at a time, and either a key that commands a switch beside
  the pack or a harness sized for the run. EuRoC's SRD, read in Issue 1.0 (7 March 2025), doesn't say the key has to
  carry the current itself; Issue 1.1 is still to check.
- Model, not measurement: neither the run's length nor the wire is decided, and the four fins are counted as stalled.

## 30 December 2026: the two harness rules go to the av-bay repository

- Seán: Jay isn't asked to confirm D-22Dec.1 and D-26Dec.1. They're decided, and they go into the requirements of the
  [av-bay repository](https://github.com/ULAS-HiPR/avbay), which holds the av-bay, the access panel and every harness.
- Both rows and the [battery path](docs/reviews/2026-12-22-battery-path.md) review point there now. The entries of
  26 December that say Jay confirms them are history.

## 30 December 2026: three choices for the shared circuits (D-30Dec.3 to D-30Dec.5)

- Kione is drawing 01-mcu, 03-3v3 and 05-can. Her questions left three choices open: the through-hole CAN connector,
  the watchdog inside the STM32, and VBAT straight to 3.3 V. Claude picked them in her sheet of answers, and Seán kept
  all three.
- Checked against what was already decided: none of them breaks a row. Two leave something for Salsa's owner. Its path
  to neutral still has to work with the firmware hung (D-2Nov.8), and a dip of its 3.3 V clears its own Abort (D-5Nov.2).
- D-30Dec.1 and .2 are free in this file. Fajita uses those numbers for its valve power and its chip, and the first
  comes here once Fajita's pull request 1 merges.
- No change to Burrito, Churro or their fab files.

## 31 December 2026: Churro's plugs, and the avionics battery's path goes to Nano-Fit (D-31Dec.1, D-31Dec.2)

- Seán cut the trial of the plugs before the order: "We don't need to test those. I've experience with that family
  already." It leaves the lists that waited for it.
- The idea of 16 December was still open: six contacts for J601 and a single row for J401. Asked that night whether it is
  enough, Seán answered "Oui ça suffit." The question described Churro alone.
- Checked the same night against both boards, it isn't enough. A six-way J601 takes the plug of Burrito's pyro outputs
  (J6601), and theirs fits J601. A single-row J401 takes the plug of Burrito's on/off loop (J103), and the umbilical's
  fits J103, 5 V straight on a 3.0 V reference. Six contacts also don't fit J601's place without moving J604, J602 and
  the parts under them.
- So the avionics battery's path goes to Nano-Fit from the pack to Burrito, J601 and J604, the family J101 already has.
  J401 stays as it was. Seán, 31 Dec: "Oui. J'approuve".
- The keys of the dual-row Micro-Fits were measured on 3D models: every two-, four- and six-way plug stops at the mouth
  of every other size, in every position. The models are KiCad's, with the same key geometry as Molex's own model of
  43650-0303. No part was tried.
- Churro's schematic, parts list, layout and board follow. J601, J604, their two pours and one signal track change;
  every other part, track and via is where it was. ERC 0; DRC 0 errors, 0 unconnected, parity 0; 112 distances and 828
  silkscreen items, 0 misses.
- Still to do before the order: circuit 1 and the clip holes against the picture in Molex's drawing, then the fab set,
  the STEP files and the pictures again.
- For the av-bay: the avionics battery's lead and Burrito's lead take other plugs, the umbilical's doesn't change, and
  the two Nano-Fit latches stand 1.4 mm past Churro's edge.
- No change to Burrito.

## 31 December 2026: the umbilical's plug and Burrito's J103 are still open

- Since the entry above, three pages said that every power plug but the actuator's and the CATS Vega's packs' has one
  socket. The check of the av-bay's requirements found a pair nobody had compared: the umbilical's plug (430250200, for
  J401) and Burrito's on/off socket, J103. J103's keys are on none of the models we have, and 5 V there sits straight on
  U1002, a 3.0 V reference.
- Compared since, on a model of J103 made from Molex's own three-way (43650-0303), with each of its two wells
  keyed at any corner or at none. In 22 of the 25 combinations the plug stops at the mouth. In the other three
  it goes 3.2 mm in out of 6.3, 0.8 mm past the pins' tips, and only the latch stops it. The keys and the latch
  are guesses, so this doesn't settle it.
- J103's own plug goes all the way into a four-way or a six-way socket in three of the 25. Burrito then stays off, so
  it shows.
- 09, the system tour and `current-system.md` say so now. The try by hand that D-22Nov.18 left open stays open: on the
  first boards, before the umbilical's first plug-in.
- No change to a board or to the order.

## 31 December 2026: circuit 1 on Churro's Nano-Fits is settled

- J601 and J604 waited for somebody to look at the picture in Molex's right-angle drawing (SD-105313-100). It isn't
  needed for circuit 1. The vertical header's drawing (SD-105311-100 rev H1, Burrito's J101) shows circuit 1 on the
  right, looking into the header with the latch up. The same plug, 105307, fits both headers, so it is on the same side
  of the latch on both. J601's and J604's latch is on top: the body ends 3.78 mm above the board and the latch 6.64.
  Our footprints have circuit 1 on that side.
- The clip holes stay slots. On that drawing C is the distance between the two clip holes, so C = 3.14 and 8.14 mm is
  the likelier reading on the right-angle part too, and the slots take it.
- Still open before the order: circuit 1 on the Micro-Fits (J401, J602, J603) against Molex's drawing.
- No change to the board.

## 1 January 2027: one CAN line for both e-regs, a 15 mm cable pipe, and no USB at EuRoC's panel (D-31Dec.3, D-31Dec.4, D-1Jan.1)

- The first two were agreed on 31 December. Serafina asked whether the two e-regs could share Fajita's second CAN port.
  Seán had planned a link each. Counting the wires through the nitrous tank settled it: sharing saves three there, and a
  chip on Fajita.
- A second link as a backup was looked at too. Fajita has no port left for it, and the pipe was full. What covers a
  broken cable is the e-reg making itself safe when it stops hearing Fajita. Its valve closes; what its vents do is for
  James.
- The same count showed that the 10 mm pipe asked for in November was too small: it was sized before the valve servos had
  their own wire, and it left out the access panel. Jay made it 15 mm inside, and Seán agreed. The wire list is in
  `docs/calculations/cable-pipe.py`.
- On 1 January Seán chose where Burrito's USB goes on the EuRoC rocket: it stays in the av-bay. Its four wires would have
  fitted. The mode is read before the rocket is raised, and the lamp, the sounder and the telemetry repeat it. Ériú keeps
  the extension, because its panel is on the av-bay.
- Changed: `current-system.md`, the propulsion boundary, the access panel brief, the behaviour map and the recovery
  logic. 05-can in shared-circuits says which board carries the 120 Ω.
- No change to Burrito or Churro.

## 1 January 2027: two of the day's lines made exact (D-31Dec.3, D-31Dec.4)

- D-31Dec.3 said that an e-reg which stops hearing Fajita closes its valve. That holds on the pad. In flight a closed
  valve starves the engine, so what the valve does there is James's to say, like the vents.
- D-31Dec.4 gave 12.8 mm for the fuel tank's pipe. That's with Salsa's arm key as a signal. As decided (D-14Dec.10) the
  key carries Salsa's 25 A, and then it's 14.1 mm. It still fits the 15.
- `docs/calculations/cable-pipe.py` also counts both e-regs between the tanks now: 22 wires in the fuel tank's pipe, and
  13.7 mm, or 12.2 with the key as a signal.

## 1 January 2027: circuit 1 on the Micro-Fits is settled

- Molex's drawing for the right-angle header (SD-43045-001 rev H) was the last one nobody had looked at. Seán got the
  file. Its *PCB layout: component side* puts circuit 1 in the row next to the peg. Turned to face the same way, all four
  of our sockets agree with it, pin for pin and at the peg: J401, J602 and J603 on Churro, and the pyro outputs, J6601,
  on Burrito.
- So pack + and GND are where the plug's own numbers put them. Nothing changes on the boards.

## 1 January 2027: PROP is four feeds (D-1Jan.2)

- Fajita's first two pull requests merged today. The first one gives the valve servos a wire of their own from the
  actuator pack, with a 25 A slow fuse and a key on the access panel. Fajita and the two e-regs each get a small fused
  wire for the board, and an e-reg's vents run from that one.
- Here it was still one PROP feed with a 20 A fuse, from 14 December. D-1Jan.2 replaces that.
- Also out of date since 14 December: `current-system.md` still called PROP at 2S provisional. D-14Dec.13 settled it.
- Changed: `current-system.md`, the propulsion boundary, the power contract, the Foinse and connector chapters and the
  system tour.
- No change to Burrito or Churro.
