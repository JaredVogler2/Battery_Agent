import fitz,json,pickle
doc=fitz.open('13658891.pdf')
p=doc[5]
p.get_pixmap(matrix=fitz.Matrix(2.4,2.4),clip=fitz.Rect(0,0,p.rect.width,410)).save('fig.png')
raw=p.get_drawings();print(len(raw));pickle.dump(raw,open('draw.pkl','wb'))
for i,l in enumerate(raw):
 if len(l['items']) >=22 and l['rect'].width>20:
  print(i,l['type'],len(l['items']),l['rect'],l['color'],l['width'])
