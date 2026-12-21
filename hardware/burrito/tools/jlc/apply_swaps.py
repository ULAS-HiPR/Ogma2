"""apply_swaps.py : D-8Dec.3, D-9Dec.1, D-9Dec.2, D-9Dec.4, D-9Dec.5, D-10Dec.1, D-21Dec.1. Write the same-footprint swaps into Burrito's schematic symbols and PCB
footprints, and mark the parts fitted by hand after delivery (Assembly field), so jlc_files.py leaves them
out of JLC's BOM and position file while our own BOM keeps them. No footprint, pad or net changes.
Run from hardware/burrito; the board and sheets stay in KiCad 10 format. Idempotent.
"""
import glob, re, uuid

TXU = {'Value': 'TXU0202QDCURQ1', 'MPN': 'TXU0202QDCURQ1', 'LCSC': 'C7372013',
       'Library_Check': 'D-8Dec.3: TXU0202-Q1 pin table, DCU: 1 B2, 2 GND, 3 VCCA, 4 A2Y, 5 A1, 6 OE, 7 VCCB, '
                        '8 B1Y, same as TXU0202 Table 6-1 and the pads (checked 8 Dec)'}
ESD = {'Value': 'ESD2CANFD24DBZRQ1', 'MPN': 'ESD2CANFD24DBZRQ1', 'LCSC': 'C20345392',
       'Library_Check': 'D-8Dec.3: ESD2CANFD24-Q1 DBZ: IO 1/2, GND 3, as ESD2CAN24 (checked 8 Dec). '
                        'Stock DBZ land-pattern final audit open.'}
R47 = {'MPN': 'RC2010FK-074K7L', 'Manufacturer': 'YAGEO', 'LCSC': 'C513572'}
TPS1H100A = {'Value': 'TPS1H100AQPWPRQ1', 'MPN': 'TPS1H100AQPWPRQ1', 'Manufacturer': 'Texas Instruments',
             'LCSC': 'C478465',
             'Library_Check': 'transcribed and checked: TPS1H100-Q1 RevD p3 Version B; CS14; EP15 ground or float; '
                              'drawing-derived: PWP0014K 4229706/B, copper/mask/stencil dimensions; thermal/assembly '
                              'review pending. D-9Dec.4: TI SLVSCM2D table 5-1: version A differs from B only at pin 14 (ST for CS); '
                              'pin 14 is unconnected and DIAG_EN is grounded, so both are high impedance (table 2). '
                              'Limit unchanged: 2000 x 1.233 V / 1.24 kOhm = 1.99 A.'}
