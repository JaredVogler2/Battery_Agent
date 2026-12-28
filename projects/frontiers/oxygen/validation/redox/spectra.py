"""Compare raw O 1s spectra with the independently published panel graphics."""
from io import BytesIO
from itertools import permutations, product
import numpy as np
from source import SUPP

PANELS = (
    (32.5,599.5,40,450), (725.,1291.5,40,450),
    (35.5,602.5,603,1015), (725.5,1292.2,603,1015)
)
ORDER="abcd"


def profiles(t):
    for k,start in zip(ORDER,(1,14,23,32)):
        if 's25'+k not in t['S25'][1][start].lower():
            raise ValueError("unexpected S25 group")
        raw=np.array([[z if isinstance(z,(float,int)) else np.nan
                       for z in row[start:start+8]] for row in t['S25'][2:]],float).T
        if raw.shape!=(8,201) or np.max(abs(np.diff(raw[0])+.1))>1e-6:
            raise ValueError("unexpected binding energy grid")
        missing=np.flatnonzero(np.any(np.isnan(raw),axis=0))
        if list(missing)!=dict(a=[],b=[144],c=[164],d=[])[k]:
            raise ValueError("unrecognized gaps")
        for col in raw[1:]:
            pos=np.flatnonzero(np.isnan(col))
            col[pos]=(col[pos-1]+col[pos+1])/2
        yield k,raw


def components(group):
    for k,u in group.items():
        ev,intensity,p0,p1,p2,p3,base,total=u
        comp=np.array([p0,p1,p2,p3])-base
        fitted=total-base
        residual=comp.sum(axis=0)-fitted
        areas=np.trapezoid(comp,dx=.1,axis=1)
        if min(areas)<0 or abs(residual).max()>.4:
            raise ValueError('component sum does not reconstruct fit')
        r=dict(block=k,max_closure_counts=float(abs(residual).max()),
               rms_fit_counts=float(np.mean((total-intensity)**2)**.5))
        for j,a in enumerate(areas):
            r[f"p{j}_eV"]=float(ev[np.argmax(comp[j])])
            r[f"p{j}_area"]=float(a)
        r["all_pct"]=100*float(areas[1]/sum(areas))
        r["two_pct"]=100*float(areas[1]/sum(areas[:2]))
        yield r


def graphic(folder):
    import fitz
    from PIL import Image
    with fitz.open(folder/SUPP) as doc:
        x,=doc[28].get_images()
        png=doc.extract_image(x[0])['image']
    a=np.asarray(Image.open(BytesIO(png)).convert('RGB'))
    if a.shape!=(1088,1311,3):
        raise ValueError("changed raster dimensions")
    return a


def match(group,image,shift=0,radius=2,threshold=60,parity=None):
    """Use raw counts and black markers only. Disregard captions, fit areas and colors."""
    e=np.arange(5340,5239,-1)/10
    mask=(e<533.6)&(e>524.4)
    if parity is not None:
        mask&=(np.arange(len(e))%2==parity)
    dark=np.all(image<threshold,axis=2)
    for k,(left,right,top,bot) in zip(ORDER,PANELS):
        ys=[]
        for i in np.rint(np.linspace(left,right,101)).astype(int)+shift:
            line=np.nonzero(dark[top:bot,i-radius:i+radius+1])[0]
            ys.append(np.median(line) if len(line) else np.nan)
        z=mask & np.isfinite(ys)
        y=np.array(ys)[z]
        if not 40<=len(y)<=93:
            raise ValueError("unexpected number of points")
        for key,u in group.items():
            sig=np.interp(e[z],u[0][::-1],u[1][::-1])
            # An independent slope and offset per comparison permit arbitrary plot scaling.
            slope,intercept=np.polyfit(sig,y,1)
            residual=y-slope*sig-intercept
            yield dict(panel=k,block=key,n=len(y),scale=float(slope),
                       rms_px=float(np.sqrt(np.mean(residual**2))),
                       curvature_r=float(np.corrcoef(np.diff(sig,2),np.diff(-y,2))[0,1]))


def challenge(group,image):
    for dx,w,limit,part in product((-1,0,1),(1,2),(45,85),(None,0,1)):
        rows=list(match(group,image,dx,w,limit,part))
        def grade(field):
            s={(r['panel'],r['block']):r[field] for r in rows}
            def loss(seq):
                v=[s[a,b] for a,b in zip(ORDER,seq)]
                return np.mean(np.square(v))**.5 if field=="rms_px" else 1-np.mean(v)
            scores=sorted((float(loss(p)),''.join(p)) for p in permutations(ORDER))
            return scores[0][1],scores[0][0],scores[1][0],float(loss(ORDER))
        best,err,next_err,direct=grade('rms_px')
        alt,cost,_,_=grade('curvature_r')
        yield dict(shift_px=dx,half_width=w,grey_below=limit,points="both" if part is None else part,
            best=best,rms_px=err,runner_up_px=next_err,direct_px=direct,
            curvature_best=alt,mean_curvature_r=1-cost)


def denominator(peaks):
    areas={r['block']: [float(r[f'p{i}_area']) for i in range(4)] for r in peaks}
    def frac(k,x):
        a,b,c,d=areas[k]
        return 100*b/(a+b+x*(c+d))
    def delta(x,seq):
        a,b,c,d=[frac(k,x) for k in seq]
        return a,b,c,d,a-b,c-d,(c-d)-(a-b)
    for seq in ('abcd','abdc'):
        low,high=0.,1.
        values=[0.,.1,.25,.5,.75,1.]
        if delta(low,seq)[-1]*delta(high,seq)[-1]<0:
            for _ in range(60):
                mid=(low+high)/2
                if delta(mid,seq)[-1]*delta(low,seq)[-1]<=0:
                    high=mid
                else:
                    low=mid
            values.append(high)
        for x in sorted(values):
            a,b,c,d,one,two,extra=delta(x,seq)
            yield dict(order=seq,surface_weight=x,bare_charged_pct=a,bare_return_pct=b,
                       coated_charged_pct=c,coated_return_pct=d,bare_swing_pp=one,
                       coated_swing_pp=two,extra_swing_pp=extra)


