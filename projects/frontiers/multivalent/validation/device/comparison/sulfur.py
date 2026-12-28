"""Independent sulfur screens. Optional source replay. No workbook copied."""
from itertools import product
from math import pi
from inventory import assess, direct, witness, critical, minimum_cost


def screen(q, ce, dq=0., pixel=False):
    results = []
    for cq,cd,first in product((False,True),repeat=3):
        if pixel and cq:
            continue   # S39a nominal discharge explicitly
        cases = [(0.,0.), (0.,.005), (0.,.01)]
        if pixel:
            cases += [(k*dq,k/366) for k in (3,6)]
        threshold = critical(q,ce,1675.,cq,cd,first)
        for x,e in cases:
            record = assess(q,ce,x,e,cq,cd,first)
            n = len(q)
            first_seen = next((i for i in range(1,n+1) if
                    max(witness_at(q[:i],ce[:i],x,e,cq,cd,first)) > 1675.),None)
            results.append(dict(n=n, q_label='C' if cq else 'D', CE='C/D' if cd else 'D/C',
                                starts='C' if first else 'D', dq=x, de=e, **record,
                                first_seen=first_seen, critical_de_q_fixed=threshold))
    return results


def witness_at(*args):
    w = assess(*args)
    return w['C'],w['D']


F = 96485.33212
I_CAP = 2*F*.1*90e-6/3.6    # full I2/2I- extent, mAh per coin
COIN_S = .91*pi*.6**2*.001   # g sulfur per 12 mm circular electrode
K_BOTH = 1675+I_CAP/COIN_S
K_MAX = 1675+I_CAP/(.6*pi*.6**2*.001)


def iodine(q,ce):
    out=[]
    for cq,cd,first in product((False,True),repeat=3):
        de=critical(q,ce,K_BOTH,cq,cd,first)
        v=assess(q,ce,de=de,q_charge=cq,cd=cd,first=first)
        n=next((i for i in range(1,len(q)+1) if
                max(witness_at(q[:i],ce[:i],0,0,cq,cd,first))>K_BOTH),None)
        out.append(dict(q_label='C' if cq else 'D',CE='C/D' if cd else 'D/C',
                        starts='C' if first else 'D',first_seen=n,critical_de=de,
                        threshold_range=max(v['C'],v['D'])))
    return out


def yang_cycles(sheet):
    seq = list(sheet.iter_rows(min_row=3,max_row=122,min_col=17,max_col=23,values_only=True))
    i,d,c,_,n,q,p = zip(*seq)
    assert list(i[:35])==list(range(1,36)) and list(n)==list(range(1,121))
    rate = direct(d[:35],c[:35])
    return dict(rate=dict(summed_d=sum(d[:35]),summed_c=sum(c[:35]),
                          **witness(rate), swapped=witness(rate,True)),
                long=screen(q,[v*.01 for v in p]),iodine=iodine(q,[v*.01 for v in p]))


