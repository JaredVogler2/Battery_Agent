import mpmath as m
m.mp.dps=54
def opt(z,guess):
 z=m.mpf(z)
 def fun(x,y,c,d,e,a,b,k,f,p,r):
    F=lambda t:m.exp(-4*t)-m.exp(-5*t)
    G=lambda t,j:m.exp((j-4)*t)-m.exp(-4*t)
    R=lambda t:F(t)-c*G(t,x)+d*G(t,y)-e*G(t,z)
    H=lambda j:p*G(a,j)-r*G(b,j)+(1-p-r)*G(k,j)
    return R(a)-f,R(b)+f,R(k)-f,m.diff(R,a),m.diff(R,b),m.diff(R,k),H(x)-m.mpf('.001'),H(y),H(z)-m.mpf('.001'),m.diff(H,x),m.diff(H,y)
 vals=m.findroot(fun,guess,tol=1e-45,maxsteps=50)
 x,y,c,d,e,a,b,k,f,p,r=vals
 R=lambda t:(1+c-d+e)*m.exp(-4*t)-m.exp(-5*t)-c*m.exp((x-4)*t)+d*m.exp((y-4)*t)-e*m.exp((z-4)*t)
 w=lambda t:m.diff(R,t)
 j=k+.01
 while w(j)<0 and j<100:j+=.01
 root=m.findroot(w,(j-.01,j))
 print(z,[float(x) for x in vals],float(root),float(-R(root)/f),'risk',float(f*1000+c+e+.5),flush=True)
 if z==m.mpf('2.3') or z==m.mpf('2.069'):
    print([m.nstr(v,36) for v in list(vals)+[root]])
 return tuple(vals)
guess=(.6518,1.664,2.405,.3937,.0001,.084,.457,1.338,.003,.371,.289)
for z in [str(j/1000) for j in range(2070,2301,5)]:
 guess=opt(z,guess)
