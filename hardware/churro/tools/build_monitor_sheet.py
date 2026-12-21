"""Build c03-monitor.kicad_sch: Churro's measurement and status (D-22Nov.4, D-22Nov.5, D-14Dec.11, D-14Dec.12).

Three INA237s on the pack leads (one shunt each, between the pack connector and the charger's BAT node), one
ADS1115 on the three TS nodes and the 5 V bus, the TCA9535 reading every charger's STAT and PG and driving the three
status LEDs. Burrito's I2C4 reaches all of it through J102; U7101, Burrito's own INA237, is 0x40 on the same bus, so
Churro's INAs avoid it. Run: python3 hardware/churro/tools/build_monitor_sheet.py
"""
from build_charger_sheet import build, uid, HERE

G = 'GND'
V3 = 'EXT_3V3'
PARTS = []
x0 = 38.1
# INA237s: (name, address straps A1, A0, shunt value, footprint)
INA = [('AV', G, V3, '0x41', '5m 1% 3W', 'Resistor_SMD:R_2512_6332Metric', 'AV pack: Burrito\'s load and the charge current'),
       ('ACT', V3, G, '0x44', '50m 1%', 'Resistor_SMD:R_0805_2012Metric', 'Actuator pack: charge current only (D-14Dec.10)'),
       ('CATS', V3, V3, '0x45', '50m 1%', 'Resistor_SMD:R_0805_2012Metric', 'CATS pack: charge current only')]
for k, (ch, a1, a0, addr, rs, rfp, why) in enumerate(INA):
    x = x0 + k * 63.5
    PARTS.append((f'U{k+1}', 'Ogma2:INA228AIDGSR', 'INA237AIDGSR', 'Ogma2:INA228AIDGSR', x + 20.32, 63.5,
                  {'10': f'PACK_{ch}', '9': f'CHG_{ch}', '8': f'CHG_{ch}', '6': V3, '7': G, '1': a1, '2': a0,
                   '4': 'SDA', '5': 'SCL', '3': 'NC'},
                  {'Address': addr, 'Note': why + '; same pins as the INA228 (D-9Dec.5)'}))
    PARTS.append((f'R{k+1}', 'Device:R', rs, rfp, x, 45.72, {'1': f'PACK_{ch}', '2': f'CHG_{ch}'},
                  {'Note': f'{ch} shunt, Kelvin to U50{k+1} pins 10 and 9'}))
    PARTS.append((f'C{k+1}', 'Device:C', '100n 16V X7R', 'Capacitor_SMD:C_0402_1005Metric', x + 5.08, 81.28,
                  {'1': V3, '2': G}, {}))
# ADS1115 on the TS nodes and the bus
PARTS += [
    ('U4', 'Ogma2:ADS1115IDGSR', 'ADS1115IDGSR', 'Ogma2:ADS1115IDGSR', 58.42, 139.7,
     {'4': 'TS_AV_ADC', '5': 'TS_ACT_ADC', '6': 'TS_CATS_ADC', '7': 'VBUS_HALF', '8': V3, '3': G, '2': 'NC', '10': 'SCL',
      '9': 'SDA', '1': G}, {'Address': '0x48', 'Note': 'Pack temperatures from the chargers\' TS nodes, only while REGN is up (umbilical in)'}),
    ('C4', 'Device:C', '100n 16V X7R', 'Capacitor_SMD:C_0402_1005Metric', 33.02, 165.1, {'1': V3, '2': G}, {}),
    ('R4', 'Device:R', '100k 1%', 'Resistor_SMD:R_0402_1005Metric', 86.36, 129.54, {'1': 'VBUS_5V', '2': 'VBUS_HALF'}, {}),
    ('R5', 'Device:R', '100k 1%', 'Resistor_SMD:R_0402_1005Metric', 86.36, 149.86, {'1': 'VBUS_HALF', '2': G}, {}),
]
# A series resistor from each TS node to its input (Seán, 15 Dec, "1. oui"): the node rides on its charger's REGN and
# can sit above U4's VDD + 0.3 V limit, and with Burrito off it would feed EXT_3V3 through the input's clamp.
# 1 MOhm, not 100k (adversarial review A-3/B-1, Seán 17 Dec "1-3 oui"): with Burrito off, 100k let the clamp pull the
# node down enough to move the charger's cold cut-off 5 to 6 C below 0 C.
PARTS += [(f'R{18 + k}', 'Device:R', '1M', 'Resistor_SMD:R_0402_1005Metric', 22.86 + 12.7 * k, 111.76,
           {'1': f'TS_{ch}', '2': f'TS_{ch}_ADC'}, {'Note': f'Limits the current from TS_{ch} into U504\'s input clamp to about 3 uA'})
          for k, ch in enumerate(('AV', 'ACT', 'CATS'))]
# TCA9535: STAT and PG in, three LED gates out
tca = {'24': V3, '23': 'SDA', '22': 'SCL', '1': 'EXT_IO2', '21': G, '2': G, '3': G, '12': G,
       '4': 'STAT_AV', '5': 'PG_AV', '6': 'STAT_ACT', '7': 'PG_ACT', '8': 'STAT_CATS', '9': 'PG_CATS',
       '13': 'LED_G_GATE', '14': 'LED_W_GATE', '15': 'LED_A_GATE'}
