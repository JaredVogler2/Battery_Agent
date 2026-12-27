"""Read cumulative counters independently of the step integrations for A05–A07."""
from pathlib import Path
from statistics import mean
import sys
from voltage import table


def cycles(path):
    # Isolate consecutive line blocks without using the main extraction routines.
    with path.open(encoding='latin1') as f:
        header = {}
        for line in f:
            if line.startswith('~Time['):
                cols = line.rstrip().split('\t')
                if [cols[k] for k in (3,5,7,12)] != ['Line','U[V]','Ah[Ah]','Wh[Wh]']:
                    raise ValueError('unexpected counter columns')
                break
            k, _, v = line[1:].partition(':')
            header[k] = v.strip()
        blocks = []
        for line in f:
            row = line.split('\t')
            n = int(row[3])
            if n>19:
                break
            if not blocks or n!=int(blocks[-1][3]):
                blocks.append(row)
            else:
                blocks[-1] = row
    ends = [i for i,row in enumerate(blocks) if row[3] in ('12','18')]
    if [int(blocks[i][3]) for i in ends]!=[12,18,18]:
        raise ValueError('missing discharge')
    def delta(i,k):
        return float(blocks[i-2][k])-float(blocks[i][k])
    q = [1000*delta(i,7) for i in ends]
    w = [delta(i,12) for i in ends]
    return q, w, float(blocks[ends[0]-2][5])


def close(a,b,tol=1e-5):
    if not abs(a-float(b))<tol:
        raise ValueError((a,b))


def main(folder):
    records = table('calendar_pairs')
    available = {r['cell']:r for r in table('arrival_cells')}
    for row in records:
        cell = row['cell']
        b, wb, _ = cycles(next((folder/row['baseline']).glob('*'+cell+'_*.txt')))
        f, wf, _ = cycles(next(folder.glob('*'+cell+'_*.txt')))
        for i in (1,2):
            close(b[i],row['initial'+str(i)])
            close(f[i],row['final'+str(i)])
            close(100*f[i]/b[i],row['retention'+str(i)])
        for value,key in [(wb[2],'initial2_Wh'),(wf[2],'final2_Wh'),(wf[0],'arrival_Wh'),
                          (100*wf[0]/wf[2],'arrival_pct')]:
            close(value,available[cell][key])
    # Check lookup with explicit bracketing and no NumPy interpolation.
    inputs = table('voltage_inputs')
    for r in inputs:
        path = folder/f"{int(r['visit']):02}_CheckUp"/r['record']
        _, w, v = cycles(path)
        close(w[0],r['arrival_Wh'])
        close(v,r['last_V'],1e-8)
    for r in table('voltage_predictions'):
        if r['cohort']!='visit9':
            continue
        train = [t for t in inputs if t['visit']=='1' and t['cell']!=r['cell'] and not t['excluded']]
        volts = sorted({float(t['last_V']) for t in train})
        v = float(next(t['last_V'] for t in inputs if t['cell']==r['cell'] and t['visit']=='9'))
        a = max((x for x in volts if x<=v),default=min(volts))
        b = min((x for x in volts if x>=v),default=max(volts))
        def value(x):
            return mean(float(t['arrival_Wh']) for t in train if float(t['last_V'])==x)
        predicted = value(a) if a==b else ((b-v)*value(a)+(v-a)*value(b))/(b-a)
        close(predicted,r['lookup'],1e-8)
    print(f'Checked {len(records)} pairs including alternatives, {len(inputs)} intermediate files and visit 9 lookup.')


if __name__=='__main__':
    main(Path(sys.argv[1]))
