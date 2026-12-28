"""Crystallographic indexing controls for the 19.03 degree shoulder."""
from itertools import product
from math import asin,sin,cos,pi,radians,degrees,sqrt
from statistics import median,mean
from util import read,rows
from twin import witness_rows

WAVE=1.54178  # Angstrom
SH=19.03
C0,C1,A1=14.2176,14.2344,2.8525
PLANES=[(-1,1,2),(1,1,1),(2,2,0),(3,1,1),(2,2,2),(4,0,0),
        (3,3,1),(4,2,2),(5,1,1),(4,4,0)]


def angle(d):
    return 2*degrees(asin(WAVE/(2*d)))


def spacing(t):
    return WAVE/(2*sin(radians(t/2)))


def norm(h):
    return sqrt(sum(x*x for x in h))


def fsum(h):
    # Translations (0,0,0), (1/2,1/2,0), (1/2,0,1/2), (0,1/2,1/2).
    a,b,c=h
    return 1+(-1)**(a+b)+(-1)**(a+c)+(-1)**(b+c)


def raw():
    return {r['cod']:r for r in read('lattices.csv')}


def lattice(cod):
    return float(raw()[str(cod)]['a'].split('(')[0])


def standards():
    for cod,r in raw().items():
        if int(r['group'])!=227:
            continue
        a=lattice(cod)
        yield dict(cod=cod,formula=r['formula'],a=a,two_theta_111=angle(a/sqrt(3)),
                   two_theta_311=angle(a/sqrt(11)),two_theta_400=angle(a/4),
                   strain_for_S3=sqrt(3)*spacing(SH)/a-1)


def s3():
    # x(18.7)=272, x(19.2)=725. Axes are in twice the Bragg angle.
    for key,c in (('Y_LRMO',C0),('Y_W',C1)):
        pts={int(d['x_px']):float(d['y_px']) for d in read('S3_points.csv') if d['key']==key}
        x,y=min(pts.items(),key=lambda p:p[1])
        def t(i):
            return 18.7+(i-272)*.5/453
        top=median([j for j,v in pts.items() if v<=y+2])
        left,right=median(pts[i] for i in range(492,505)),median(pts[i] for i in range(683,696))
        sx,sy=max(((j,left+(right-left)*(j-498)/(689-498)-v)
                   for j,v in pts.items() if 530<=j<=615),key=lambda p:p[1])
        ref=angle(c/3)
        yield dict(panel=key,c=c,predicted_003=ref,x_peak=x,x_top=top,
                   observed_003=t(top),residual=t(top)-ref,
                   shoulder_local_max=t(sx),shoulder_height_over_chord_px=sy,
                   height_to_003=sy/(right-y),shifted_S3_if_same_offset=SH-(t(top)-ref))


def shells():
    a=spacing(SH)*sqrt(3)
    for name,d,hkl in [('Fig1D',2.43,(2,2,2)),('Fig1D',2.15,(4,0,0)),
                        ('S2C',2.54,(3,1,1)),('S2C_relative_to_S2B',2.54*(C1/3)/4.83,(3,1,1))]:
        v=d*norm(hkl)
        yield dict(source=name,hkl=' '.join(map(str,hkl)),d_A=d,a_inferred_A=v,
                   predicted_111=angle(v/sqrt(3)),d_if_S3_111=a/norm(hkl),
                   correction_to_match_S3=a/v-1)


def links():
    # Distances to candidate parent and residual salt reflections. Centering
    # restrictions only. A close position need not mean measurable intensity.
    host=[]
    for family,a,c in [('R',A1,C1),('salt',14.361,9.602)]:
        for h,k,l in product(range(-8,9),range(-8,9),range(15)):
            if not (h or k or l) or (-h+k+l)%3:
                continue
            inv=4*(h*h+h*k+k*k)/(3*a*a)+l*l/(c*c)
            if 0<inv<.8:
                host.append((family,(h,k,l),angle(1/sqrt(inv))))
    # Prior Lee cell is monoclinic C-centered, not a fit to Ying data.
    a,b,c,beta=4.9166,8.5065,5.0117,radians(109.376)
    for h,k,l in product(range(-6,7),range(-8,9),range(7)):
        if (h+k)%2 or not (h or k or l):
            continue
        inv=((h/a)**2+(l/c)**2-2*h*l*cos(beta)/(a*c))/sin(beta)**2+(k/b)**2
        if 0<inv<.8:
            host.append(('C',(h,k,l),angle(1/sqrt(inv))))
    for h in PLANES:
        a=spacing(SH)*sqrt(3)
        t=angle(a/norm(h))
        record=dict(hkl=' '.join(map(str,h)),F_sum=int(fsum(h)),a_if_at_S3=spacing(SH)*norm(h),
                    d_if_S3_111=a/norm(h),two_theta_if_S3_111=t)
        for f in ['R','C','salt']:
            _,h0,t0=min((z for z in host if z[0]==f),key=lambda z:abs(z[2]-t))
            record[f+'_nearest']=' '.join(map(str,h0))
            record[f+'_position']=t0
            record[f+'_distance']=abs(t-t0)
        yield record


def interpolate(x):
    if not .10<=x<=1:
        raise ValueError('outside interpolation')
    for x0,x1,j,k in [(.1,.55,1514074,1514073),(.55,1.,1514073,1514072)]:
        if x0<=x<=x1:
            return lattice(j)+(lattice(k)-lattice(j))*(x-x0)/(x1-x0)


def competing():
    for w in witness_rows():
        if w['W_salt_share']!=.5:
            continue
        a=interpolate(w['x'])
        for t in (SH,list(s3())[1]['shifted_S3_if_same_offset']):
            yield dict(host_MnIII=w['host_MnIII'],x=w['x'],a_interpolated=a,
                       predicted_111=angle(a/sqrt(3)),S3=t,
                       a_at_S3=spacing(t)*sqrt(3),strain_for_match=spacing(t)*sqrt(3)/a-1)


def structure(sites,hkl):
    # Inversion-paired sites under Fd-3m:2. Real and imaginary components.
    parts={}
    for site in sites:
        phase=2*pi*sum(float(site[j])*k for j,k in zip('xyz',hkl))
        parts[site['site']]=parts.get(site['site'],0j)+float(site['occupancy'])*complex(cos(phase),sin(phase))
    if max(abs(f.imag) for f in parts.values())>1e-10:
        raise ValueError('unexpected origin')
    return {k:f.real for k,f in parts.items()}


def weights():
    sites=read('sites.csv')
    for cod in range(1514072,1514076):
        selected=[s for s in sites if int(s['cod'])==cod]
        ref=structure(selected,(1,1,1))
        for h in PLANES+[(3,3,3)]:
            counts=structure(selected,h)
            def F(v,form):
                return sum(v[k]*f for k,f in zip(('Li1','Mn1','O1'),form))
            def ratio(form):
                return (F(counts,form)/F(ref,form))**2
            yield dict(cod=cod,hkl=' '.join(map(str,h)),**counts,
                       Z_ratio=ratio((3.,25.,8.)),ionic_proxy_ratio=ratio((2.,21.5,10.)))


def outputs():
    return {'site_sums.csv':rows(weights()),'standards.csv':rows(standards()),'XRD.csv':rows(s3()),'shell.csv':rows(shells()),
            'reflections.csv':rows(links()),'strains.csv':rows(competing())}
