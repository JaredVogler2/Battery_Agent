import mpmath as m
m.mp.dps=60
def exp(x):return m.exp(x)
a,b,k=map(m.mpf,('.0839675289970159959097609404','.4571578847208165293860983599','1.3387716185145101310598545668'))
x,y,c,d=map(m.mpf,('.651809846611229596783126370122','1.664480018939540323048896127858','2.405207100342010023421581599756','.393710457443743608517795075901'))
g=lambda k,s:exp(-(4-s)*k)-exp(-4*k)
f=lambda k:exp(-4*k)-exp(-5*k)
for z in map(m.mpf,('2.06895','2.069','2.07','2.1','2.5','3')):
    M=m.matrix([[-g(t,x),g(t,y),-sign] for t,sign in [(a,1),(b,-1),(k,1)]])
    u,v,r=m.lu_solve(M,m.matrix([g(t,z) for t in [a,b,k]]))
    print('z',z,'sensitivity',*[float(w) for w in (u,v,r*1000+u+1)])
    for power in [-3,-4,-5,-6,-7]:
        e=m.mpf(10)**power
        C=c+e*u
        D=d+e*v
        err=lambda t:f(t)-C*g(t,x)+D*g(t,y)-e*g(t,z)
        roots=[m.findroot(lambda j:m.diff(err,j),t) for t in [a,b,k]]
        risk=max(abs(err(t)) for t in roots)*1000+C+e+m.mpf('.5')
        if risk<m.mpf('5.9695947178'):
            print(power,'risk',m.nstr(risk,20),*[m.nstr(val,30) for val in [C,D,*roots]])
            break
