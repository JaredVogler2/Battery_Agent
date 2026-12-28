"""Read TP6 points from the pinned article, Fig. 11. No images redistributed."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import correlation, fmean
import sys
import zlib
from station import HERE, table

CENTRES=((142.70,362.70),(352.61,476.71),(533.03,533.06))


def digitize(pdf):
    data=pdf.read_bytes()
    if sha256(data).hexdigest()!='dde0387f915779c4a5f668f334a2ff68070d20edb9ff22667ed4b7f288a5857d':
        raise ValueError('PDF version')
    start=data.index(b'stream\r\n',data.index(b'\n105 0 obj'))+8
    raw=zlib.decompress(data[start:])
    assert len(raw)==3*1630*1077
    def rgb(x,y):
        i=3*(y*1630+x)
        return raw[i:i+3]
    edges=[y for y in range(348,597) if sum(max(rgb(x,y))<64 for x in range(106,572))>330]
    assert edges==[362,363,364,583,584,585]
    for x,y,c in [(143,364,(227,115,36)),(353,477,(163,174,0)),(533,534,(34,39,44))]:
        pts=[(a,b) for a in range(x-12,x+13) for b in range(y-12,y+13)
             if max(abs(i-j) for i,j in zip(rgb(a,b),c))<30]
        yield tuple(round(fmean(k),2) for k in zip(*pts))


def check():
    # A positive affine rescaling of the x coordinate leaves Pearson r unchanged.
    x=[a for a,b in CENTRES]
    ys=[100-30*(b-363)/221 for a,b in CENTRES]
    out={'figure_pct':ys}
    for key in ('all','pass'):
        g=sorted((r for r in table(HERE,'impact_cells') if r['TP']=='6' and r['cut']==key),
                 key=lambda r:-float(r['CE1_pct']))
        q=[float(r['CE1_pct']) for r in g]
        rs=[correlation(t,q) for t in product(*[(a-2,a+2) for a in x])]
        out[key]=dict(CE1_pct=q,r=correlation(x,q),corner_min=min(rs),corner_max=max(rs),
                      max_abs_difference_pp=max(abs(a-b) for a,b in zip(ys,q)))
    return out


if __name__=='__main__':
    if len(sys.argv)>1:
        assert tuple(digitize(Path(sys.argv[1])))==CENTRES
    print(check())
