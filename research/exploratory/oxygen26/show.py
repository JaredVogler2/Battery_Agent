from xml.etree import ElementTree as ET
r=ET.parse('marie.xml')
for i,p in enumerate(r.findall('.//p')):
 print(i," ".join(''.join(p.itertext()).split()))
