# Burrito Rev A, Lens A (power and protection): findings

Ogma2 `main` at 1c1bcbf (9 Dec 2026 20:09 UTC). Board coordinates are KiCad's (mm, y down). Datasheets were read on ti.com and st.com; every claim from one names it.

| ID | Severity | Where | What is wrong | Evidence (file and line, datasheet page) | How sure, 1–5 | The smallest check that would settle it |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | S2 | `VBAT_SHUNT_IN`, U101 pins 17–18 to R7101 pad 1. Vias at (133.905, 166.32) and (131.155, 154.47); L3 track from (133.905, 166.32) to (131.155, 154.47). | Observed: the eFuse output reaches the shunt through one 0.3 mm track: 13.0 mm on L3 (In2.Cu, 15.2 µm copper), about 2 mm of 0.3 mm on L1, and two 0.3 mm vias. The two `VBAT_SHUNT_IN` pours on L1 don't touch, and the net has no other copper. That track carries all the logic power. Observed: the `LOGIC_FEED` netclass asks for 1.0 mm. The layout brief asks for ≥1.0 mm, and twice that on the 0.5 oz inner layers. D-23Nov.31 put U101's output to R7101 on L1. Inferred: about 49 mΩ, so about 30 mV at the ~0.6 A worst normal load. U101 limits at 6 A, so an overload between about 1.5 A and 6 A cooks or opens this buried track before U101 acts (Onderdonk: about 1.3 A for 1 s, about 6 A for 50 ms). Inferred: the 4 Dec router drew it at its default width. The "safety pass" for 6 A and 4 V feed copper (project-log 3 Dec) left no record. | `Burrito.kicad_pcb`:182420–182450 (segments, width 0.3, In2.Cu); Gerber `Burrito-In2_Cu.g2`:2797–2803 (D31 = C,0.300); stack-up `Burrito.kicad_pcb`:74–77 (In2.Cu 0.0152 mm); `Burrito.kicad_pro`:626, 822–823 (LOGIC_FEED, track 1.0); `docs/briefs/layout-brief.md`:255, 265; `decisions.md`:104 (D-23Nov.31); R1005 3 kΩ, I(OL) = 18 / R(ILIM) kΩ, SLVSE94G eq. 5, p.22. | 5 that it is drawn so; 3 on the harm | Before paying: open the net in KiCad, which takes a minute. On a delivered board: hold VBAT_PROTECTED at 2 A for 60 s and put a thermal camera on x 133.4, y 156–166. |
| A2 | S3 | The other `LOGIC_FEED` and `SRC_6A` links | Observed: 4V_PRE leaves the buck's L1 pour through one via at (125.57, 150.15). It runs on L6 at 0.6 mm and enters U1401 pin 5's own 1.2 mm² island through one via. VBAT_PROTECTED runs from R7101 pad 2 to U1301's VIN on L3 at 1.0 mm, through single vias at (128.12, 145.55), (123.62, 146.65) and (122.32, 152.45). ENERGY_TAP runs from Q101's drain to U101's IN through one via at (129.05, 168.32). The pyro feed to F6101 runs on L3 at 2.0 mm for about 55 mm, with one via at each end, (125.75, 168.52) and (158.1, 150.87). The brief asks SRC_6A for ≥4.0 mm on L1 and L4 in parallel. Inferred: fine at normal load (logic ≤0.9 A, about 2 A pulses per pyro channel). Marginal with three channels at once, or a shorted output held at F6101's 4 A. | Copper islands from my parse of `Burrito.kicad_pcb` (pads, tracks and fills joined per layer); `docs/briefs/layout-brief.md`:262, 265. | 4 on geometry; 2 on harm | Shorted-output bench test into an inert load at F6101's rating, with a thermal camera on the L3 run and its two end vias. |
| A3 | S3 | U1401 (LM73100) OVLO: R1401 26.7 kΩ over R1402 10 kΩ on `CORE_OV_DIV` | Inferred: OVLO trips at 4.34–4.49 V on 4V_PRE and re-enables only below 3.95–4.10 V. The buck holds 4V_PRE at 4.00 V ±about 1.2%, so 3.95–4.05 V. After any OV trip, the flight core can stay off until 4V_PRE falls, which means a power cycle. C1403 covers about 1 ms. A trip needs more than 8% overshoot, so it is rare. | SNOSDC0A p.6 (OVLO rising 1.183–1.223 V, falling 1.076–1.116 V); SLVSGL3 p.7 (V_FB 1.0 V ±1%); R1301/R1302 30k/10k. | 4 on arithmetic; 2 on a trigger | First board: pull `CORE_OV_DIV` above 1.25 V through 1 kΩ, let go, and see whether CORE_HELD_4V comes back. |
| A4 | S3 | U1401 pin 7 (DVDT): C1402 47 nF, no series resistor (`CORE_SLEW` = C1402.1, U1401.7 only) | Observed: TI recommends 100 Ω in series when C_dVdT > 10 nF and gives no reason. Unknown: if the resistor protects the gate's turn-off, reverse blocking in a 4V_PRE dip could be slower, and C1403 could feed 4V_PRE and shorten the hold-up. Observed: the slew is 2000 / 47 000 V/ms, so CORE_HELD_4V rises in about 94 ms. | SNOSDC0A §7.3.4.1, p.19, eq. 4; t_RCB 1 µs, p.7. | 3 that it deviates; 1 on the effect | Bench: drop VBAT_PROTECTED with the flight rail loaded, and scope 4V_PRE, CORE_HELD_4V and FLIGHT_3V3. Or ask on TI E2E. |
| A5 | S3 | U1401 pin 9 (IMON): R1406 10 kΩ, read by nothing (`CORE_IMON` = R1406.1, U1401.9) | Inferred: the pin gives 1.53–2.07 V/A. That passes TI's 1.5 V recommended maximum above about 0.8 A, and the 1.8 V absolute maximum above about 1 A. A FLIGHT_3V3 overload holds U1701 at its 1.5–1.9 A limit, which puts 2.3–3.9 V on IMON. TI says to ground an unused IMON, or to clamp it with a 1.8 V Zener. | SNOSDC0A p.4 (IMON 1.8 V max), p.6 and p.20 (G_IMON 153–207 µA/A; V_IMON ≤1.5 V; 1.8 V Zener); SBVS282 Electrical Characteristics (I_LIM 1.5 / 1.7 / 1.9 A, read via TI's translation ZHCSFW2). | 4 | Settled on paper. The choice left is R1406's value, or 0 Ω. |
| A6 | S3 | U501 (TPS2553DBVR-1, R502 210 kΩ) feeds both TCAN3413s (U503 and U505 on `CAN_3V3`) | Observed: the limit is 110–151 mA. Two transceivers driving dominant into 60 Ω draw up to 2 × 55 mA plus VIO. One bus fault at ±25 V draws 130 mA. Past the 3–11 ms deglitch, the -1 part latches off and both buses drop until PD10 is cycled. So a fault in Salsa's harness takes the Fajita link down too: that follows from D-5Nov.3's shared limiter. The budget allows 80 mA for CAN. | SLVS841G p.16–17 (I_OS equations), p.7 and p.14 (deglitch, latch); SLLSFS8A Electrical Characteristics (I_CC dominant 42 / 55 mA at 60 Ω; 130 mA with a bus fault); `docs/architecture/justifications/power-domains.md`:111. | 3 | Bench: both buses at full load with error frames. Then short CAN2 H to 12 V through 1 Ω and watch bus 1. |
| A7 | S3 | U101 UVLO (R1001 100 kΩ over R1002 22.1 kΩ) against sag during a fire | Observed: U101 turns off at 6.02–6.35 V at J101. Inferred: the pyro current comes from the same pack, before U101. Three channels at about 2 A each, through a cold, nearly empty pack (about 3.4 V/cell), its lead, J101 and Q101, can sag below that point. The logic would then drop for longer than C1403's ~1 ms, during a deployment. | SLVSE94G p.6 (V_UVLOF 1.09–1.15 V); D-9Dec.4 (1.99 A limit per channel). | 2 | Bench: a 6.8 V supply through about 100 mΩ, fire three inert loads together, and watch VBAT_BURRITO_INPUT and FLIGHT_3V3. |
| A8 | S3 | Reversed pack at J101: U101 pin 6 (UVLO) and pin 7 (OVP) | Inferred: at −8.4 V the dividers put −1.52 V on UVLO and −1.12 V on OVP, and the absolute minimum is −0.3 V. R1001 and R1003 hold the current to about 80 µA and 120 µA, and TI's own figure takes these dividers from IN_SYS, so the pins probably survive. 02-power.md says Q101 blocks a reversed pack. | SLVSE94G p.5 (UVLO and OVP −0.3 V min), p.20 (blocking-FET topology); `docs/architecture/02-power.md`:64–67. | 2 | Ask on TI E2E, or put −8.4 V limited to 50 mA on one board. |
| A9 | S3 | U1301 output: C1403 1000 µF polymer and C1705 47 µF sit in parallel with C1305/C1306 through U1401's 28 mΩ | Inferred: about 1.15 mF hangs on the module's output, against a 33–40 µF minimum. TI says the internal compensation is tuned for "a certain range of output capacitance" and gives no maximum. It is probably stable at lower bandwidth, but nothing shows it. | SLVSGL3 p.26, p.16 Table 8-1. | 2 | First board: a 0.1 → 0.6 A load step on 4V_PRE with C1403 charged; look for ringing. |
| A10 | S3 | The docs against the CAD | Observed: R1701 and R1801 are 32 kΩ, and 02-power.md says 31.9 kΩ. Both rails sit at 3.360 V, not 3.352 V; the margins move 8 mV, which is harmless. 02-power.md still lists the NOR as lost in a dip under 1 ms, but since D-27Nov.2 the NOR sits on FLIGHT_3V3 behind C1403. C1005's value field says 16 V. Its LCSC part C14860 is a CL31B106KAHNNNE, which is 25 V by Samsung's code (inferred). | `01flight-ldo.kicad_sch`:2626; `01comms-ldo.kicad_sch`:2415; `output/fab-2026-12-08/jlc/Burrito-BOM-JLC.csv`:77; `docs/architecture/02-power.md`:124, 133; `hardware/burrito/jlc-stock.md` (C14860). | 5 | Correct the text. |

