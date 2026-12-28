"""Independent digitization of Wang et al., doi:10.1002/adma.202508973, CC BY 4.0.

Recalibrated and sampled from figures 1g and S6b. The original files
are external. With no argument verify the derived estimates offline.
"""
import argparse
import csv
from hashlib import sha256
from io import BytesIO,StringIO
from pathlib import Path
from statistics import median
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
FILE=HERE/'wang.csv'
DOC='ADMA-37-e08973-s001.docx'
JPG='ADMA-37-e08973-g003.jpg'
HASH={DOC:'2fe132c8e9f8d9500d61c493fc8365cdea49a3bf0d5e916a55624bae4c9b8c5b',
      JPG:'19bd76831cb6eb66d10af1346177d4220d2e29c36c717be363b721f719be7aa1'}


def read(folder):
    from PIL import Image
    for name,digest in HASH.items():
        if sha256((folder/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('Verify '+name)
    with ZipFile(folder/DOC) as doc:
        a=Image.open(BytesIO(doc.read('word/media/image6.png'))).convert('RGBA')
    b=Image.open(folder/JPG).convert('RGBA')
    if (a.size,b.size)!=((1706,532),(800,800)):
        raise ValueError('Recalibrate artwork')
    return a,b


def trace(image, pre):
    # Return is the upper green stroke except in the origin's crossing.
    # The direct-delithiation control in panel 1g is black. Exclude legend.
    if pre:
        x0,x1,span,y0,y1,xend,ybegin=338,533,8,759.5,576,499,757
    else:
        x0,x1,span,y0,y1,xend,ybegin=675,1079,10,441,61,903,428
    def hit(x,y):
        r,g,b,a=image.getpixel((x,y))
        return a>100 and min(g-r,g-b)>21
    # Verify axis endpoints of both branches separately.
    top=max(x for x in range(x0,x1) if any(hit(x,y) for y in range(y1,y1+3)))
    bottom=max(x for x in range(x0,x1) if any(hit(x,y) for y in range(int(y0)-2,int(y0)+1)))
    if (top,bottom) != ((499,431) if pre else (903,975)):
        raise ValueError((top,bottom))
    def V(y):
        return (y0-y)/(y0-y1)
    points=[(0.,V(ybegin))]
    for x in range(x0+2,xend):
        # Green and black strokes overlap in Fig. 1g. Interpolate this gap.
        if pre and 376<=x<=380:
            continue
        # Vertical sections can span several rows. Keep the first component.
        ys=[y for y in range(y1,int(y0)+1) if hit(x,y)]
        if not ys:
            continue
        k=next((i for i in range(1,len(ys)) if ys[i]-ys[i-1]>2),len(ys))
        points.append(((x-x0)*span/(x1-x0),V(median(ys[:k]))))
    q=6.65 if pre else (xend-x0)*span/(x1-x0)
    points.append((q,1.))
    return points


def data(folder):
    f=StringIO()
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['line','axis_charge','V'])
    for key,img in zip(('plain','pre'),read(folder)):
        for q,v in trace(img,key=='pre'):
            writer.writerow([key,f'{q:.8f}',f'{v:.8f}'])
    return f.getvalue()


def check():
    with FILE.open() as f:
        raw=list(csv.DictReader(f))
    for name in ('plain','pre'):
        pts=[(float(k['axis_charge']),float(k['V'])) for k in raw if k['line']==name]
        if pts[0][0]!=0 or pts[-1][1]!=1 or any(q>=r or v>w for (q,v),(r,w) in zip(pts,pts[1:])):
            raise ValueError('Check trace order')
        area=sum(.5*(v+w)*(r-q) for (q,v),(r,w) in zip(pts,pts[1:]))
        print(name,len(pts),pts[-1][0],area,area/pts[-1][0])


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('folder',nargs='?',type=Path)
    a.add_argument('--write',action='store_true')
    args=a.parse_args()
    if args.folder:
        text=data(args.folder)
        if args.write:
            FILE.write_text(text)
        elif text!=FILE.read_text():
            raise ValueError('Profile mismatch')
    check()
