"""Audit uninterrupted signed current across the 16 later pairs per cell."""
import csv
import sys
from compare import write, OUT
from fetch import traces


def excess(q_in, q_out, allowance=1.8, error=.01):
    return max(0., (1-error)*q_in - (1+error)*q_out - allowance)


def audit(path, pairs):
    net = idle = 0.
    previous = None
    with path.open(encoding='latin1') as file:
        for line in file:
            if line.startswith('~Time'):
                break
        for row in csv.reader(file,delimiter='\t'):
            line = int(row[4])
            if line<108:
                continue
            if line>118:
                break
            t, current, total = float(row[0]),float(row[7]),float(row[9])
            if previous is None:
                start = total
            else:
                assert t >= previous
                delta = (t-previous)*current
                net += delta
                if line not in (110,111,114,115):
                    idle += abs(delta)
            previous = t
            end = total
    assert len(pairs)==16
    sums = [sum(float(row[k]) for row in pairs) for k in
            ('charge_Ah','discharge_Ah','charge_Wh','discharge_Wh')]
    a,b,x,y = sums
    assert max(abs(net-(a-b)),abs(end-start-(a-b)),idle)<.01
    return dict(temp=pairs[0]['temp'],cell=pairs[0]['cell'],input_Ah=a,output_Ah=b,
                difference_Ah=a-b,integrated_Ah=net,counter_Ah=end-start,idle_abs_Ah=idle,
                excess_after_allowances_Ah=excess(a,b),efficiency=y/x)


if __name__=='__main__':
    with (OUT/'warning_cycles.csv').open() as file:
        data = [r for r in csv.DictReader(file) if r['block']=='later']
    result = []
    for temp in (10,20,25):
        for path in traces(sys.argv[1],cold=temp==10,mild=temp==20):
            if path.name.startswith('Sh_'):
                cell = path.name.split('_MRe_')[1].split('_')[0]
                result.append(audit(path,[r for r in data if r['temp']==str(temp) and r['cell']==cell]))
    assert len(result)==12
    write('balance.csv',result)
