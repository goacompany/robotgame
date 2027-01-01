# sheet.py out a b step cols [w] : contact sheet of rendered frames
import sys,os
from PIL import Image,ImageDraw
o,a,b,s,c=sys.argv[1],*map(int,sys.argv[2:6]);w=int(sys.argv[6]) if len(sys.argv)>6 else 400;h=w*9//16
F=[k for k in range(a,b,s) if os.path.exists('fr/%04d.jpg'%k)];I=Image.new('RGB',(w*c,h*((len(F)+c-1)//c)))
for i,k in enumerate(F):im=Image.open('fr/%04d.jpg'%k).resize((w,h));ImageDraw.Draw(im).text((5,5),str(k),fill=(255,255,0));I.paste(im,(i%c*w,i//c*h))
I.save(o,quality=88);print(len(F))
