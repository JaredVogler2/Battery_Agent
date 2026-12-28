"""S11. Validate 8 CY raw records and recover six two-hour rest endpoints."""
import argparse
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path

from inventory import ROOT, save
from output_match import read


def recover(path,temp,records):
    with path.open(encoding='latin1') as f:
        header = {}
        for line in f:
            if line.startswith('~Time'):
                cols = line.strip().split('\t')
                if [cols[i] for i in (0,3,4,6,7,9,12,14,15)]!=[
                        '~Time[h]','t-Step[h]','Line','U[V]','I[A]','Ah[Ah]',
                        'Ah-Step','Wh[Wh]','Wh-Step']:
                    raise ValueError('column identities')
                break
            k,_,v = line[1:].partition(':')
            header[k] = v.strip()
        cell = header['Battery serial']
        if [float(header['Nominal battery '+k+' voltage [V]']) for k in
                ('discharge','charge')]!=[1.5,3.8]:
            raise ValueError('nominal limits')
        data = [r for r in records if r['model']=='Na_HP' and r['cell']==cell]
        if len(data)!=20:
            raise ValueError('pair count')
        steps = groupby(csv.reader(f,delimiter='\t'),lambda r:int(r[4]))
        expected = [32,32,51,51,51,72]
        previous = None
        for index,pause in enumerate(expected):
            for line,rows in steps:
                if line==pause:
                    break
                if previous is not None:
                    for row in rows:
                        if float(row[7])!=0:
                            raise ValueError('intervening charge')
            else:
                raise ValueError('missing pause')
            for last in rows:
                if float(last[7])!=0:
                    raise ValueError('nonzero rest current')
            if last[5]!='Pause' or abs(float(last[3])-2)>.001:
                raise ValueError('pause length')
            out = dict(temp_C=temp,cell=cell,boundary=index,rest_h=last[3],
                       voltage_V=last[6],surface_C=last[17],rate='',counter_Ah='',
                       counter_Wh='',step_gap_s='',integration_Ah='',integration_Wh='')
            for key in ('CC1','CC2','CP1','CP2'):
                for field in ('in_Ah','out_Ah','in_Wh','out_Wh'):
                    out[key+'_'+field] = ''
            if index==5:
                yield out
                return
            rate = data[4*index]['rate']
            start = previous = last
            integral = energy = net = work = gap = 0.
            cc = 34 if pause==32 else 53
            for j,required in enumerate([cc,cc+1,cc,cc+1,cc+4,cc+5,cc+4,cc+5]):
                line,rows = next(steps)
                if line!=required:
                    raise ValueError('step order')
                t = q = w = 0.
                for row in rows:
                    now = float(row[3])
                    if now<t or float(row[0])<float(previous[0]):
                        raise ValueError('time order')
                    q += (now-t)*float(row[7])
                    w += (now-t)*float(row[7])*float(row[6])
                    t = now
                if j:
                    gap = max(gap,3600*abs(float(row[0])-float(previous[0])-t))
                previous = row
                ref = data[4*index+j//2]
                if (ref['mode'],ref['repeat'],ref['rate'])!=(
                        'CC' if j<4 else 'CP',str(1+(j//2)%2),rate):
                    raise ValueError('pair order')
                for i,unit in ((12,'Ah'),(15,'Wh')):
                    key = ('input_' if j%2==0 else 'output_')+unit
                    if float(row[i])!=(-1)**j*float(ref[key]):
                        raise ValueError('step total disagreement')
                integral += q
                energy += w
                prefix = ref['mode']+ref['repeat']+('_in_' if j%2==0 else '_out_')
                out[prefix+'Ah'] = f'{(-1)**j*q:.12f}'
                out[prefix+'Wh'] = f'{(-1)**j*w:.12f}'
                net += float(row[12])
                work += float(row[15])
            errors = [float(previous[9])-float(start[9])-net,
                      float(previous[14])-float(start[14])-work,
                      gap,integral-net,energy-work]
            if any(abs(x)>bound for x,bound in zip(errors,(1e-6,1e-6,.1,.005,.02))):
                raise ValueError((cell,index,errors))
            out.update(rate=rate,**{k:f'{x:.10f}' for k,x in zip(
                ('counter_Ah','counter_Wh','step_gap_s','integration_Ah','integration_Wh'),errors)})
            yield out


def run(raw,write=False):
    rows = []
    for temp,name in ((25,'inputs.sha256'),(10,'cold_inputs.sha256')):
        records = read(temp)
        for line in (ROOT/name).read_text().splitlines():
            sha,key = line.split()
            if not Path(key).name.startswith('CY_'):
                continue
            p = raw/key
            with p.open('rb') as f:
                if file_digest(f,'sha256').hexdigest()!=sha:
                    raise ValueError('source hash')
            rows.extend(recover(p,temp,records))
    if len(rows)!=48:
        raise ValueError('boundary inventory')
    save('inventory_boundaries',rows,write)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.folder,args.write)
