#!/usr/bin/env python3
"""Apply the 1 December decisions to Burrito's sheets: D-1Dec.2 (comms branch on by default), D-1Dec.3 (boundary
parts out), D-1Dec.5 (C1006, J102 pins 5/6), D-1Dec.6 (CAN peer LEDs), D-1Dec.9 (USB data only), D-1Dec.10 (channel 3
on the recovery arm), and D-1Dec.11's checked consequence (TPS1H100 DIAG_EN to GND, TI SLVSCM2D: "Connect to device
GND if not used"; the sense pin is unused since D-27Nov.2).

    python3 tools/apply_1dec.py                 # dry run: what would change, per sheet (writes nothing)
    python3 tools/apply_1dec.py --apply         # edit the sheets in place, git rm the two emptied sheets
    python3 tools/apply_1dec.py --apply --board DIR   # edit a copy of the sheets in DIR instead

Close KiCad first. Run on a clean branch. Same method as tools/apply_power_squash.py.
Afterwards: python3 tools/netcheck.py --diff <old sheets> <new sheets>; KiCad ERC; Update PCB from Schematic.

Choices this script makes inside the decisions (each named in the log and the commit):
- FLIGHT_COMMS_EN's pull-up R1205 goes to FLIGHT_3V3, the fallback D-1Dec.2 names: at 4V_PRE, PC6 would sit at
  ST's FT limit (VDD + 4.0 V, DS14258 Table 17) while FLIGHT_3V3 is still down at power-up. R1207 and R1502 (the two
  pull-downs on the old COMMS_BRANCH_EN) go, so U1501's EN is FLIGHT_COMMS_EN alone.
- R4614-R4617 (470 ohm on SPI) stay: Seeed's Wio-LR2021 PCB guide asks for them, D-1Dec.3's condition. R4618-R4620 go.
- EXT_IO2 takes PC0 (pad 15). PC13 (pad 7) stays quiet for the LSE erratum.
- The BOOT_3V3 pull-ups left (R1010 on BAT_SOURCE_PG, R1304 on BUCK_PG, R1405 on CORE_INPUT_PG) go to FLIGHT_3V3:
  only test points read those PG lines.
- CAN: the transceiver-side pull-ups to CAN_3V3 (R507, R508, R513, R514) go, so a driven line can't feed the switched
  rail while it is off; the FLIGHT_3V3 pull-ups (R504, R505, R506, R511, R512) stay. The TXUs' bypass caps go.
- CAN peer LEDs: CAN_PEER_LED on PE3 (pad 2), CAN2_PEER_LED on PE8 (pad 39); swap at placement if the pads suit.
"""
import argparse, subprocess, sys, copy
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'capture'))
sys.path.insert(0, str(HERE))
import kicadsch as K
import netcheck as N
from sexpr import children, first
from apply_power_squash import patch_pin_positions, pre_trim, free_net

BOARD = HERE.parent

EMPTY_SHEETS = ['01a-source-mux',    # D-1Dec.9: U1101, U1102 and their parts
                '06-outputs']        # D-1Dec.10: the staging latch U6001

PARTS = {
    # D-1Dec.9 and D-1Dec.2
    '01b-bootstrap': ['U1201', 'U1202', 'U1204', 'C1201', 'C1202', 'C1204', 'R1201', 'R1202', 'R1203', 'R1207'],
    '01comms-limit': ['R1502'],
    '01c-preregulator': ['TP37'],
    '04c-usb-service': ['U4401', 'R4403', 'R4407'],
    # D-1Dec.3
    '04b-uart-boundary': ['U4303', 'C4305'],
    '05-can': ['U502', 'U504', 'R507', 'R508', 'R513', 'R514', 'C503', 'C504', 'C507', 'C508'],
    '08-rail-diagnostics': ['U8001', 'C8005'],
    '07-churro-aux': ['U7002', 'C7003'],
    '04f-radio-module': ['R4618', 'R4619', 'R4620'],
    # D-1Dec.10
    '06a-arm-boundary': ['J6102', 'F6102', 'R6103', 'R6104', 'R6106', 'R6108'],
    '06pyro3': ['U6502', 'C6502', 'R6503'],
    # test points with their nets
    '10-test-points': ['TP21', 'TP29', 'TP30'],
}

