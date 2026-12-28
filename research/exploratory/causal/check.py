from contact_storage import *
rows=contact(Path('../kinetic-audit/niu.xls'))
for eps,cap,J,c,g,modes in TRIALS:
 e=Q(eps)
 x,g,h=map(Q,g)
 m=[tuple(map(Q,wt)) for wt in modes]
 print(e,check_fit(rows,e,x,20*x,g,h,m)[0])
 terms=coefficients(rows,e,J,list(map(Q,c)))
 for u in (Q(0),Q(1,20)):
  try:print(u,negative(kernel(terms,Q(cap),Q(20),u)))
  except ArithmeticError:print('failed')