## Checked and found fine

- **Board against schematic.** KiCad 10's DRC has 0 schematic-parity items and 0 unconnected items (`output/fab-2026-12-08/drc.json`, 19:55 9 Dec).
- **U101 (TPS26630) pin map.** All 24 pins and the pad match SLVSE94G Table 5-1. IN (1, 2) is ENERGY_TAP and IN_SYS (5) is VBAT_BURRITO_INPUT. MODE (11) is on GND, for auto-retry. PowerPAD 25 has nine vias.
- **Q101 and Q102 against TI's blocking-FET circuit (SLVSE94G p.20).** Q101's source is on IN_SYS, its drain on IN and its gate on B_GATE. Q102 (2N7002) has its drain on B_GATE, its source on IN_SYS and its gate on DRV. The 2N7002 meets TI's Q2 rules: V_GS ±20 V, V_DS ≥15 V, V_GS(th) ≤3 V.
- **Q101 ratings.** The CSD18532Q5B is rated 60 V V_DS and ±20 V V_GS, against B_GATE − IN_SYS of 8.3–14 V. R_DS(on) is 2.5 / 3.2 mΩ at 10 V (SLPS322; SLVSE94G p.7).
- **U101 thresholds.**
  - UVLO turns on at 6.50–6.76 V and off at 6.02–6.35 V.
  - OVP trips at 8.81–9.17 V, above the 8.4 V pack and Churro's 8.4 V.
  - The limit is 6.0 A ±7%.
  - The retry time is 648 ms.
  - SHDN switches at 2 V rising and 0.8 V falling. The enable gives it 3.0 V and the hold about 3.0 V.
  - IMON gives 27.9 µA/A × 10 kΩ × 6 A = 1.7 V, under the 5.5 V maximum.
  - With 22 nF on dVdT, the output slews at about 2.3 V/ms.
