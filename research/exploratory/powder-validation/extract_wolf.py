"""Reconstruct Wolf et al., Adv Sci (2026), DOI 10.1002/advs.78248, Fig 2c.
The plotted vol% curve is CC BY 4.0. This is a digitization, not raw bin data.
Requires PyMuPDF 1.26.6 and numpy. Run in a scratch directory."""
import hashlib, math, csv, urllib.request
from pathlib import Path
import fitz
import numpy as np
SOURCE="https://pmc-oa-opendata.s3.amazonaws.com/PMC13658891.1/PMC13658891.1.pdf"
SHA="f699866d57dfbdaf4dbd00b1bc36c35dc139970d7cc03b097531f2d5c64c35c0"
def get_paths():
    f=Path('13658891.pdf')
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(SOURCE,timeout=50).read())
    assert hashlib.sha256(f.read_bytes()).hexdigest()==SHA
    pdf=fitz.open(f)
    assert pdf[5].get_contents()==[14]
    stream=pdf.xref_stream(14)
    # Stop before the unrelated XRD traces to avoid parsing ~2.8 million commands.
    pdf.update_stream(14,stream[:stream.index(b'0.90951 0.56475 0.068116 0.00293 sc')]+b'\nQ')
    p=pdf[5].get_drawings()
    assert p[127]['fill']==p[140]['fill'] and len(p[127]['items'])==836
    return p

def line_segments(paths):
    segments=[]
    for path in paths:
        for op,*pts in path['items']:
            xy=np.array([(v.x,v.y) for v in pts])
            if op=='c':
                t=np.linspace(0,1,33)
                xy=np.stack(((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3),axis=-1)@xy
            else: assert op=='l'
            segments.extend(np.column_stack((xy[:-1],xy[1:])))
    return np.asarray(segments).T

def calibrate(p):
    # Log x axis 0.01, 0.1, 1, 10 micrometres. Linear y axis 0 .. 25 vol%.
    ticks_x=np.array([(p[i]['rect'].x0+p[i]['rect'].x1)/2 for i in range(39,43)])
    ticks_y=np.array([(p[i]['rect'].y0+p[i]['rect'].y1)/2 for i in range(86,92)])
    ax,bx=np.polyfit([-2,-1,0,1],ticks_x,1)
    ay,by=np.polyfit([0,5,10,15,20,25],ticks_y,1)
    return ax,bx,ay,by

def curve(p,n):
    ax,bx,ay,by=calibrate(p)
    # Pristine NCM is the grey line. Include the split overlapped paths.
    x0,y0,x1,y1=line_segments(p[127:136])
    edges=np.linspace(min(x0.min(),x1.min()), max(x0.max(),x1.max()), n+1)
    x=(edges[1:]+edges[:-1])/2
    bounds=[]
    for xi in x:
        keep=(x0>xi)!=(x1>xi)
        ys=y0[keep]+(y1[keep]-y0[keep])*(xi-x0[keep])/(x1[keep]-x0[keep])
        assert len(ys)>=2,xi
        bounds.append([max(0,(ys.max()-by)/ay), max(0,(ys.min()-by)/ay)])
    lower,upper=np.array(bounds).T
    central=(lower+upper)/2
    d=10**((x-bx)/ax)
    return d,central,lower,upper

def normalize(y): return y/y.sum()
def quantiles(d,w):
    return np.interp([.1,.5,.9],np.cumsum(w)-w*.5,d)
def uptake(d,w,ell):
    u=1-sum(np.exp(-(2*np.pi*k*ell/d)**2)*(6/(np.pi*k)**2) for k in range(1,161))
    return w@u
def run():
    p=get_paths()
    print('calibration', calibrate(p))
    table=[]
    for n in [256,1024,4096]:
        d,center,lo,hi=curve(p,n)
        print('grid, peak diameter, peak height',n,d[np.argmax(center)],center.max())
        if n==1024:
            w=normalize(center)
            np.savetxt('wolf_fig2c.csv',np.column_stack((d,center,lo,hi,w,np.cumsum(w))),delimiter=',',fmt='%.12g',header='d_um,trace_mid_vol_pct,trace_low_vol_pct,trace_high_vol_pct,log_grid_volume_share,cumulative_share',comments='')
        for mode,f in [('log_mid',center),('log_lo',lo),('log_hi',hi),('linear_mid',center*d),('fines_heavy',np.where(d<3.8,hi,lo)),('coarse_heavy',np.where(d<3.8,lo,hi))]:
            w=normalize(f)
            qs=quantiles(d,w)
            row=[n,mode,*qs,*[1/uptake(d,w,e) for e in (.1,.5,1,2)]]
            table.append(row)
            print(mode,np.round(row[2:],5))
    with open('wolf_sensitivity.csv','w',newline='') as out:
        csv.writer(out).writerows([['n','mode','d10_um','d50_um','d90_um','floor_at_0.1um','floor_at_0.5um','floor_at_1um','floor_at_2um'],*table])
if __name__=='__main__':run()
