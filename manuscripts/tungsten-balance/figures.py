"""Generate the two original vector figures directly from the numeric tables."""
import csv
import os

os.environ.setdefault('SOURCE_DATE_EPOCH', '1798675200')
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.ticker import MultipleLocator
from balance import HERE, REDOX, breakpoint, verify

OUT = HERE/'figures'
INK, GRAY, BLUE, RED, GREEN = '#152F40', '#496070', '#17599C', '#B44217', '#00645E'
mpl.rcParams.update({
    'font.size': 9, 'axes.labelsize': 9, 'axes.titlesize': 10, 'axes.titleweight': 'bold',
    'font.family': 'DejaVu Sans', 'text.color': INK, 'axes.labelcolor': INK,
    'xtick.color': INK, 'ytick.color': INK, 'axes.titlepad': 10,
    'axes.edgecolor': GRAY, 'axes.spines.top': False, 'axes.spines.right': False,
    'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.linewidth': .75, 'axes.axisbelow': True,
})


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def save(fig, name):
    fig.savefig(OUT/(name+'.pdf'), metadata={'Creator':'Matplotlib','Author':''})
    plt.close(fig)


def comparison():
    data = {x['series']:x for x in read(REDOX/'wash_bracket.csv')
            if x['omit_hidden']=='1' and float(x['x_allowance'])==5}
    limits = {x['scenario']:x for x in read(HERE/'bounds.csv') if x['dx_pixels']=='5'}
    fig, (a, b) = plt.subplots(1,2,figsize=(6.48,3.02),gridspec_kw={'width_ratios':[1,1.13]})
    fig.subplots_adjust(left=.091,right=.974,top=.84,bottom=.18,wspace=.36)
    a.set_title('a   First discharge',loc='left')
    a.set(xlim=(-.29,1.29),ylim=(80,212),ylabel='Specific capacity (mAh/g)')
    a.set_xticks([0,1],['Before wash','After wash'])
    a.yaxis.set_major_locator(MultipleLocator(20))
    a.grid(axis='y',color='#DCE6EB',lw=.65)
    for names,col,mk,label in [(('C16','W16'),BLUE,'o','W-treated'),(('B17','D17'),GREEN,'s','Plain')]:
        q = [float(data[n]['q_mAhg']) for n in names]
        err = [float(data[n]['q_high'])-v for n,v in zip(names,q)]
        a.errorbar([0,1],q,yerr=err,color=col,marker=mk,capsize=4,lw=1.6,markersize=4)
        for i,v in enumerate(q):
            y=v+(10 if names[0]=='C16' or i else -15)
            a.text(i,y,f'{v:.1f}',ha='center',color=col,fontsize=8.6)
        a.text(.5,sum(q)/2+(10 if names[0]=='C16' else -14),label,
               ha='center',weight='bold',fontsize=8.5,color=col)
    b.set_title('b   Mass needed and available',loc='left')
    b.set(xlim=(0,9.15),ylim=(-.45,3.86),xlabel='Mass fraction before washing (%)')
    b.set_yticks([])
    b.grid(axis='x',color='#DCE6EB',lw=.65)
    b.spines['left'].set_visible(False)
    b.set_xticks([0,2,4,6,8])
    for i,(n,label) in enumerate([('salt_cations_only','Lithium tungstate only'),
            ('dry_oxides','Dry Li–W oxides'), ('dry_extended','Also allow carbonate and hydroxide'),
            ('dry_extended','Minimum needed for equal charge')]):
        v=float(limits[n]['loss_needed_pct' if i==3 else 'loss_ceiling_pct'])
        col=RED if i==3 else BLUE
        b.barh(i,v,color=col,height=.3)
        b.text(v+.11,i,f'{v:.2f}',va='center',color=col,weight='bold',fontsize=8.8)
        b.text(0,i+.267,label,fontsize=8.3,weight='bold' if i==3 else 'regular')
    save(fig,'comparison')


def tolerance():
    data = read(HERE/'frontier.csv')
    x = [float(r['assay_radius_pct']) for r in data if float(r['opposing_capacity_radius_at_tie_pct'])>0]
    y = [float(r['opposing_capacity_radius_at_tie_pct']) for r in data[:len(x)]]
    x.append(float(100*breakpoint()))
    y.append(0.)
    fig,ax=plt.subplots(figsize=(6.48,3.08))
    fig.subplots_adjust(left=.102,right=.968,top=.947,bottom=.184)
    ax.set(xlim=(0,2.85),ylim=(0,2.38),xlabel='Additional error allowed on each elemental ratio (%)',
           ylabel='Capacity scale error per curve (%)')
    ax.grid(color='#E1E9EC',lw=.7)
    ax.fill_between(x,y,color='#D9EFEB')
    ax.plot(x,y,color=GREEN,lw=2.2)
    t=float(100*breakpoint(True)[0])
    ax.plot([0,2.26],[0,2.26],ls='--',lw=1.1,color=GRAY)
    ax.text(1.97,2.18,'Equal errors',fontsize=8.2,ha='right',color=GRAY)
    ax.plot(t,t,'o',ms=6,color=RED)
    ax.annotate('Both errors at 1.105%',xy=(t,t),xytext=(.27,1.98),color=RED,weight='bold',
                arrowprops={'arrowstyle':'-','color':RED,'shrinkB':5},fontsize=8.7)
    ax.text(.53,.84,'Mass loss alone\nfalls short',ha='center',color=GREEN,weight='bold')
    ax.text(2.19,1.18,'Inconclusive',ha='center',color=INK,weight='bold')
    ax.text(.036,2.10,f'{y[0]:.3f}%',fontsize=8.3,color=GREEN)
    ax.text(x[-1]+.015,.07,f'{x[-1]:.3f}%',fontsize=8.3,color=GREEN)
    save(fig,'tolerance')


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    verify()
    comparison()
    tolerance()
