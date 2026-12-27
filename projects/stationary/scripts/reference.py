"""Compare reference discharges bracketing the entire efficiency sequence."""
from collections import defaultdict
from itertools import groupby
from statistics import mean
import csv
import sys
from balance import excess
from compare import OUT, write
from fetch import traces

REF = [22,23,24,25]
LOAD = [110,111,110,111,114,115,114,115]


def change(before, after):
    if min(before, after)<=0:
        raise ValueError('nonpositive reference')
    return 100*(after/before-1)


def read(path):
    with path.open('rb') as stream:
        header = {}
        for line in stream:
            if line.startswith(b'~Time'):
                break
            key, _, value = line[1:].partition(b':')
            header[key.decode('latin1')] = value.strip().decode('latin1')
        expected = REF*2 + LOAD*4 + [n+100 for n in REF]*2
        records = []
        groups = groupby((line.split(b'\t') for line in stream),lambda row:int(row[4]))
        for number, group in groups:
            if number not in expected:
                continue
            if number != expected[len(records)]:
                raise ValueError((path,number))
            first = last = next(group)
            for row in group:
                last = row
            records.append(tuple(float(last[i]) for i in (12,15,3,6,9)) + (float(first[17]),))
        if len(records)!=len(expected):
            raise ValueError((path,len(records)))
        return header, records


def discharge(block, nominal):
    if len(block)!=4:
        raise ValueError('missing reference step')
    charge, tail, main, end = block
    if not (charge[0]>0 and tail[0]>=0 and main[0]<0 and end[0]<=0):
        raise ValueError('unexpected step signs')
    if abs(-main[0]/main[2]/nominal-.5)>.01:
        raise ValueError('reference current mismatch')
    return -(main[0]+end[0]), -(main[1]+end[1]), -end[0]


def process(path,temp):
    meta, data = read(path)
    model = {'CY':'Na_HP','HAIDI':'LFP','Sh':'Na_HE'}[path.name.split('_')[0]]
    nominal = float(meta['Nominal battery capacity [Ah]'])
    nominal_wh = nominal*float(meta['Nominal battery voltage [V]'])
    result = dict(model=model,temp=temp,cell=meta['Battery serial'],
                  channel=meta['Testchannel'],start=meta['Start of Test'],nominal_Ah=nominal)
    for repeat in (1,2):
        j = 4*(repeat-1)
        a,b,c = discharge(data[j:j+4],nominal)
        x,y,z = discharge(data[40+j:44+j],nominal)
        for field,val in dict(before_Ah=a,after_Ah=x,before_Wh=b,after_Wh=y,
                              before_tail_Ah=c,after_tail_Ah=z,
                              change_Ah_pct=change(a,x),change_Wh_pct=change(b,y)).items():
            result[f'{field}_{repeat}'] = val
    result.update(before_start_C=data[6][5], after_start_C=data[46][5],
                  before_hold_min=60*data[5][2], after_hold_min=60*data[45][2],
                  main_only_change_pct=change(-data[6][0],-data[46][0]))
    load = data[8:40]
    cp_rates = []
    for i, (q,w,h,voltage,counter,temp_start) in enumerate(load):
        if i%2==0:
            rate = q/nominal/h if i%8<4 else w/nominal_wh/h
            if i%8>=4:
                cp_rates.append(rate)  # Current limiting reduces average power.
            elif abs(rate-1)>.02:
                raise ValueError((path,i,rate))
        elif q>=0 or w>=0:
            raise ValueError('discharge sign')
    result.update(cp_min_per_h=min(cp_rates),cp_max_per_h=max(cp_rates))
    qi,wi = [sum(s[idx] for s in load[::2]) for idx in (0,1)]
    qo,wo = [-sum(s[idx] for s in load[1::2]) for idx in (0,1)]
    return dict(**result, input_Ah=qi, output_Ah=qo, input_Wh=wi, output_Wh=wo,
                net_nominal=(qi-qo)/nominal, efficiency=wo/wi,
                excess_Ah=excess(qi,qo,allowance=1.2*nominal))


def summarize(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['model'],r['temp']].append(r)
    for (model,temp),g in sorted(groups.items()):
        if len({r['cell'] for r in g})!=4:
            raise ValueError('cell count')
        stats = dict(model=model,temp=temp,exceed_count=sum(r['excess_Ah']>0 for r in g))
        for field in ['net_nominal','efficiency','change_Ah_pct_2','change_Wh_pct_2','change_Ah_pct_1']:
            values = [r[field] for r in g]
            for fn in (mean,min,max):
                stats[fn.__name__+'_'+field] = fn(values)
        yield stats


def trend(summary):
    high = {r['temp']:r for r in summary if r['model']=='Na_HE'}
    result = []
    for i,j in [(25,30),(30,35),(35,45)]:
        a,b = high[i],high[j]
        smaller = abs(b['mean_change_Ah_pct_2']) < abs(a['mean_change_Ah_pct_2'])
        greater = b['mean_efficiency'] > a['mean_efficiency']
        result.append(dict(from_C=i,to_C=j,smaller_change=smaller,higher_efficiency=greater,
                           both=smaller and greater))
    return result


if __name__=='__main__':
    rows = [process(p,t) for t in (10,20,25) for p in traces(sys.argv[1], cold=t==10,mild=t==20)]
    assert len(rows)==36
    for path in traces(sys.argv[1], warm=True):
        rows.append(process(path,int(path.parent.name[2:4])))
    assert len(rows)==48
    with (OUT/'balance.csv').open() as f:
        old = {(int(r['temp']),r['cell']):float(r['difference_Ah']) for r in csv.DictReader(f)}
    for r in rows:
        if r['model']=='Na_HE' and r['temp']<=25:
            assert abs(old[r['temp'],r['cell']]-(r['input_Ah']-r['output_Ah'])) < .00001
    write('reference_cells.csv',rows)
    summary = list(summarize(rows))
    write('reference_summary.csv',summary)
    write('warm_test.csv',trend(summary))
