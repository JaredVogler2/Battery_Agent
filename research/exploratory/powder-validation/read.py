from pathlib import Path
import xml.etree.ElementTree as et,re
for p in sorted(list(Path('../particles-source/').glob('*.xml'))+list(Path('.').glob('*.xml'))):
 try:r=et.parse(p)
 except: continue
 print(p.stem,' '.join(r.find('.//article-title').itertext())[:54])
 for e in r.iter('p'):
  t=''.join(e.itertext())
  if re.search('volume.based|weigh.{0,5} by volume|volume.weighted|volume distribution|volume.percent|laser diffr|size distribution.{0,50}volume|particle size analy|volume.{0,45}size distribution',t,re.I):print('  ',re.search('.{0,115}(volume.based|weigh.{0,5} by volume|volume.weighted|volume distribution|volume.percent|laser diffr|size distribution.{0,50}volume|particle size analy|volume.{0,45}size distribution).{0,150}',t,re.I).group())
