"""Build c04-connectors.kicad_sch: Churro's pack, Burrito and J102 connectors (D-14Dec.1, D-14Dec.7, D-14Dec.8).

Three identical pack connectors (one 2S pack each: +, -, NTC), the AV lead to Burrito's J101 through the AV fuse
(U1001 became a fuse, D-14Dec.8), and the GH lead that mates Burrito's J102 (I2C4 and EXT_3V3).
Run: python3 hardware/churro/tools/build_connector_sheet.py
"""
from build_charger_sheet import build, uid, HERE

G = 'GND'
PARTS = []
for k, ch in enumerate(['AV', 'ACT', 'CATS']):
    PARTS.append((f'J{k+1}', 'Ogma2:430450400', '43045-0400', 'Ogma2:430450400', 50.8 + k * 63.5, 63.5,
                  {'1': f'PACK_{ch}', '2': G, '3': f'TS_{ch}', '4': G},
                  {'Note': f'{ch} pack: 1 +, 2 and 4 -, 3 NTC (103AT to -). Micro-Fit 3.0, horizontal on a long edge (D-14Dec.1); '
                           'all three share one pinout, and all packs are 2S, so a swapped lead is harmless'}))
PARTS += [
    ('F1', 'Device:Fuse', '7A fast', 'Fuse:Fuse_Littelfuse-NANO2-451_453', 76.2, 127.0, {'1': 'CHG_AV', '2': 'AV_OUT'},
     {'MPN': 'Littelfuse 0451007.MRL', 'Note': 'AV fuse (D-14Dec.8): opens on a Churro-side short before the pack\'s own fuse; '
                                               'Burrito\'s U101 limits at about 6 A'}),
    ('J4', 'Ogma2:1053111102', '105311-1102', 'Ogma2:105311-1102', 114.3, 127.0, {'1': 'AV_OUT', '2': G},
     {'Note': 'AV lead to Burrito J101 (Nano-Fit), the same lead as a pack (D-27Nov.3)'}),
    ('J5', 'Connector_Generic:Conn_01x06', 'GH 6-pin', 'Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal',
     190.5, 127.0, {'1': 'EXT_3V3', '2': 'SCL', '3': 'SDA', '4': G, '5': 'NC', '6': 'NC'},
     {'MPN': 'JST SM06B-GHS-TB', 'Note': 'Mates Burrito J102: 1 EXT_3V3, 2 SCL, 3 SDA, 4 GND, 5 EXT_IO2 and 6 EXT_IO1 unused on Churro '
                                         '(D-27Nov.3, D-1Dec.5, D-14Dec.8)'}),
    ('C1', 'Device:C', '1u 16V X7R', 'Capacitor_SMD:C_0603_1608Metric', 228.6, 127.0, {'1': 'EXT_3V3', '2': G}, {}),
    ('#FLG1', 'power:PWR_FLAG', 'PWR_FLAG', '', 228.6, 104.14, {'1': 'EXT_3V3'}, {}),
]
HIER = {'PACK_AV': 'bidirectional', 'PACK_ACT': 'bidirectional', 'PACK_CATS': 'bidirectional', 'TS_AV': 'passive',
        'TS_ACT': 'passive', 'TS_CATS': 'passive', 'CHG_AV': 'bidirectional', 'EXT_3V3': 'output', 'SCL': 'output',
        'SDA': 'bidirectional'}
NOTES = ['PROP and ACT do not pass through Churro: they leave the actuator pack through their own fuses in the harness (D-14Dec.10).',
         'Each pack lead is fused at the pack, in the harness (single-fault requirement, D-14Dec.5 to D-14Dec.8).',
         'EXT_3V3 comes from Burrito behind its limiter U7001; SCL and SDA are pulled up on Burrito.']

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else uid('root')
    paths = [(f'/{root}/{uid("sheet", "connectors")}', 6)]
    (HERE / 'c04-connectors.kicad_sch').write_text(build(root, paths, sid='c04', parts=PARTS, hier=HIER, notes=NOTES,
                                                          title='Pack, Burrito and J102 connectors',
                                                          comment='D-14Dec.1, D-14Dec.7, D-14Dec.8, D-27Nov.3'))
    print('wrote c04-connectors.kicad_sch;', len(PARTS), 'parts')
