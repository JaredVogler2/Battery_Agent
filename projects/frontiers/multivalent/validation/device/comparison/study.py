"""F18 follow-up. Offline checks and tables from replayed evidence."""
import argparse
import csv
import io
import json
from inventory import witness, direct
from itertools import product
from pathlib import Path
from balance import coating_mass, collection, required_sheet
from sulfur import I_CAP, COIN_S, K_BOTH, K_MAX


HERE = Path(__file__).resolve().parent
MG, S, AREA = 110.6, 11.55, 12. # mg, mg, cm²
LEDGER = dict(reported=490., Cu16_s75=490-98.28+.896*16*AREA+S/.75,
              Cu16_s52=490-98.28+.896*16*AREA+S/(.75*.7))
SUPPORTED = coating_mass(0,2.4,2.2,1)


def clocks(z):
    keys = ('alignment','charge_rate','idle','horizon')
    bp = [r for r in z['timings'] if r['arm']=='BP']
    foil = [r for r in z['timings'] if r['arm']=='foil']
    for a,b in zip(bp,foil,strict=True):
        fixed = {k:a[k] for k in keys}
        assert all(b[k]==v for k,v in fixed.items())
        if a['horizon'] and (a['ended'] or b['ended']):
            continue
        ratio = a['delivery']/b['delivery']
        out = dict(**fixed, BP_completed=a['completed'],foil_completed=b['completed'],
                   BP_mAh_g=a['delivery'], foil_mAh_g=b['delivery'], ratio=ratio)
        for t in (25,50,100):
            direct = 7.25+.174*t
            covered = 7.25+SUPPORTED
            for x in (0,50):
                out[f'vmin_t{t}_x{x}'] = (covered+x)/((direct+x)*ratio)
            out[f'extras_for_equalV_t{t}'] = max(0.,(covered-direct*ratio)/(ratio-1))
        yield dict(**out,vmin_limit=1/ratio)


def audit(y):
    for ledger,total in LEDGER.items():
        for source,rows in [('workbook',y['courses']),('published',y['art'])]:
            for r in rows:
                if r.get('direction','discharge') != 'discharge' or r.get('scale',9)!=9:
                    continue
                q = r.get('endpoint',r.get('span'))
                if source=='published':
                    # Replace first 100 mAh/g by the full ordinate range of the
                    # displayed cell, then apply a +/- 20 mV mean error elsewhere.
                    lo,hi = (r['after100']+100*v+(q-100)*dv
                             for v,dv in ((.4,-.02),(2.4,.02)))
                else:
                    lo,hi=r['lower'],r['upper']
                yield dict(ledger=ledger,total_mg=total,source=source,
                           label=r.get('cycle',r.get('label')),q_mAh_g=q,volts=r['mean'],
                           Wh_kg=r['energy']*S/total,low_Wh_kg=lo*S/total,high_Wh_kg=hi*S/total)


def polarization(y):
    for scope in ('window','positive','all'):
        e = {r['signal']:r['mean'] for r in y['half'] if r['scope']==scope}
        u,md = e['terminal_out'],e['Mg_stripping']
        for (ledger,total),offset in product(LEDGER.items(),(-.05,0,.05)):
            for variant,standard,candidate,common in [
                ('one_face',MG/AREA,SUPPORTED,total-MG),
                ('two_face',MG/(AREA*2),SUPPORTED-10.752/2,total-MG),
                ('equal_Mg',2.2,SUPPORTED,total-MG),
                ('thin25',.174*25,SUPPORTED,total-MG)]:
                # Equal positive mass and separate separator/solution per face,
                # even when sharing the backing and foil between faces.
                a,b = (common/AREA+v for v in (standard,candidate))
                ideal = (md+offset)/u
                yield dict(scope=scope,ledger=ledger,case=variant,offset_V=offset,base_V=u,
                           strip_V=md,deposition_V=e['Mg_deposition'],extra_mg_cm2=b-a,
                           required_gain=b/a-1,ideal_gain=ideal,affordable_mg_cm2=ideal*a,
                           needed_capacity_ratio_at_ideal=b/a/(1+ideal))


def designs(y):
    # Trade study, no measured contact, film conductivity or polarization transfer.
    u = y['courses'][0]['mean']
    current = 167.5*S*.001/AREA*10  # mA/cm² to A/m²
    proxy_sheet = 1/(300*7.3e-6)
    # All supported variants carry an extra 1 mm by 30 mm edge bus.
    rail_mass = .1*3*10.752
    for (case,bare),n,rho,penalty,film in product(
            [('reported',MG/AREA),('thin25',.174*25),('equal_Mg',2.2)],
            (0,1,3,6,12), (1e-5,1e-4,.001), (0,.02,.05),(.5/.9,2.4)):
        if not n and rho!=1e-5:
            continue
        fraction = n*.0001/.03
        # Include the vertical turn into a rectangular bus alongside the lateral flow.
        rail_drop = .0015*(.03/.001+.001/(3*(fraction or 1)*.03))*current*AREA*1e-4
        mass = coating_mass(0,film,2.2,fraction)+rail_mass/AREA
        ref = LEDGER['reported']-MG+AREA*bare
        allowed = u*(bare-mass)*AREA/ref-penalty
        geometry = .03,.04,n,fraction
        actual = rail_drop+collection(*geometry,proxy_sheet,rho,current)
        limit = required_sheet(*geometry,rho,current,allowed-rail_drop)
        yield dict(case=case,bare_mg_cm2=bare,film_mg_cm2=film,stripes=n,area_fraction=fraction,
                   candidate_mg_cm2=mass,current_A_m2=current,rho_ohm_m2=rho if n else None,
                   penalty_V=penalty,allowed_V=allowed,proxy_sheet=proxy_sheet,bus_V=rail_drop,
                   trial_V=actual,certified_sheet_max=limit if limit>=0 else None,
                   spare_mg_at_proxy=ref*(allowed-actual)/u)


