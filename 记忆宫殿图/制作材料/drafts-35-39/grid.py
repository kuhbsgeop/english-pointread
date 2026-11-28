import sys
from PIL import Image,ImageDraw
im=Image.open(sys.argv[1]).convert('RGB').resize((1536,864));d=ImageDraw.Draw(im)
for p in range(0,101,5):
  x=p*15.36;y=p*8.64;c=(255,0,0) if p%10==0 else (255,150,150)
  d.line([(x,0),(x,864)],fill=c,width=1);d.line([(0,y),(1536,y)],fill=c,width=1)
  if p%10==0:d.text((x+2,2),str(p),fill=(255,255,0));d.text((2,y+2),str(p),fill=(255,255,0))
im.save(sys.argv[2],quality=92)
