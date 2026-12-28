from pathlib import Path
import csv,hashlib,collections,itertools
sigs={}
summary=collections.Counter();ll=collections.Counter()
def tm(s):
 a,b,c=map(float,s.split(':'));return a*3600+b*60+c
for f in sorted(Path('.').rglob('*.csv')):
 raw=f.read_bytes()
 try:i=raw.index(b'Time Stamp,')
 except: print('no header',f);continue
 body=raw[i:]
 rows=list(csv.reader(body.decode('latin1').splitlines()))[2:]
 sig=hashlib.sha256(body).hexdigest()[:8]
 if sig in sigs:print('dupe',sigs[sig],f)
 sigs[sig]=f
 if not rows:print('empty',f);continue
 procs=tuple(sorted(set(r[7] for r in rows)))
 summary[procs]+=1
 groups=[(k,list(g)) for k,g in itertools.groupby(rows,lambda r:(r[7],r[1],r[2]))]
 main=[(k,len(g),tm(g[-1][4])) for k,g in groups if k[0] not in ('HPPC_4pulse_Return',)]
 rests=sum(x[0][2]=='PAU' and abs(x[2]-1800)<5 for x in main)
 ll[rests]+=1
 print(f, sig, rows[0][0], rows[-1][0],rests,[(r[0][1],round(r[-1])) for r in main if r[0][2]=='DCH'],groups[-1][0][1],rows[-1][11:14],len(rows))
print(summary,ll,len(sigs))
