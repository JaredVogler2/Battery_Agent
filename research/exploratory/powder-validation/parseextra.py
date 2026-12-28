import glob,xml.etree.ElementTree as et,re
for i in glob.glob('PMC*.xml'):
 r=et.parse(i)
 if not 'by-nc' in str(et.tostring(r.find('.//license'))):continue
 names=[x.get('{http://www.w3.org/1999/xlink}href') for x in r.iter('media')]; names=list(dict.fromkeys(x for x in names if x and x.endswith(('xlsx','zip','xls'))))
 print(i,names)
 for t in r.iter('p'):
  s=''.join(t.itertext())
  if re.search('Size distribution|particle size distribution|[Mm]astersizer|laser diffracti|[Pp]article size analysis|[Pp]article size analyzer',s,re.I):
   print(re.search('.{0,56}(Size distribution|particle size distribution|[Mm]astersizer|laser diffracti|[Pp]article size analysis|[Pp]article size analyzer).{0,86}',s,re.I).group())