FREE = ['NEW_FLIGHT_CLEAR_REQUEST', 'STAGE_INHIBIT_LATCHED', 'STAGING_ARM_SENSE', 'STAGE_ARM_INVALID',
        'CC_BAT_VALID',
        # orphans: every pin they served is gone
        'STAGE_ELIGIBLE', 'STAGING_ARM_FEED', 'BAT_VALID', 'USB_PRESENT', 'USB_LIMITED', 'MUX_SOURCE_STATUS']

RELABEL = {
    'LOGIC_SELECTED': 'VBAT_PROTECTED',            # D-1Dec.9: the buck takes VBAT_PROTECTED directly
    'BOOT_3V3': 'FLIGHT_3V3',                      # the PG pull-ups left on it
    'COMMS_BRANCH_EN': 'FLIGHT_COMMS_EN',          # D-1Dec.2: FLIGHT_COMMS_EN drives U1501 EN directly
    'USB_PRESENT_DIV': 'USB_VBUS_PRESENT',         # D-1Dec.3 / .9: the divider goes straight to comms PA1
    'CAN_TX_ISO': 'CAN_TX', 'CAN_RX_ISO': 'CAN_RX', 'CAN_STB_ISO': 'CAN_STB',
    'CAN2_TX_ISO': 'CAN2_TX', 'CAN2_RX_ISO': 'CAN2_RX', 'CAN2_STB_ISO': 'CAN_STB',
    'VEHICLE_VBAT_SCALED': 'ADC_VEHICLE_VBAT', 'FLIGHT_3V3_SCALED': 'ADC_FLIGHT_3V3',
    'PYRO_RAIL_SCALED': 'ADC_PYRO_RAIL',
    'CHURRO_SCL': 'EXT_SCL', 'CHURRO_SDA': 'EXT_SDA',
    'LORA_RESET_N_MOD': 'LORA_RESET_N', 'LORA_BUSY_MOD': 'LORA_BUSY', 'LORA_DIO1_MOD': 'LORA_DIO1',
    'STAGING_ARMED_VBAT': 'RECOVERY_ARMED_VBAT',   # D-1Dec.10: R6510 on the recovery arm
    'PYRO3_HS_ENABLE': 'PYRO3_FIRE',               # D-1Dec.10: PYRO3_FIRE drives U6504 IN directly
    'STAGE_ARM_DIV': 'GND',                        # D-1Dec.10: U6103's staging input tied off
}

# One pin's own label, renamed: (sheet, ref, pin, old, new)
PIN_LABELS = [
    ('01b-bootstrap', 'R1205', '2', 'GND', 'FLIGHT_3V3'),          # D-1Dec.2: pull-down becomes the pull-up
    ('07-churro-aux', 'R7005', '1', 'FLIGHT_3V3', 'EXT_3V3'),      # D-1Dec.3: I2C4 pull-ups on the port's rail
    ('07-churro-aux', 'R7006', '1', 'FLIGHT_3V3', 'EXT_3V3'),
    ('06pyro1', 'U6304', '12', 'FLIGHT_3V3', 'GND'),               # DIAG_EN to GND (TI SLVSCM2D)
    ('06pyro2', 'U6404', '12', 'FLIGHT_3V3', 'GND'),
    ('06pyro3', 'U6504', '12', 'FLIGHT_3V3', 'GND'),
    ('01-power', 'J102', '5', 'EXT_IO1', 'EXT_IO2'),               # D-1Dec.5: pins 5 and 6 swap
    ('01-power', 'J102', '6', 'EXT_IO2', 'EXT_IO1'),
]

# Flight MCU pads that lose their no-connect flag and take a net: (pad, net, side)
NEW_PINS = [('2', 'CAN_PEER_LED', -1), ('39', 'CAN2_PEER_LED', -1), ('15', 'EXT_IO2', +1)]

# CAN peer LEDs on 05-can (D-1Dec.6): (net, resistor, LED, x0, y)
LEDS = [('CAN_PEER_LED', 'R518', 'D503', 45.72, 289.56), ('CAN2_PEER_LED', 'R519', 'D504', 45.72, 457.2)]

VALUES = {('44-master-enable', 'C1006'): {'Value': '4.7u 16V X7R', 'MPN': '4.7u 16V X7R'}}   # D-1Dec.5