def zhao_cycles(pdf):
    import fitz
    from PIL import Image
    import io
    import numpy as np
    doc = fitz.open(pdf)
    page=doc[39]
    a=np.asarray(Image.open(io.BytesIO(doc.extract_image(page.get_images()[0][0])['image'])))
    assert a.shape==(532,1213,3)
    r,g,b = a.astype(int).transpose(2,0,1)
    red = (r>145)&(g<145)&(b<136)&(r-b>70)&(r-g>60)
    blue = (b>120)&(r<133)&(b-r>56)&(g-r>21)
    yy,xx = np.mgrid[-10:11,-10:11]
    disk = (xx**2+yy**2<=7.5**2)
    tri = ((yy>=-8)&(yy<=7)&(abs(xx)<=(yy+10)*.58)&((yy>=4)|(abs(xx)>=(yy+3)*.58)))
    q,ce = [],[]
    scores = [[],[]]
    for i in range(1,28):
        x = round(132+i*418/30)
        for m,(mask,shape) in enumerate([(red,disk),(blue,tri)]):
            # Valid marker centers x-4 .. x+4 and y=50 .. 409
            windows=np.lib.stride_tricks.sliding_window_view(mask[40:420,x-14:x+15],(21,21))
            counts=windows[:,:,shape].sum(axis=2)
            y = 50+int(np.argmax(counts)//9)
            scores[m].append(int(counts.max()))
            if m==0:
                q.append((439-y)*1200/402)
            else:
                ce.append((439-y)/366)
    # Independent branch-end review on S39b. Read tip pixels from the source
    # in the broad lower (<.58V) and upper (>1.74V) bands excluding annotations.
    black = ((r<65)&(b<65)&(g<65))
    azure = ((b>122)&(g>94)&(b-r>53)&(g-r>24)&(b-g>13))
    green = ((g>84)&(g-r>49)&(g-b>7))
    rust = ((r>110)&(r-g>45)&(r-b>43))
    ends = []
    for cycle,mask in zip([1,2,5,27],[black,azure,green,rust]):
        def endpoint(y1,y2):
            cut = 1040 if y1>200 or cycle==1 else 1171
            x = int(np.flatnonzero(mask[y1:y2,795:cut].sum(axis=0)>=2).max()+795)
            return (x-772)*1000/399
        z = cycle-1
        ends.append(dict(cycle=cycle, D=q[z], CE=ce[z], C_if_dc=q[z]/ce[z],
                         C_if_cd=q[z]*ce[z],D_tip=endpoint(354,390),
                         C_tip=endpoint(117,153)))
    return dict(template_min=list(map(min,scores)),ends=ends,
                prior26=assess(q[:-1],ce[:-1],cd=False),
                long=screen(q,ce,1200/402,True))


def solvents(sheet):
    """Direct charge/discharge controls, Yang supplementary Fig. 3a-d."""
    from balance import integrate
    rows=list(sheet.iter_rows(min_row=4,max_col=41,values_only=True))
    out=[]
    for name,start,n in [('DME',0,4),('G2',9,5),('G3',20,5),('G4',31,5)]:
        d,c,bins=[],[],[]
        for i,col in enumerate(range(start,start+2*n,2),1):
            pairs=[(k,r[col],r[col+1]) for k,r in enumerate(rows,4)
                   if isinstance(r[col],(int,float))]
            reset=[k for k,(_,q,v) in enumerate(pairs) if q==0]
            assert len(reset)==2 and reset[0]==0
            j=reset[1]
            row=dict(solvent=name,cycle=i,charge_start=pairs[j][0],charge_end=pairs[-1][0])
            for leg,group in [('D',pairs[:j]),('C',pairs[j:])]:
                ix,q,v=zip(*group)
                assert ix[-1]-ix[0]+1==len(q)
                row[leg]=dict(**integrate(q,v),final_V=v[-1])
                if leg=='C':
                    k=next((k for k,val in enumerate(v) if val>=1.9),None)
                    row['before_1V9']=q[-1] if k is None else q[k-1]
                    row['early_Wh_kg']=integrate(q[:k],v[:k])['energy']
                    if q[-1]>1200:
                        h=next(t for t,u in enumerate(q) if u>1200)
                        stop=v[h-1]+(1200-q[h-1])*(v[h]-v[h-1])/(q[h]-q[h-1])
                        row['visible_Wh_kg']=integrate(q[:h]+(1200,),v[:h]+(stop,))['energy']
                    else:
                        row['visible_Wh_kg']=row['C']['energy']
                    row['end_below_1V9']=k is None
                    d.append(row['D']['span'])
                    c.append(row['C']['span'])
                    bins.extend((min(a,b),y-x) for x,y,a,b in zip(q,q[1:],v,v[1:]))
                    need=max(witness(direct(d,c))['C']-K_MAX,0.)
                    row['cost_low']=minimum_cost(bins,need)
                    row['input_upper']=sum(x['C']['upper'] for x in out
                                            if x['solvent']==name)+row['C']['upper']
            out.append(row)
    return out


def vector_screen(pdf):
    """Integrate published S3b and S3c polylines independently of XLSX branches."""
    import fitz
    from math import fsum
    doc=fitz.open(pdf)
    paths=doc[3].get_drawings()
    out=[]
    for name,xaxis,yaxis,c4,d5 in [('G2',384,417,438,439),('G3',0,33,53,54)]:
        x0,y0,x1,_=paths[xaxis]['rect']
        y1=paths[yaxis]['rect'].y0
        for leg,idx in (('C4',c4),('D5',d5)):
            lines=paths[idx]['items']
            assert all(seg[0]=='l' for seg in lines)
            points=[lines[0][1]]+[seg[-1] for seg in lines]
            q=[(p.x-x0)*1200/(x1-x0) for p in points]
            v=[.4+(y0-p.y)*1.6/(y0-y1) for p in points]
            assert min(b-a for a,b in zip(q,q[1:]))>=-1e-4
            e=fsum((b-a)*(x+y)/2 for a,b,x,y in zip(q,q[1:],v,v[1:]))
            out.append(dict(solvent=name,leg=leg,path=idx,q_first=q[0],q_last=q[-1],
                            last_voltage=v[-1],energy=e))
    return out
