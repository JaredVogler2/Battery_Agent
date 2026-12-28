"""Optional replay of the primary measurements from unmodified local sources."""
from pathlib import Path
from hashlib import file_digest
import csv
import argparse
import json

HERE=Path(__file__).resolve().parent


def sources(folders):
    found={}
    with (HERE/'sources.csv').open() as f:
        for row in csv.DictReader(f):
            name=row['cache']
            for folder in folders:
                options=[folder/name,folder/row['url'].split('/')[-1]]
                p=next((x for x in options if x.is_file()),None)
                if p:
                    with p.open('rb') as raw:
                        assert file_digest(raw,'sha256').hexdigest()==row['sha256']
                    found[name]=p
                    break
    for name in ['cu.pdf','fig2.jpg','11458587_5.xlsx','11458587_6.xlsx','9565680.xml']:
        if name not in found:
            raise FileNotFoundError(name)
    return found


def films(pdf):
    import fitz
    import numpy as np
    with fitz.open(pdf) as doc:
        image=doc[27].get_images()[0]
        pic=fitz.Pixmap(doc,image[0])
        data=np.frombuffer(pic.samples,dtype='uint8').reshape((pic.height,pic.width,3))
        assert data.shape==(993,1247,3)
        r,g,b=data.transpose(2,0,1)
        green=(r<50)&(g>80)&(b<75)
        # Islam SI page 28, Figure S26a green 4-point-probe markers.
        series=[]
        for nm,x in [(27,186),(44,208),(57,221),(118,256)]:
            mask=green[165:303,x-8:x+9] if nm==27 else green[165:303,x-1:x+2]
            ys=np.flatnonzero(mask.any(axis=1))+165
            assert len(ys)>=7
            center=(int(ys.min())+int(ys.max()))/2
            series.append(dict(nm=nm,x=x,y_min=int(ys.min()),y_max=int(ys.max()),y=center,
                               k_W_mK=round((381-center)*600/(381-19),6)))
        return series


def polarity(sheet,raster):
    import numpy as np
    from PIL import Image
    rgb=np.array(Image.open(raster).convert('RGB')).astype(int)
    assert rgb.shape==(718,800,3) or rgb.shape[1]==800
    r,g,b=rgb.transpose(2,0,1)
    masks={'red':r-np.maximum(g,b)>55,'green':(g>70)&(g-r>20)&(g-b>18),
           'blue':(b>85)&(b-r>55)&(b-g>15)}
    out=[]
    data=list(sheet.values)
    for k,label in ((4,'Mg'),(7,'Cu'),(10,'BP')):
        assert data[0][k]==label+'‖Mg'
        z=np.array([row[k:k+2] for row in data[2:]],float)
        v,i=z[np.isfinite(z).all(axis=1)].T
        x=589+(v+.1)*990
        y=5+(-i-4)*23.333
        def near(mask,radius):
            return sum(bool(mask[round(b)-radius:round(b)+radius+1,
                                 round(a)-radius:round(a)+radius+1].any()) for a,b in zip(x,y))
        out.append(dict(workbook=label,count=len(i),minimum_at_V=float(v[i.argmin()]),
                        min_logA=float(i.min()),max_logA=float(i.max()),
                        **{color+str(d):near(mask,d) for color,mask in masks.items() for d in (1,2,3)}))
    return out


def symmetric(sheet):
    import numpy as np
    rows=np.array(list(sheet.iter_rows(min_row=2,values_only=True)),float)
    values=[]
    for k,name in ((2,'BP_on_Cu'),(6,'Mg')):
        data=rows[:,k:k+2]
        t,v=data[np.isfinite(data).all(axis=1)].T
        assert min(np.diff(t))>=0 and max(np.diff(t))<.01
        stops=np.r_[0,1+np.flatnonzero(np.diff(v>0)),len(t)-1]
        durations=np.diff(t[stops])
        changes=dict(runs=len(durations),first_sign=int(np.sign(v[0])),
                     last_sign=int(np.sign(v[-1])),end_h=float(t[-1]),
                     min_run_h=round(float(min(durations)),6),
                     max_run_h=round(float(max(durations)),6),
                     first500_min=round(float(min(durations[:500])),6))
        for start,end in ((0,10),(10,100),(100,200),(200,250),(250,500),(500,750),(750,1000)):
            if end>t[-1]:
                continue
            mid=(t>start)&(t<end)
            u=np.r_[start,t[mid],end]
            w=np.abs(np.r_[np.interp(start,t,v),v[mid],np.interp(end,t,v)])
            lower,upper=[sum(np.diff(u)*f(w[:-1],w[1:]))/(end-start) for f in (np.minimum,np.maximum)]
            mean=(lower+upper)/2
            values.append(dict(arm=name,start=start,end=end,**(changes if start==0 else {}),
                               mean_abs_mV=round(float(mean*1e3),6),
                               left_right_floor=round(float(lower*1e3),6),
                               left_right_ceiling=round(float(upper*1e3),6),
                               half_secant_ohm_cm2=round(float(mean*1e3/1.8),6)))
    return values


