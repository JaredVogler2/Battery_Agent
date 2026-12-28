"""External source verification for F18 device.

Downloads only by request. The workbooks and artwork remain outside the
repository. Output consists of summary statistics and audit checks.
"""
from pathlib import Path
import argparse
import csv
from hashlib import sha256
import json
from urllib.request import Request, urlopen
from integrals import integral, split, mg_pouch

HERE = Path(__file__).resolve().parent


def locate(folder, download=False):
    found = {}
    with (HERE/'sources.csv').open() as f:
        for row in csv.DictReader(f):
            path = folder/row['cache']
            if not path.exists():
                path = folder/row['url'].rsplit('/',1)[1]
            if not path.exists() and download:
                folder.mkdir(parents=True, exist_ok=True)
                req = Request(row['url'],headers={'User-Agent':'Battery-Research-Review/1.0'})
                with urlopen(req,timeout=180) as response:
                    data=response.read(int(row['bytes'])+1)
                if sha256(data).hexdigest() != row['sha256']:
                    raise ValueError('Download mismatch '+row['id'])
                path.write_bytes(data)
            if path.stat().st_size != int(row['bytes']) or sha256(path.read_bytes()).hexdigest() != row['sha256']:
                raise ValueError('Source mismatch '+row['id'])
            found[row['id']] = path
    return found


def columns(sheet, first_row, names):
    from openpyxl.utils.cell import column_index_from_string
    keys = names.split()
    ids = [column_index_from_string(s)-1 for s in keys]
    out = {s:[] for s in keys}
    for row in sheet.iter_rows(min_row=first_row,max_col=max(ids)+2,values_only=True):
        for key, i in zip(keys, ids):
            x,y = row[i:i+2]
            if type(x) in (float,int) and type(y) in (float,int):
                out[key].append((x,y))
            elif x not in (None,'--') or y not in (None,'--'):
                raise ValueError(f'Unexpected measurement {sheet.title}, column {key}')
    return out


def pair(d, c):
    return dict(discharge=integral(d), charge=integral(c))


def ca_workbook(w):
    data = columns(w['Figure5'], 4, 'A BZ CB CD CF CL')
    # Columns CI/CJ start one row higher.
    cycles = columns(w['Figure5'], 3, 'CI')['CI']
    check = columns(w['Fig.S36'], 3, 'A C')
    d1,c1,d20,c20 = split(data['BZ'])
    if check['A'] != d1+c1 or check['C'] != d20+c20:
        raise ValueError('Unconfirmed pouch curve mapping')
    if [r[0] for r in cycles] != list(range(1,21)):
        raise ValueError('Unexpected Ca cycle labels')
    out = {'Ca50':pair(d1,c1),'Ca50_20':pair(d20,c20)}
    for key,current in zip(('CB','CD','CF'),(100,200,500)):
        d,c = split(data[key])
        out['Ca'+str(current)] = pair(d,c)
    ragone = [list(v) for v in data['CL']]
    if len(ragone) != 4:
        raise ValueError('Ragone table changed')
    # Carbon control illustrates an ambiguity in assigning the mass fraction.
    additives = columns(w['Fig.S29'], 3, 'A C')
    control = {}
    for name,z in [('COF',data['A']), ('SuperP',additives['A']), ('CNT',additives['C'])]:
        d,c = split(z)
        control[name] = [d[-1][0], c[-1][0]]
    return out, dict(ragone=ragone, additives=control, first_g=cycles[0][1],
                     last_g=cycles[-1][1], count=len(cycles))


