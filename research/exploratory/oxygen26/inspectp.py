import pymupdf as f
p=f.open('marie.pdf')[2]
for i,d in enumerate(p.get_drawings()):
 r=d['rect']
 print('%3d'%i, d['type'], '%-2d'%len(d['items']), ' '.join('%7.3f'%x for x in r), d['items'][0][0],tuple(round(x,2) for x in d['fill']) if d['fill'] else '')
