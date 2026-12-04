import sys
from PIL import Image
# tile.py bild ausgabe x0 y0 x1 y1 [zielbreite]
f,out,*r=sys.argv[1:]; x0,y0,x1,y1=map(float,r[:4]); w=int(r[4]) if len(r)>4 else 900
im=Image.open(f); W,H=im.size
c=im.crop((int(x0*W),int(y0*H),int(x1*W),int(y1*H)))
s=w/c.width; c=c.resize((w,int(c.height*s)),Image.LANCZOS); c.save(out,quality=90)
