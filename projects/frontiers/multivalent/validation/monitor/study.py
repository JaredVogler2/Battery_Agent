"""Integrated XRD and XAS checks. All reported arrays are derived summaries."""
import argparse
import csv
from io import StringIO
from itertools import product
from pathlib import Path
import numpy as np

from inputs import ENERGY, documents, enlarged, kwon, radial
from monitor import bands, integral, peak, profile, radial_mean, veto, white_line

HERE = Path(__file__).resolve().parent
TAGS = ('P','C','D')
MASKS = tuple(product((50,90,120),(25,50,75)))
BANDS = tuple(product((-.01,0.,.01),(.02,.025,.035)))
SPANS = (.5,.8,1.,1.5)
H = 342.   # display height, Fig. 3d frame bottom to pristine first peak


def ok_table(runs):
    """Estimate main changes and compare the same integration choices in each pair."""
    for host, scans in runs.items():
        def stats(scan, trim=0., edge=.025):
            q,y = scan[:2]
            ratio, lower, higher = bands(q,y,trim,edge,max_step=.055)
            high = None if host=='MgMn2O4' else peak(q,y,4.08+trim,4.56-trim,edge,.055)
            return ratio, lower, higher, high

        def measures(scan):
            energies = [white_line(*scan[2:], ENERGY[host],w) for w in SPANS]
            return np.array([stats(scan,*settings)[0] for settings in BANDS]), np.array(energies)

        initial = scans['initial']
        r0, a0, b0, z0 = stats(initial)
        ratios0, energies0 = measures(initial)
        for name,sample in scans.items():
            r, a, b, z = stats(sample)
            ratios, energies = measures(sample)
            change = energies-energies0
            yield dict(host=host,state=name,raw_ratio=r,normalized_ratio=r/r0,
                       lower_q=a.position,lower_shift_pct=100*(a.position/a0.position-1),
                       middle_q=b.position,middle_shift_pct=100*(b.position/b0.position-1),
                       upper_q=z.position if z else "",
                       upper_shift_pct=100*(z.position/z0.position-1) if z else "",
                       white_line_eV=energies[1],shift_eV=change[1],
                       ratio_low=min(ratios/ratios0),ratio_high=max(ratios/ratios0),
                       shift_low_eV=min(change),shift_high_eV=max(change),
                       nominal=veto(r/r0, change[1]),stress=veto(r/r0,change[1],.03,.10))


def projection(initial, deep, sample):
    """Unconstrained projection onto the endpoint chord, with normalized residuals."""
    v = deep-initial
    f = (sample-initial)@v/(v@v)
    return f, np.linalg.norm(sample-initial-f*v)/np.linalg.norm(sample)


def held_out(data):
    """Withhold 120 and its recharge from the endpoint templates."""
    def features(scan,lo,hi,edge=.025):
        if lo>1000:
            x,y = scan[2:]
            return np.interp(np.linspace(lo,hi,601),x,y)-np.median(y[(x>7690)&(x<7700)])
        x,y = profile(*scan[:2],lo,hi,edge,.055)
        return y/integral(y,x)

    for name in ('D120','recharge_after_D120'):
        for label,lo,hi in [('lower',2.39,2.66),('middle',2.78,3.22),('upper',4.08,4.56),
                            ('Co_K',7690.,7760.)]:
            def score(l,h,b):
                return projection(*(features(data[key],l,h,b)
                                    for key in ('initial','D210',name)))
            value, resid = score(lo,hi,.025)
            checks = ([score(l,h,.025)[0] for l,h in [(7690,7760),(7710,7750),(7718,7730)]]
                      if label=='Co_K' else [score(lo+t,hi-t,b)[0] for t,b in BANDS])
            yield dict(host='MgCo2O4',held_out=name,window=label,projection=value,
                       min_score=min(checks),max_score=max(checks),relative_residual=resid)


