import gzip, json, os, sqlite3, sys
D='jlcparts/data'
lut=json.load(gzip.open(f'{D}/attributes-lut.json.gz','rt'))
def val(i):
    k,v=lut[i]; vals=v.get('values',{}); p=v.get('primary')
    if p in vals: return k, vals[p][0], v
    first=next(iter(vals.values()),[None])
    return k, first[0] if isinstance(first,list) else first, v
con=sqlite3.connect('jlc.sqlite'); con.execute('drop table if exists parts')
con.execute('create table parts(lcsc text, mfr text, descr text, stock int, price real, cat text, package text, cls text, maker text, attrs text)')
n=0
for fn in sorted(os.listdir(D)):
    if not fn.endswith('.jsonl.gz'): continue
    cat=fn.replace('browse-components-','').rsplit('__',1)[0]
    with gzip.open(f'{D}/{fn}','rt') as f:
        h=json.loads(f.readline()); rows=[]
        for line in f:
            r=json.loads(line); A={}
            for i in r[h['attributes']] or []:
                k,v,full=val(i); A[k]=v
                if k in ('Resistance','Capacitance','Tolerance','Power','Voltage Rated','Temperature Coefficient','Voltage - Rated'):
                    A[k+'_all']=full['values']
            pr=r[h['price']][0]['price'] if r[h['price']] else None
            rows.append((r[h['lcsc']],r[h['mfr']],r[h['description']],r[h['stock']],pr,cat,str(A.get('Package')),str(A.get('Basic/Extended')),str(A.get('Manufacturer')),json.dumps(A)))
        con.executemany('insert into parts values (?,?,?,?,?,?,?,?,?,?)',rows); n+=len(rows)
con.execute('create index i_mfr on parts(mfr)'); con.execute('create index i_cat on parts(cat)'); con.commit(); print(n)
