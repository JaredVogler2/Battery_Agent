from readraw import *
r=extract('aed4045_data_s1.xlsx',4)
T=(1,4,20,50,100)
for name,wt,(_,a,b,_,c,d,e),pts in [('NFM',15,'U V W X Y Z AA'.split(),('AC','AF')),('NVP',10,'AH AI AJ AK AL AM AN'.split(),('AP','AR')),('NMT',10,'AS AT AU AV AW AX AY'.split(),('BA','BC'))]:
 print(name)
 for base in [e,d]:
  result=[]
  for qp,col in zip(pts,[b,base]):
   D={n:r[qp][n+3] for n in range(4,101)}
   E={n:r[col][i+4]for i,n in enumerate(T) if n>=4}
   k={n:E[n]/D[n] for n in E}
   A=sum(E.values()); lo=hi=0
   for l,h in zip(T[1:],T[2:]):
    span=sum(D[n]for n in range(l+1,h)); lo+=k[h]*span;hi+=k[l]*span
   result.append((A,lo,hi))
  (p,a0,b0),(q,a1,b1)=result
  print(base,'energy control range',p+a0,p+b0,'treat',q+a1,q+b1,'gain%',100*((q+a1)/(p+b0)-1),100*((q+b1)/(p+a0)-1),'limit',100*((q+a1)-(p+b0))/(a1+b0))
