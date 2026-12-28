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

import math
from fractions import Fraction as Q
sys.dont_write_bytecode=True
sys.path.insert(0,str(base.resolve()/'charging/scripts'))
from contact_matching import CASES, matching
case=CASES['two']
x,r=map(Q,case[:2])
y=x*r
X=(y-x)/19
low,high=matching([Q('.2'),Q('.4')],list(map(Q,case[4].split())),x-X)
def lag(f,x,y,modes):
    B=1+sum(float(w)*1j*f/(float(t)+1j*f) for t,w in modes)
    return math.degrees(math.atan2(B.imag+float(y)*f,B.real)-math.atan2(B.imag+float(x)*f,B.real))

fig,ax=axes('Two circuits predict the same timing at the proposed frequencies','Frequency (Hz), logarithmic scale',(.080,.20,.878,.55))
key(fig,['Fivefold resistance change','Twentyfold resistance change'])
freq=[10**(-2+.005*i) for i in range(601)]
ax.set_xscale('log')
ax.grid(axis='y',color=pale,lw=.7)
ax.set_yticks([0,10,20,30,40,50],['0°','10°','20°','30°','40°','50°'])
ax.set_xticks([.01,.02,.05,.1,.2,.4,1,2,4,10],['0.01','0.02','0.05','0.1','0.2','0.4','1','2','4','10'])
ax.minorticks_off()
for a,b,c,clr,ls in [(x,y,low,teal,'-'),(X,20*X,high,amber,'--')]:
    ax.plot(freq,[lag(f,a,b,c) for f in freq],color=clr,ls=ls,lw=2)
for f in [.2,.4]:
    val=lag(f,x,y,low)
    ax.vlines(f,0,val,lw=1,colors=muted,ls=':')
    ax.scatter(f,val,s=35,color=ink,zorder=10,edgecolor='white')
ax.set_ylim(0,51)
ax.set_xlim(.009,11)
fig.savefig('lag.pdf')
plt.close(fig)

fig,ax=axes('An electrical check on the twentyfold interpretation','Frequency extension factor k at each end',(.085,.20,.875,.53))
key(fig,['At most 2% reading error','At most 5% reading error'])
rows=read('contact_storage_window')
for err,c,mark in [(.02,teal,'o'),(.05,amber,'s')]:
    rec=[r for r in rows if float(r['allowance'])==.05 and float(r['relative_error'])==err]
    X=[int(r['extension']) for r in rec]
    Y=[float(r['observed_ratio_floor']) for r in rec]
    ax.plot(X,Y,color=c,lw=1.7,marker=mark,ms=5)
ax.text(5.1,5.96,'5.41',color=teal,fontsize=10,weight='bold',ha='center')
ax.set_xlim(.5,20.5)
ax.set_ylim(0,7.6)
ax.set_xticks(X)
ax.set_yticks([0,2,4,6],['0','2×','4×','6×'])
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('window.pdf')
plt.close(fig)

fig,ax=axes('How much amplitude error lets each model fit?','Weak / enhanced resistance ratio',(.095,.20,.87,.54))
for xp,c,t in [(.028,muted,'Constant capacitance'),(.4,teal,'Slab'),(.6,amber,'Sphere')]:
    fig.text(xp,.82,t,color=c,size=10,weight='bold')
for model,c,marker in [('constant',muted,'^'),('sphere',amber,'s'),('slab',teal,'o')]:
    chosen=[r for r in read('contact_diffusion_fits') if r['model']==model and r['search']=='fixed' and float(r['ratio']) in [1,2,3,4,5,10,20,50,100]]
    X=[int(r['ratio']) for r in chosen]
    Y=[float(r['error_pct']) for r in chosen]
    ax.plot(X,Y,color=c,marker=marker,lw=1.6,ms=4)
ax.set_xscale('log')
ax.axhline(5,color=ink,lw=1,ls=':')
ax.set_xlim(.91,110)
ax.set_xticks(X,[str(k) for k in X])
ax.minorticks_off()
ax.set_ylim(0,22)
ax.set_yticks([0,5,10,15,20],['0','5%','10%','15%','20%'])
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('diffusion.pdf')
plt.close(fig)

fig,ax=axes('Sensitivity of the time ratio to reading the plotted lines','Weak / enhanced response time',(.22,.20,.73,.55))
rows=read('contact_provenance_bounds')
for j,case in enumerate(['central','stroke','strict_ink','wide']):
    for source,clr,y in [('S19',teal,3-j+.12),('R15',amber,3-j-.12)]:
        r=next(r for r in rows if r['source']==source and r['case']==case and r['measure']=='pole_free')
        ax.plot([float(r['min_ratio']),float(r['max_ratio'])],[y,y],color=clr,lw=4,solid_capstyle='butt')
key(fig,['Supplement figure S19','Review response figure R15'])
ax.set_yticks([3,2,1,0],['Central line','Entire stroke','Stricter color','Wider window'])
ax.set_ylim(-.45,3.45)
ax.grid(axis='x',color=pale,lw=.7)
tau=next(float(r['time_ratio']) for r in read('contact_provenance_fits') if r['source']=='workbook' and r['height']=='free')
ax.axvline(tau,color=ink,ls=':',lw=1.4)
fig.savefig('pixels.pdf')
plt.close(fig)