TEXTS = {   # (sheet, old text) -> new text; None removes the note
    ('01-power', "(a reset aloft), C1007 keeps BAT_SHDN_N and, through J102.5 (EXT_IO1)"):
        "(a reset aloft), C1007 keeps BAT_SHDN_N and, through J102.6 (EXT_IO1)",
    ('01b-bootstrap', 'Comms enable = BAT_VALID ? FLIGHT_COMMS_EN : USB_PRESENT.'):
        'Comms enable: FLIGHT_COMMS_EN, pulled up by R1205 (on by default); the flight MCU pulls it low, open-drain, '
        'to shed or retry (D-1Dec.2).',
    ('01b-bootstrap', 'Battery-valid threshold ~5.48 V rising. USB divider = 0.5714. Threshold tolerances, ramps and glitches still need proof.'):
        'USB carries data only (D-1Dec.9). R1208 / R1209 (0.5714) scale VBUS to USB_VBUS_PRESENT, comms PA1 (pad 15).',
    ('01b-bootstrap', 'Lets the board start before firmware is running, then hands the appropriate power controls to the flight MCU.\n'
                      'Connects to: Battery/USB status -> comms power enable; 4V_PRE level -> core input enable. Feeds the held flight path, comms limiter and the inter-MCU status link.'):
        'Lets the board start before firmware is running, then hands the power controls to the flight MCU.\n'
        'Connects to: 4V_PRE level -> core input enable; FLIGHT_COMMS_EN -> comms limiter; VBUS divider -> comms MCU.',
    ('01c-preregulator', 'Efficiently reduces the selected input to about 4 V before the quieter 3.3 V regulators.\n'
                         'Connects to: 01a source selector -> 01d held flight input, 01comms-limit and 01optional-limit. This is a shared supply, not redundant power.'):
        'Efficiently reduces the battery input to about 4 V before the quieter 3.3 V regulators.\n'
        'Connects to: VBAT_PROTECTED (01-power) -> 01d held flight input and 01comms-limit. This is a shared supply, not redundant power.',
    ('01c-preregulator', 'Feedback senses the real output node. Minimum USB input/dropout, effective output capacitance and conducted/radiated noise still require tests.'):
        'Feedback senses the real output node. Minimum battery input/dropout, effective output capacitance and conducted/radiated noise still require tests.',
    ('01comms-limit', 'Removable output link follows the latch-off switch. Local input/output bypass, enable pull-down and output bleed shown explicitly.'):
        'Removable output link follows the latch-off switch. Local input/output bypass and output bleed shown explicitly; '
        'the enable is FLIGHT_COMMS_EN, pulled up on 01b (D-1Dec.2).',
    ('01comms-limit', 'Connects to: 01c 4 V supply and 01b comms permission -> 01comms-ldo.'):
        'Connects to: 01c 4 V supply and FLIGHT_COMMS_EN (01b, on by default) -> 01comms-ldo.',
    ('04b-uart-boundary', 'Includes the flight-requested comms reset, battery-valid and USB-present status, not just UART data.'):
        'Includes the flight-requested comms reset, not just UART data. USB-present reaches the comms MCU from 01b (D-1Dec.3).',
    ('04b-uart-boundary', 'POWER STATUS: two indications out. Channel 4 is unused: USB_CONFIG_OK is dropped (D-21Nov.14).'): None,
    ('04c-usb-service', 'U4401 limit fixed by R4403 60.4k: 387-491 mA from attach (D-6.5); strict hosts may need a powered hub.'): None,
    ('04c-usb-service', 'Enumeration, configured-current policy, cable ESD and USB signal integrity still require first-PCBA tests.'):
        'Enumeration, cable ESD and USB signal integrity still require first-PCBA tests.',
    ('04c-usb-service', 'Lets a laptop power service logic and exchange data with the comms MCU.\n'
                        'Connects to: USB-C -> current-limited logic input on 01a, and protected USB data -> U401.'):
        'Lets a laptop exchange data with the comms MCU; USB powers nothing (D-1Dec.9).\n'
        'Connects to: USB-C -> protected USB data -> U401; VBUS -> R1208 / R1209 sense on 01b. A bench board needs a pack or a supply on J101.',
    ('04c-usb-service', 'USB-C SERVICE / DATA PROTECTION / CURRENT POLICY'): 'USB-C SERVICE / DATA PROTECTION',
    ('04f-radio-module', '470-ohm values are initial damping choices; verify SPI edge/timing margin on the first PCBA.'):
        "R4614-R4617: 470 ohm on the four SPI lines, as Seeed's Wio-LR2021 PCB guide asks; BUSY, DIO1 and NRESET wire direct (D-1Dec.3).",
    ('04f-radio-module', 'Connects to: Comms SPI/status signals through 04e ->'): 'Connects to: Comms SPI and status pins ->',
    ('05-can', 'The switched rail and TXU stop signal back-powering.'):
        "The TCAN3413's logic pins are high impedance unpowered (TI SLLSFS8A), so FDCAN wires direct, pulled up on FLIGHT_3V3 (D-1Dec.3).",
    ('05-can', 'Flight CAN pins -> switched transceivers ->'): 'Flight CAN pins -> transceivers on a switched rail ->',
    ('05-can', 'Both transceivers share CAN_3V3 (PB1) and standby (PE10).'): 'Both transceivers share CAN_3V3 (PD10) and standby (PD15).',
    ('06a-arm-boundary', 'Feeds each pyro group from ENERGY_TAP through its own fuse and external arm switch, and senses the armed voltage.\n'
                         'Connects to: ENERGY_TAP (01-power) -> F6101 / F6102 -> J6101 / J6102 -> RECOVERY_ARMED_VBAT (06pyro1, 06pyro2) and STAGING_ARMED_VBAT (06pyro3); arm sense -> PE13 / PE15.'):
        'Feeds the three pyro channels from ENERGY_TAP through one fuse and the external arm switch, and senses the armed voltage.\n'
        'Connects to: ENERGY_TAP (01-power) -> F6101 -> J6101 -> RECOVERY_ARMED_VBAT (06pyro1, 06pyro2, 06pyro3); arm sense -> flight MCU (D-1Dec.10).',
    ('06a-arm-boundary', "F6101 / F6102: Littelfuse 0451004.MRL, 4 A fast-acting NANO2, one per arm feed so a staging short cannot open recovery's fuse (D-2Nov.2).\n"
                         'A 2 A firing pulse is half the rating and cannot open it; both recovery channels at once are 4 A, at the rating.\n'
                         "J6101: Molex Mini-Fit Jr. 39281023 (4.2 mm, 9 A); J6102: JST VH B2P-VH (3.96 mm, 10 A) (D-21Nov.12).\n"
                         "Two families: neither takes the other's plug, Churro J701's Micro-Fit, the GH enable loops or J101's Nano-Fit."):
        'F6101: Littelfuse 0451004.MRL, 4 A fast-acting NANO2, on the one arm feed (D-1Dec.10).\n'
        'A 2 A firing pulse is half the rating and cannot open it; two channels at once are 4 A, at the rating; three at once would exceed it.\n'
        'J6101: Molex Mini-Fit Jr. 39281023 (4.2 mm, 9 A) (D-21Nov.12).\n'
        "It takes none of Churro J701's Micro-Fit, the GH enable loops or J101's Nano-Fit.",
    ('06a-arm-boundary', 'OPEN: the arm switches; F6101 / F6102 breaking capacity against the pack.'):
        'OPEN: the arm switch; F6101 breaking capacity against the pack.',
    ('06a-arm-boundary', 'STAGE_ARM_INVALID (U6103 OUTB) -> R6108 -> PE15, read inverted; it is also the staging latch D input on 06-outputs.'):
        "U6103's second input (INB) is tied to GND and OUTB left open: no staging arm (D-1Dec.10).",
    ('06pyro3', '1  HIGH-SIDE REQUEST: PYRO3_FIRE AND STAGE_ELIGIBLE (U6502)'): '1  HIGH-SIDE REQUEST: PYRO3_FIRE DIRECT TO U6504 IN',
    ('06pyro3', 'PYRO3 / STAGING DOMAIN'): 'PYRO3 / RECOVERY DOMAIN',
    ('06pyro3', 'Shows the two switched sides for the staging channel: PE12 through the latch AND gate drives the high side, PD14 the low side.\n'
                'Connects to: STAGING_ARMED_VBAT (06a), STAGE_ELIGIBLE (06-outputs) and the flight MCU -> J6601 load pair on 06b; current report -> 06c.'):
        'Shows the two switched sides for channel 3, a plain third channel on the recovery arm (D-1Dec.10): PYRO3_FIRE drives the high side.\n'
        'Connects to: RECOVERY_ARMED_VBAT (06a) and the flight MCU -> J6601 load pair on 06b.',
    ('06pyro1', 'Connects to: RECOVERY_ARMED_VBAT (06a) and the flight MCU -> J6601 load pair on 06b; current report -> 06c.'):
        'Connects to: RECOVERY_ARMED_VBAT (06a) and the flight MCU -> J6601 load pair on 06b.',
    ('06pyro2', 'Connects to: RECOVERY_ARMED_VBAT (06a) and the flight MCU -> J6601 load pair on 06b; current report -> 06c.'):
        'Connects to: RECOVERY_ARMED_VBAT (06a) and the flight MCU -> J6601 load pair on 06b.',
    ('07-churro-aux', 'Supplies limited 3.3 V power and a controlled monitoring bus to Churro and the local current monitor.\n'
                      'Connects to: FLIGHT_3V3 + flight I2C -> J102 (6-pin GH) and INA228 on 07a.'):
        'Supplies limited 3.3 V power and the flight I2C4 bus to the external port and the local current monitor.\n'
        'Connects to: FLIGHT_3V3 + flight I2C4 -> J102 (6-pin GH) and INA228 on 07a; EXT_IO2 -> flight PC0 (pad 15).',
    ('07-churro-aux', 'The switch opens the connector conductors when AUX is off. Partial-ramp isolation still needs bench proof.'):
        "I2C4 wires straight to J102; R7005 / R7006 pull up to EXT_3V3, so an unpowered port isn't fed through its bus pins (D-1Dec.3).",
    ('08-rail-diagnostics', 'Three rails -> resistor dividers -> power-off signal switches -> flight ADC.'): 'Three rails -> resistor dividers -> flight ADC.',
    ('08-rail-diagnostics', 'All four analog switches enable only with FLIGHT_3V3; the fourth (pins 11 / 12) is unused since the servos went (D-19Nov.2). Verify injection, leakage, settling and ADC calibration on the first PCBA.'):
        'With the flight MCU off each divider holds its ADC pin to 1.66 V and 0.2 mA at most, so no switch (D-1Dec.3). Verify leakage, settling and ADC calibration on the first PCBA.',
    ('08-rail-diagnostics', 'RAIL VOLTAGE DIVIDERS / UNPOWERED ADC BOUNDARY'): 'RAIL VOLTAGE DIVIDERS',
    ('44-master-enable', '100nF is an edge filter, not a guaranteed debounce circuit.'):
        'C1006 4.7 uF with R1006 rides through a chattering loop for about 42 ms (D-1Dec.5).',
    ('44-master-enable', 'USB may still power service logic.'): 'USB powers nothing (D-1Dec.9).',
    ('10-test-points', 'PYROx_FIRE / GATE / LS_SELECT, STAGE_ELIGIBLE, PYRO3_HS_ENABLE (B-02).'): 'PYROx_FIRE / GATE / LS_SELECT (B-02).',
    ('Burrito', 'P3  Logic source mux / battery priority'): None,
    ('Burrito', 'P32  Staging reset latch'): None,
    ('Burrito', 'P36  PYRO3 / staging domain'): 'P36  PYRO3 / recovery domain',
}
for sh in ('06pyro1', '06pyro2', '06pyro3'):
    TEXTS[(sh, 'CS can reach 4.9 V: never connect it directly to the 3.3 V ADC. Analog closure on next sheet.')] = \
        'Current sense unused: DIAG_EN (pin 12) to GND, CS (pin 14) open (TI SLVSCM2D; D-1Dec.11).'
    TEXTS[(sh, '2  HIGH-SIDE ENERGY SWITCH / CURRENT REPORT')] = '2  HIGH-SIDE ENERGY SWITCH'
