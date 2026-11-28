import sys;from PIL import Image
a=sys.argv;im=Image.open(a[1]);W,H=im.size;x0,y0,x1,y1=[float(v) for v in a[2:6]]
c=im.crop((round(x0/100*W),round(y0/100*H),round(x1/100*W),round(y1/100*H)));s=float(a[7]) if len(a)>7 else 1.5
c.resize((round(c.width*s),round(c.height*s))).save(a[6])
