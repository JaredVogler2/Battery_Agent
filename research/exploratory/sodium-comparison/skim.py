import glob,re
for fn in glob.glob('PMC*.txt'):
 print(fn)
 for i,p in enumerate(open(fn)):
  for m in re.finditer('full[- ]cell|based on the mass|mass loading|mass ratio|calculated based|total mass|weight ratio|areal loading',p,re.I):
   print(i,p[max(0,m.start()-62):m.end()+153].strip())