- **U1002 (LM4040) and its feed.** Pin 1 is the cathode and pin 2 the anode, as in SNOS633 Table 4-1. From 6.0 to 8.4 V, 0.11–0.36 mA is left for the shunt after SHDN's 22.1 kΩ load, above its 60 µA minimum.
- **The hold diodes.** D1003 and D1004 have the cathode on pad 1 (symbol: K = 1), so pad 1 sits on BAT_SHDN_N and EXT_IO1. J103's 3.0 V can't reach PE14, and Churro can't drive the hold node.
- **U1301 (TPSM63603E) pin map.** All 30 pins match SLVSGL3 Table 6-1.
  - EN/SYNC is tied to VIN; its absolute maximum is 40 V.
  - SW is open.
  - CBOOT and RBOOT are open, which keeps the internal 100 Ω (p.21).
  - VLDOIN is on VOUT, inside 3.4–12.5 V.
  - VCC has its 1 µF.
- **U1301 settings.**
  - FB: 30 kΩ over 10 kΩ gives 4.00 V, with RFBB = 10 kΩ as Table 8-1 asks.
  - RT: 16.5 kΩ gives 800 kHz.
  - Input: 22 µF plus 100 nF, against 2 × 4.7 µF asked.
  - Output: 2 × 47 µF X6S, about 75 µF at 4 V, against about 33 µF needed.
  - Start-up needs VIN ≥3.95 V; U101 releases above 6.5 V.
