"""Optional offline source replay. Requires Pillow and PyMuPDF, no networking."""
import argparse
import csv
from hashlib import sha256
import io
from math import ceil
from pathlib import Path
from statistics import median


HERE = Path(__file__).resolve().parent
YFIG = 'sciadv.aei9538-f3.webp'
KFIG = 'ja4c08115_0004.jpg'
KSI = 'ja4c08115_si_001.pdf'
KXML = 'kong.xml'
# x0, xmax tick, q at xmax tick, yref, Vref, y end, cycles
GEOM = {
    'YB':(115.8,706.4,160,55.8,4.6,426.3,(40,80,120,160,200)),
    'YW':(859.7,1445.2,160,55.6,4.6,425.5,(40,80,120,160,200)),
    'KB':(67.7,487.6,120,37.8,4.5,375.,(1,100,200,300,400,500)),
    'KW':(611.8,995.2,160,38.8,4.5,376.,(1,100,200,300,400,500))
}
K_COLORS = [(110,0,238),(0,220,255),(162,255,0),(255,130,0),(255,0,0),(160,0,0)]


def read(name):
    with (HERE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def writecsv(rows):
    f=io.StringIO()
    csv.writer(f,lineterminator='\n').writerows(rows)
    return f.getvalue()


def verify(parts,write=False):
    for n,x in parts.items():
        p=HERE/n
        if write:
            p.write_text(x,encoding='utf-8')
        if x!=p.read_text(encoding='utf-8'):
            raise ValueError(n+' changed')


def prediction(g,y):
    for (j,a),(k,b) in zip(g,g[1:]):
        if j<=y<=k:
            return a+(b-a)*(y-j)/(k-j)
    raise ValueError('outside guide')


def pick(im,key,k,y,guess,variant=0):
    """Use guide for branch selection. Missing rows stay missing."""
    width=6+variant
    if key.startswith('Y') and y<220:
        width=4+variant
    if key=='YW' and y>=325:
        width=4+variant//2
    xs=[]
    for x in range(round(guess)-width,round(guess)+width+1):
        if x<GEOM[key][0]+1:
            continue
        r,g,b=im.getpixel((x,y))
        if key.startswith('Y'):
            delta=(b-r) if key=='YB' else (r-b)
            threshold=16 if key=='YW' and k==4 else 30
            good=delta>threshold+variant*4
        else:
            good=sum((v-c)**2 for v,c in zip((r,g,b),K_COLORS[k])) < (59+variant*5)**2
        if good:
            xs.append(x)
    if not xs:
        return None
    if key.startswith('Y') and y>=191:
        # Multiple nearby red lines can fall in one window. Follow nearest component.
        groups=[]
        for x in xs:
            if not groups or groups[-1][-1]!=x-1:
                groups.append([])
            groups[-1].append(x)
        xs=min(groups,key=lambda g:abs(median(g)-guess))
    return median(xs)


def profiles(images,variant=0):
    guides=read('guides.csv')
    table=[['panel','cycle','y_px','x_px']]
    for key,g in GEOM.items():
        for j,n in enumerate(g[-1]):
            rows=[(int(r['y']),int(r[f'c{j+1}'])) for r in guides if r['panel']==key]
            found=[]
            for y in range(rows[0][0],rows[-1][0]+1):
                if key.startswith('Y') and 166-variant<=y<=188+variant:
                    continue  # overlapping charge and discharge
                x=pick(images[key[0]],key,j,y,prediction(rows,y),variant)
                if x is not None:
                    found.append((y,x))
                    table.append([key,n,y,float(x)])
            if len(found)<200 or found[-1][0]<g[-2]-10:
                raise ValueError((key,n,len(found),found[-1:]))
    return writecsv(table)


def trace(image,study,variant=0):
    """Sample the connected centerline. Kong pixels represent clusters of cycles."""
    ystudy=study=='Y'
    x0,x1=(115.8,1481.3) if ystudy else (34.5,319.5)
    bottom,step=(534.45,(534.45-68.2)/240) if ystudy else (512.25,(512.25-360.1)/200)
    cols=[]
    for x in range(ceil(x0)+2,round(x1)):
        tracks={}
        for group in ('B','W'):
            if group=='B' and ystudy and x>915:
                continue
            lo,hi=(250,368) if ystudy else (420,466)
            if group=='W':
                lo,hi=(204,292) if ystudy else (376,416)
                if x>226 and not ystudy:
                    lo=396
            sel=[]
            for y in range(lo,hi+1):
                r,g,b=image.getpixel((x,y))
                if group=='B':
                    ok=max(r,g,b)<105+variant*15
                else:
                    ok=r-max(b,g)>83+variant*8
                if ok:
                    sel.append(y)
            if not sel:
                continue
            tracks[group]=median(sel)
        cols.append((x,tracks))
    for group in ('B','W'):
        xs=[(x,d[group]) for x,d in cols if group in d]
        if max(b[0]-a[0] for a,b in zip(xs,xs[1:]))>5:
            raise ValueError((study,group,'gap'))
        end=290 if group=='B' and ystudy else 500
        for n in range(1,end+1):
            x=x0+(x1-x0)*n/500
            y=prediction(xs,max(xs[0][0],min(xs[-1][0],x)))
            yield [study+group,n,round(x,4),round(y,4),round((bottom-y)/step,6)]


YPOUCH='sciadv.aei9538-f5.webp'
YSI='sciadv.aei9538_sm.pdf'
YXML='PMC13715697.1.xml'
# x0, x150 mAh, x250 mAh/g, y4.5 V, y1.5 V
PGEOM={'E1':(100.8,702.2,655.8,54.6,473.3),
       **{p:(51.8,685.3,637.8,54.1,472.2) for p in ('F01','F02','F0333','F05')}}


def pouch_profiles(cache):
    from PIL import Image
    full=Image.open(cache/YPOUCH).convert('RGB')
    imE=full.crop((0,1250,808,1803))
    imF=full.crop((809,1250,1600,1803))
    table=[['panel','y_px','x_px']]
    guide=read('pouch_guides.csv')
    for key in PGEOM:
        g=[(int(r['y']),int(r[key])) for r in guide if r[key]]
        rows=[]
        for y in range(g[0][0],g[-1][0]+1):
            x0=round(prediction(g,y))
            if key=='E1' and (141<=y<=154 or 179<=y<=185):
                continue
            if key!='E1' and 165<=y<=208:
                continue
            xs=[]
            for x in range(max(x0-4,int(PGEOM[key][0])+3),x0+5):
                r,t,b=(imE if key=='E1' else imF).getpixel((x,y))
                if key=='E1':
                    good=r+t+b<435 and max(r,t,b)-min(r,t,b)<76
                    if y<136:
                        good=r+t+b<460
                else:
                    good=(r+t+b<525 and r>t+12)
                if good:
                    xs.append(x)
            if xs:
                rows.append([key,y,float(median(xs))])
        if len(rows)<250 or rows[-1][1]<468:
            raise ValueError((key,len(rows)))
        table.extend(rows)
    return writecsv(table)


def pouch_cycles(cache):
    import fitz
    from PIL import Image
    with fitz.open(cache/YSI) as doc:
        p=doc[29]
        r,m,*_=p.get_images()[0]
        if 'S29.' not in p.get_text():
            raise ValueError('unexpected SI')
        rgb=Image.open(io.BytesIO(doc.extract_image(r)['image'])).convert('RGB')
        mask=Image.open(io.BytesIO(doc.extract_image(m)['image'])).convert('L')
        im=Image.new('RGB',rgb.size,'white')
        im.paste(rgb,mask=mask)
    im=im.crop((180,32,1660,582))
    table=[['cycle','x_px','y_px','Q_mAh','n_red']]
    for n in range(1,101):
        x0=29+14.22*n
        rows=[]
        for x in range(round(x0)-5,round(x0)+6):
            for y in range(170,345):
                r,g,b=im.getpixel((x,y))
                if r>max(g,b)+140:
                    rows.append(y)
        if len(rows)<10:
            raise ValueError(('missing dot',n))
        y=median(rows)
        table.append([n,round(x0,2),y,round((526.5-y)*120/(526.5-98),6),len(rows)])
    return writecsv(table)


def doses(cache):
    import fitz
    from PIL import Image
    with fitz.open(cache/YSI) as doc:
        p=doc[15]
        r,m,*_=p.get_images()[0]
        if 'S15.' not in p.get_text():
            raise ValueError('unexpected SI')
        rgb=Image.open(io.BytesIO(doc.extract_image(r)['image'])).convert('RGB')
        mask=Image.open(io.BytesIO(doc.extract_image(m)['image'])).convert('L')
        im=Image.new('RGB',rgb.size,'white')
        im.paste(rgb,mask=mask)
    a=im.crop((200,100,1050,780))
    b=im.crop((200,900,1050,1580))
    # Printed legends differ across panels.
    orange=(230,175,45)
    blue=(0,107,172)
    red=(251,111,111)
    def similar(pixel,color):
        return sum((v-w)**2 for v,w in zip(pixel,color))<69**2
    guides=read('dose_guides.csv')
    t=[['wt_pct','y_px','x_px']]
    q=[['wt_pct','cycle','x_px','y_px','q_mAh_g']]
    for d,colorA,colorB in [(4,orange,blue),(6,red,red),(8,blue,orange)]:
        g=[(int(r['y']),int(r['d'+str(d)])) for r in guides if r['d'+str(d)]]
        for y in range(g[0][0],645):
            if 177<=y<=205:
                continue
            x=round(prediction(g,y))
            xs=[i for i in range(x-7,x+8) if similar(a.getpixel((i,y)),colorA)]
            if xs:
                t.append([d,y,float(median(xs))])
        cols=[]
        for x in range(90,380):
            ys=[y for y in range(220,370) if similar(b.getpixel((x,y)),colorB)]
            if ys:
                cols.append((x,median(ys)))
        if max(y[0]-x[0] for x,y in zip(cols,cols[1:]))>12:
            raise ValueError('missing S15B cycles')
        for n in range(40,201):
            x=45.5+(823-45.5)*n/500
            y=prediction(cols,x)
            cap=(642.5-y)*240/(642.5-51.)
            q.append([d,n,round(x,4),round(y,4),round(cap,6)])
    return {'dose_curves.csv':writecsv(t),'dose_track.csv':writecsv(q)}


def sources(cache):
    from PIL import Image
    import fitz
    imgs={}
    for f in (YFIG,KFIG):
        imgs[f]=Image.open(cache/f).convert('RGB')
    with fitz.open(cache/KSI) as doc:
        p=doc[30]
        if 'Figure S27.' not in p.get_text():
            raise ValueError('unexpected SI')
        image=doc.extract_image(p.get_images()[0][0])
        profile=Image.open(io.BytesIO(image['image'])).convert('RGB')
        if profile.size!=(1084,427):
            raise ValueError('unexpected S27')
    yi=imgs[YFIG]
    ki=imgs[KFIG]
    if yi.size!=(1600,1685) or ki.size!=(688,532):
        raise ValueError('unexpected axes')
    images={'Y':yi.crop((0,1170,1600,1685)),'K':profile}
    pins=[['file','sha256']]
    for f in (YFIG,KFIG,KSI,KXML,YPOUCH,YSI,YXML,'dose_guides.csv','pouch_guides.csv','../wash_icp.csv','../wash_bracket.csv','guides.csv'):
        parent=HERE if f.startswith('..') or f.endswith('guides.csv') else cache
        pins.append([f,sha256((parent/f).read_bytes()).hexdigest()])
    out={**doses(cache),'pins.csv':writecsv(pins),'pouch_profiles.csv':pouch_profiles(cache),
         'pouch_cycles.csv':pouch_cycles(cache)}
    for variant in (0,2):
        f='core' if not variant else 'variant'
        out[f+'_profiles.csv']=profiles(images,variant)
        out[f+'_capacity.csv']=writecsv([['panel','cycle','x_px','y_px','q_mAh_g'],
                                      *trace(yi.crop((0,500,1600,1080)),'Y',variant),
                                      *trace(ki,'K',variant)])
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    verify(sources(a.cache),a.write)
