"""JLC's part for every fitted BOM line of Churro, keyed by (value, footprint) (D-17Dec.1).

From the pre-order check of 17 December 2026 against the jlcparts copy of JLC's parts library (deployed
17 Dec 10:26 UTC): all 33 lines in JLC's own stock. Exact MPNs where the schematic names a part; otherwise
matched on value, package, tolerance, voltage and dielectric; the picks Seán approved on 17 Dec are marked.
build_charger_sheet.build() writes these as fields on every symbol of the line, and no symbol names its part any
other way. Confirm each LCSC number on
jlcpcb.com when ordering.
"""

BOM = {
    # capacitors
    ('1u 25V X7R', 'Capacitor_SMD:C_0603_1608Metric'): ('C59302', '0603B105K250NT', 'Fenghua'),
    ('22u 25V X5R', 'Capacitor_SMD:C_0805_2012Metric'): ('C45783', 'CL21A226MAQNNNE', 'Samsung'),
    # the schematic's own part: its DC-bias curve gives the 9.8 uF at 8.4 V in the note
    ('22u 25V X6S', 'Capacitor_SMD:C_1206_3216Metric'): ('C521069', 'GRM31CC81E226KE11L', 'Murata'),
    ('4.7u 10V X7R', 'Capacitor_SMD:C_0603_1608Metric'): ('C18185770', 'TCC0603X7R475K100CT', 'CCTC'),
    ('47n 25V X7R', 'Capacitor_SMD:C_0402_1005Metric'): ('C880605', 'TCC0402X7R473K500AT', 'CCTC'),
    ('100n 16V X7R', 'Capacitor_SMD:C_0402_1005Metric'): ('C307331', 'CL05B104KB54PNC', 'Samsung'),
    ('1u 16V X7R', 'Capacitor_SMD:C_0603_1608Metric'): ('C59302', '0603B105K250NT', 'Fenghua'),
    # pick: 35 V, ESR 0.6 ohm at 100 kHz stated, same 6.3 x 7.7 can
    ('100u 35V', 'Capacitor_SMD:CP_Elec_6.3x7.7'): ('C2836437', 'RVE100UF35V67RV0072', 'KNSCHA'),
    # diodes and LEDs (picks; the green and amber are Burrito's)
    ('SMBJ6.0A', 'Diode_SMD:D_SMB'): ('C83270', 'SMBJ6.0A', 'Littelfuse'),
    ('LED green', 'LED_SMD:LED_0603_1608Metric'): ('C965804', 'XL-1608UGC-04', 'XINGLIGHT'),
    ('LED white', 'LED_SMD:LED_0603_1608Metric'): ('C965808', 'XL-1608UWC-04', 'XINGLIGHT'),
    ('LED amber', 'LED_SMD:LED_0603_1608Metric'): ('C965800', 'XL-1608UOC-06', 'XINGLIGHT'),
    ('5A fast', 'Fuse:Fuse_Littelfuse-NANO2-451_453'): ('C48467', '0451005.MRL', 'Littelfuse'),
    # connectors
    ('43045-0200', 'Connector_Molex:Molex_Micro-Fit_3.0_43045-0200_2x01_P3.00mm_Horizontal'):
        ('C122431', '430450200', 'Molex'),
    ('43045-0400', 'Ogma2:430450400'): ('C122413', '430450400', 'Molex'),
    # the avionics battery's path (D-31Dec.2), tin like the plugs' 1053002100 crimps: tin never mates gold
    ('105313-1104', 'Ogma2:105313-1104'): ('C561765', '1053131104', 'Molex'),
    ('105313-1102', 'Ogma2:105313-1102'): ('C564339', '1053131102', 'Molex'),
    ('GH 6-pin', 'Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal'):
        ('C133065', 'SM06B-GHS-TB(LF)(SN)', 'JST'),
    # inductor, transistor
    ('1u Isat>=2.5A', 'Ogma2:L_Murata_DFE252012F'): ('C435392', 'DFE252012F-1R0M=P2', 'Murata'),
    ('2N7002', 'Package_TO_SOT_SMD:SOT-23'): ('C8545', '2N7002', 'Changjing'),
    ('Si7129DN', 'Package_SO:Vishay_PowerPAK_1212-8_Single'): ('C727679', 'SI7129DN-T1-GE3', 'Vishay'),
    # resistors
    ('1.10k 1%', 'Resistor_SMD:R_0402_1005Metric'): ('C2909306', 'FRC0402F1101TS', 'FOJAN'),
    ('2.26k 1%', 'Resistor_SMD:R_0402_1005Metric'): ('C2998174', 'FRC0402F2261TS', 'FOJAN'),
    ('1M', 'Resistor_SMD:R_0402_1005Metric'): ('C26083', '0402WGF1004TCE', 'UNI-ROYAL'),
    ('5.23k 1%', 'Resistor_SMD:R_0402_1005Metric'): ('C2933105', 'FRC0402F5231TS', 'FOJAN'),
    ('30.1k 1%', 'Resistor_SMD:R_0402_1005Metric'): ('C2998131', 'FRC0402F3012TS', 'FOJAN'),
    ('5m 1% 3W', 'Resistor_SMD:R_2512_6332Metric'): ('C154688', 'LR2512-23R005F4', 'RALEC'),
    # pick: metal strip, 75 ppm/K, 0.5 W (D-21Dec.2; Yageo's PE0805FRM470R05L, the first pick, was at 0 on 21 Dec)
    ('50m 1%', 'Resistor_SMD:R_0805_2012Metric'): ('C844495', 'WSLP0805R0500FEA', 'Vishay'),
    ('100k 1%', 'Resistor_SMD:R_0402_1005Metric'): ('C25741', '0402WGF1003TCE', 'UNI-ROYAL'),
    ('10k', 'Resistor_SMD:R_0402_1005Metric'): ('C25744', '0402WGF1002TCE', 'UNI-ROYAL'),
    ('560', 'Resistor_SMD:R_0603_1608Metric'): ('C23204', '0603WAF5600T5E', 'UNI-ROYAL'),
    ('100k', 'Resistor_SMD:R_0402_1005Metric'): ('C25741', '0402WGF1003TCE', 'UNI-ROYAL'),
    # ICs
    ('BQ25886RGER', 'Ogma2:BQ25886RGER'): ('C2765094', 'BQ25886RGER', 'Texas Instruments'),
    ('INA237AIDGSR', 'Ogma2:INA228AIDGSR'): ('C2864837', 'INA237AIDGSR', 'Texas Instruments'),
    ('ADS1115IDGSR', 'Ogma2:ADS1115IDGSR'): ('C37593', 'ADS1115IDGSR', 'Texas Instruments'),
    ('TCA9535PWR', 'Ogma2:TCA9535PWR'): ('C130204', 'TCA9535PWR', 'Texas Instruments'),
}


def fields(value, footprint):
    """The LCSC, MPN and Manufacturer fields of a fitted line, or {} for a line with none (test points, DNP)."""
    hit = BOM.get((value, footprint))
    return dict(zip(('LCSC', 'MPN', 'Manufacturer'), hit)) if hit else {}
