from data import *
import statistics
e,g=({int(i):{k:float(v) for k,v in r.items()} for i,r in read(n) if int(i)>2} for n in [20,22])
for data in (e,g):
 print({k:(len(col),col[-1]) for k in data[3] if (col:=[r[k] for r in data.values() if k in r])})
for profile,d,v,y,index,m,a in [('Without','B','B','G','A',59.49,31.94),('With','E','D','I','C',61.43,32.3)]:
 for offset in range(8):
  ratio=[r[y]/r[v]/e[i+offset][d] for i,r in g.items() if y in r and i+offset in e and d in e[i+offset]]
  print(profile,offset,len(ratio),min(ratio),max(ratio),statistics.mean(ratio),statistics.stdev(ratio),m/(a+m))
for i,r in itertools.islice(read(21),3):
 print(i,len(r),list(r.items())[92:104],list(r.items())[-8:])
