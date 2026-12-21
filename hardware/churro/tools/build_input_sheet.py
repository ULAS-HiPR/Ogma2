"""Build c02-input.kicad_sch: Churro's 5 V umbilical input (D-14Dec.7, D-14Dec.11).

Connector J801 (charge pair only), fuse, TVS and bulk capacitor, feeding VBUS_5V to the three charge channels.
Shares the generator in build_charger_sheet.py. Run: python3 hardware/churro/tools/build_input_sheet.py
"""
from build_charger_sheet import build, uid, HERE

GND = 'GND'
PARTS = [
    ('J1', 'Connector_Generic:Conn_01x02', '43045-0200', 'Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal',
     50.8, 101.6, {'1': 'VIN_RAW', '2': GND},
     {'Note': 'J801, umbilical charge pair: keyed, latching, horizontal on a long edge (D-14Dec.1). Part with the vehicle owner'}),
    # Reverse protection (review A-1; Seán 19 Dec, "1. Oui"): a P-MOSFET in series. Reversed, its gate sits at its source
    # and its body diode is reverse-biased, so nothing conducts: nothing trips and nothing needs resetting. D401 and C401
    # sit after it and never see a reversal. Vishay Si7129DN: -30 V, +-20 V gate, 20 mOhm max at -4.5 V.
    ('Q1', 'Transistor_FET:Si7129DN', 'Si7129DN', 'Package_SO:Vishay_PowerPAK_1212-8_Single', 76.2, 76.2,
     {'5': 'VIN_RAW', '1': 'VIN_PROT', '2': 'VIN_PROT', '3': 'VIN_PROT', '4': 'VIN_GATE'},
     {'Note': 'Reverse polarity: off when the umbilical is reversed; on, 60 mV at 3.0 A (20 mOhm max at -4.5 V, Vishay). Gate rated +-20 V; D401 holds the source below 11 V'}),
    ('R1', 'Device:R', '10k', 'Resistor_SMD:R_0402_1005Metric', 50.8, 63.5, {'1': 'VIN_GATE', '2': GND},
     {'Note': 'Holds Q401\'s gate at ground'}),
    ('F1', 'Device:Fuse', '5A fast', 'Fuse:Fuse_Littelfuse-NANO2-451_453', 101.6, 88.9, {'1': 'VIN_PROT', '2': 'VBUS_5V'},
     {'Note': 'Three channels draw 3.0 A at most (ILIM 1.01 A each), 61 % of the rating (D-16Dec.5)'}),
    ('D1', 'Device:D_Zener', 'SMBJ6.0A', 'Diode_SMD:D_SMB', 152.4, 101.6, {'1': 'VBUS_5V', '2': GND},
     {'Note': 'TVS, 6.0 V stand-off, 6.67 V minimum breakdown: conducts on a supply set high, so F401 opens (D-14Dec.11). Q401 keeps a reversed supply from it'}),
    ('C1', 'Device:C_Polarized', '100u 35V', 'Capacitor_SMD:CP_Elec_6.3x7.7', 177.8, 101.6, {'1': 'VBUS_5V', '2': GND},
     {'Note': 'Bulk against the cable inductance on a hot plug'}),
    ('TP1', 'Connector:TestPoint', 'VBUS_5V', 'TestPoint:TestPoint_Pad_D1.0mm', 228.6, 101.6, {'1': 'VBUS_5V'},
     {'Note': 'Bench test point on the front, after F401 (D-15Dec.3)'}),
    ('#FLG1', 'power:PWR_FLAG', 'PWR_FLAG', '', 127.0, 81.28, {'1': 'VBUS_5V'}, {}),
    ('#FLG2', 'power:PWR_FLAG', 'PWR_FLAG', '', 127.0, 121.92, {'1': GND}, {}),
]
HIER = {'VBUS_5V': 'output'}
NOTES = ['The umbilical carries the 5 V charge pair only (D-14Dec.7); a pulled umbilical shows as PG high on every charger.',
         'Above about 7 V D401 conducts and F401 opens before the chargers see 20 V (D-14Dec.11). Reversed, Q401 stays off and',
         'nothing after it sees the reversal (review A-1, D-19Dec.1).',
         'Every pack charges from VBUS_5V through its own BQ25886, which blocks reverse current (inferred, bench test).']

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else uid('root')
    paths = [(f'/{root}/{uid("sheet", "input")}', 4)]
    (HERE / 'c02-input.kicad_sch').write_text(build(root, paths, sid='c02', parts=PARTS, hier=HIER, notes=NOTES,
                                                     title='5 V umbilical input', comment='D-14Dec.7, D-14Dec.11, D-19Dec.1'))
    print('wrote c02-input.kicad_sch;', len(PARTS), 'parts')
