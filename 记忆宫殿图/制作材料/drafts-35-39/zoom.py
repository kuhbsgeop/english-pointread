import sys
from PIL import Image,ImageDraw
def z(name,x0,y0,x1,y1,out,s=2):
  im=Image.open(name).convert('RGB').resize((1024,576)).crop((x0,y0,x1,y1));im=im.resize((im.width*s,im.height*s));d=ImageDraw.Draw(im)
  for x in range((x0//16+1)*16,x1,16):
    X=(x-x0)*s;d.line([(X,0),(X,im.height)],fill=(255,0,0) if x%64==0 else (255,170,170))
    if x%64==0:d.text((X+2,2),str(x),fill=(255,255,0))
  for y in range((y0//16+1)*16,y1,16):
    Y=(y-y0)*s;d.line([(0,Y),(im.width,Y)],fill=(255,0,0) if y%64==0 else (255,170,170))
    if y%64==0:d.text((2,Y+2),str(y),fill=(255,255,0))
  im.save(out,quality=92)
if __name__=='__main__':
  a=sys.argv;z(a[1],*map(int,a[2:6]),a[6],int(a[7]) if len(a)>7 else 2)
