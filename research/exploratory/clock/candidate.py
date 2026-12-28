import sys
from uptake_onset import *
from scipy.optimize import root as newton
import numpy as np
from math import sqrt,pi,exp
def f(x):
 if x<.015:
  return 6*sqrt(x/pi)-3*x,(3/sqrt(x*pi)-3) if x>0 else 1e50
 e=[exp(-pi*pi*x*i*i) for i in range(1,27)]
 return 1-6/pi**2*sum(u/i**2 for i,u in enumerate(e,1)),6*sum(e)
def go(label,h):
 a,b=map(float,SEEDS[label][:2])
 m=lambda u:(np.array(f(u/a))/[1,a]+np.array(f(u/b))/[1,b])/2
 with localcontext() as ctx:
  ctx.prec=42
  p,x,y,r,g,o,*_=map(float,proposal(label,D(str(h))))
 def res(Z):
  p,x,y,r,g,s=Z
  age=s*s
  if min(p,x,y,r,g)<=0: return [100.]*6
  t=np.array([0,p,x,y,1.])
  F=np.array([m(T+h)-g*np.array(f((T+age)*r))*[1,r] for T in t])
  return [F[2,0]-F[0,0], F[4,0]-F[2,0], F[1,0]-F[3,0],*list(F[1:4,1]*[sqrt(h),1,1])]
 z=newton(res,[p,x,y,r,g,.002],tol=1e-11)
 if max(abs(z.fun))>1.e-7: print(h,'no');return
 p,x,y,r,g,s=z.x
 t=np.array([0,p,x,y,1])
 u=s*s
 v=[m(T+h)-g*np.array(f((T+u)*r))*[1,r] for T in t]
 d=(v[0][0]-v[1][0])/2
 print(h,'age',u,'p',p,'d/2',d/2,'pars',x,y,r,g,(v[0][0]+v[1][0])/2)

 C=np.array([[1,f((T+u)*r)[0],g*f((T+u)*r)[1]*(T+u),g*r*f((T+u)*r)[1]] for T in t])
 I=np.array([m(T+h)[1] for T in t])
 W=np.array([1,-1,1,-1,1])

 with localcontext() as ctx:
  ctx.prec=42
  print('four',proposal(label,D(str(h))))
 from uptake_five import upper
 P,X,Y,R,G,J,*_=map(float,proposal(label,D(str(h))))
 def check(sol,i):
  try:
   print(i, 'OK', upper(tuple(Q(str(float(v))) for v in sol), Q('.01107633994'),i),list(map(float,sol)))
  except Exception as e:print(i, e)
 check([J,G,R,0],0)
 for j in range(1,5):
  for target in [.01106,.01102,.01096,.0109,.01088,.0108,.0106,.0105]:
   def equations(w):
    o,G,R,b=w
    if b<0 or R<=0: return [10.]*4
    return np.delete([m(T+h)[0]-o-G*f((T+b)*R)[0]-ww*target for T,ww in zip(t,W)],j)
   trial=newton(equations,[(v[0][0]+v[1][0])/2,g,r,u],tol=1e-12)
   if max(abs(trial.fun))<1e-9:check(trial.x,j)
go('mean_time',.0002)
