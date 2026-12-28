import csv,collections,pathlib
v=list(csv.DictReader(open('timing.csv')))
info={(a['archive'],pathlib.Path(a['name']).name):a for a in csv.DictReader(open('/workspace/Battery_Agent/projects/ageing/results/a123_audit.csv'))}
for k in [3,13,23,33]:
 rows=[r for r in v if int(r['step'])==k]
 for condition in ('unique','clean','complete','strictclock'):
  if condition=='unique':rows=[r for r in rows if info[(r['archive'],r['file'])]['duplicate_of']=='']
  if condition=='clean':rows=[r for r in rows if info[(r['archive'],r['file'])]['complete']=='True' and info[(r['archive'],r['file'])]['flagged_rows']=='0' and info[(r['archive'],r['file'])]['messages']=='']
  if condition=='complete':rows=[r for r in rows if 9.95<=float(r['active_s'])<=10.05 and float(r['stop'])>=19.95 and int(r['zero']) and int(r['pause']) and r['preceding_status'].startswith('DCH') and r['n']=='201']
  if condition=='strictclock':rows=[r for r in rows if r['strict']=='1']
  print(k,condition,len(rows),len(set((r['archive'],r['file']) for r in rows)),collections.Counter(r['archive'] for r in rows))
  if condition=='complete':
   for key in ('nactive','t40','t41','t50','lead41','lead50','minGap','finalTie'):
    x=[float(r[key]) for r in rows]; print(key,round(min(x),4),round(max(x),4),end=', ')
   print()
