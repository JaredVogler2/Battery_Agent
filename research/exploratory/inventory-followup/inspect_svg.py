import xml.etree.ElementTree as ET
import re
def paths(p):
 for i,x in enumerate(ET.parse('p%s.svg'%p).getroot().iter()):
  if x.tag.endswith('path') and x.get('stroke','') not in ['','none']:
   s=x.attrib['d']; args=[float(k)for k in re.findall(r'[+-]?[\d.]+',s)]
   yield i,x.get('stroke-width'),x.get('stroke'),[round(q)for q in args[:2]+args[-2:]],len(args)//2
if __name__=='__main__':
 for p in [9,10,11,12,13]:
  print('PAGE',p)
  for i,width,color,xy,n in paths(p):
   if n>15 or (xy[0]==xy[2] and xy[1]<xy[3]and xy[3]-xy[1]>40):
    print(i,width,color.split(',')[0][4:],*xy,n)
