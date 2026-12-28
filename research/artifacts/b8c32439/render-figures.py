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


fig,ax=axes('Change in apparent resistance when current rises','Temperature (°C)',(.095,.20,.86,.55))
data=read('impedance_pulses_matched')
temps=[10,20,25,30,35,45]
for i,(model,col,mk) in enumerate([('CY',teal,'o'),('HAKADI',amber,'^'),('HAIDI',ink,'s')]):
    rec={int(r['level']):r for r in data if r['gap']=='all' and r['timing']=='z' and r['model']==model and r['ms']=='100' and r['subgroup']=='T'}
    fig.text(.03+i*.32,.82,model+('  ·  lithium' if i==2 else '  ·  sodium'),size=10,color=col,weight='bold')
    ax.plot(temps,[float(rec[t]['median_delta']) for t in temps],marker=mk,ms=4.5,lw=1.6,c=col)
ax.axhline(0,c=muted,lw=.8,ls=':')
ax.grid(axis='y',color=pale,lw=.7)
ax.set_xticks(temps)
ax.set_yticks([-40,-30,-20,-10,0],['−40','−30','−20','−10','0 mΩ'])
ax.set_ylim(-46,6)
fig.savefig('cold.pdf')
plt.close(fig)

fig,ax=axes('Minimum share assigned to reaction branches at 10°C','Median lower bound across the retained pairs',(.15,.2,.77,.55))
key(fig,['Rectangular current steps','Recorded current envelopes'])
nom=read('pulse_kinetics_temperature')
alt=read('pulse_kinetics_envelope')
for j,model in enumerate(['CY','HAKADI','HAIDI']):
    for k,(rows,col) in enumerate([(nom,teal),(alt,amber)]):
        r=next(r for r in rows if r['T']=='10' and r['model']==model and r['error']=='5' and (r.get('timing')=='z' or r.get('envelope')=='suffix'))
        y=2-j+.15-.3*k
        z=100*float(r['median_share'])
        ax.barh(y,z,height=.22,color=col)
        ax.text(z+.7,y,f'{z:.1f}%',size=9.5,color=col,va='center',weight='bold')
ax.set_yticks([2,1,0],['CY','HAKADI','HAIDI'])
ax.set_xticks([0,10,20,30,40],['0','10%','20%','30%','40%'])
ax.set_ylim(-.48,2.48)
ax.set_xlim(0,46)
ax.grid(axis='x',color=pale,lw=.7)
fig.savefig('shares.pdf')
plt.close(fig)

fig,ax=axes('Which prediction works best on the held cells?','Mean absolute error (mΩ)',(.14,.20,.81,.54))
data=read('impedance_pulses_errors')
for i,(field,col,label) in enumerate([('six',teal,'Six readings'),('trained',amber,'Trained frequency'),('angular',muted,'Fixed angular rule')]):
    fig.text([.03,.32,.68][i],.82,label,size=10,color=col,weight='bold')
    for j,ms in enumerate(['10','100']):
        v=float(next(r[field] for r in data if r['kind']=='small' and r['ms']==ms and r['model']=='all' and r['split']=='held'))
        y=1-j+(1-i)*.25
        ax.barh(y,v,height=.195,color=col)
        ax.text(v+.1,y,f'{v:.2f}',size=9.5,color=col,weight='bold',va='center')
ax.set_xlim(0,7.95)
ax.set_yticks([1,0],['10 ms','100 ms'])
ax.grid(axis='x',color=pale,lw=.7)
fig.savefig('predictions.pdf')
plt.close(fig)

fig,ax=axes('Reconstructing the 10 ms reading after a long recording gap','Timing assumption',(.085,.20,.88,.55))
key(fig,['HAKADI  ·  60 paired cases','HAIDI  ·  18 paired cases'])
data=read('impedance_pulses_clock')
for model,col,off in [('HAKADI',teal,-.17),('HAIDI',amber,.17)]:
    row=next(r for r in data if r['model']==model and r['test']=='all_clocks' and r['gap']=='long' and r['ms']=='10')
    for j,k in enumerate(['z','midpoint','counter']):
        v=float(row[k])
        ax.bar(j+off,v,width=.32,color=col)
        ax.text(j+off,v+.18,f'{v:.2f}',ha='center',size=9.5,color=col,weight='bold')
ax.set_xticks([0,1,2],['First active sample','Gap midpoint','Charge counter'])
ax.set_yticks([0,2,4,6],['0','2','4','6 mΩ'])
ax.set_ylim(0,7.6)
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('timing.pdf')
plt.close(fig)
fig,ax=axes('Cold comparisons that still exclude the linear model','Error allowance per voltage change (mV)',(.086,.205,.87,.56))
key(fig,['CY  ·  22 comparisons','HAKADI  ·  22 comparisons'])
data=read('pulse_kinetics_voltage')
allowances=[0,.5,1,2,3,5]
for model,col,off in [('CY',teal,-.18),('HAKADI',amber,.18)]:
    series=[r for r in data if r['T']=='10' and r['model']==model]
    for j,e in enumerate(allowances):
        count=sum(int(r[f'above_{e}_mV']) for r in series)
        ax.bar(j+off,count,width=.335,color=col)
        ax.text(j+off,count+.7,str(count),ha='center',size=9.5,color=col,weight='bold')
ax.set_xticks(range(6),[str(x) for x in allowances])
ax.set_yticks([0,5,10,15,20])
ax.set_ylim(0,26)
ax.grid(axis='y',color=pale,lw=.7)
fig.savefig('precision.pdf')
plt.close(fig)
