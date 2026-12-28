"""Additional PDF illustrations. Pass the unzipped source directory as argument."""
import csv
import sys
from pathlib import Path
import matplotlib.pyplot as plt

base=Path(sys.argv[1])/'projects'
with (base/'charging/results/size_order.csv').open() as f:
    trial=next(csv.DictReader(f))
u,v=(float(trial[k]) for k in ['first','second'])
assert abs(u+2*v-float(trial['attained_variation']))<2e-8
ink,sea,amber,gray='#152e44','#086563','#aa4f20','#d8e3e5'
plt.rcParams.update({'axes.labelsize':9,'xtick.labelsize':8,'ytick.labelsize':8,
                    'text.color':ink,'axes.labelcolor':ink,'axes.spines.right':False,
                    'axes.spines.top':False,'axes.edgecolor':gray})
fig,ax=plt.subplots(figsize=(6.3,2.48))
fig.subplots_adjust(left=.12,right=.97,top=.96,bottom=.27)
for i in range(3):
    if i!=1:ax.axvspan(i,i+1,color='#ecf4f5')
ax.plot([-.6,.23,.77,1.23,1.77,2.23,2.77,3.6],[u,u,0,0,v,v,0,0],lw=2,color=ink)
for x,y,arm in zip([.23,.77,1.23,1.77,2.23,2.77],[u,0,0,v,v,0],'BAABBA'):
    ax.scatter(x,y,color=sea if arm=='A' else amber,s=40,ec='white',lw=.85,zorder=3)
    ax.text(x,y+17,arm,ha='center',fontsize=8,color=sea if arm=='A' else amber,weight='bold')
ax.set_xticks([.5,1.5,2.5],['53','54','55'])
ax.set_ylim(-12,267)
ax.set_xlim(-.6,3.6)
ax.set_xlabel('Diameter channel (zero-based index, schematic positions)')
ax.set_ylabel('Capacity (mAh/g)')
fig.savefig('variation.pdf')
with (base/'materials/results/profiles_inventory_joint.csv').open() as f:
    records=[r for r in csv.DictReader(f) if r['scenario']=='profiles_stress' and float(r['mV'])==20 and r['band']!='all']
assert len(records)==3
fig,ax=plt.subplots(figsize=(6.3,2.56))
fig.subplots_adjust(left=.20,right=.94,top=.96,bottom=.24)
for i,row in enumerate(records):
    a,b=float(row['min_shortfall']),float(row['max_shortfall'])
    ax.plot([a,b],[2-i]*2,color=sea,linewidth=5,solid_capstyle='round')
    ax.text(a-.45,2-i,'%.2f'%a,ha='right',va='center',fontsize=9)
    ax.text(b+.45,2-i,'%.2f'%b,ha='left',va='center',fontsize=9)
ax.set_yticks([2,1,0],['Early (17)','Middle (30)','Late (50)'])
ax.set_xlabel('Unexplained charge lower bound (mAh/g NVP)')
ax.set_xlim(-.18,22)
ax.axvline(0,color=amber,lw=1)
ax.set_ylim(-.53,2.53)
ax.set_axisbelow(True)
ax.grid(axis='x',color=gray,lw=.5)
ax.spines['left'].set_visible(False)
fig.savefig('sodium.pdf')
