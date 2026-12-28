from pathlib import Path
import csv,sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42})
base=Path(sys.argv[1])/'projects'
def read(name,project='charging'):
    with (base/project/'results'/(name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))
teal,amber,ink,muted,pale='#086563','#AA4F20','#152E44','#465F72','#DFE9ED'
def axes(title,xlabel,area=(.09,.20,.88,.59)):
    fig=plt.figure(figsize=(7.8,2.95))
    fig.text(.025,.916,title,fontsize=12,color=ink,weight='bold')
    ax=fig.add_axes(area)
    for side in ['top','right','left']: ax.spines[side].set_visible(False)
    ax.spines['bottom'].set_color(pale)
    ax.tick_params(length=0,pad=6,labelcolor=ink)
    ax.set_xlabel(xlabel,color=muted)
    ax.set_axisbelow(True)
    return fig,ax
def key(fig,tags):
    for x,c,t in zip([.028,.482],[teal,amber],tags):
        fig.text(x,.825,t,color=c,size=10,weight='bold')


import numpy as np
from math import exp
sys.path.insert(0,str(base/'charging/scripts'))
from pulse_history import correction,extrema,history_factor

src=read('pulse_history_primary')
obs={(r['model'],r['cell'],r['soc'],int(r['T'])):r for r in src
     if r['pair']=='1-3' and r['status']=='ok' and float(r['max_step'])<=61 and r['model']!='HAIDI'}
cold=[(k[:3],r,obs[k[:3]+(20,)]) for k,r in obs.items() if k[3]==10 and k[:3]+(20,) in obs]
assert len(cold)==18
cold.sort(key=lambda x:x[0])
fig,ax=axes('Same cell, same charge level, two temperatures','Shared charge settings, grouped by cell',(.12,.21,.85,.55))
key(fig,['10 °C   ·   16 above the line','20 °C   ·   0 above the line'])
cells={}
for i,(k,r,s) in enumerate(cold):
    cells.setdefault(k[1],[]).append(i)
    y,z=[float(a['stress_mV']) for a in [r,s]]
    ax.plot([i,i],[y,z],c='#B6C6CC',lw=1.3)
    ax.scatter(i,y,c=teal,s=30,marker='o',zorder=3)
    ax.scatter(i,z,c=amber,s=24,marker='s',zorder=3)
ax.axhline(5,color=ink,ls='--',lw=1)
ax.set_xticks([np.mean(v) for v in cells.values()],list(cells))
ax.set_yticks([-20,-10,0,5,10,20],['−20','−10','0','5','10','20 mV'])
ax.set_ylim(-24,23)
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('paired.pdf')
plt.close(fig)

fig,ax=axes('The short-rest result depends on current accuracy','Extra current error allowed per sample',(.09,.21,.87,.54))
key(fig,['Earlier slope','Minimax correction'])
adj=read('pulse_history_adjustment')
for j,(method,col,off) in enumerate([('slope',teal,-.17),('minimax',amber,.17)]):
    for x,ma in enumerate([0,1,5]):
        n=sum(int(r[f'at1mV_{ma}mA_1000mV']) for r in adj if r['method']==method and r['ms']=='250')
        ax.bar(x+off,n,width=.3,color=col)
        ax.text(x+off,n+1.3,str(n),color=col,ha='center',fontsize=10,weight='bold')
ax.set_xticks([0,1,2],['0 mA','1 mA','5 mA'])
ax.set_yticks([0,10,20,30,40])
ax.set_xlim(-.58,2.58)
ax.set_ylim(0,50)
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('short.pdf')
plt.close(fig)

fig,ax=axes('The optimal correction balances two opposite errors','Relaxation rate (per second)',(.13,.21,.80,.55))
key(fig,['Slope   ·   0.608 mV worst error','Minimax   ·   0.275 mV worst error'])
k=np.geomspace(.005,5.,700)
for keyname,col in [('slope',teal),('minimax',amber)]:
    c,err=correction(4,.1,.25,keyname)
    def func(k):
        return 1000*((1+c)*np.exp(-4*k)-np.exp(-4.1*k)-c*np.exp(-3.75*k))
    ax.plot(k,func(k),c=col,lw=2.)
    if keyname=='minimax':
        for p in extrema(4,.1,.25,c):
            ax.scatter(p,func(p),s=22,c=col,zorder=3)
            ax.axhline(func(p),ls=':',c=col,lw=.8)
ax.set_xscale('log')
ax.minorticks_off()
ax.set_xticks([.01,.03,.1,.3,1.,3.],['0.01','0.03','0.1','0.3','1','3'])
ax.set_yticks([-.6,-.3,0,.3],['−0.6','−0.3','0','0.3 mV'])
ax.set_ylim(-.69,.39)
ax.axhline(0,lw=.6,color=ink)
fig.savefig('peaks.pdf')
plt.close(fig)

fig,ax=axes('How much of an old voltage can affect a 100 ms dip?','Rest time (seconds)',(.145,.21,.81,.55))
fig.text(.03,.824,'Largest possible contribution from 1 V of initial polarization',size=10,color=teal,weight='bold')
l=np.geomspace(1,4500,300)
ax.loglog(l,[1000*history_factor(t,.1) for t in l],lw=2,color=teal)
ax.set_ylim(.006,60)
for t,offset in [(4,(12,-2)),(3000,(-100,13))]:
    val=1000*history_factor(t,.1)
    ax.scatter(t,val,c=amber,s=23,zorder=5)
    ax.annotate(f'{val:.3g} mV',(t,val),xytext=offset,textcoords='offset points',color=ink,weight='bold')
ax.set_xticks([1,4,20,100,500,3000],['1','4','20','100','500','3000'])
ax.set_yticks([.01,.1,1,10],['0.01','0.1','1','10 mV'])
ax.minorticks_off()
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('memory.pdf')
plt.close(fig)