TEXTS[('05-can', '__new__')] = ('D503 / D504: peer-heard LEDs on PE3 (pad 2) and PE8 (pad 39). On while a valid frame from the far board '
                                'arrived in the last second;\nslow blink while the bus is up and nobody answers; off in flight (D-1Dec.6). '
                                'Which pad drives which bus: by placement.', (15.24, 490.22))


def chain(tree, p):
    """Pins and labels on the wire net through point p."""
    pts, used = K.connected_points(tree, p)
    pins = [(r, n) for r, s in K.symbols(tree).items() for n, q in N.sheet_pins(tree, s).items() if q in pts]
    labs = [l for k in ('global_label', 'label') for l in children(tree, k)
            if K.xy(l) in pts or any(K.on_segment(K.xy(l), a, b) for w, a, b in K.wires(tree) if w in used)]
    return pins, labs


def rename_pin_label(tree, sh, ref, pin, old, new, log):
    p = N.sheet_pins(tree, K.symbols(tree)[ref])[pin]
    pins, labs = chain(tree, p)
    assert pins == [(ref, pin)] and [l[1] for l in labs] == [old], (sh, ref, pin, pins, [l[1] for l in labs])
    labs[0][1] = new
    log.append(f'{sh}: {ref}.{pin} {old} -> {new}')


