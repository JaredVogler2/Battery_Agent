from rehm_impedance import *
from collections import Counter
import sys
def segments(t,current):
    indices = np.flatnonzero(np.abs(current)>.05)
    for g in np.split(indices,np.flatnonzero(np.diff(indices)>1)+1):
        if len(g)<5:continue
        a,b=g[0],g[-1]
        yield a,b,t[b]-t[a],np.median(current[g])
if __name__=='__main__':
 sums=Counter(); unknown=Counter()
 for model,c,T,s,time,v,I in records('.',sys.argv[1:],'timeseries_raw'):
    t=(time-time[0])*3600
    shape=[]
    orient=[]
    for a,b,d,i in segments(t,I):
        if .12<=d<=.18 and .06<abs(i)<.40:kind='s'
        elif d<12 and abs(i)>.65:kind='b'
        else:continue
        shape.append((kind,np.sign(i)))
        if (i<0 or kind=='s') and (t[a]-t[a-5]>.01 or np.max(abs(I[a-5:a]))>.03):
            unknown[(model,c,'bad pre',kind,np.sign(i))]+=1
        if i<0 and kind=='b' and d<9:
            unknown[(model,c,'cut long')]+=1
    desc=tuple(sorted((k,int(h),n) for (k,h),n in Counter(shape).items()))
    sums[model,desc]+=1
 print(sums,unknown)
