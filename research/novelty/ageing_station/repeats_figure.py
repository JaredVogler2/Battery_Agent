"""Check expected marker locations in the published Fig. 9h, on the original pixel grid."""
from hashlib import sha256
from pathlib import Path
import json
import sys
import zlib
from station import HERE,table


def marker(efc,ce):
    return round(935+685*efc/3000),round(2156.5+86*(100-ce)/50)


def check(pdf):
    data=pdf.read_bytes()
    assert sha256(data).hexdigest()=='dde0387f915779c4a5f668f334a2ff68070d20edb9ff22667ed4b7f288a5857d'
    start=data.index(b'stream\r\n',data.index(b'\n97 0 obj'))+8
    raw=zlib.decompress(data[start:])
    assert len(raw)==3*1661*2366

    def pix(x,y):
        i=3*(y*1661+x)
        return raw[i:i+3]

    def orange(x,y):
        r,g,b=pix(x,y)
        return r>140 and r-g>65 and g-b>30

    def blue(x,y):
        r,g,b=pix(x,y)
        return b>85 and b-r>70 and b-g>40

    def box(x0,y0,mask):
        q=[(x,y) for x in range(x0-6,x0+7) for y in range(y0-10,y0+11)]
        return dict(center=[x0,y0],colored=sum(mask(x,y) for x,y in q),
                    white=sum(min(pix(x,y))>245 for x,y in q))

    sides=[x for x in range(900,1630) if sum(max(pix(x,y))<70 for y in range(2150,2270))>50]
    assert sides==[934,935,936,1619,1620,1621]
    # Isolated vertical section through the horizontal grid at 100 and 50 percent.
    assert [y for y in range(2147,2274) if max(pix(1560,y))<241]==[2155,2156,2157,2158,2241,2242,2243,2244]
    checks={}
    dma=table(HERE,'impact_dma')
    for n in (13,14,15,17,18,35):
        d=dma[n-1]
        checks[n]=[box(*marker(float(d['EFC']),float(d[k])*100),orange)
                    for k in ('EffAhNewFirst','EffAhNewSecond')]
    right={name:max(x for x in range(1350,1620) for y in range(lo,hi) if orange(x,y))
           for name,lo,hi in [('capacity',1835,1969),('resistance',1989,2122),('CE',2145,2275)]}
    blue_rows=[y for y in range(2145,2275) if any(blue(x,y) for x in range(1346,1359))]
    return dict(orange=checks,rightmost_orange=right,blue_at_end=blue_rows)


if __name__=='__main__':
    text=json.dumps(check(Path(sys.argv[1])),indent=2)+'\n'
    path=HERE/'repeats_figure.json'
    if sys.argv[2:]==['--save']:
        path.write_text(text)
    elif path.read_text()!=text:
        raise ValueError('figure mismatch')
    print(text)
