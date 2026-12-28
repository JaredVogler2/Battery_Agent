"""Optional mpmath search for the two matched-mass modes of rate_bounds.py.

Solve for the intermediate time, two rates, ratio, mass and dual endpoint
weight. The tolerance is tightened slightly to allow rounding the witness.
"""
import mpmath as mp
mp.mp.dps=52
e=mp.exp
def f(a,k,l,r,m,c):
 p=0
 def w(k,t):
  return e(-k*r*t)-e(-k*t)
 def s(k,t):
  return e(-k*t)-r*e(-k*r*t)
 def h(t):
  return t+m*w(k,t)-(200-m)*w(l,t)
 def d(t):
  return 1+m*k*s(k,t)-(200-m)*l*s(l,t)
 def g(k):
  return c*w(k,p)-(1+c)*w(k,a)+w(k,1)
 def gp(k):
  return c*p*s(k,p)-(1+c)*a*s(k,a)+s(k,1)
 return (h(1)-mp.mpf('.39999999'),h(a),d(a),g(k)+g(l),gp(k),gp(l))

if __name__ == "__main__":
    print(mp.findroot(f,[.17,.78,6.5,1.009,190,-.2],tol=mp.mpf("1e-46")))
