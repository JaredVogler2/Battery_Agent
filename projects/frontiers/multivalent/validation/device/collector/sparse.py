"""Regular stripe control with finite longitudinal and lateral conductances."""
from math import fsum,isfinite,pi,sqrt,tanh
from transport import uniform


def sparse(L,pitch,width,G0,Gm,rho,N=256):
    """A periodic pitch, ideal common bus at y=0, Neumann other edges.

    Returns lower and upper bounds on utilization, with an analytic series
    tail enclosure but ordinary floating-point arithmetic.
    """
    if (not all(map(isfinite,(L,pitch,width,G0,Gm,rho))) or min(L,pitch,G0,rho)<=0
            or Gm<0 or not 0<=width<=pitch or not isinstance(N,int) or N<1):
        raise ValueError('invalid pitch or conductance')
    f=width/pitch
    if f in (0.,1.) or not Gm:
        u=1/uniform(L**2/(rho*(G0+Gm*f)))
        return u,u
    G1=G0+Gm
    gap=(pitch-width)/2
    def deficit(n):
        q=pi*(n+.5)
        k=q/L
        x=sqrt(k*k+1/(rho*G1))
        y=sqrt(k*k+1/(rho*G0))
        a=width/2
        tx,ty=tanh(x*a),tanh(y*gap)
        A=G1*x*tx
        B=G0*y*ty
        b1,b2=1/(1+G1*rho*k*k),1/(1+G0*rho*k*k)
        h=(A*b1+B*b2)/(A+B)
        avg=f*(b1+(h-b1)*tx/(x*a))+(1-f)*(b2+(h-b2)*ty/(y*gap))
        return 2*avg/q**2
    high=1-fsum(deficit(n) for n in range(N))
    tail=min(2/(pi*pi*(N-.5)),2*L*L/(3*pi**4*G0*rho*(N-.5)**3))
    return max(0.,high-tail),high


def optimistic(L,pitch,width,G0,Gm,rho):
    """Relaxation 1 homogenized along width, 2 perfect strips and full edge."""
    f=width/pitch
    longitudinal=1/uniform(L*L/(rho*(G0+f*Gm)))
    cross=1/uniform((pitch-width)**2/(4*rho*G0))
    axial=1/uniform(L*L/(rho*G0))
    transverse=1-(1-f)*(1-cross)*(1-axial)
    return longitudinal,transverse
