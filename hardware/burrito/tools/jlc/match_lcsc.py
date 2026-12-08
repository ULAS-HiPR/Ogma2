"""match_lcsc.py BOARD JLC_SQLITE OUT.json : an LCSC number for every fitted BOM line of the board.

Parts with an MPN match JLC's library on the MPN (stock first). Generic resistors and capacitors match
on value, package, tolerance / voltage / dielectric, Basic then Preferred then Extended, then stock.
jlc.sqlite is built from the jlcparts scrape (https://github.com/yaqwsx/jlcparts, gh-pages data) by
build_jlc_db.py. Third-party data: confirm each number on jlcpcb.com before ordering.
"""
import json, re, sqlite3, sys
from collections import defaultdict

CLS = "case cls when 'Basic' then 0 when 'Preferred' then 1 else 2 end"
MULT = {'': 1, 'R': 1, 'k': 1e3, 'K': 1e3, 'M': 1e6, 'm': 1e-3}
CMULT = {'p': 1e-12, 'n': 1e-9, 'u': 1e-6, 'µ': 1e-6}
DIEL = {'X5R': ('X5R', 'X7R'), 'X7R': ('X7R',), 'X6S': ('X6S', 'X7R', 'X7S'), 'C0G': ('C0G', 'NP0')}
# Parts chosen here, by the first reference of their line: (LCSC, MPN, stock, class, price).
CHOSEN = {
    'D9101': ('C2286', 'KT-0603R', None, 'Basic', None),            # red 0603, JLC basic
    'D503': ('C965804', 'XL-1608UGC-04', None, 'Extended', None),  # green 0603 (CAN peer LEDs, status, power)
    'D504': ('C965804', 'XL-1608UGC-04', None, 'Extended', None),
    'D9001': ('C965804', 'XL-1608UGC-04', None, 'Extended', None),
    'D9301': ('C965804', 'XL-1608UGC-04', None, 'Extended', None),
    'D9201': ('C965800', 'XL-1608UOC-06', None, 'Extended', None),  # amber/orange 605 nm 0603
}
NOALNUM = re.compile(r'[^0-9A-Za-z]')


def lines(board):
    s = open(board).read()
    out = defaultdict(list)
    for m in re.finditer(r'\n\t\(footprint "([^"]+)"\n(.*?)\n\t\)', s, re.S):
        fp, b = m.group(1), m.group(2)
        P = dict(re.findall(r'\(property "([^"]+)" "([^"]*)"', b))
        a = re.search(r'\n\t\t\(attr ([^)]*)\)', b)
        attr = a.group(1) if a else ''
        if 'exclude_from_bom' in attr or 'dnp' in attr or not a:
            continue
        out[(P['Value'], fp, P.get('MPN', ''))].append(P['Reference'])
    return out


def pkg(fp):
    m = re.search(r'_(\d{4})_\d{4}Metric', fp)
    return m.group(1) if m else None


def by_mpn(con, mpn):
    base = re.sub(r'\(.*?\)', '', mpn).strip()
    rows = con.execute(f"select lcsc, mfr, stock, cls, price from parts where upper(mfr) = upper(?) or upper(mfr) = upper(?) "
                       f"order by stock desc", (mpn, base)).fetchall()
    if not rows:   # the same MPN written without its hyphens or spaces (43650-0215 = 436500215)
        key = NOALNUM.sub('', base).upper()
        rows = [r for r in con.execute("select lcsc, mfr, stock, cls, price from parts where mfr like ? order by stock desc",
                                       (key[:4] + '%',)) if NOALNUM.sub('', re.sub(r'\(.*?\)', '', r[1])).upper() == key]
    return rows[0] if rows else None


def resistor(con, value, package):
    tok = value.split()
    m = re.fullmatch(r'(\d+(?:\.\d+)?)([RkKMm]?)', tok[0])
    if not m:
        return None
    ohm = float(m.group(1)) * MULT[m.group(2)]
    tol = next((float(t[:-1]) for t in tok[1:] if t.endswith('%')), 5.0 if ohm == 0 else 1.0)
    pw = next((float(t[:-1]) for t in tok[1:] if re.fullmatch(r'[\d.]+W', t)), 0)
    best = None
    for r in con.execute(f"select lcsc, mfr, stock, cls, price, attrs from parts where cat like '%chip_resistor%' and package = ? "
                         f"order by {CLS}, stock desc", (package,)):
        A = json.loads(r[5])
        if A.get('Resistance') is None or abs(A['Resistance'] - ohm) > 1e-9 * max(ohm, 1):
            continue
        t = A.get('Tolerance')
        if ohm and (t is None or abs(t) > tol + 1e-9):
            continue
        if pw and (A.get('Power') or 0) < pw:
            continue
        return r[:5]
    return best


def capacitor(con, value, package):
    tok = value.split()
    m = re.fullmatch(r'(\d+(?:\.\d+)?)([pnuµ])', tok[0])
    if not m:
        return None
    f = float(m.group(1)) * CMULT[m.group(2)]
    v = next((float(t[:-1]) for t in tok[1:] if re.fullmatch(r'[\d.]+V', t)), 0)
    d = next((t for t in tok[1:] if t in DIEL), None)
    for r in con.execute(f"select lcsc, mfr, stock, cls, price, attrs from parts where cat like '%multilayer_ceramic%smd%' "
                         f"and package = ? order by {CLS}, stock desc", (package,)):
        A = json.loads(r[5])
        if A.get('Capacitance') is None or abs(A['Capacitance'] - f) > f * 1e-6:
            continue
        if (A.get('Rated Voltage') or 0) < v:
            continue
        if d and A.get('Temperature Coefficient') not in DIEL[d]:
            continue
        return r[:5]
    return None


def main(board, db, out):
    con = sqlite3.connect(db)
    res = {}
    for (value, fp, mpn), refs in sorted(lines(board).items(), key=lambda kv: kv[1][0]):
        lib = fp.split(':')[-1]
        key = f'{value} | {lib} | {mpn}'
        if refs[0] in CHOSEN:
            hit, how = CHOSEN[refs[0]], 'chosen'
        elif mpn and not (re.match(r'[RC]_\d{4}', lib) and mpn.split()[0] == value.split()[0]):
            hit, how = by_mpn(con, mpn), 'mpn'
        elif re.match(r'R_\d{4}|Fuse_1206', lib):
            hit, how = resistor(con, value.replace('link', '').strip() or value, pkg(lib) or '1206'), 'value'
        elif re.match(r'C_\d{4}', lib):
            hit, how = capacitor(con, value, pkg(lib)), 'value'
        else:
            hit, how = by_mpn(con, value), 'value as mpn'
        res[key] = {'refs': refs, 'value': value, 'footprint': lib, 'mpn': mpn, 'how': how,
                    'lcsc': hit[0] if hit else None, 'jlc_mpn': hit[1] if hit else None,
                    'stock': hit[2] if hit else None, 'class': hit[3] if hit else None, 'price': hit[4] if hit else None}
    json.dump(res, open(out, 'w'), indent=1)
    miss = [k for k, v in res.items() if not v['lcsc']]
    print(f'{len(res)} lines, {len(res) - len(miss)} matched, {len(miss)} not')
    return res


if __name__ == '__main__':
    main(*sys.argv[1:4])
