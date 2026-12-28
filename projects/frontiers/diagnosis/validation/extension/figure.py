"""Reproducible F16 extension figure. All values taken from archived tables."""
import argparse
import csv
from xml.sax.saxutils import escape
from source import HERE


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def svg():
    cells=[r for r in read('comparisons.csv') if r['cohort']=='transfer']
    peaks=[r for r in read('peaks.csv') if r['source']=='Cui']
    assert len(cells)==50 and len(peaks)==55
    navy,muted,teal,rust='#17324a','#526579','#006a63','#a7410b'
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 574" role="img" aria-labelledby="title desc">',
         '<title id="title">Excluding a persistent bypass and finding a large extra loss</title>',
         '<desc id="desc">Left, 48 of 50 transfer files excluded a steady 10 mS bypass with multiple inventory checkpoints, versus 42 using the whole record. Right, under an extra limit on ordinary losses, 52 of 55 alternating sequences show a peak over 11 mS. Only 18 have crossed by the end of cycle 27. These tests answer different questions.</desc>',
         '<rect width="1160" height="574" fill="white"/>',
         '<g font-family="DejaVu Sans, sans-serif">']
    def text(x,y,t,size=15,color=navy,weight=400,anchor='start'):
        out.append(f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(t))}</text>')
    def line(x,y,X,Y,color='#d6e0e7',width=1,dash=''):
        extra=f' stroke-dasharray="{dash}"' if dash else ''
        out.append(f'<line x1="{x:g}" y1="{y:g}" x2="{X:g}" y2="{Y:g}" stroke="{color}" stroke-width="{width}"{extra}/>')
    text(34,42,'What can the measured charge rule out?',28,weight=700)
    text(34,71,'Two different laboratory questions • Every limit depends on the allowed charge inventory.',17,muted)
    line(34,90,1126,90)
    text(34,125,'A   Sustained bypass excluded',20,weight=700)
    text(34,151,'50 ordinary CALCE transfer files, 10 cells',15,muted)
    text(616,125,'B   A large extra loss is required',20,weight=700)
    text(616,151,'55 Cui cells with alternating bypasses • secondary test',15,muted)
    line(580,104,580,502)
    y1=lambda n:412-4.56*n
    y2=lambda n:412-4.15*n
    for left,func,maxval in [(80,y1,50),(659,y2,55)]:
        for tick in [0,10,20,30,40,maxval]:
            Y=func(tick)
            line(left,Y,left+462,Y)
            text(left-10,Y+5,tick,14,muted,anchor='end')
        line(left,184,left,412,'#8699a8')
        line(left,412,left+462,412,'#8699a8')
    text(35,174,'Files',13,muted)
    text(615,174,'Cells',13,muted)
    X=lambda g:80+462*g/20
    for g in [0,5,10,15,20]:
        line(X(g),412,X(g),417,navy)
        text(X(g),435,g,14,muted,anchor='middle')
    line(X(10),178,X(10),412,'#818d99',1.5,'4 5')
    for name,color in [('whole_mS',rust),('all_mS',teal)]:
        vals=sorted(float(r[name]) for r in cells)
        coords=['M80,412']
        n=0
        for v in vals:
            if v>20:
                break
            n+=1
            coords.append(f'H{X(v):.2f} V{y1(n):.2f}')
        coords.append('H542')
        out.append(f'<path d="{" ".join(coords)}" fill="none" stroke="{color}" stroke-width="2.7"/>')
        count=sum(v<10 for v in vals)
        x=X(10)
        y=y1(count)
        out.append(f'<circle cx="{x:g}" cy="{y:g}" r="5" fill="{color}" stroke="white"/>')
        text(x-11 if name=='all_mS' else x+9,y-9 if name=='all_mS' else y+19,
             count,16,color,700,'end' if name=='all_mS' else 'start')
    text(311,459,'Conductance threshold (mS)',15,anchor='middle')
    line(69,487,97,487,teal,3)
    text(105,492,'All intervals',15,teal,600)
    line(265,487,293,487,rust,3)
    text(301,492,'Whole record only',15,rust,600)
    # Cumulative number through each cycle. Show final seven slots.
    for k in range(22,29):
        x=692+(k-22)*66
        n=sum(r['first_11_episode']!='' and int(r['first_11_episode'])<=k for r in peaks)
        top=y2(n)
        out.append(f'<rect x="{x-19}" y="{top:g}" width="38" height="{412-top:g}" fill="#25587d"/>')
        text(x,top-8,n,15,'#25587d',700,'middle')
        text(x,435,k,14,muted,anchor='middle')
    text(890,459,'Cycle reached',15,anchor='middle')
    text(890,492,'First 21 cycles at zero. Threshold 11 mS.',15,'#25587d',600,'middle')
    line(34,512,1126,512)
    text(34,537,'A allows arbitrary additional consumption. B caps ordinary consumption at 1% of charge input plus 1 mA over time.',14,muted)
    text(34,559,'F16 extension • CALCE CS2 and Cui et al. (2023) • The measurements do not establish an internal defect.',14,muted)
    return '\n'.join(out+['</g></svg>',''])


def verify(write=False):
    p=HERE/'inventory.svg'
    if write:
        p.write_text(svg())
    elif p.read_text()!=svg():
        raise ValueError('stale plot')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