def panels(images):
    """Kwon enlarged patterns. Keep moment coordinates in the original horizontal pixel units."""
    for band in ('311','400','440'):
        for t,j in MASKS:
            for name in TAGS:
                x,y = enlarged(images,name,band,(t,j))
                for width in (9,12,15):
                    p = peak(x,y,x.min(),x.max(),width,6.)
                    yield dict(peak=band,threshold=t,percentile=j,strip=width,state=name,
                               center_px=p.centroid,sd_px=p.sigma,area_display=p.area)


def cancellation(p,c,d):
    """Share of the charged intensity giving the pristine center and the remaining width ratio."""
    if not d[0] < p[0] < c[0]:
        raise ValueError('centers do not straddle')
    f=(p[0]-d[0])/(c[0]-d[0])
    sd=np.sqrt(f*c[1]**2+(1-f)*d[1]**2+f*(1-f)*(c[0]-d[0])**2)
    return f, sd/p[1]


def zoom_results(readings):
    for t,j in MASKS:
        for width in (9,12,15):
            r = {(v['peak'],v['state']):(v['center_px'],v['sd_px'],v['area_display'])
                 for v in readings if (v['threshold'],v['percentile'],v['strip'])==(t,j,width)}
            ratio = np.array([r['400',n][2]/r['311',n][2] for n in TAGS])
            f,sd = cancellation(*(r['440',n] for n in TAGS))
            yield dict(threshold=t,percentile=j,strip_px=width,
                       zoom_charge_ratio=ratio[1]/ratio[0],zoom_return_ratio=ratio[2]/ratio[0],
                       alias_charge_share=f,alias_sd_over_reference=sd)


def spectral_challenge(images, cases):
    """Only mix the linear absorption signal, never the complex Fourier magnitudes."""
    # Use highest-precision share among the earlier pure-endpoint mixtures.
    q_share = next(float(r['high_area_share']) for r in csv.DictReader(
                   (HERE.parent/'extension'/'mixture.csv').read_text().splitlines())
                   if float(r['outside_intensity'])==1)
    observed = next(r['alias_charge_share'] for r in cases
                    if (r['threshold'],r['percentile'],r['strip_px'])==(90,50,12))
    grid = np.linspace(6557.,6562.,2001)
    curves = []
    for setting in product((50,70,90),(25,50,75)):
        runs = kwon(images,setting)
        p,c,d = [np.interp(grid,arr[2],arr[3]) for arr in runs.values()]
        for w in SPANS:
            center = white_line(grid,p,(6557.,6562.),w)
            curves.append((setting,w,center,c,d))
    for source, weight in [('lattice',q_share),('measured_shape',observed),
                           ('charged',1.),('remagnesiated',0.)]:
        for relative in ((.5,1.,2.) if 0 < weight < 1 else (1.,)):
            # Absorber signal per unit diffraction area, charged relative to discharged.
            f = relative*weight/(1-weight+relative*weight)
            shifts = [white_line(grid,f*c+(1-f)*d,(6557.,6562.),w)-p
                      for _,w,p,c,d in curves]
            i = next(i for i,(setting,w,*_) in enumerate(curves) if setting==(90,50) and w==.8)
            yield dict(alias=source,charged_XRD_share=weight,relative_signal=relative,
                       charged_XAS_share=f,white_line_shift_eV=shifts[i],
                       shift_min_eV=min(shifts),shift_max_eV=max(shifts))


def flank_checks(images):
    """Display contrasts. Integrate the linear interpolant after shifting the common window."""
    curves = {(state,m):radial(images,state,m) for m in MASKS for state in TAGS}
    for (left,right) in ((1.,1.25),(1.05,1.20),(1.35,1.5)):
        for label, radius in [('aligned',0.),('independent',.005),('independent',.01),
                              ('independent',.02),('independent',.025),('common_grid',.05)]:
            if left>1.3 and radius>0:
                continue
            def readings(offset):
                return np.array([[radial_mean(*curves[state,m],left+offset,right+offset,.055)
                                  for m in MASKS] for state in TAGS])
            base = readings(0.)[:,4]
            if label=='common_grid':
                def gap(arr):
                    return min(arr[0])-np.max(arr[1:])
                lower = min(gap(readings(t)) for t in np.linspace(-radius,radius,21))
            else:
                if radius:
                    # The window mean increases under translation since f(right+t)>f(left+t).
                    for x,y in curves.values():
                        def span(a):
                            return np.r_[np.interp([a-radius,a+radius],x,y),
                                         y[(x>a-radius)&(x<a+radius)]]
                        if min(span(right))<=max(span(left)):
                            raise ValueError('window monotonicity not established')
                lower = min(readings(-radius)[0])-np.max(readings(radius)[1:])
            yield dict(left_A=left,right_A=right,drift=label,limit_A=radius,
                       P_display=base[0],C_display=base[1],D_display=base[2],
                       nominal_gap_pct=100*(base[0]-max(base[1:]))/H,
                       stressed_gap_pct=100*lower/H,
                       max_joint_error_pct_for_10pct_at_exact_return=max(0.,10*lower/H))



