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
ax.set(xlim=(0,.9),ylim=(-2.25,1.55),ylabel='Past change (mV)')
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

from rest_four import CASES
fig,ax=axes('When a longer recording changes the answer','Time since rest began (s)',(.20,.215,.755,.55))
key(fig,('Three voltage samples','Four voltage samples'))
for i,(lbl,col,pts) in enumerate([('2.0 s history',teal,[4-float(Y),4-float(X),4]),
                                 ('2.3 s history',amber,[1.7,4-float(CASES[1][2]),4-float(CASES[1][1]),4])]):
    y=1-i
    ax.plot([2-.3*i,4],[y,y],color=col,lw=2)
    ax.plot([4,5],[y,y],color=muted,lw=.8,ls='--')
    ax.scatter(pts,[y]*len(pts),s=60,color=col,zorder=4)
    ax.scatter(5,y,marker='D',s=30,color=ink)
    for xx in pts:
        ax.text(xx,y+.22,f'{xx:.2f}',ha='center',color=col,fontsize=9)
    ax.text(4.58,y+.19,['5.97 mV','5.61 mV'][i],ha='center',color=ink,weight='bold',fontsize=9)
ax.set_yticks([1,0],['2.0 s history','2.3 s history'])
ax.set_xticks([1.7,2,2.5,3,3.5,4,4.5,5])
ax.set(xlim=(1.55,5.12),ylim=(-.3,1.51))
finish(fig,'lag')
fig,ax=axes('Covering every choice of two earlier readings','Older lag, y (seconds)',(.115,.21,.86,.56))
key(fig,('Continuous bound up to 2 s','Four additional witnesses'))
ax.fill_between([0,2],[0,0],[0,2],color=teal,alpha=.23)
ax.plot([0,2,2,0],[0,2,0,0],lw=1,color=teal)
ax.text(1.3,.7,'C96',ha='center',color=teal,weight='bold')
for i in range(3):
    l=2+i*.1
    ax.fill_between([l,l+.1],[0,0],[1.2,1.2],edgecolor=amber,color=amber,alpha=.23 if i!=1 else .5)
    ax.text(l+.05,.6,str(i+1),color=ink,va='center',ha='center',weight='bold')
ax.fill_between([2,2.3],[1.2,1.2],[2,2.3],color=amber,alpha=.65)
ax.text(2.15,1.65,'4',color=ink,ha='center',weight='bold')
ax.set(xlim=(0,2.4),ylim=(0,2.4),ylabel='Newer lag, x (s)')
ax.set_xticks([0,.5,1,1.5,2,2.3])
ax.set_yticks([0,.6,1.2,1.8,2.3])
finish(fig,'coverage')
fig,ax=axes('Why a longer history can reveal a hidden difference','Time before the present reading (s)',(.115,.205,.86,.56))
key(fig,('Two-second witness','Updated 2.3-second witness'))
z=np.linspace(0,2.3,800)
params=list(map(float,CASES[1]))
ax.axhspan(0,1,color='#E1F0ED')
ax.axhline(0,color=muted,lw=.8)
ax.axhline(1,color=muted,lw=.8)
for w,r,k in [(WEIGHTS,RATES,teal),([params[9],-params[10],1-params[9]-params[10]],params[6:9],amber)]:
    ax.plot(z,sum(float(i)*inc(j,z) for i,j in zip(w,r)),color=k,lw=2.4)
ax.scatter([params[1],params[2],2.3],[1,0,1],s=22,color=amber,zorder=5)
ax.set(xlim=(0,2.35),ylim=(-.25,3.8),ylabel='Past change (mV)')
ax.text(.09,2.5,'Shading marks the range that the',fontsize=9,color=muted)
ax.text(.09,2.09,'measurement errors can hide.',fontsize=9,color=muted)
finish(fig,'extra')
fig,ax=axes('At a fixed lag, noisier readings change the best weight','Error bound per reading (mV)',(.115,.21,.86,.56))
from rest_design import fixed,decay
A=balanced(4,1,1)[4]*500
B=decay(4,1,1,np.log(1.25))[1]*500
eps=np.linspace(0,65,350)
ax.axvspan(A,B,color='#E1F0ED')
ax.plot(eps,[fixed(4,1,1,2*v/1000)[0] for v in eps],lw=2.5,color=teal)
ax.set(xlim=(0,65),ylim=(-.05,.89),ylabel='Multiplier')
ax.text(9,.24,'Balanced',color=teal,ha='center')
ax.text((A+B)/2,.09,'Adjusted',color=teal,ha='center')
ax.text((B+65)/2,.24,'Hold',color=teal,ha='center')
fig.text(.028,.822,'One-second lag and horizon   /   Four-second rest   /   One-volt mode budget',color=muted,size=10)
finish(fig,'regimes')

import ast
records=[]
for line in (base.parent/'manuscripts/rest-forecast/rounded.txt').read_text().splitlines():
    source,cell,rest=line.split(' ',2)
    values=ast.literal_eval(rest.split(' earlier_than_window')[0])
    records.append((cell if source=='A123' else 'HAKADI 2',values))
bars('A fourth reading helped on three cells and hurt on one',
     [r[0] for r in records],[r[1]['triple'] for r in records],[r[1]['inside'] for r in records],
     ('Three readings','Four within 2.3 seconds'),'rounded',.76)

