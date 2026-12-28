"""Optional re-extraction of F17 loading statistics from local primary files.

Outputs contain derived scalar integrals and diagnostics only. See README for
attribution, source URLs, axis checks, assumptions and permitted use.
"""
import csv
import hashlib
import json
from pathlib import Path
import sys
import io

import fitz
import numpy as np
import openpyxl
from PIL import Image

HERE = Path(__file__).resolve().parent
DIGEST = {
    "w.pdf": "dd7bfcec1abf45eef8f106bdc450c740fe5dcd70eca47b4bc0d4fdcc1cb97310",
    "wsi.pdf": "a15f8e746ab9a78e9e6ce0d617bbf9977439c017e248409e3a5625e0ae58ac77",
    "hu.xlsx": "4a8c289eadb74409da4a807fc274197ec181ad54fb02e981348cf5f61fbb7fd5",
}


def image(path, page, expected):
    with fitz.open(path) as pdf:
        xref = pdf[page-1].get_images()[0][0]
        im = Image.open(io.BytesIO(pdf.extract_image(xref)['image'])).convert('RGB')
        if im.size != expected:
            raise ValueError('check image geometry')
        return np.array(im, dtype=np.int16)


# Each row is a set of rough horizontal guides at these native image rows.
# Use only to locate the right branch of each trace, away from labels.
ROWS = [300,330,395,450,500,530,545,565,600,620,700,800,870,940,1000,1050,1100,1176]
TRACES = {
    'E1': ((79,79,79), [227,238,287,347,430,497,533,583,672,721,919,1137,1260,1311,1328,1337,1345,1356]),
    'F1': ((65,4,26), [288,299,346,406,481,537,571,613,697,745,936,1203,1360,1409,1429,1439,1448,1460]),
    'F2': ((143,6,54), [288,289,320,371,433,479,505,541,613,659,828,1027,1180,1275,1306,1319,1330,1345]),
    'F3': ((206,49,79), [288,288,299,337,389,428,449,480,541,580,740,895,1008,1131,1182,1204,1220,1239]),
    'F5': ((239,98,70), [288,288,288,307,345,376,394,418,468,499,644,781,860,955,1031,1064,1089,1114]),
}


def read_branch(a, key):
    """Read >250 crossings of cumulative discharge vs terminal voltage."""
    rgb, guide = TRACES[key]
    if key == 'E1':
        x0, x150, y15, y45 = 227, 1581, 1181, 238
    else:
        x0, x150, y15, y45 = 288, 1715, 1179, 237
    # A two pixel margin inside axes. Stay clear of shared origins.
    found = []
    for y in range(300, y15-3):
        near = np.interp(y, ROWS, guide)
        if near <= x0+7:
            continue
        start, stop = max(x0+4, int(near)-34), int(near)+35
        line = a[y, start:stop]
        loc = np.flatnonzero(np.max(np.abs(line-rgb), axis=1) <= 25)
        if not len(loc):
            continue
        # Avoid averaging charge with discharge at same-colour crossings.
        groups = np.split(loc, np.flatnonzero(np.diff(loc)>1)+1)
        centers = [start+float(np.median(g)) for g in groups]
        x = min(centers, key=lambda s: abs(s-near))
        if abs(x-near)>22:
            continue
        found.append((y, x))
    if len(found) < 600:
        raise ValueError('too little visible stroke')
    y, x = np.array(found).T
    # Five-row running median removes compression speckles.
    sm = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(x,2,mode='edge'),5),axis=1)
    # Maximum and minimum monotone repairs, averaged.
    upper, lower = np.maximum.accumulate(sm), np.minimum.accumulate(sm[::-1])[::-1]
    clean = (upper+lower)/2
    # Check gap across any bridged intersections in the main branch.
    if max(np.diff(y)) > 90 or np.max(abs(clean-x)) > 13:
        raise ValueError(f'check {key} masking or image calibration')
    q = (clean-x0)*150/(x150-x0)
    v = 1.5+(y15-y)*3/(y15-y45)
    # For integration only, bridge to the zero-capacity origin and carry
    # the final observed value to the bottom edge behind the x-axis.
    v0 = min(4.4, max(v[0]+.01, dict(E1=4.30,F1=4.30,F2=4.20,F3=4.12,F5=4.00)[key]))
    # Constraints use each threshold's measured crossing to within dx & dy.
    # No zero-Q anchor at the assumed starting voltage in the bounds.
    dx, dy = 5*150/(x150-x0), 5*3/(y15-y45)
    qcap = q[-1] + 2*dx  # endpoint behind axis. 10 px extra allowance
    # As v increases, Q(v) must decrease. At v_i+dy, Q <= q_i+dx.
    # At v_i-dy, Q >= q_i-dx. Round *outward* for one-sided limits.
    def mass_bounds(vv):
        i = np.searchsorted(-v, -(vv+dy), side='right')-1
        j = np.searchsorted(-v, -(vv-dy), side='left')
        lo = np.where(i<0, 0., np.maximum(0., q[np.maximum(0,i)]-dx))
        hi = np.where(j>=len(v), qcap, q[np.minimum(j,len(v)-1)]+dx)
        return lo, hi

    stats = {'rows':len(x),'max_internal_gap_px':int(max(np.diff(y))),
             'max_repair_px':float(np.max(abs(clean-x))),
             'first_visible_mAh':float(q[0]),'first_visible_V':float(v[0]),
             'results':[]}
    for stop in [1.5, 2., 3.]:
        grid = np.linspace(stop,4.4,1+round((4.4-stop)*1000))
        lo, hi = mass_bounds(grid)
        estimate = np.interp(grid,np.r_[1.5,v[::-1],v0],np.r_[q[-1],q[::-1],0.])
        if np.any(lo>estimate+1e-8) or np.any(estimate>hi+1e-8):
            raise ValueError('outside image sensitivity bounds')
        stats['results'].append({
            'stop_V':stop, 'Q_mAh':float(estimate[0]),
            'Q_low':float(lo[0]),'Q_high':float(hi[0]),
            'E_mWh':float(stop*estimate[0] + np.trapezoid(estimate,grid)),
            'E_low':float(stop*lo[0]+np.diff(grid)@lo[1:]),
            'E_high':float(stop*hi[0]+np.diff(grid)@hi[:-1])})
    return stats