def yin_width(directory,fetch=False):
    """Test whether the previous operando plot actually supports a width-based veto."""
    from importlib.util import spec_from_file_location, module_from_spec
    from hashlib import sha256
    from urllib.request import urlopen
    # Reuse the exact edge reader, including its pinned PDF digest.
    spec = spec_from_file_location("f18_edges", HERE.parent/'extension'/'source.py')
    reader = module_from_spec(spec)
    spec.loader.exec_module(reader)
    source_file = Path(directory)/'xrd.pdf'
    if fetch and not source_file.exists():
        url, digest = reader.URLS['xrd']
        with urlopen(url,timeout=90) as f:
            body = f.read()
        if sha256(body).hexdigest() != digest:
            raise ValueError('unrecognized Yin PDF')
        source_file.write_bytes(body)
    with reader.doc('xrd',Path(directory)) as doc:
        _, alpha = reader.image_data(doc,38)
        rows = list(reader.trace440(doc))
    t = np.array([r['hour'] for r in rows])
    initial = t <= 2.
    near = abs(t-33.) <= .5
    for rise, threshold in product((2.5,2.8,3.1),(135,165,195)):
        key = f'mid{int(10*rise)}_{threshold}'
        midpoint = np.array([r[key] for r in rows])
        ref = np.median(midpoint[initial])
        if max(midpoint[t<=25.]) < ref+5:
            raise ValueError('no excursion')
        k = np.where((t>25.)&(t<=42.5)&(midpoint<=ref))[0][0]
        widths = np.array([(706-reader.edge(alpha[:,706:553:-1],r['right_base'],rise,threshold))
                           -(464+reader.edge(alpha[:,464:579],r['left_base'],rise,threshold))
                           for r in rows])
        w = 100*(widths/np.median(widths[initial])-1)
        flag = next(j for j in range(k,len(t)) if w[j] > 5)
        yield dict(rise=rise,threshold=threshold,trigger_h=t[k],baseline_max_pct=max(w[initial]),
                   trigger_pct=w[k],first_over5_h=t[flag],lag_h=t[flag]-t[k],
                   minimum_near33_pct=min(w[near]),maximum_near33_pct=max(w[near]))


def extract(directory, fetch=False):
    runs, images = documents(directory, fetch)
    runs['MgCrMnO4'] = kwon(images)
    cases = list(zoom_results(list(panels(images))))
    return dict(signals=list(ok_table(runs)), projection=list(held_out(runs['MgCo2O4'])),
                zoom=cases, alias=list(spectral_challenge(images,cases)),
                separation=list(flank_checks(images)),
                operando=list(yin_width(directory,fetch)))


def encode(rows):
    buf = StringIO()
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:f'{v:.7f}' if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
    return buf.getvalue()


def check(data, write=False):
    for name, rows in data.items():
        path = HERE/(name+'.csv')
        contents = encode(rows)
        if write:
            path.write_text(contents)
        elif path.read_text()!=contents:
            raise ValueError('table mismatch '+name)
        print(name,len(rows))


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('cache',type=Path)
    cli.add_argument('--fetch',action='store_true')
    cli.add_argument('--write',action='store_true')
    args=cli.parse_args()
    check(extract(args.cache,args.fetch),args.write)
