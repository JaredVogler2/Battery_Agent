"""Second experimental series. Reconstruct Q(V) from Ying Fig. 2A, not source traces."""
import numpy as np
from source import PLOT

# Approximate horizontal pixel centers to distinguish discharge from charge and text.
# Pixels near the crossings are omitted. Axis origin is top left.
ROW=[80,100,125,150,170,190,200,225,250,275,300,350,400,450,500]
ANCHORS={2:[128,136,156,181,208,246,270,324,354,373,387,404,414,422,430],
         0:[130,144,166,194,224,265,290,352,395,427,449,469,480,491,498]}
X0=127.
SCALE=300/(732.5-X0)
VPIX=2.4/(503.-53.)
# Charge end and 4.4 V tick positions in the same panel, measured at arrow/dash.
CHARGE={2:(571.5,333.5),0:(645.,325.5)}


def extract(image,channel,threshold=45,skip=0):
    diff=image[:,:,channel]-image[:,:,2-channel]
    yy=[72]
    xx=[X0]
    for y in range(80,502):
        if 153-skip<=y<=169+skip:
            continue
        center=np.interp(y,ROW,ANCHORS[channel])
        w=6 if y>=430 else 11
        xs=np.arange(round(center)-w,round(center)+w+1)
        pts=xs[diff[y,xs]>threshold]
        if len(pts):
            xx.append(float(np.median(pts)))
            yy.append(y)
    if len(yy)<360 or max(np.diff(yy))>38:
        raise ValueError("insufficient line")
    # At the final black axis take the last line center.
    x=np.array(xx+[xx[-1]])
    v=2.2+(503.-np.array(yy+[503]))*VPIX
    q=np.maximum.accumulate(x-X0)*SCALE
    if max(abs(q-(x-X0)*SCALE))>2:
        raise ValueError("unexpected line selection")
    return v[::-1],q[::-1],len(yy)-1


def delivered(v,q,cut,dx=0,dy=0):
    # Bound Q(V) using an adverse horizontal shift and vertical registration offset.
    # dx,dy > 0 are favorable for energy.
    base=v+dy*VPIX
    levels=np.union1d([cut,4.6],base[(base>cut)&(base<4.6)])
    # Include exact zero clipping in lower envelope.
    if dx<0:
        edges=q+dx*SCALE
        for i in np.flatnonzero(edges[:-1]*edges[1:]<0):
            mid=base[i]-edges[i]*(base[i+1]-base[i])/(edges[i+1]-edges[i])
            if cut<mid<4.6:
                levels=np.union1d(levels,[mid])
    amount=np.maximum(0,np.interp(levels,base,q)+dx*SCALE)
    return float(amount[0]),float(np.trapezoid(amount,levels))


def controls(folder):
    from PIL import Image
    img=np.array(Image.open(folder/PLOT).convert('RGB'),dtype=float)
    if img.shape!=(1916,1600,3):
        raise ValueError('changed image')
    for k,name in [(2,'LRMO'),(0,'W_spin')]:
        end,start=CHARGE[k]
        for threshold,skip in ((45,0),(30,6),(65,6)):
            v,q,n=extract(img,k,threshold,skip)
            for cut in (2.2,2.5,3.5,3.65):
                val,a=delivered(v,q,cut)
                lo,b=delivered(v,q,cut,-4,-1)
                hi,c=delivered(v,q,cut,4,1)
                yield dict(series=name,threshold=threshold,widen_mask_px=skip,rows=n,cut_vsLi_V=cut,
                    first_charge_mAhg=(end-X0)*SCALE,charge_over4p4_mAhg=(end-start)*SCALE,
                    q_mAhg=val,q_low=lo,q_high=hi,
                    E_Whkg=cut*val+a,E_low=cut*lo+b,E_high=cut*hi+c,
                    mean_V=cut+a/val,mean_low=cut+b/hi,mean_high=cut+c/lo)