def mg_workbook(main, supp):
    rows = columns(supp['Fig. S34'],3,'B E H J L N P R')
    out = {f'MgSS{i}':pair(rows[d],rows[c])
           for i,d,c in [(1,'H','J'), (2,'L','N'), (3,'P','R')]}
    high = columns(main['Figure 6d'],3,'C G K O S W AA AE')
    for i,d,c in [(1,'C','G'), (2,'K','O'), (3,'S','W')]:
        out[f'MgFast{i}'] = pair(high[d],high[c])
    pieces = split(high['AA'])
    if len(pieces) != 2 or high['W'] != high['AE']:
        raise ValueError('Check Figure 6d cycle 5 before interpretation')
    end = columns(main['Figure 6e'],2,'B G')
    if len(end['B']) != 225 or end['B'][199][0] != 200:
        raise ValueError('Check Mg duration')
    compare = columns(supp['Fig. 33'],3,'A C E G')
    for seq in compare.values():
        if [t for t,q in seq] != list(range(1,51)):
            raise ValueError('Unexpected control length')
    controls = {}
    for k in [1,10,25,50]:
        controls[str(k)] = [sum(q for i,q in compare[j][:k]) for j in ['A','C']]
    audit = dict(SS_Q=[q for i,q in rows['B'][:3]], SS_n=len(rows['B']),
                 SS_CE_n=len(rows['E']), fast1=end['B'][0][1], fast200=end['B'][199][1],
                 fast225=end['B'][-1][1], fast5_end=pieces[0][-1][0],
                 fast5_restart=pieces[1][0][0], duplicate_fast_charge=True,
                 controls=controls, duplicate_micro=(compare['E']==compare['G']))
    # The quantities below are in specific mAh per g of initial positive active.
    # They are derived breakpoints and bounds, without a copy of the time series.
    if [v[0] for v in end['B']] != [v[0] for v in end['G']]:
        raise ValueError('Figure 6e alignment')
    d = [q for k,q in end['B']]
    ce = [q/100 for k,q in end['G']]
    from stock import inventory, tolerance
    audit['stock'] = inventory(d, ce)
    audit["tol_pp"] = [tolerance(d, ce, i) for i in (0,1)]
    pouch = mg_pouch(columns(supp['Fig. S36d'],2,'B')['B'])
    return out, audit, pouch


def ca_image(path):
    """Independent, approximate Fig. 5f discharge readout from the pink trace.

    In Fig. 5g the left and right axes have different units. Read their
    slopes independently. Text labels and tick positions checked visually.
    """
    from PIL import Image
    from statistics import median
    im = Image.open(path).convert('RGB')
    if im.size != (1600,1193):
        raise ValueError('Recalibrate Figure 5')
    qv = []
    # Avoid the crossing of the charge and discharge curves near the origin.
    for x in range(109, 375):
        hits = []
        for y in range(925,1132):
            r,g,b = im.getpixel((x,y))
            if r-g>55 and b-g>7 and r>b and r>155 and g<155:
                hits.append(y)
        if hits:
            qv.append(((x-71.5)*300/426, .5+(1132.5-median(hits))*3/313))
    if len(qv)<240:
        raise ValueError('Check Figure 5f color separation')
    # The restricted interval checks shape without extrapolating to the ends.
    # Fig. 5g approximated rows y=819, 852, 1132.5 for right 2.5, left 250, zero.
    return dict(image_mean=integral(qv)['mean_V'], from_q=qv[0][0], to_q=qv[-1][0],
                implied_mg=1000*(2.5/313.5)/(250/280.5), count=len(qv))


def extract(folder, download=False):
    import openpyxl
    files = locate(Path(folder),download)
    def book(k):
        return openpyxl.load_workbook(files[k],read_only=True,data_only=True)
    ca = book('Ca5')
    curves, ca_check = ca_workbook(ca)
    image = ca_image(files['Ca-1'])
    profile = columns(ca['Fig.S36'],3,'A')['A']
    d,c = split(profile)
    image['reference_mean'] = integral([(q,v) for q,v in d
                                        if image['from_q'] <= q <= image['to_q']])['mean_V']
    ca.close()
    main,supp = book('Mg5'),book('Mg6')
    mg,mg_check,pouch = mg_workbook(main,supp)
    main.close()
    supp.close()
    curves.update(mg)
    return dict(curves=curves, calcium=ca_check, magnesium=mg_check, pouch=pouch, plot=image)


def verify(folder, download=False, write=False):
    data = extract(folder,download)
    def rounded(v):
        if isinstance(v,dict):
            return {k:rounded(x) for k,x in v.items()}
        if isinstance(v,list):
            return [rounded(x) for x in v]
        return round(v,8) if isinstance(v,float) else v
    path = HERE/'observations.json'
    compact = rounded(data)
    if write:
        path.write_text(json.dumps(compact,indent=2)+'\n')
    elif json.loads(path.read_text()) != compact:
        raise ValueError('Source summary mismatch')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--download',action='store_true')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    verify(args.folder,args.download,args.write)