- **U1401 (LM73100) pin map.** All pins match SNOSDC0A, and pin 10 (DNC) is open.
- **U1401 settings.**
  - EN/UVLO turns on at 3.55–3.67 V of 4V_PRE and off at 3.23–3.35 V.
  - PGTH is at 3.55–3.67 V.
  - Inrush into C1403 is about 49 mA.
- **The held core.**
  - Reverse current from OUT is always blocked (p.15), so C1403 can feed only U1701 and R1403/R1404.
  - 1000 µF from 4.0 to 3.55 V at 400 mA lasts about 1.1 ms (0.9–1.35 ms at ±20%), as 02-power.md says.
  - The LDO's dropout (≤200 mV at 1 A) leaves the headroom that needs.
  - C1403 is rated 6.3 V, against U1401's 4.4 V trip.
- **U1701 and U1801 (TPS7A91) pin map.** Both match SBVS282: SS_CTRL is on GND, EN on IN, and the thermal pad on GND with 2 vias.
- **U1701 and U1801 settings.**
  - 0.8 V × (1 + 32/10) = 3.36 V.
  - The input has 47 µF, against the ≥10 µF asked.
  - NR/SS has 100 nF and the feed-forward 10 nF.
  - The 1.5 A minimum current limit is well above the load.
- **TPS2553 limits (SLVS841G equations).**
  - R1504 66.5 kΩ gives 354–444 mA.
  - R502 and R7004, 210 kΩ, give 110–151 mA.
  - FLIGHT_COMMS_EN sits at 2.75 V, against V_IH 1.1 V.
  - IN is at most 4.0 V, against 6.5 V.
  - I_REV is ≤1 µA, so EXT_3V3 on J102 can't feed FLIGHT_3V3.
- **U7101 (INA237) against SBOSA20A.**
  - Pins match.
  - A0 = A1 = GND gives 0x40, which doesn't clash with Churro's 0x41, 0x44, 0x48, 0x49 or 0x20.
  - At 6.55 A full scale, the 5 mΩ shunt gives 32.8 mV, inside ±163.84 mV (ADCRANGE 0).
  - SHUNT_CAL = 819 and POWER = 0.2 × CURRENT_LSB × POWER, as in `docs/firmware-interface.md`:410–413.
  - The 10 Ω input resistors and the 100 Ω on VBUS are under TI's 100 Ω.
  - IN± and VBUS are rated −0.3 to 85 V and may sit above VS, so 8.4 V with EXT_3V3 off is fine. SDA and SCL are rated to 6 V.
  - The monitor's supply is EXT_3V3, so it goes when the external port is off. firmware-interface.md accepts that monitoring can go.
