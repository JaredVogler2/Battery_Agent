import fitz,itertools,pickle
p=fitz.open('13658891.pdf')
s=p.xref_stream(14)
s=s[:s.index(b'0.90951 0.56475 0.068116 0.00293 sc')] + b'\nQ'
p.update_stream(14,s)
raw=p[5].get_drawings()
pickle.dump(raw,open('small.pkl','wb'))
for i,l in enumerate(raw):
 b=l['rect']
 if 227<b.y0<366 and 115<b.x0<294 or (221<b.y0 and 115<b.x0<299 and (b.width>10 or b.height>10)):
  print(i,len(l['items']),tuple(round(x,3) for x in b),tuple(round(x,3) for x in l['fill']))
