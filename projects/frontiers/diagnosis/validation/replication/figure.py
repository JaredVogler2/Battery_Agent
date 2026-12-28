"""Plot derived c4 measurements and sensitivity intervals using only stdlib."""
from compare import read
from pathlib import Path
from xml.sax.saxutils import escape

DARK='#143349'
ORANGE='#be4515'
SEA='#047368'
BLUE='#235fa3'
GREY='#526c7f'


def render():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 486" width="1160" height="486">',
         '<title>Voltage events and apparent response on the Aalborg c4 cell</title>',
         '<rect width="1160" height="486" fill="white"/>',
         '<g font-family="DejaVu Sans,Arial,sans-serif">']
    def text(x,y,s,n=15,c=DARK,a='start',w=400):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{n}" fill="{c}" text-anchor="{a}" font-weight="{w}">{escape(s)}</text>')
    def line(x1,y1,x2,y2,c='#cdd9de',w=1,dash=''):
        out.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{c}" stroke-width="{w}" {dash}/>')
    def dot(x,y,r,col):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')
    text(23,36,'A    Finding the four dynamic changes',21,w=700)
    text(23,63,'Retained peaks of the slope-corrected voltage step',15,GREY)
    x=lambda t:107+457*t/5400
    for k,run in enumerate(('B3a','B3b','B4')):
        label=['3 Ω','10 Ω','Open'][k]
        mid=147+103*k
        y=lambda v:mid-5.1*v
        text(15,mid+5,label,15,DARK,w=700)
        line(106,mid,565,mid)
        for sign in (1,-1):
            line(106,y(2*sign),565,y(2*sign),ORANGE,1.3,'stroke-dasharray="4 4"')
        text(98,y(2)+4,'+2',12,ORANGE,'end')
        text(98,y(-2)+4,'−2',12,ORANGE,'end')
        for p in read('peaks'):
            if p['run']==run and p['method']=='joint':
                v=p['mV']
                strong=abs(v)>=2
                dot(x(p['seconds']),y(v),4 if strong else 1.4,BLUE if strong else '#7896aa')
                if strong:
                    a = 'end' if v<0 else 'start'
                    text(x(p['seconds'])+(9 if v>0 else -9),y(v)+(-5 if v>0 else 15),f'{v:+.2f} mV',13,BLUE,a,700)
    line(106,392,565,392)
    for m in range(0,91,15):
        text(x(m*60),413,str(m),14,GREY,'middle')
    text(330,437,'Minutes into the repeated current profile',15,DARK,'middle')
    line(597,24,597,439)
    text(617,36,'B    Equal nominal loads give different steps',20,w=700)
    text(617,63,'Apparent response by run and direction',15,GREY)
    for pos,col,lab in [(737,SEA,'At rest'),(895,BLUE,'Dynamic run')]:
        line(pos-13,95,pos+13,95,col,3)
        dot(pos,95,5,col)
        text(pos+20,100,lab,14,col)
    z=lambda q:760+366*(q-5)/9
    for tick in range(6,15,2):
        line(z(tick),117,z(tick),392)
        text(z(tick),413,str(tick),14,GREY,'middle')
    yy=144
    for row in read('matched'):
        if row['method']!='joint' or row['median_error_mV']!=.1:
            continue
        desc='closed' if row['sign']>0 else 'opened'
        text(617,yy+6,f"{int(row['ohm'])} Ω {desc}",15,DARK,w=700)
        for shift,low,high,point,col in [(-10,'rest_min','rest_max','rest_mOhm',SEA),
                                        (10,'dyn_min','dyn_max','dynamic_mOhm',BLUE)]:
            y0=yy+shift
            line(z(row[low]),y0,z(row[high]),y0,col,3)
            dot(z(row[point]),y0,5,col)
        yy+=70
    line(z(5),392,z(14),392)
    text(941,437,'Step per nominal ampere (mΩ)',15,DARK,'middle')
    text(23,471,'AAU Energy, cell c4, CC BY 4.0. Dashed lines mark the exploratory 2 mV cutoff. Bars allow ±0.1 mV per median and ±0.2 s timing.',15,GREY)
    return '\n'.join(out+['</g></svg>'])+'\n'


if __name__ == '__main__':
    Path(__file__).with_name('replication.svg').write_text(render())
