"""Original aggregate comparison. Use standard-library XML only."""
import argparse
from xml.etree import ElementTree as ET

from study import HERE, evidence, solvent_comparison, K_MAX


def render():
    root=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',viewBox='0 0 1150 498',
                    width='1150',height='498',role='img')
    ET.SubElement(root,'title').text='Charge versus available sulfur and iodine inventory in two Mg cells'
    ET.SubElement(root,'desc').text=('G3 net charge passes the generous two-reservoir bound by cycle three. '
        'G3 takes 54% more energy on charge four than G2 for nearly equal subsequent output.')
    ink='#142e40'
    muted='#39596a'
    grid='#d8e1e5'
    teal='#00796d'
    rust='#b43d18'
    def mark(tag,**props):
        return ET.SubElement(root,tag,{k.replace('_','-'):str(v) for k,v in props.items()})
    def label(x,y,t,size=16,color=ink,weight=400,anchor='start'):
        mark('text',x=x,y=y,font_family='Arial, sans-serif',font_weight=weight,
             font_size=size,text_anchor=anchor,fill=color).text=t
    def line(a,b,c,d,color=grid,width=1):
        mark('line',x1=a,y1=b,x2=c,y2=d,stroke=color,stroke_width=width)
    def box(x,y,w,h,color):
        mark('rect',x=x,y=y,width=w,height=h,fill=color)
    box(0,0,1150,498,'#ffffff')
    label(28,39,'Two magnesium–sulfur cells delivered nearly equal energy on discharge five',27,ink,700)
    label(28,70,'The previous charge cost 54% more with triglyme. Each test used sulfur, Mg foil and iodine.',19,muted)
    line(28,91,1122,91)
    label(28,125,'Net charge since the start of charge one',21,ink,700)
    label(28,150,'mAh per g sulfur',16,muted)
    label(633,125,'Input and next discharge',21,ink,700)
    label(633,150,'Wh per kg sulfur',16,muted)
    line(605,112,605,437)
    def y(v):
        return round(405-v*.066,2)
    x0=92
    box(x0,y(K_MAX),370,y(1675)-y(K_MAX),'#fff1d7')
    for v in (0,1675,K_MAX):
        line(x0,y(v),462,y(v),muted)
        label(80,y(v)+5,f'{v:,.0f}',15,muted,anchor='end')
    label(103,y(K_MAX)+19,'Extra allowance for iodine',14,'#684302')
    label(103,y(1675)+19,'Sulfur limit',14,muted)
    data=list(solvent_comparison(evidence()[0]))
    for i,(name,color) in enumerate((('G2',teal),('G3',rust))):
        rows=[r for r in data if r['solvent']==name]
        a,b=x0,405
        net=0
        for j,r in enumerate(rows[:4]):
            net+=r['C']-(r['D'] if j else 0.)
            x=x0+92*(j+1)
            line(a,b,x,y(net),color,3)
            mark('circle',cx=x,cy=y(net),r=5,fill=color)
            if not i:
                label(x,430,str(j+1),15,muted,anchor='middle')
            a,b=x,y(net)
        label(476,b+5,f'{name}  {net:,.0f}',17,color,700)
        for j,t in enumerate((rows[3]['in_Wh_kgS'],rows[4]['out_Wh_kgS'])):
            h=204+j*130+i*39
            if not i:
                label(633,h-10,('Charge 4','Discharge 5')[j],17,ink,700)
            label(633,h+21,name,17,color,700)
            width=round(t*.126,2)
            box(672,h,width,28,color)
            label(684+width,h+21,f'{t:,.0f}',17,color,700)
    label(152,451,'At end of charge number',15,muted)
    label(28,482,'Yang et al., Supplementary Fig. 3 data. Calculated limits assume 0.6 mg sulfur/cm² and the full nominal iodine inventory.',15,muted)
    return ET.tostring(root,encoding='unicode')+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    target=HERE/'comparison.svg'
    if p.parse_args().write:
        target.write_text(render())
    elif target.read_text()!=render():
        raise ValueError('figure mismatch')
