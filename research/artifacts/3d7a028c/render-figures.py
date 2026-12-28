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
sys.path.insert(0,str(base/'charging'/'scripts'))
from rest_design import design,balanced
from rest_certificate import X,Y,C,D,RATES,WEIGHTS
def finish(fig,name):
    fig.savefig(name+'.pdf')
    plt.close(fig)
def bars(title,labels,a,b,tags,name,xmax,sp=.22):
    fig,ax=axes(title,'Mean absolute error (mV)    •    smaller is better',(.235,.21,.73,.55))
    key(fig,tags)
    ax.grid(axis='x',color=pale)
    for off,vals,col in [(-.18,a,teal),(.18,b,amber)]:
        y=np.arange(len(labels))+off
        ax.barh(y,vals,color=col,height=.29)
        for z,v in zip(y,vals):
            ax.text(v+xmax*.014,z,f'{v:.3f}',va='center',color=col,fontsize=9)
    ax.set_yticks(np.arange(len(labels)),labels)
    ax.set_xlim(0,xmax)
    ax.invert_yaxis()
    finish(fig,name)
test=read('rest_forecast_transfer')
bars('Other cells helped predict the next second',
     [r['cell'] if r['source']=='A123' else 'HAKADI 2' for r in test],
     [float(r['fitted']) for r in test],[float(r['triple']) for r in test],
     ('Two readings, learned on other cells','Three readings, theoretical design'),'learned',.65)
s,c,r,H=design(4,1,.001)
_,_,a,b,A,B,_=balanced(4,1,s)
p=(.001+B)/(A+B)
def inc(k,z):
    k=float(k)
    return 1000*(np.exp(-k*(4-z))-np.exp(-k*4))
fig,ax=axes('How far back must the third reading be?','Time before the present reading (s)',(.1,.21,.865,.55))
key(fig,('Masked by reading errors','An earlier point helps'))
z=np.linspace(0,.9,901)
y=p*inc(a,z)-(1-p)*inc(b,z)
ax.axhspan(0,1,color='#E1F0ED')
ax.axhline(0,color=ink,lw=.8)
ax.plot(z[z<=H],y[z<=H],lw=2.5,color=teal)
ax.plot(z[z>H],y[z>H],lw=2.5,color=amber)
for x,v,k in [(s,1,teal),(H,0,amber)]:
    ax.scatter(x,v,color=k,s=35,zorder=5)
    ax.vlines(x,-1.85,v,color=k,ls=':',lw=1.1)
ax.text(s+.019,1.1,'Best pair   0.346 s',color=teal,fontsize=10)
ax.text(H-.014,-1.28,'Threshold   0.663 s',ha='right',color=amber,fontsize=10)
ax.set(xlim=(0,.9),ylim=(-2.05,1.55),ylabel='Past change (mV)')
finish(fig,'cutoff')
fig,ax=axes('Two different histories can hide in the same readings','Time since rest began (s)',(.1,.21,.865,.55))
key(fig,('Opposite true voltages','Allowed error around zero'))
t=np.linspace(2,5,900)
v=sum(float(w)*inc(k,4-t) for k,w in zip(RATES,WEIGHTS))-.5
ax.fill_between([2,4],[-.5,-.5],[.5,.5],color=amber,alpha=.25)
ax.axhline(0,color=muted,lw=.7)
ax.axvline(4,color=muted,lw=.7,ls='--')
ax.plot(t,v,color=teal,lw=2)
ax.plot(t,-v,color=teal,lw=2,ls='--')
ax.set(xlim=(2,5),ylim=(-6.75,6.75),ylabel='Voltage shift (mV)')
ax.text(3.93,3.2,'Observe until 4 s',color=muted,ha='right')
ax.text(4.94,5.47,'+5.97',ha='right',color=teal,weight='bold')
ax.text(4.94,-6.08,'−5.97',ha='right',color=teal,weight='bold')
finish(fig,'hidden')
temps=[r for r in read('rest_forecast_diffusion_temperatures') if r['ahead']=='1000']
fig,ax=axes('The choice of curve depends on the cell and temperature','Temperature (°C)',(.13,.20,.84,.54))
key(fig,('Below zero favors diffusion','Above zero favors log time'))
ax.axhline(0,color=ink,lw=1)
ax.axhspan(-22,0,color='#E9F3F1')
ax.axhspan(0,12,color='#FAEFE8')
for name,mark,k in [('CY','o',ink),('HAIDI','s',teal),('HAKADI','^',amber)]:
    sub=[r for r in temps if r['source']==name]
    d=np.array([float(r['ten'])-float(r['log_time']) for r in sub])*1000
    ax.plot([int(r['T']) for r in sub],d,color=k,lw=1.7,marker=mark,ms=6,label=name)
ax.set_xticks([10,20,25,30,35,45])
ax.set(xlim=(8,47),ylim=(-22,12),ylabel='MAE difference (µV)')
ax.legend(frameon=False,ncol=3,loc='upper right',fontsize=9)
finish(fig,'temps')

