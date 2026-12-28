from optical_relaxation import *
a=load(Path('../kinetic-audit/niu.xls'))
for c in NAMES:
 data=a[c]
 for i,z in enumerate([data,[v for v in data if v[0]<=Q(5,2)],[v for v in data if v[0]>=Q(1,25)],[v for v in data if v[0]<=10.001]]+[data[:j]+data[j+1:] for j in range(len(data))]):
  try:
   res=solve(z)
   if i<4:print(c,i,*[power_bound(q) for q in res[:5]],res[5:])
  except ArithmeticError as e: print('fail',c,i,e)

