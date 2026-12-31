"""Build c04-connectors.kicad_sch: Churro's pack, Burrito and J102 connectors (D-14Dec.1, D-14Dec.7, D-14Dec.14).

One connector per 2S pack (+, -, NTC, -), the AV lead to Burrito's J101 straight from the AV node (U1001 and then its
fuse removed, D-14Dec.8, D-14Dec.14), and the GH lead that mates Burrito's J102 (I2C4 and EXT_3V3). The avionics battery's
path is Nano-Fit from the pack to Burrito, J601 and J604; every other power lead on Churro is Micro-Fit (D-31Dec.2).
Run: python3 hardware/churro/tools/build_connector_sheet.py
"""
from build_charger_sheet import build, uid, HERE

G = 'GND'
PARTS = []
for k, ch in enumerate(['AV', 'ACT', 'CATS']):
    lib, value, fp = (('Connector_Generic:Conn_01x04', '105313-1104', 'Ogma2:105313-1104') if ch == 'AV' else
                      ('Ogma2:430450400', '43045-0400', 'Ogma2:430450400'))
    family = ('Nano-Fit, so no other pack\'s plug fits here and this one fits nowhere else (D-31Dec.2)' if ch == 'AV' else
              'Micro-Fit 3.0. ACT and CATS share one part: swapped, both still charge safely, but their readings swap and the LEDs '
              'draw from the CATS pack')
    PARTS.append((f'J{k+1}', lib, value, fp, 50.8 + k * 63.5, 63.5,
                  {'1': f'PACK_{ch}', '2': G, '3': f'TS_{ch}', '4': G},
                  {'Note': f'{ch} pack: 1 +, 2 and 4 -, 3 NTC (103AT to -); all three packs share this pinout. Horizontal on a '
                           f'long edge (D-14Dec.1). {family}'}))
PARTS += [
    ('J4', 'Connector_Generic:Conn_01x02', '105313-1102', 'Ogma2:105313-1102',
     114.3, 127.0, {'1': 'CHG_AV', '2': G},
     {'Note': 'AV lead to Burrito J101 (D-27Nov.3): Nano-Fit, 2 circuits, the same plug at both ends, wired straight, so the umbilical\'s 5 V plug fits neither end (D-31Dec.2). Horizontal (D-14Dec.1). Beside J601, so the AV current stays short (D-14Dec.14); no fuse on Churro, the pack-end fuse covers it'}),
    ('J5', 'Connector_Generic:Conn_01x06', 'GH 6-pin', 'Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal',
     190.5, 127.0, {'1': 'EXT_3V3', '2': 'SCL', '3': 'SDA', '4': G, '5': 'EXT_IO2', '6': 'NC'},
     {'Note': 'Mates Burrito J102 one to one: 1 EXT_3V3, 2 SCL, 3 SDA, 4 GND, 5 EXT_IO2 from U505 INT '
                                         '(D-16Dec.4), 6 EXT_IO1 unused on Churro (D-27Nov.3, D-1Dec.5, D-14Dec.8)'}),
    ('C2', 'Device:C_Polarized', 'DNP polymer', 'Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B', 114.3, 152.4,
     {'1': 'PACK_AV', '2': G}, {'DNP': 'yes', 'Note': 'At J601, on the pack side of the 5 mOhm shunt: fitted only if a hot plug of '
                                                    'a full AV pack rings past 11 V on the bench (BAT 12 V absolute maximum, D-16Dec.7)'}),
    ('C1', 'Device:C', '1u 16V X7R', 'Capacitor_SMD:C_0603_1608Metric', 228.6, 127.0, {'1': 'EXT_3V3', '2': G}, {}),
    ('#FLG1', 'power:PWR_FLAG', 'PWR_FLAG', '', 228.6, 104.14, {'1': 'EXT_3V3'}, {}),    *[(f'TP{k}', 'Connector:TestPoint', n, 'TestPoint:TestPoint_Pad_D1.0mm', 254.0 + 25.4 * (k - 1), 127.0, {'1': n},
       {'Note': 'Bench test point on the front (D-15Dec.3)'}) for k, n in enumerate(('EXT_3V3', 'SCL', 'SDA', G), 1)],
]
HIER = {'PACK_AV': 'bidirectional', 'PACK_ACT': 'bidirectional', 'PACK_CATS': 'bidirectional', 'TS_AV': 'passive',
        'TS_ACT': 'passive', 'TS_CATS': 'passive', 'CHG_AV': 'bidirectional', 'EXT_3V3': 'output', 'SCL': 'output',
        'SDA': 'bidirectional', 'EXT_IO2': 'input'}
NOTES = ['PROP and ACT do not pass through Churro: they leave the actuator pack through their own fuses in the harness (D-14Dec.10).',
         'Each pack lead is fused at the pack, in the harness (single-fault requirement, D-14Dec.5 to D-14Dec.8).',
         'EXT_3V3 comes from Burrito behind its limiter U7001; SCL and SDA are pulled up on Burrito.']

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else uid('root')
    paths = [(f'/{root}/{uid("sheet", "connectors")}', 6)]
    (HERE / 'c04-connectors.kicad_sch').write_text(build(root, paths, sid='c04', parts=PARTS, hier=HIER, notes=NOTES,
                                                          title='Pack, Burrito and J102 connectors',
                                                          comment='D-14Dec.1, D-14Dec.7, D-14Dec.14, D-27Nov.3'))
    print('wrote c04-connectors.kicad_sch;', len(PARTS), 'parts')