def pin_to_net(tree, sh, ref, pin, net, side, log):
    """Replace the no-connect flag on a pin with a 5.08 mm stub and a global label."""
    p = N.sheet_pins(tree, K.symbols(tree)[ref])[pin]
    assert K.remove(tree, lambda x: x[0] == 'no_connect' and K.xy(x) == p) == 1, (ref, pin)
    q = (round(p[0] + 5.08 * side, 2), p[1])
    K.add(tree, K.wire(p, q, sh, f'1dec.{ref}.{pin}'))
    K.add(tree, K.global_label(net, q, 0 if side > 0 else 180, sh, f'1dec.{ref}.{pin}'))
    log.append(f'{sh}: {ref}.{pin} no-connect -> {net}')


def add_led(tree, src, sh, net, rref, dref, x0, y, log):
    """R (as R9001) and LED (as D9001) from 09-indicators: net -> R -> LED anode, cathode to GND."""
    libs = first(tree, 'lib_symbols')
    for lid in ('Device:LED', 'Device:R'):
        if not any(s[1] == lid for s in children(libs, 'symbol')):
            libs.append(copy.deepcopy(K.lib_symbol(src, lid)))
    inst = K.sheet_path(tree)
    S = K.symbols(src)
    for tref, ref, cx, ang in (('R9001', rref, x0 + 13.97, 90), ('D9001', dref, x0 + 29.21, 180)):
        s = K.move_symbol(copy.deepcopy(S[tref]), (cx, y), ang)
        first(s, 'uuid')[1] = K.ident(sh, 'symbol', ref)
        for pr in children(s, 'property'):
            if pr[1] == 'Reference':
                pr[2] = ref
        for pth in K.walk(s, 'path'):
            pth[1] = inst
            first(pth, 'reference')[1] = ref
        for pn in children(s, 'pin'):
            first(pn, 'uuid')[1] = K.ident(sh, 'pin', ref, pn[1])
        K.add(tree, s)
    rp = N.sheet_pins(tree, K.symbols(tree)[rref])
    dp = N.sheet_pins(tree, K.symbols(tree)[dref])
    assert rp['1'][0] < rp['2'][0] and dp['2'][0] < dp['1'][0], (rp, dp)   # R left to right; LED anode left
    a = (x0, y)
    K.add(tree, K.wire(a, rp['1'], sh, f'led.{rref}.in'))
    K.add(tree, K.global_label(net, a, 180, sh, f'led.{rref}'))
    K.add(tree, K.wire(rp['2'], dp['2'], sh, f'led.{rref}.{dref}'))
    g = (round(dp['1'][0] + 5.08, 2), y)
    K.add(tree, K.wire(dp['1'], g, sh, f'led.{dref}.k'))
    K.add(tree, K.global_label('GND', g, 0, sh, f'led.{dref}.gnd'))
    log.append(f'{sh}: {net} -> {rref} 2.2k -> {dref} (green) -> GND at ({x0}, {y})')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--board', default=str(BOARD))
    a = ap.parse_args()
    board = Path(a.board)
    patch_pin_positions()
    log, trees, orig = [], {}, {}

    def tree(name):
        if name not in trees:
            trees[name] = K.load(board / f'{name}.kicad_sch')
            orig[name] = K.emit(trees[name])
        return trees[name]

    sheets = [f.stem for f in sorted(board.glob('*.kicad_sch')) if f.stem not in EMPTY_SHEETS + ['Burrito']]
    allrefs = {r for sh in sheets for r in K.symbols(tree(sh))}
    for _, r, d, *_ in LEDS:
        assert r not in allrefs and d not in allrefs, (r, d)

    nparts = 0
    for sh in EMPTY_SHEETS:
        refs = [r for r in K.symbols(tree(sh)) if not r.startswith('#')]
        log.append(f'{sh}: whole sheet goes ({len(refs)} parts: {" ".join(sorted(refs))})')
        nparts += len(refs)
    for sh, refs in PARTS.items():
        t = tree(sh)
        for r in refs:
            assert r in K.symbols(t), (sh, r)
            for pt in set(N.sheet_pins(t, K.symbols(t)[r]).values()):
                pre_trim(t, pt, r)
            lg = K.remove_part(t, r)
            nparts += 1
            log.append(f'{sh}: remove {r} ({len(lg)} wires/labels/flags stripped)')
    for sh in sheets:
        for n in FREE:
            free_net(tree(sh), n, log, sh)
    for sh, ref, pin, old, new in PIN_LABELS:
        rename_pin_label(tree(sh), sh, ref, pin, old, new, log)
    nl = 0
    for sh in sheets:
        for k in ('global_label', 'label'):
            for l in children(tree(sh), k):
                if l[1] in RELABEL:
                    l[1] = RELABEL[l[1]]
                    nl += 1
    log.append(f'relabelled {nl} labels')
    for pad, net, side in NEW_PINS:
        pin_to_net(tree('02-flight-mcu'), '02-flight-mcu', 'U201', pad, net, side, log)
    for net, r, d, x0, y in LEDS:
        add_led(tree('05-can'), tree('09-indicators'), '05-can', net, r, d, x0, y, log)
    for (sh, ref), vals in VALUES.items():
        for pr in children(K.symbols(tree(sh))[ref], 'property'):
            if pr[1] in vals:
                log.append(f'{sh}: {ref} {pr[1]} {pr[2]} -> {vals[pr[1]]}')
                pr[2] = vals[pr[1]]
    for (sh, old), new in TEXTS.items():
        t = tree(sh)
        if old == '__new__':
            K.add(t, K.text(new[0], new[1], sh, '1dec.note'))
            log.append(f'{sh}: note added')
            continue
        hits = [x for x in children(t, 'text') if old in x[1]]
        assert len(hits) == 1, (sh, old[:60], len(hits))
        if new is None:
            K.remove(t, lambda x, h=hits[0]: x is h)
            log.append(f'{sh}: note removed: {old[:50]}')
        else:
            hits[0][1] = hits[0][1].replace(old, new)
            log.append(f'{sh}: note: {old[:50]}')
    root = tree('Burrito')
    for sh in EMPTY_SHEETS:
        n = K.remove(root, lambda x, sh=sh: x[0] == 'sheet' and any(
            p[0] == 'property' and p[1] == 'Sheetfile' and p[2] == f'{sh}.kicad_sch' for p in x if isinstance(p, list)))
        assert n == 1, sh
        log.append(f'Burrito: sheet block {sh} removed')
    print('\n'.join(log))
    print(f'{nparts} parts removed (the two emptied sheets included); {2 * len(LEDS)} added.')
    if not a.apply:
        print('dry run: nothing written.')
        return
    for name, t in trees.items():
        if name in EMPTY_SHEETS or K.emit(t) == orig[name]:
            continue
        K.save(t, board / f'{name}.kicad_sch')
        print('wrote', name)
    for sh in EMPTY_SHEETS:
        f = board / f'{sh}.kicad_sch'
        if f.exists():
            try:
                subprocess.check_call(['git', '-C', str(board), 'rm', '-q', '-f', f.name])
            except Exception:
                f.unlink()
    print('written. Next: netcheck --diff, KiCad ERC, Update PCB from Schematic.')


if __name__ == '__main__':
    main()
