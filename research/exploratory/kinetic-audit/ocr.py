import fitz
from PIL import Image
import subprocess
doc=fitz.open('pbsi.pdf');page=doc[6]
print(page.get_images())
x,s=page.get_images()[0][:2]
p=fitz.Pixmap(doc,x)
mask=fitz.Pixmap(doc,s)
p=fitz.Pixmap(p,mask)
img=Image.frombytes('RGBA',(p.width,p.height),p.samples)
out=Image.new('RGB',img.size,'white');out.paste(img,mask=img.split()[3]);img=out.convert('L')
labels=[(15,115),(157,260),(416,520),(798,933),(940,1056),(1095,1225),(1270,1375)]
mosaic=Image.new('L',(sum(b-a+25 for a,b in labels),16*45),255)
for i in range(16):
 y=65+i*30
 left=10
 for a,b in labels:
  box=img.crop((a,y,b,y+28));mosaic.paste(box,(left,45*i+8));left+=b-a+25
mosaic.resize((mosaic.width*3,mosaic.height*3)).save('send.png')
