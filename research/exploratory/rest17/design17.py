import numpy as np
from scipy.optimize import root
import mpmath as mp
mp.mp.dps=55
def eq(x,y,c,d,a,b,k,E,p,r):
 u=1-p-r
 f=lambda t:mp.exp(-4*t)-mp.exp(-5*t)
 g=lambda t,s:mp.exp(-(4-s)*t)-mp.exp(-4*t)
 e=lambda t:f(t)-c*g(t,x)+d*g(t,y)
 h=lambda s:p*g(a,s)-r*g(b,s)+u*g(k,s)
 return e(a)-E,e(b)+E,e(k)-E,mp.diff(e,a),mp.diff(e,b),mp.diff(e,k),h(x)-mp.mpf('.001'),h(y),mp.diff(h,x),mp.diff(h,y)
vals=mp.findroot(eq,(.657,1.66,2.39,.397,.084,.456,1.34,.003,.37,.29))
for key,v in zip("xycdabkEpr",vals):print(key,mp.nstr(v,40))
x,y,c,d,a,b,k,E,p,r=vals
u=1-p-r
g=lambda t,s:mp.exp(-(4-s)*t)-mp.exp(-4*t)
h=lambda s:p*g(a,s)-r*g(b,s)+u*g(k,s)
print('g(2)',h(2),'Hmax',mp.findroot(lambda s:h(s)-mp.mpf('.001'),(1.9,2.4)))
print('Risk',1000*E+c+mp.mpf('.5'))
print('third weight',u)
print('poles',*[mp.nstr(mp.exp(-v),22) for v in (a,b,k)])
def eq2(x,c,a,b,E,p):
 f=lambda t:mp.exp(-4*t)-mp.exp(-5*t)
 e=lambda t:f(t)-c*g(t,x)
 h=lambda s:p*g(a,s)-(1-p)*g(b,s)
 return e(a)-E,e(b)+E,mp.diff(e,a),mp.diff(e,b),h(x)-mp.mpf('.001'),mp.diff(h,x)
from rest_design import *
s=design(4,1,.001)[0]
c,e,a,b,A,B,q=balanced(4,1,s)
x,c,a,b,E,p=mp.findroot(eq2,(s,c,a,b,e,(q+B)/(A+B)))
for name,v in zip('xcabEp',[x,c,a,b,E,p]):print(name,mp.nstr(v,42))
h=lambda s:p*g(a,s)-(1-p)*g(b,s)
print('threshold',mp.findroot(h,.663))
print('risk',1000*E+c+mp.mpf('.5'))
