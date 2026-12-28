from fractions import Fraction as Q
import mpmath as m
m.mp.dps=35
V=[(m.mpf('551.5')-p)*100/432 for p in [502,371.5,308.5,168.5]]
guess=(.0732,.8574,30.60,1.109)
for d in [Q(50,60),Q(51,60)]:
 def f(x,y,a,e):
  return tuple(100-a*x**(i-float(d))-(100-a)*y**(i-float(d))-v-j*e for i,v,j in zip([1,2,4,12],V,[1,-1,1,-1]))
 guess=tuple(m.findroot(f,guess))
 x,y,a,e=guess
 print(d,m.nstr(m.root(x,d.denominator),18),m.nstr(m.root(y,d.denominator),18),m.nstr(a,18),e)
