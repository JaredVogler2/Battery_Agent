import mpmath as m
m.mp.dps=60
def exp(x):return m.exp(x)
a,b,k=map(m.mpf,('.0839675289970159959097609404','.4571578847208165293860983599','1.3387716185145101310598545668'))
x,y,c,d=map(m.mpf,('.651809846611229596783126370122','1.664480018939540323048896127858','2.405207100342010023421581599756','.393710457443743608517795075901'))
g=lambda k,s:exp(-(4-s)*k)-exp(-4*k)
f=lambda k:exp(-4*k)-exp(-5*k)

for z in [m.mpf('2.3')]:
 def eq(X,Y,C,D,E,a,b,k,t,risk):
    h=lambda t:f(t)-C*g(t,X)+D*g(t,Y)-E*g(t,z)
    H=lambda s: P*g(a,s)-R*g(b,s)+S*g(k,s)-(1-P-R-S)*g(t,s)
    return [h(a)-risk,h(b)+risk,h(k)-risk,h(t)+risk]+[m.diff(h,i) for i in [a,b,k,t]] +[H(X)-m.mpf('.001'),H(Y),H(z)-m.mpf('.001'),m.diff(H,X),m.diff(H,Y)]
 def fix(C,D,E,a,b,k,risk):
    h=lambda t:f(t)-C*g(t,x)+D*g(t,y)-E*g(t,z)
    return h(a)-risk,h(b)+risk,h(k)-risk,m.diff(h,a),m.diff(h,b),m.diff(h,k),m.diff(lambda j:0*j,j) 
 for E in [m.mpf('.2')]:
    def eq(C,D,a,b,k,risk):
        h=lambda t:f(t)-C*g(t,x)+D*g(t,y)-E*g(t,z)
        return h(a)-risk,h(b)+risk,h(k)-risk,m.diff(h,a),m.diff(h,b),m.diff(h,k)
    try:
        C,D,a1,b1,k1,err=m.findroot(eq,(c,d,a,b,k,.003),tol=1e-45)
    except:continue
    h=lambda t:f(t)-C*g(t,x)+D*g(t,y)-E*g(t,z)
    peak=min((float(h(t)),t) for t in m.arange(2,10,.05))
    print(z,float(E),float(1000*max(err,-peak[0])+C+E+.5),float(peak[1]))
    print([m.nstr(j,30) for j in [C,D,a1,b1,k1,m.findroot(lambda j:m.diff(h,j),2.5)]])
