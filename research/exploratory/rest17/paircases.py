from math import exp
from scipy.optimize import brentq
for (p,r,s) in [(377594,293086,329320),(381313,295114,323573),(385550,297433,317017),(344241,253620,249796)]:
 rates=(.084,.457,1.34)
 w=[(p*.986+40)*1e-6,-r*.986e-6,s*.986e-6]
 v=lambda t:sum(a*exp(-t*k) for a,k in zip(w,rates))
 dv=lambda t:-sum(a*k*exp(-t*k) for a,k in zip(w,rates))
 roots=[brentq(dv,x*.01,(x+1)*.01) for x in range(400) if dv(x*.01)*dv((x+1)*.01)<0]
 print(w,roots,'lower',.5+1000*(v(4)-v(5)), [(round(4-j,5),round(1000*(v(j)-v(4)),6)) for j in [4,2.8,2.,1.9,1.8,1.7,*roots]])
