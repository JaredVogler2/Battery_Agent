"""Independent optional check. Triangular finite elements on one half-pitch.

Model comparison only. Perfectly conducting short edge. Separate BP and Cu
meshes if contact resistance is positive. Units SI. No mesh files required.
"""
from allocation import (Pattern,history,trial,tapered_lower,RC,CONTROL,R_BP,RHO,
                        L,W,CU)
from sparse import sparse
from math import isclose


def solve(shape,r=CONTROL,R=R_BP,rc=RC,rho=RHO,c=1.,nx=96,ny=12):
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import spsolve
    n,a,b,t,k,_=shape
    length=L/k
    # Separate nodes on each side of contact, each transverse region subdivided ny times.
    pts=[]
    tri=[]
    material=[]
    ids=[]
    for i in range(nx+1):
        f=i/nx
        w=((1-f)*a+f*b)*.5e-6
        y=np.r_[np.linspace(0.,w,ny+1),np.linspace(w,W/(2*n),ny+1)[1:]]
        base=len(pts)
        points=[(length*f,q) for q in y]
        pts.extend(points)
        if rc>0:
            pts.extend(points[:ny+1])
        ids.append(base)
    for i in range(nx):
        for film in (0,1):
            shift=2*ny+1 if film and rc else 0
            for j in range(ny if film else 2*ny):
                p,q=ids[i]+j+shift,ids[i+1]+j+shift
                tri.extend(((p,q,q+1),(p,q+1,p+1)))
                material.extend((film,film))
    tri=np.array(tri)
    film=np.array(material,dtype=bool)
    pts=np.array(pts)
    p=pts[tri]
    diff=np.roll(p,1,axis=1)-np.roll(p,-1,axis=1)
    x,y=(p[:,1:,:]-p[:,:1,:]).transpose(2,0,1)
    area=.5*(x[:,0]*y[:,1]-x[:,1]*y[:,0])
    assert np.min(area)>0
    conductance=np.where(film,t/r,1/R)
    stiffness=(diff@diff.transpose(0,2,1))*(conductance/(4*area))[:,None,None]
    weights=np.bincount(tri[~film].flatten(),np.repeat(area[~film]/3,3),len(pts))
    A=length*W/(2*n)
    assert isclose(weights.sum(),A)
    m=len(pts)
    p,q=np.arange(m),np.arange(m)
    values=c*weights/rho
    if rc>0:
        w=np.bincount(tri[film].flatten(),np.repeat(area[film]/(3*rc),3),m)
        copper=np.flatnonzero(w)
        bp=copper-2*ny-1
        z=w[copper]
        p=np.r_[p,copper,bp,copper,bp]
        q=np.r_[q,copper,bp,bp,copper]
        values=np.r_[values,z,z,-z,-z]
    p=np.r_[p,np.repeat(tri,3,axis=1).flatten()]
    q=np.r_[q,np.tile(tri,(1,3)).flatten()]
    values=np.r_[values,stiffness.flatten()]
    K=coo_matrix((values,(p,q)),shape=(m,m)).tocsr()
    end=ids[-1]
    v=np.ones(m)
    v[:end]=spsolve(K[:end,:end],-K[:end,end:]@v[end:])
    assert min(v)>0 and max(v)<1+1e-7
    return A/(weights@v),v[weights>0]


def main():
    cases=[('six',Pattern(6,100.,100.,12000.),18.,0.),
           ('taper',Pattern(),CONTROL,RC),
           ('dual',Pattern(76,20.,20.,1700.,2),CONTROL,RC)]
    print('Ideal edge FEM | shape | axial | per region | utilization | stock incl Cu')
    for name,shape,r,rc in cases:
        for nx,ny in [(24,6),(96,12),(384,48)]:
            g,v=solve(shape,r,rc=rc,nx=nx,ny=ny)
            gm,u=solve(shape,r,rc=rc,nx=nx,ny=ny,c=.99)
            gp,w=solve(shape,r,rc=rc,nx=nx,ny=ny,c=1.01)
            assert (u>v-1e-7).all() and (w>v**1.01-1e-7).all()
            rec=list(history())
            b,f=rec[-1][1:]
            p=(f-b)/.01
            physical=(b+p)*g-p*gm
            t=trial(shape,r,rc=rc)
            upper=1+t.axial+t.sideways+t.contact
            assert g<=upper+1e-6 and physical<=b+f*(upper-1)+1e-6
            stock=physical+shape.nm*CU
            assert tapered_lower(shape,rec,r=r)<=stock+1e-6
            print(f'{name:>8s} {nx:5} {ny:4} {1/g:12.7f} {stock:12.7f}')
            if not rc and nx==384:
                _,ref=sparse(L,W/6,.0001,1/R_BP,12000/18,RHO,N=512)
                assert abs(1/g-ref)<.00015


if __name__=='__main__':
    main()