SWAPS = {
    'U4301': TXU, 'D501': ESD, 'D502': ESD, 'R1012': R47, 'R1013': R47,
    'U1002': {'Value': 'LM4040BIM3-3.0/NOPB', 'MPN': 'LM4040BIM3-3.0/NOPB', 'Manufacturer': 'Texas Instruments',
              'LCSC': 'C139380'},
    'U3403': {'Value': 'BMP580', 'MPN': 'BMP580', 'LCSC': 'C22391138',
              'Library_Check': 'D-8Dec.3: BST-BMP580-DS004-02 rev 1.2, figures 18 and 25, section 8.2: land = '
                               'outline, pads 0.25 x 0.275 mm, centres +-0.7625 mm, 0.5 mm pitch, pin 1 corner '
                               'and pin order as Ogma2:BMP390 (drawn from BST-BMP390-DS002). Pin functions '
                               'identical (table 28). I2C 0x46 (SDO to GND).'},
    # D-9Dec.2: back to the original Nichicon (hand-fit; the AISHI was only for JLC, which had 4 of 5)
    'C1403': {'Value': '1000u 6.3V polymer', 'MPN': 'PCW0J102MCO1GS', 'Manufacturer': 'Nichicon', 'LCSC': '',
              'Implementation_Note': 'Flight hold-up only. Nichicon PCW, polymer, 1000 uF 6.3 V, phi 8 x 10 mm, '
                                     'AEC-Q200. Fitted by hand (D-9Dec.1, D-9Dec.2). Its land was checked against '
                                     'Nichicon\'s data on 22 Nov (schematic-status, step 11).'},
    # D-9Dec.2: parts bought for hand-fitting, chosen on stock (9 Dec 2026)
    'U3604': {'Value': 'W25Q01JVSFIQ', 'MPN': 'W25Q01JVSFIQ', 'Manufacturer': 'Winbond', 'LCSC': 'C5830874',
              'Library_Check': 'D-9Dec.2: 1 Gbit for Rev A; no 2 Gbit part in SOIC-16 300 mil was buyable. Winbond '
                               'W25Q01JV datasheet rev B, SOIC-16 300 mil (SF): 1 IO3, 2 VCC, 3 /RESET, 4-6 NC, '
                               '7 /CS, 8 DO/IO1, 9 IO2, 10 GND, 11-14 NC, 15 DI/IO0, 16 CLK, as the pads. Two '
                               '512 Mbit dies (die select C2h); IQ = QE fixed 1; powers up in 3-byte addressing.'},
    # D-9Dec.4: the alternates of hardware/burrito/alternates.md, accepted by Seán on 9 Dec; pin_check.py passes
    'U201': {'Value': 'STM32H563VGT6', 'MPN': 'STM32H563VGT6', 'Manufacturer': 'STMicroelectronics', 'LCSC': 'C18221950',
             'Library_Check': 'D-9Dec.4: ST open pin data, STM32H563VGTx against STM32H563VITx: same die (DIE484), all '
                              '100 pins, names, types and signals identical; 1 MB flash instead of 2 MB.'},
    # D-21Dec.1: JLC had no STM32H563RGT6 or RIT6 on 21 Dec; the H562 is the same die less Ethernet and FDCAN2
    'U401': {'Value': 'STM32H562RGT6', 'MPN': 'STM32H562RGT6', 'Manufacturer': 'STMicroelectronics', 'LCSC': 'C19711662',
             'Library_Check': 'D-21Dec.1: ST open pin data, STM32H562RGTx against STM32H563RITx: same die (DIE484), all '
                              '64 pins, names and types identical; signals identical less Ethernet and FDCAN2, unused '
                              'here; 640 KB RAM, 1 MB flash instead of 2 MB.'},
    'U6304': TPS1H100A, 'U6404': TPS1H100A, 'U6504': TPS1H100A,
    'Q101': {'Value': 'CSD18532Q5B', 'MPN': 'CSD18532Q5B', 'Manufacturer': 'Texas Instruments', 'LCSC': 'C882766',
             'Library_Check': 'D-9Dec.4: TI SLPS322E against SLPS488B (CSD18540Q5B): both DNK0008A, S 1-3, G 4, D 5-8. '
                              '60 V, VGS +-20 V; RDS(on) 3.2 mOhm max at 10 V (was 2.2). Land: dimensional audit pending, as before.'},
    'U1301': {'Value': 'TPSM63603EXTRDHR', 'MPN': 'TPSM63603EXTRDHR',
              'Library_Check': 'D-9Dec.4: TI SLVSGL3 against SLVSFS5A: pin table identical (30 pins); FB 1.0 V; '
                               'RT 16.5 kOhm = 800 kHz in both; TJ -55 to 125 C.'},
    # D-9Dec.5: INA237 at JLC now; the INA228-Q1 can't arrive before March
    'U7101': {'Value': 'INA237AIDGSR', 'MPN': 'INA237AIDGSR', 'Manufacturer': 'Texas Instruments', 'LCSC': 'C2864837',
              'Library_Check': 'D-9Dec.5: TI SBOSA20A (INA237) against SLYS021A (INA228): DGS pins identical, 1 A1, '
                               '2 A0, 3 ALERT, 4 SDA, 5 SCL, 6 VS, 7 GND, 8 VBUS, 9 IN-, 10 IN+; 0x40 at A1 = A0 = GND. '
                               'No ENERGY or CHARGE registers; 16-bit; gain +-0.3 %.'},
    # D-10Dec.1: value changes from the Rev A review (docs/briefs/burrito-revA-changes.md), stock of 9 Dec
    'R1401': {'Value': '30k 0.1%', 'LCSC': 'C723585', 'MPN': 'RT0603BRD0730KL'},       # A3: OVLO 4.72-4.90 V up, 4.30-4.47 V down
    'R1406': {'Value': '0R', 'LCSC': 'C21189', 'MPN': '0603WAF0000T5E'},               # A5: IMON grounded, unused
    'R502': {'Value': '113k 1%', 'LCSC': 'C2933131', 'MPN': 'FRC0603F1133TS'},         # A6: CAN limit 207-270 mA
    'C1402': {'Value': '10n 50V X7R', 'LCSC': 'C15195', 'MPN': 'CL05B103KB5NNNC'},     # A4: dVdT <= 10 nF
}
HAND = ('J102', 'U4302', 'U2302', 'U1301', 'BZ9001', 'J501', 'J502', 'J101', 'U4606',
        # D-9Dec.1: short at JLC on 9 Dec; D-9Dec.4 puts U201, U401, U6304-U6504 and Q101 back on JLC
        'C1403')
