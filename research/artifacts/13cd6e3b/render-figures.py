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
def chart(title,labels,vals,unit,xmax,fmt,name,second=None):
    fig,ax=plt.subplots(figsize=(7.6,2.05 if second is None else 2.6))
    fig.subplots_adjust(left=.365,bottom=.09,right=.881,top=.77)
    fig.text(.015,.898,title,fontsize=11,color=ink,fontweight='bold')
    ax.set_xlim(0,xmax)
    ax.set_ylim(-.5,2.5)
    ax.axis('off')
    for k,label in enumerate(labels):
        y=2-k
        ax.text(-.035*xmax,y,label,ha='right',va='center',color=ink)
        for value,dy,col in ([(vals[k],0,teal)] if second is None else [(vals[k],.17,teal),(second[k],-.17,amber)]):
            ax.barh(y+dy,xmax,height=.42 if second is None else .23,color=pale)
            ax.barh(y+dy,value,height=.42 if second is None else .23,color=col)
            ax.text(xmax*1.04,y+dy,fmt.format(value),color=col,weight='bold',va='center',ha='left')
    if second:
        fig.text(.37,.793,'Self-similar geometry',color=teal,weight='bold',size=9.5)
        fig.text(.66,.793,'Free exponents',color=amber,weight='bold',size=9.5)
    else:
        fig.text(.88,.89,unit,ha='right',color=muted,size=10)
    fig.savefig(name+'.pdf')
    plt.close(fig)

bounds={int(r['cap_over_gain']):r for r in read('scaling_bounds') if r['shares']=='rounded' and r['low']=='start'}
chart('Error needed to accommodate both powders',['Fixed masses, H = 280','Within 1%, H = 320','Any ratio, H = 640'],
      [float(bounds[c][tag]) for c,tag in [(280,'fixed_mass_floor'),(320,'one_pct_floor'),(640,'uniform_floor')]],'mAh/g',7.25,'{:.2f}','scale')
lo=[float(r['lower_factor']) for r in read('particle_kinetics_family')]
hi=[float(r['min_factor']) for r in read('particle_kinetics_joint') if r['size']=='free' and r['law']=='self_similar' and r['rounding']=='True']
chart('Best attainable tolerance on individual impedance components',['All 16 particles','Omit one','Omit two'],hi,'',7.4,'{:.2f}×','impedance',lo)
data={r['model']:int(r['excluded']) for r in read('profiles_polarization_bounds','materials') if r['band']=='all' and float(r['voltage_error_mV'])==20}
chart('Cycles that still conflict with the inventory model',['Constant, up to ±250 mV','Passive losses','Passive with misalignment'],[data[k] for k in ['wide','passive','slip']],'of 97 cycles',97,'{}','losses')