- **Back-feed.**
  - USB_VBUS reaches only D4401, C4401, C4402 and R1208/R1209, which put ≤3.0 V on comms PA1. USB powers nothing.
  - J102 is not a power input: EXT_3V3 is an output behind U7001, which blocks reverse current.
  - With FLIGHT_3V3 dead, FLIGHT_COMMS_EN puts 2.75 V on PC6. PC6 is FT_h, checked in the repo on 2 Dec.
  - The ADC dividers put ≤1.55 V on an unpowered MCU.
  - The debug pads only bring the rails out (J2301 pin 1 FLIGHT_3V3, J4201 pin 1 COMMS_3V3).
- **Decoupling, U201.**
  - Six 100 nF and a 4.7 µF on VDD and VDDUSB.
  - VCAP pins 48 and 98 each have 2.2 µF.
  - VDDA and VREF+ have 2 × (1 µF + 100 nF), and VREF− is on GND.
  - VBAT has a BAT54, 100 µF and 100 nF.
- **Decoupling, U401.**
  - VDD has 100 nF per pin plus 4.7 µF.
  - VCAP has 2 × 2.2 µF.
  - VBAT (pin 1) is on COMMS_3V3.
  - VDDA has 2 × (1 µF + 100 nF).
  - These match ST's AN5711 rule, quoted on ST's forum, of 2.2 µF on each of two VCAP pins.
- **Ratings at 8.4 V and at a hot-plug clamped near 20 V by Churro's SMBJ12A.**
  - C1002, C1003, C1004 and C1303 are 50 V.
  - C1005 is 25 V and C1304 25 V.
  - C7101 and C7102 are 100 V.
  - The buck takes 36 V, the INA237 85 V, U101 67 V and Q101 60 V.
- **Standby drain with J103 open (inferred).** About 0.7 mA flows through the UV and OV dividers and the LM4040 branch. That is expected: J103 isn't a disarm, as the docs say.
- **Heat.** The buck loses about 0.3–0.4 W (inferred). The LDOs dissipate 0.26 W and 0.19 W. R7101 takes 0.18 W at 6 A, inside its 3 W rating.

## Could not check, and why

- **Buck loop stability with ~1.15 mF on the output.** I ran no simulation, and TI publishes no data above the minimum output capacitance.
- **STM32H5 FT-pin limits with VDD at 0.** I did not read DS14258's limits for comms PA1, PE14, PB8/PB9, PC0 and PC2. Only PC6 was confirmed, by the repo's 2 Dec reading.
- **Datasheets I didn't fetch.**
  - Nichicon PCW0J102MCO1GS (ESR and ripple).
  - CJ 2N7002 C8545: its C_iss, against TPS2663's ≤50 pF for Q2.
  - The C1304 part (C49118556).
  - BAS116 and BAT54 ratings.
  - PUI SMT-1028 coil current on FLIGHT_3V3.
  - Nano-Fit contact rating.
- **R7101's part.** LCSC C154688 is listed as LR2512-23R005F4, not the Vishay WSLP2512 in the value field. I did not check its rating.
- **A1's heating.** It is estimated from IPC-2221 and Onderdonk; I had no IPC-2152 inner-layer chart or measurement.
- **B_GATE during U101's thermal retry.** I did not read whether Q101 stays on; if it doesn't, pyro current flows through its body diode.
- **Churro's side.** U1001, its pull-down on EXT_IO1 and its TVS are not designed yet.
- **Zone fills.** I used the committed fills and did not refill them in KiCad. Copper islands come from my own parse of the board, cross-checked for A1 in the Gerber.
