"""Create the partition sensitivity figure from the 100-seed audit tables."""
from pathlib import Path
import csv
from statistics import mean
from xml.etree import ElementTree as ET

here=Path(__file__).resolve().parent
data=here.parents[1]/'projects/ageing/results'


def read(name):
    with (data/name).open() as f:
        return list(csv.DictReader(f))


def quantile(values,p):
    x=sorted(values)
    i=(len(x)-1)*p
    j=int(i)
    return x[j]+(x[j+1]-x[j])*(i-j)


S=ET.Element('svg',xmlns='http://www.w3.org/2000/svg',width='860',height='410',viewBox='0 0 860 410')
ET.SubElement(S,'title').text='Sensitivity of 15-minute mean absolute error to partition choice'
ET.SubElement(S,'rect',width='860',height='410',fill='#f6f8fa')
g=ET.SubElement(S,'g',{'font-family':'sans-serif','fill':'#172c42'})


def label(x,y,txt,size=15,weight='normal',anchor='start'):
    ET.SubElement(g,'text',{'x':str(x),'y':str(y),'font-size':str(size),
                           'font-weight':weight,'text-anchor':anchor}).text=txt


def px(mae):
    return str(266+15*(mae-35))


label(22,34,'How sensitive is a 15-minute estimate to the test split?',22,'bold')
label(22,62,'Mean absolute error in mAh, weighting each cell equally. Lower is better.',15)
for i in range(35,66,5):
    ET.SubElement(g,'line',x1=px(i),x2=px(i),y1='90',y2='343',stroke='#d7e1e6')
    label(px(i),82,str(i),13,anchor='middle')
grouped=[r for r in read('regroup.csv') if r['restriction']=='protocol_and_count']
mixed=[r for r in read('shuffles.csv') if r['cohort']=='primary']
for j,(key,title) in enumerate([('nn15','Nearest neighbor'),('ridge15','Ridge regression')]):
    y=111+131*j
    label(22,y,title,17,'bold')
    fixed=next(float(r['cell_mae']) for r in read('benchmark.csv')
               if r['model']==key and r['cohort']=='primary')
    for i,(title2,rows,color) in enumerate([('Fixed cell split',[],'#172c42'),
                                             ('Reshuffled cells',grouped,'#006964'),
                                             ('Reshuffled records',mixed,'#ac481a')]):
        yi=y+24+29*i
        label(34,yi+5,title2)
        scores=[float(r[key+'_mae']) for r in rows]
        if scores:
            ET.SubElement(g,'line',x1=px(quantile(scores,.05)),x2=px(quantile(scores,.95)),
                          y1=str(yi),y2=str(yi),stroke=color,**{'stroke-width':'3'})
        point=mean(scores) if scores else fixed
        ET.SubElement(g,'circle',cx=px(point),cy=str(yi),r='5.5',fill=color)
        label(814,yi+5,f'{point:.2f}',15,'bold','end')
label(22,372,'Dots show means. Lines span the 5th to 95th percentiles over 100 partition choices.',14)
label(22,394,'All three methods preserve the number of check-ups in each fold for each protocol.',14)
ET.indent(S)
ET.ElementTree(S).write(here/'errors.svg',encoding='utf-8')