def raman(t):
    for dose,i in [(0,9),(2,22)]:
        x,y=np.array([r[i:i+2] for r in t['S9'][2:]][::-1]).T
        if x[0]>300 or x[-1]<750 or min(np.diff(x))<=0:
            raise ValueError('Raman axis')
        for d,correct in product((-5,-3,0,3,5),(0,1)):
            def signal(w):
                z=w+d
                base=correct*np.interp(z,[300,750],np.interp([300,750],x,y))
                return float(np.interp(z,x,y)-base)
            yield dict(precursor_pct=dose,shift_per_cm=d,line_300_750=correct,
                    I605=signal(605),I635=signal(635),I652=signal(652),
                    ratio_635_605=signal(635)/signal(605),ratio_652_605=signal(652)/signal(605))


def interfaces(t):
    for element,which in [('Cl', (1,75,84)),('In',(8,92,101))]:
        for sample,i in zip(('LICF','bare200','treated200'),which):
            n=4 if sample=='bare200' else 2
            rows=t['S28' if sample=='LICF' else 'Fig 4']
            z=np.array([r[i:i+4+n] for r in rows if isinstance(r[i],(int,float))],float).T
            if not np.isfinite(z).all() or np.max(abs(np.diff(z[0])+.1))>1e-6:
                raise ValueError('XPS grid')
            yield (element,sample),z


def doublets(data):
    for (element,sample),z in data.items():
        profiles=z[2:-2]-z[-2]
        residual=profiles.sum(axis=0)+z[-2]-z[-1]
        if np.max(abs(residual))>.02:
            raise ValueError("component closure")
        a=np.trapezoid(profiles,dx=.1,axis=1)
        for i,u in enumerate(profiles):
            yield dict(element=element,sample=sample,curve=i,
                peak_eV=float(z[0,np.argmax(u)]),area=float(a[i]),
                fraction_pct=float(100*a[i]/sum(a)),
                max_closure_counts=float(np.max(abs(residual))))


def alignment(data):
    """Fit a rigid translation plus an independent positive intensity scale per element."""
    offsets=np.arange(-75,76)/100.
    for sample,background,margin in product(('bare200','treated200'),('supplied','end_chord'),(0.,.3)):
        err={}
        for element,lo,hi in [('Cl',196.,204.),('In',442.5,455.)]:
            def signal(which,grid):
                z=data[element,which][:,::-1]
                x,y=z[:2]
                base=z[-2] if background=='supplied' else np.interp(x,x[[0,-1]],y[[0,-1]])
                if grid.min()<x.min() or grid.max()>x.max():
                    raise ValueError('no extrapolation')
                return np.interp(grid,x,y-base)
            axis=np.arange(round(10*(lo+margin)),round(10*(hi-margin))+1)/10.
            y=signal(sample,axis)
            templates=signal('LICF',axis[None,:]-offsets[:,None])
            scale=(templates@y)/(templates**2).sum(axis=1)
            if min(scale)<0:
                raise ValueError('negative fitted scale')
            err[element]=np.sum((y-templates*scale[:,None])**2,axis=1)/(y@y)
        cl,ind=err['Cl'],err['In']
        joint=(cl+ind)/2
        c,i=float(offsets[cl.argmin()]),float(offsets[ind.argmin()])
        yield dict(sample=sample,background=background,shrink_window_eV=margin,
            Cl_shift_eV=c,In_shift_eV=i,In_minus_Cl_shift_eV=i-c,
            common_shift_eV=float(offsets[joint.argmin()]),
            shared_relative_error=float(np.sqrt(joint.min())),
            separate_relative_error=float(np.sqrt((cl.min()+ind.min())/2)))


def graphic_axis(folder,data):
    """Compare visible In 3d component crests with fit maxima using labeled axis ticks."""
    from PIL import Image
    from source import CLOCK
    pic=np.asarray(Image.open(folder/CLOCK).convert('RGB'))
    if pic.shape!=(1400,1600,3):
        raise ValueError('changed Fig 4')
    for threshold in (20,35,50):
        dark=np.max(pic,axis=2)<110
        ticks=[]
        for loc in (1274,1378,1481,1585):
            p=np.flatnonzero(dark[1349,loc-3:loc+4])+loc-3
            if not len(p):
                raise ValueError("In ticks")
            ticks.append(np.mean(p))
        slope,b=np.polyfit(ticks,[456.,452.,448.,444.],1)
        for sample,lo,hi,x,y in [('bare200',871,990,1250,1315),
              ('bare200',780,995,1390,1575),('treated200',1130,1250,1250,1380),
              ('treated200',1070,1250,1390,1575)]:
            r,g,blue=pic[lo:hi,x:y].astype(float).transpose(2,0,1)
            if sample=='bare200':
                j,i=np.nonzero((g-r>threshold)&(blue-r>threshold))
            else:
                j,i=np.nonzero((g-r>threshold)&(g-blue>threshold))
            center=float(np.median(i[j<=min(j)+6])+x)
            z=data['In',sample]
            component=3 if x==1250 else 2
            max_ev=float(z[0,np.argmax(z[component]-z[-2])])
            crest=float(slope*center+b)
            yield dict(sample=sample,threshold=threshold,eV_per_px=float(slope),
                crest_x=center,crest_eV=crest,fit_max_eV=max_ev,
                apparent_offset_eV=crest-max_ev)