PARTS += [('U5', 'Ogma2:TCA9535PWR', 'TCA9535PWR', 'Ogma2:TCA9535PWR', 160.02, 144.78, tca,
           {'Address': '0x20', 'Note': 'P00-P05 inputs; P10-P12 the only outputs Burrito writes (IR-7, D-14Dec.12). INT drives '
                                       'EXT_IO2 to Burrito: an input changed, read the port (IR-2, D-16Dec.4)'}),
          ('C5', 'Device:C', '100n 16V X7R', 'Capacitor_SMD:C_0402_1005Metric', 203.2, 165.1, {'1': V3, '2': G}, {})]
for k, net in enumerate(['STAT_AV', 'PG_AV', 'STAT_ACT', 'PG_ACT', 'STAT_CATS', 'PG_CATS']):
    PARTS.append((f'R{6+k}', 'Device:R', '10k', 'Resistor_SMD:R_0402_1005Metric', 210.82 + k * 7.62, 119.38,
                  {'1': V3, '2': net}, {}))
# The seven unused ports held low (cold read, 16 Dec): the TCA9535 has no pull-ups, and an input left floating toggles
# INT and draws current (TI SCPS201). Pulled down, not tied: the output register starts at all ones. All seven share
# one 10k: they are inputs (only P10-P12 are ever written, D-14Dec.12), joined under the chip's body.
for pin in ('10', '11', '16', '17', '18', '19', '20'):
    tca[pin] = 'TCA_UNUSED'
PARTS.append(('R21', 'Device:R', '10k', 'Resistor_SMD:R_0402_1005Metric', 152.4, 180.34, {'1': 'TCA_UNUSED', '2': G},
              {'Note': 'Holds the unused inputs P06, P07 and P13-P17 low'}))
# LEDs, lit from the actuator pack through a MOSFET each
for k, (col, name) in enumerate([('G', 'green'), ('W', 'white'), ('A', 'amber')]):
    x = 279.4 + k * 25.4
    PARTS += [
        (f'R{12+k}', 'Device:R', '560', 'Resistor_SMD:R_0603_1608Metric', x, 50.8, {'1': 'CHG_ACT', '2': f'LED_{col}_A'},
         {'Note': 'About 10 mA from the actuator pack'}),
        (f'D{k+1}', 'Device:LED', f'LED {name}', 'LED_SMD:LED_0603_1608Metric', x, 73.66, {'2': f'LED_{col}_A', '1': f'LED_{col}_K'}, {}),
        (f'Q{k+1}', 'Transistor_FET:2N7002', '2N7002', 'Package_TO_SOT_SMD:SOT-23', x, 96.52,
         {'3': f'LED_{col}_K', '1': f'LED_{col}_GATE', '2': G}, {}),
        (f'R{15+k}', 'Device:R', '100k', 'Resistor_SMD:R_0402_1005Metric', x - 10.16, 109.22, {'1': f'LED_{col}_GATE', '2': G},
         {'Note': 'Holds the LED off until Burrito drives the pin'}),
    ]
HIER = {n: 'bidirectional' for n in ['PACK_AV', 'CHG_AV', 'PACK_ACT', 'CHG_ACT', 'PACK_CATS', 'CHG_CATS']}
HIER.update({n: 'input' for n in ['TS_AV', 'TS_ACT', 'TS_CATS', 'VBUS_5V', 'STAT_AV', 'PG_AV', 'STAT_ACT', 'PG_ACT',
                                  'STAT_CATS', 'PG_CATS', V3]})
HIER.update({'SCL': 'input', 'SDA': 'bidirectional', 'EXT_IO2': 'output'})
NOTES = ['I2C4 addresses: INA237 0x41 (AV), 0x44 (actuator), 0x45 (CATS); ADS1115 0x48; TCA9535 0x20. Burrito\'s U7101 is 0x40.',
         'Pull-ups for SCL and SDA are on Burrito (R7005, R7006 to EXT_3V3); none here.',
         'The ADS1115 reads the TS nodes, so temperatures exist only while the chargers\' REGN is up, i.e. with the umbilical in.',
         'R518-R520 (1M) sit between each TS node and U504: a node can reach 85 % of REGN, above U504\'s VDD + 0.3 V.',
         'With Burrito off (U504 unpowered) they hold the clamp\'s current to about 3 uA, which moves the chargers\' 0 C cut-off',
         'about 0.5 C colder (100k moved it 5 to 6 C: review A-3/B-1, 17 Dec). Firmware keeps EXT_3V3 on while the umbilical is in.',
         'Against U504\'s input (6 MOhm common-mode, 15 MOhm differential at +-4.096 V, TI 5.5) they cost about 19 % of gain,',
         'so each board is calibrated. Above 3.3 V (a pack below about 7 to 17 C) U504 reads full scale.',
         'D-22Nov.4 had a second ADS1115 at 0x49 for the CATS cell and ACT\'s key; neither job is left, so it is not drawn.',
         'Firmware: clear Output Port 1 before setting P10-P12 as outputs, or all three LEDs flash (the register starts at 1s).']

if __name__ == '__main__':
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else uid('root')
    paths = [(f'/{root}/{uid("sheet", "monitor")}', 5)]
    (HERE / 'c03-monitor.kicad_sch').write_text(build(root, paths, sid='c03', parts=PARTS, hier=HIER, notes=NOTES,
                                                       title='Measurement, charger status and status LEDs',
                                                       comment='D-22Nov.4, D-22Nov.5, D-14Dec.11, D-14Dec.12'))
    print('wrote c03-monitor.kicad_sch;', len(PARTS), 'parts')
