import xml.etree.ElementTree as et,glob,zipfile,re
for name in sorted(glob.glob("414*.xlsx")):
 f=zipfile.ZipFile(name)
 if "xl/sharedStrings.xml" in f.namelist():
  text=[''.join(x.itertext()) for x in et.fromstring(f.read("xl/sharedStrings.xml"))]
  terms=[t for t in text if re.search('volum|diam|size|µm|μm|particle|PSD|[Dd]90|diff\. vol|frequency',t,re.I)]
 else:terms=[]
 sheets=[x.attrib.get('name') for x in et.fromstring(f.read('xl/workbook.xml')).iter() if x.tag.endswith('}sheet')]
 print(name,str(sheets)[:350],str(terms)[:520])
for name in glob.glob('414*.zip'):
 print(name,zipfile.ZipFile(name).namelist()[:10])
