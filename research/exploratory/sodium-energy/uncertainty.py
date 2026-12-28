from inspect2 import *
def box(c,v):
 mid=[(x+y)/2 for x,y in zip(v,v[1:])]
 work=sum(x*(b-a) for x,a,b in zip(mid,c,c[1:]))
 low=high=work
 d=.005
 i=1
 while i<len(c):
  k=i
  while k<len(c) and c[k]==c[i]:k+=1
  left=0 if c[i]==0 else -d
  if k==len(c):
   m=[0]+mid
   minus=left*mid[i-1]
   options=[((low+minus)/(c[-1]+left),(high+minus)/(c[-1]+left))]
   for j in range(i,k):
    shift=left*mid[i-1]+(d-left)*mid[j-1]
    options.append(((low+shift)/(c[-1]+d),(high+shift)/(c[-1]+d)))
   return min(x for x,y in options)-.00005,max(y for x,y in options)+.00005
  baseline=left*mid[i-1]-d*mid[k-1]
  low+=baseline+(d-left)*min(mid[i-1:k])
  high+=baseline+(d-left)*max(mid[i-1:k])
  i=k
for idx,off in [(j-3,0) for j in (4,5,19,20,21,50,100)]+[(j+99,1) for j in (4,5,19,20,21,50,100)]:
 c,v=q[2*idx:2*idx+2];k=next(j+1 for j,(a,b) in enumerate(zip(c,c[1:])) if b<a)
 print(idx+3-off*102,box(c[k:],v[k:]))