def sulfur(y,z):
    for source,long in [('Yang_6d',y['coins']['long']),('Zhao_S39',z['sulfur']['long'])]:
        for r in long:
            lower = max(r['C'],r['D'])
            yield dict(source=source,**r,capacity_min=lower,
                       unexplained_min=max(0.,lower-1675),minimum_mass_ratio=lower/1675)


def reserve(y):
    for r in y['coins']['long']:
        match = next(v for v in y['coins']['iodine']
                     if all(v[k]==r[k] for k in ('q_label','CE','starts')))
        k = max(r['C'],r['D'])
        frac = max(k-1675.,0)*COIN_S/I_CAP
        yield dict(q_label=r['q_label'],CE=r['CE'],starts=r['starts'],de=r['de'],
                   range_min=k,combined_K=K_BOTH, excess=max(k-K_BOTH,0.),
                   excess_mAh=max(k-K_BOTH,0.)*COIN_S,iodine_equiv=frac,
                   I2_M_min=.1*frac,critical_de=match['critical_de'],
                   first_seen_at_zero=match['first_seen'],
                   K_at_low_mass=1675+I_CAP/.00091,
                   needed_S_mass_ratio_at_fixed_Q=(k-I_CAP/COIN_S)/1675)


def solvent_comparison(y):
    # Full method range of roughly 0.6 to 1.0 mg S/cm². Smaller loading
    # maximizes the additive budget per nominal g sulfur.
    worst = K_MAX
    for name in ('DME','G2','G3','G4'):
        rows=[r for r in y['solvents'] if r['solvent']==name]
        d,c,limited=[],[],[]
        for i,r in enumerate(rows):
            a,b=r['D'],r['C']
            d.append(a['span'])
            c.append(b['span'])
            limited.append(r['before_1V9'])
            w=witness(direct(d,c))
            clip=witness(direct(d,limited))
            # Increase D and decrease C to obtain a lower charge excursion.
            stressed=witness(direct([1.02*x for x in d],[.98*x for x in c]))
            lag=lambda k:sum(v[k]['energy'] for v in (rows[1:i+1] if k=='D' else rows[:i]))
            upper=sum(x['C']['upper'] for x in rows[:i])
            lower=sum(x['C']['lower'] for x in rows[:i])
            yield dict(solvent=name,cycle=i+1,D=d[-1],C=c[-1],CE=c[-1]/d[-1],
                       out_Wh_kgS=a['energy'],in_Wh_kgS=b['energy'],terminal_charge_V=b['final_V'],
                       charge_window=w['C'],discharge_window=w['D'],combined_limit_at_0p6=worst,
                       charge_window_no1=witness(direct(d[1:],c[1:]))['C'] if i else None,
                       charge_window_reordered=witness(direct(d,c),True)['C'],
                       charge_excess_at_0p6=max(0.,w['C']-worst),
                       min_cost_Wh_kgS=r['cost_low'],min_input_fraction=r['cost_low']/r['input_upper'],
                       charge_excess_stressed=max(0.,stressed['C']-worst),
                       before_1V9=limited[-1],charge_window_limited=clip['C'],
                       input_through_1200=r['visible_Wh_kg'],
                       input_beyond_1200=b['energy']-r['visible_Wh_kg'],
                       early_in_Wh_kgS=r['early_Wh_kg'],late_in_Wh_kgS=b['energy']-r['early_Wh_kg'],
                       next_over_input=rows[i+1]['D']['energy']/b['energy'] if i+1<len(rows) else None,
                       total_return=lag('D')/lag('C') if i else None,
                       low_return=sum(x['D']['lower'] for x in rows[1:i+1])/upper if i else None,
                       high_return=sum(x['D']['upper'] for x in rows[1:i+1])/lower if i else None)


def dump(data):
    stream = io.StringIO()
    writer = None
    for row in data:
        if not writer:
            writer = csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
            writer.writeheader()
        writer.writerow({k:round(v,8) if isinstance(v,float) else v for k,v in row.items()})
    return stream.getvalue()


def evidence():
    return [json.loads((HERE/(x+'.json')).read_text()) for x in ('yang','zhao')]


def run(write=False):
    y,z=evidence()
    for name,data in [('windows',sulfur(y,z)),('iodine',reserve(y)),('deadlines',clocks(z)),('pouch',audit(y)),
                      ('solvents',solvent_comparison(y)),('support',polarization(y)),('stripes',designs(y))]:
        out = dump(data)
        target = HERE/(name+'.csv')
        if write:
            target.write_text(out)
        elif out!=target.read_text():
            raise ValueError(name+' mismatch')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--write',action='store_true')
    run(a.parse_args().write)