def ying(folder):
    a = image(folder/'w.pdf',9,(3602,4060))
    data = {k:read_branch(a[2700:,0 if k=='E1' else 1650:], k) for k in TRACES}
    # First charge tip in Fig 5E. Reject neighbouring coloured traces.
    block = a[2960:2982, 1420:1510]
    tip = np.where(np.max(np.abs(block-79),axis=2)<28)[1].max()+1420
    data['first_charge_mAh'] = float((tip-227)*150/(1581-227))
    b = image(folder/'wsi.pdf',30,(1812,678))
    y,x = np.where((b[:,:,0]>185)&(b[:,:,1]<40)&(b[:,:,2]<40))
    # The cycle 100 marker is partly clipped on the right by the blue axis.
    cycles=[]
    for i in range(1,101):
        z = abs(x-(209.5+14.21*i))<6
        if np.count_nonzero(z)<20:
            raise ValueError('missing S29 marker')
        cycles.append((558.5-np.median(y[z]))*120/(558.5-129.5))
    data['S29_mAh'] = {str(i): float(cycles[i-1]) for i in (1,5,10,15,20,25,50,75,100)}
    data['S29_best_after_25_mAh'] = float(max(cycles[25:]))
    return data


def integrate(pq, pv, nq, nv, cutoff):
    """First cutoff on the union of piecewise-linear knots, no smoothing."""
    top = min(pq[-1],nq[-1])
    grid = np.unique(np.r_[pq[pq<=top],nq[nq<=top],top])
    terminal = np.interp(grid,pq,pv)-np.interp(grid,nq,nv)
    at = np.flatnonzero(terminal<=cutoff)
    if len(at):
        k = at[0]
        if k==0:
            return 0.,0.,0.
        u = (terminal[k-1]-cutoff)/(terminal[k-1]-terminal[k])
        grid = np.r_[grid[:k], grid[k-1]+u*(grid[k]-grid[k-1])]
    return (float(grid[-1]),float(np.trapezoid(np.interp(grid,pq,pv),grid)),
            float(np.trapezoid(np.interp(grid,nq,nv),grid)))


def hu(folder):
    with (HERE.parent/'art'/'wang.csv').open() as f:
        nq,nv = np.array([(float(r['axis_charge']),float(r['V']))
            for r in csv.DictReader(f) if r['line']=='pre']).T
    wb = openpyxl.load_workbook(folder/'hu.xlsx',read_only=True,data_only=True)
    try:
        rows=list(wb['Figure6'].values)[2:]
    finally:
        wb.close()
    out = {}
    for name, j,k,m in [('LCO',0,8,28.17),('scNCM92',4,13,25.75)]:
        def profile(col):
            return np.array([(r[j],r[j+col]) for r in rows
                             if isinstance(r[j+col],(float,int))]).T
        qc,vc = profile(1)
        qd,vd = profile(2)
        if (qc[0]!=0 or qd[0]!=0 or np.any(np.diff(qc)<=0) or np.any(np.diff(qd)<=0)
            or rows[0][k]!=1 or rows[99][k]!=100):
            raise ValueError('check Hu source axis or rows')
        factor = (8*93/195)/qc[-1]  # g/cm² with the parent Wang electrical dose
        data = dict(positive_mg_cm2=m,charge_mAh_g=float(qc[-1]),end_V=float(vc[-1]),
            return_mAh_g=float(qd[-1]),end_return_V=float(vd[-1]),
            discharge_rows=len(qd),mean_V_vs_Li=float(np.trapezoid(vd,qd)/qd[-1]),
            table_input_mAh_cm2=rows[0][k+1],table_output_mAh_cm2=rows[0][k+2],
            table_cycle100_mAh_cm2=rows[99][k+2],matched_mg_cm2=float(1000*factor),
            match=[])
        for cutoff in (2.,3.):
            q,ep,en=integrate(qd*factor,vd,nq,nv,cutoff)
            data['match'].append(dict(stop_V=cutoff, Q_mAh_cm2=q,
                                       E_pos_mWh_cm2=ep,E_neg_mWh_cm2=en))
        out[name]=data
    return out


def extract(folder):
    for name,digest in DIGEST.items():
        if hashlib.sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('check source hash '+name)
    return {'Ying':ying(folder),'Hu':hu(folder)}


def encode(data):
    # No spreadsheet/image trace reproduced. Round derived scalars only.
    def clean(x):
        if isinstance(x, float):
            return round(x,7)
        if isinstance(x,dict):
            return {k:clean(v) for k,v in x.items()}
        if isinstance(x,list):
            return [clean(v) for v in x]
        return x
    return json.dumps(clean(data),indent=2,allow_nan=False)+'\n'


if __name__=='__main__':
    if len(sys.argv)!=2:
        raise SystemExit('provide folder of pinned PDFs and XLSX')
    print(encode(extract(Path(sys.argv[1]))),end='')
