"""Conserved-atom and capacity checks on four published preparation histories."""
from pathlib import Path
import argparse
import csv
import io

HERE = Path(__file__).resolve().parent
LI,MN,NI,CO,AL,O,W,N,H = 6.94,54.938,58.693,58.933,26.982,15.999,183.84,14.007,1.008
F = 26801.48  # mAh/mol of electrons
SALT = 2*LI + W + 4*O             # lithium tungstate
WO3 = W + 3*O
APT = 10*N + 42*H + 12*W + 42*O   # printed formula, hydration handled separately
LRMO = 1.2*LI + .54*MN + .13*(NI+CO) + 2*O
FRACTION = W/SALT


def inventory():
    """US11532815B2 Table 1, Example 1 and Comparative 2. ppm by mass."""
    metal = .85857*NI+.09995*CO+.01999*MN+.01999*AL+.0015*W
    minimum_residue_W = 3000*FRACTION
    minimum_separate_W = 2700+minimum_residue_W
    # Q_before <= 195, Q_after >= 199. For pure dilution, Q_before >= Y Q_after.
    pre, post = 195, 199
    required_loss = 1-pre/post
    yield ['basis','g_per_mol','nominal_W_ppm','salt_W_min_ppm','distinct_W_min_ppm',
           'distinct_min_over_inventory','total_reading_max_other_W_ppm',
           'dilution_min_W_ppm','max_salt_mass_fraction','min_dilution_gap_mAh_g_in',
           'max_added_mAh_g_in','min_extended_gap_mAh_g_in','scale_tolerance_pct']
    for basis,mass in [('nominal',metal+LI+2*O),('metals_without_Li',metal)]:
        ppm = .0015*W/mass*1e6
        max_salt = ppm/(1e6*FRACTION)
        low_q = post*(1-max_salt)
        extra = .003*F/mass
        yield [basis,mass,ppm,minimum_residue_W,minimum_separate_W,
               minimum_separate_W/ppm,2700-minimum_residue_W,required_loss*FRACTION*1e6,
               max_salt,low_q-pre,extra,low_q-pre-extra,100*(low_q-pre-extra)/(low_q+pre)]


def loading():
    """A published weight percentage can refer to four different quantities."""
    with (HERE.parent/'wash_icp.csv').open() as f:
        _,pre,post = csv.DictReader(f)
    yield ['g_APT_per_100g_LRMO','extra_waters_per_APT','reagent_pct_blend',
           'WO3_equiv_pct_after_volatiles','W_input_mg_per_g_LRMO',
           'W_per_pristine_unit','prewash_proxy_W_recovery','washed_proxy_W_recovery',
           'Mn_loss_or_gain_for_exact_W_pre_pct','max_salt_pct_after_volatiles']
    for grams in (4,6,8):
        for water in (0,4,10):
            apt = APT+water*(2*H+O)
            amount = grams*12/apt  # mol W per 100 g substrate
            ratio = amount*LRMO/100
            total = 100+amount*WO3
            p,q = float(pre['W'])/ratio,float(post['W'])/ratio
            yield [grams,water,100*grams/(100+grams),100*amount*WO3/total,
                   amount*W*10,ratio,p,q,100*(1/p-1),100*amount*SALT/total]


def coatings():
    """EP3576193B1 paragraphs 0072–81, Table 1. 100 g feed basis."""
    yield ['example','WO3_g','reported_min_pct','reported_max_pct',
           'Li2WO4_equivalent_pct','fraction_W_in_Li2WO4_min','fraction_W_in_Li2WO4_max',
           'ratio_0p5_to_0p1_pct']
    for name,g,lo,hi,rate in [('1',2,2.1,2.5,81),('2',4,4.1,5,83.1),
                              ('3',4,2.1,2.5,82),('4',2,2.1,2.5,78.3)]:
        salt = g*SALT/WO3
        yield [name,g,lo,hi,salt,lo/salt,hi/salt,rate]


def sequence():
    """US11437609B2 Tables 1–4. Check reporting precision and new ranking."""
    with (HERE/'sequence.csv').open() as f:
        rows = list(csv.DictReader(f))
    yield ['example','inferred_first_eff_pct','lower_pct','upper_pct',
           'rounding_consistent','min_W_vs_comparators_ppm','max_release_vs_comparators_ppm',
           'min_45C_retention_gap_pp','min_25C_discharge_gap_mAh_g','min_rate_gap_pp']
    for r in rows:
        q,d,e = [float(r[k]) for k in ('charge_mAh_g','discharge_mAh_g','eff_pct')]
        lo,hi = 100*(d-.05)/(q+.05),100*(d+.05)/(q-.05)
        ok = int(max(lo,e-.05)<=min(hi,e+.05))
        def edge(key,fn=min):
            return fn(float(r[key])-float(x[key]) for x in rows[4:])
        yield [r['example'],100*d/q,lo,hi,ok,edge('W_powder_ppm'),edge('W_liquid_ppm',max),
               edge('retention_pct'),edge('discharge_mAh_g'),edge('rate_pct')]


def filtrate():
    """WO2019004148A1, reported conductivity controls in Tables 1 and 2."""
    with (HERE/'rinse.csv').open() as f:
        records=list(csv.DictReader(f))
    ref,=[r for r in records if r['example']=='E3']
    yield ['example','Li_per_nonLi_metal','inside_0p85_to_1p05',
           'capacity_gap_vs_E3_mAh_g','Rct_gap_vs_E3_rel','gas_gap_vs_E3_rel',
           'alone_Li_predictor_error_floor','dominated_by_E3_at_centers']
    for r in records:
        total=sum(float(r[k]) for k in ('Ni','Co','Al'))
        ratio=float(r['Li'])/total
        diffs=[float(r[k])-float(ref[k])
               for k in ('first_mAh_g','Rct_relative','gas_relative')]
        same=[float(s['first_mAh_g']) for s in records if s['surface_Li_pct']==r['surface_Li_pct']]
        yield [r['example'],ratio,int(.85<=ratio<=1.05),*diffs,(max(same)-min(same))/2,
               int(diffs[0]<0 and diffs[1]>0 and diffs[2]>0)]


def run(write=False):
    for name, fn in [('pools',inventory), ('dose',loading), ('coatings',coatings),
                     ('efficiency',sequence),('filtrate',filtrate)]:
        s=io.StringIO()
        w=csv.writer(s,lineterminator='\n')
        for row in fn():
            w.writerow([f'{x:.9f}' if isinstance(x,float) else x for x in row])
        p=HERE/(name+'.csv')
        if write:
            p.write_text(s.getvalue())
        if p.read_text()!=s.getvalue():
            raise ValueError(name)
        print(name,len(s.getvalue().splitlines())-1)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