def recovery(sheet):
    import numpy as np
    z=np.array(list(sheet.iter_rows(min_row=4,max_row=43,min_col=5,max_col=10,values_only=True)))
    data=[]
    for i,name in ((0,'F_BP'),(2,'BP_on_Cu'),(4,'Cu')):
        assert np.array_equal(z[:,i],np.arange(1,41))
        for k in (1,5,10,20,30,37,40):
            loss=float(sum(1-z[:k,i+1]/100))
            data.append(dict(arm=name,n=k,mean_ce=round(float(np.mean(z[:k,i+1])),7),
                             lost_equiv=round(loss,8)))
    return data


def checkpoints(sheet):
    """Compress the upper envelope of the S33b Mg@BP nano-CuS discharge history."""
    from decimal import Decimal
    rows=list(sheet.iter_rows(min_row=3,max_row=52,min_col=1,max_col=2,values_only=True))
    assert [x for x,_ in rows]==list(range(1,51))
    values=[Decimal(str(q)) for _,q in rows]
    first,last=values[0],values[-1]
    past=sum(values[:-1])
    assert first>=last
    # Every intervening demand is below the chord connecting first and last.
    margins=[(first-q)*past-(first-last)*sum(values[:i])
             for i,q in enumerate(values) if 0<i<49]
    assert min(margins)>0
    e=min(values[i]/sum(values[:i]) for i in range(1,50))
    return dict(first=float(first),last=float(last),past_last=float(past),
                min_chord_gap=round(float(min(margins)/past),8),
                min_relative_demand=round(float(e),10),
                crossover=round(float((first-last)/past),10))


def charge_check(sheet):
    """Strongest constant input return compatible with no new Mg source."""
    from itertools import accumulate
    rows=list(sheet.iter_rows(min_row=3,max_row=52,min_col=1,max_col=12,values_only=True))
    assert [r[10] for r in rows]==list(range(1,51))
    d=[r[1] for r in rows]
    q=[r[1]*100/r[11] for r in rows]
    D=list(accumulate(d))
    ans=[]
    for shift in (0,1):
        incoming=q[shift:shift+49]
        Q=list(accumulate(incoming,initial=0.))
        alpha,k=min((D[i-1]/Q[i],i) for i in range(1,50))
        b=[x-alpha*y for x,y in zip(D,Q)]
        f=[x-.99*alpha*y for x,y in zip(D,Q)]
        assert max(b)==b[-1] and max(f)==f[-1]
        slack=min(2*x-y for x,y in zip(b,f))
        assert slack>0
        # With this alignment a draw-relative return at 99% is always covered.
        assert min(c/x for c,x in zip(incoming,d))>=.99
        ans.append(dict(shift=shift,binding_recharge=k,alpha=round(alpha,12),
                        min_input_over_draw=round(min(c/x for c,x in zip(incoming,d)),10),
                        total_input=round(Q[-1],9),min_slack=round(slack,8),
                        final_B=round(b[-1],9),final_F=round(f[-1],9),
                        extra_for_alpha99=round(max(.99*Q[i]-D[i-1] for i in range(1,50)),8)))
    return ans


def interfaces(path):
    """Yoo et al. Table 2. Retain pairing of the two impedance scales."""
    from xml.etree import ElementTree as et
    tr=et.parse(path).findall('.//table-wrap')[1].findall('.//tr')
    rows=[[''.join(c.itertext()) for c in row] for row in tr]
    assert rows[1][0]=='ActiveLayer[Ω·cm]' and rows[3][0]=='Interface[Ω·cm2]'
    assert rows[1][1]==rows[3][1]=='BeforeWetting'
    return [dict(arm=key,wet=wet,bulk_ohm_cm=float(rows[1+wet][-4+i]),
                 interface_ohm_cm2=float(rows[3+wet][-4+i]))
            for i,key in enumerate(rows[0][-4:]) for wet in (0,1)]


def build(paths):
    import openpyxl
    src=sources(paths)
    workbook=openpyxl.load_workbook(src['11458587_5.xlsx'],read_only=True,data_only=True)
    angular=polarity(workbook['Figure 2c'],src['fig2.jpg'])
    sym=symmetric(workbook['Figure 2f'])
    workbook.close()
    other=openpyxl.load_workbook(src['11458587_6.xlsx'],read_only=True,data_only=True)
    report=dict(films=films(src['cu.pdf']),polarity=angular,symmetric=sym,
                recovery=recovery(other['Fig. S10a']),
                S33b=checkpoints(other['Fig. 33']),charges=charge_check(other['Fig. 33']),
                interface=interfaces(src['9565680.xml']))
    other.close()
    return json.dumps(report,indent=2,ensure_ascii=False)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('paths',type=Path,nargs='+')
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    text=build(args.paths)
    if args.write:
        (HERE/'measured.json').write_text(text)
    elif (HERE/'measured.json').read_text()!=text:
        raise ValueError('measurements changed')