# D-9Dec.3: U3604 (W25Q01JVSFIQ, C2962013) is placed by JLC again, so it loses its Assembly field
# D-9Dec.4: so are U201, U401, U6304, U6404, U6504 and Q101, as stocked alternates
UNHAND = ('U3604', 'U201', 'U401', 'U6304', 'U6404', 'U6504', 'Q101',
          'U7101')   # D-9Dec.5
want = {r: dict(v) for r, v in SWAPS.items()}
for r in HAND:
    want.setdefault(r, {})['Assembly'] = 'Hand-fit after delivery (D-8Dec.3)'

SCH_PROP = '''		(property "{k}" "{v}"
			(at {at})
			(hide yes)
			(show_name no)
			(do_not_autoplace no)
			(effects
				(font
					(size 1.27 1.27)
				)
			)
		)'''
PCB_PROP = '''		(property "{k}" "{v}"
			(at 0 0 0)
			(layer "F.Fab")
			(hide yes)
			(uuid "{u}")
			(effects
				(font
					(size 1.27 1.27)
					(thickness 0.15)
				)
			)
		)'''


def set_prop(block, k, v, new):
    m = re.search(r'(\n\t\t\(property "%s" ")([^"]*)(")' % re.escape(k), block)
    if m:
        return block[:m.start(2)] + v + block[m.end(2):]
    i = block.rfind('\n\t\t(property ')
    j = block.index('\n\t\t)', i) + 4
    return block[:j] + '\n' + new(k, v) + block[j:]


def unhand(block, ref):
    if ref not in UNHAND:
        return block
    return re.sub(r'\n\t\t\(property "Assembly" "[^"]*"\n.*?\n\t\t\)', '', block, count=1, flags=re.S)


done = set()
for f in sorted(glob.glob('*.kicad_sch')):
    s = open(f).read()
    out, last = [], 0
    for m in re.finditer(r'\n\t\(symbol\n\t\t\(lib_id .*?\n\t\)', s, re.S):
        b = m.group(0)
        r = re.search(r'\(property "Reference" "([^"]+)"', b)
        if not r or r.group(1) not in want:
            continue
        at = re.search(r'\n\t\t\(at ([^)]*)\)', b).group(1)
        nb = unhand(b, r.group(1))
        for k, v in want[r.group(1)].items():
            nb = set_prop(nb, k, v, lambda k, v: SCH_PROP.format(k=k, v=v, at=at))
        done.add(r.group(1))
        if nb != b:
            out.append(s[last:m.start()] + nb); last = m.end()
    if out:
        open(f, 'w').write(''.join(out) + s[last:])

p = 'Burrito.kicad_pcb'
s = open(p).read()
out, last, onboard = [], 0, set()
for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n.*?\n\t\)', s, re.S):
    b = m.group(0); ref = re.search(r'\(property "Reference" "([^"]+)"', b).group(1)
    if ref not in want:
        continue
    nb = unhand(b, ref)
    for k, v in want[ref].items():
        nb = set_prop(nb, k, v, lambda k, v: PCB_PROP.format(k=k, v=v, u=uuid.uuid4()))
    if ref == 'C1403':        # D-9Dec.2: the 8 x 10 mm Nichicon again, so the model's own height
        nb = re.sub(r'(CP_Elec_8x10\.step"\n\t\t\t\(offset\n\t\t\t\t\(xyz [^)]*\)\n\t\t\t\)\n\t\t\t\(scale\n\t\t\t\t\(xyz )'
                    r'[^)]*\)', r'\g<1>1 1 1)', nb)
    onboard.add(ref)
    if nb != b:
        out.append(s[last:m.start()] + nb); last = m.end()
open(p, 'w').write(''.join(out) + s[last:])
print('schematic refs', len(done), 'board refs', len(onboard), 'of', len(want),
      'missing', sorted(set(want) - done), sorted(set(want) - onboard))
