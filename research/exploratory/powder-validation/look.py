from pathlib import Path
import sys,re,xml.etree.ElementTree as et
for i in sys.argv[1:]:
 path=Path(f'{i}.xml')
 if not path.exists(): path=Path('../particles-source')/path
 r=et.parse(path)
 print(''.join(r.find('.//article-title').itertext()),r.findtext('.//article-id[@pub-id-type="doi"]'))
 print([x.attrib for x in r.iter('license')]);print(''.join(r.find('.//license').itertext())[:550])
 for e in r.iter('fig'):
  t=''.join(e.itertext())
  if re.search('size|PSD|diameter',t,re.I):print(e.get('id'),t[:335], [x.attrib for x in e.iter('graphic')])
 for e in r.iter('p'):
  t=''.join(e.itertext())
  if re.search('D50|laser diffraction measurement|size distribution|vol%|NCM8|NCM6|positive electrode active material',t,re.I):print(t[:550])
