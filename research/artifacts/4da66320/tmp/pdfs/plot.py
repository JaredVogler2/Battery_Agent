"""Render the illustration in section 6. Run with the repository root as first argument."""
import json
from pathlib import Path
import sys
import numpy as np
import matplotlib.pyplot as plt

base=Path(sys.argv[1])
cases=json.loads((base/'projects/charging/scripts/ramp_trials.json').read_text())
case,=[c for c in cases if c['sample']=='pair' and c['h']=='0.001']
p,x,y,o,g,r,b=map(float,case['five'][0].split())
h,w=map(float,(case['h'],case['w']))
def A(t):
    z=sum(np.exp(-np.pi**2*j*j*t)/j**4 for j in range(1,23))
    return np.where(t<1/64,4*t*np.sqrt(t/np.pi)-1.5*t*t,t-1/15+6*z/np.pi**4)
def G(t,k):
    return (A(k*(t+w))-A(k*t))/(k*w)
def residual(t):
    return 100*((G(t+h,2)+G(t+h,2/3))/2-o-g*G(t+b,r))
t=np.linspace(0,1,2500)**4
ts=np.array([0,p,x,y,1])
assert np.max(abs(abs(residual(ts))-1.0006041))<2e-7
ink,sea,amber='#152e44','#086563','#aa4f20'
fig,ax=plt.subplots(figsize=(6.35,2.65))
fig.subplots_adjust(bottom=.25,top=.94,left=.13,right=.959)
ax.axhline(0,linewidth=.65,color='#8195A3')
ax.fill_between([0,1],-1,1,color='#edf6f5')
ax.plot(t**.25,residual(t),color=ink,lw=1.7)
ax.scatter(ts**.25,residual(ts),s=32,color=amber,zorder=4,ec='white',lw=.8)
ax.set_xlim(-.019,1.019)
ax.set_ylim(-1.22,1.22)
ax.set_ylabel('Residual (% of full step)',fontsize=9,color=ink)
ax.set_xlabel('Observation time (fourth-root scale)',fontsize=9,color=ink,labelpad=6)
ax.set_xticks(ts**.25,['0','0.00292','0.05788','0.24660','1'])
ax.set_yticks([-1,-.5,0,.5,1])
ax.tick_params(labelsize=8,colors=ink,width=.5,length=2.5)
for name,v in ax.spines.items():
    v.set_visible(name in ('bottom','left'))
    v.set_color('#B5C1C8')
fig.savefig('contacts.pdf')
