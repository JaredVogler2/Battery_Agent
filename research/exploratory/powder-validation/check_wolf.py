"""Recheck reconstructed C35 bounds. No import from project files."""
from pathlib import Path
import numpy as np, csv, hashlib
reference='wolf_fig2c.csv'
d,y,lo,hi,w,cdf=np.loadtxt(reference,delimiter=',',skiprows=1).T
assert np.all(np.diff(d)>0) and np.all(lo<=y) and np.all(y<=hi)
assert np.isclose(w.sum(),1) and np.allclose(w.cumsum(),cdf)
width=np.mean(np.diff(np.log(d)))*sum(y)*0.01
print('log-bin heuristic assuming vol pct per equal log-bin: width, shift',width,np.exp(-width/2))
def u(d,l):
    x=2*l/d
    return 1-sum(np.exp(-(np.pi*n*x)**2)/n**2 for n in range(1,161))*6/np.pi**2
with open('wolf_c35.csv','w',newline='') as f:
    out=csv.writer(f)
    out.writerow('scenario length_um d10_um d50_um d90_um floor_min reconstructed_floor floor_max median_proxy'.split())
    for mode,ds,wt in [('log_mid',d,w),('half_bin_hypothesis',d*np.exp(-width/2),w),('linear_mid',d,d*w)]:
        wt=wt/wt.sum()
        q=np.interp([.1,.5,.9],np.cumsum(wt)-wt/2,ds)
        print(mode,q)
        for l in [.1,.25,.5,1.,2.,3.,5.,10.]:
            a,b,c=u(q,l)
            low=.1*a+.4*b+.4*c
            high=.1+.4*a+.4*b+.1*c
            actual=wt@u(ds,l)
            assert low-2e-15<=actual<=high+2e-15
            out.writerow([mode,l,*q,1/high,1/actual,1/low,1/b])
            if l in [.5,1,2]:print(' ',l,1/high,1/actual,1/low,1/b)
for file in ('13658891.pdf','13658891.xml','extract_wolf.py','wolf_fig2c.csv','wolf_sensitivity.csv','wolf_c35.csv'):
    print(file,hashlib.sha256(Path(file).read_bytes()).hexdigest())
