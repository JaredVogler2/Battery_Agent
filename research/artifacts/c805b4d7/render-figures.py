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

ws=read('contact_phase_windows')
fig,ax=axes('Where the resistance predictions separate','Frequency (Hz), logarithmic scale',(.080,.20,.887,.55))
key(fig,['Upper limit for ratios 1 to 5','Lower limit for ratios 20 and above'])
data=[r for r in ws if float(r['peak_error'])==.05]
freq=[float(r['Hz']) for r in data]
ax.set_xscale('log')
ax.grid(axis='y',color=pale,lw=.7)
ax.set_yticks([0,20,40,60],['0°','20°','40°','60°'])
ax.set_xticks([.01,.02,.05,.1,.2,.4,1,2,4,10],['0.01','0.02','0.05','0.1','0.2','0.4','1','2','4','10'])
ax.minorticks_off()
for i,c,mark in [('small_max_difference',teal,'o'),('large_min_difference',amber,'s')]:
    ax.plot(freq,[float(r[i]) for r in data],color=c,marker=mark,markersize=4,linewidth=1.3)
ax.set_ylim(-3,70)
ax.set_xlim(.008,12)
ax.vlines(.4,41.67,59.18,color=ink,linewidth=1.8)
ax.annotate('17.5°',(.4,50),(.204,48),color=ink,size=9.5,weight='bold')
fig.savefig('lag.pdf')
plt.close(fig)

fig,ax=axes('How much flexibility helps','Worst multiplicative error factor',(.085,.20,.866,.53))
key(fig,['Single relaxation time','Any positive mixture'])
rows=[r for r in read('optical_relaxation_amplitudes') if r['subset']=='full']
for j,row in enumerate(rows):
    a=float(row['one_high'])
    b=float(row['mix_high'])
    ax.plot([a,b],[6-j,6-j],lw=2,color=muted)
    ax.scatter(a,6-j,facecolors='white',edgecolors=teal,s=58,linewidths=1.5,zorder=3)
    ax.scatter(b,6-j,color=amber,s=14,zorder=4)
ax.grid(axis='x',color=pale,lw=.7)
ax.set_xlim(1,1.9)
ax.set_yticks(range(7),[r['panel'] for r in reversed(rows)])
ax.set_ylim(-.6,6.6)
fig.savefig('spectra.pdf')
plt.close(fig)

fig,ax=axes('Changing the geometry changes the inferred depth','Charging depth in unit cells',(.225,.23,.71,.47))
fig.text(.025,.812,'Point shows the median. Thick line spans the middle half of particles.',color=muted,fontsize=10)
rows=[r for r in read('optical_depth_parametric') if r['calibration']=='20g' and r['regression']=='origin']
for j,r in enumerate(rows):
    vals=[float(r[key]) for key in ('min_cells','q1_cells','median_cells','q3_cells','max_cells')]
    ax.plot([vals[0],vals[-1]],[2-j,2-j],lw=1.5,color=muted)
    ax.plot([vals[1],vals[-2]],[2-j,2-j],lw=6,color=teal,solid_capstyle='butt')
    ax.scatter(vals[2],2-j,color=amber,s=56,zorder=5,edgecolors='white')
    ax.text(vals[-1]+.07,2-j,f'{vals[2]:.2f}',va='center',weight='bold',color=ink,size=9)
ax.axvline(2,ls=':',lw=1,color=muted)
ax.set_yticks([2,1,0],['Six faces','Thin shell','Five faces'])
ax.set_xlim(1.5,4.3)
ax.set_ylim(-.7,2.7)
fig.savefig('depth.pdf')
plt.close(fig)
