import sys
from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",14)
for src in sys.argv[1:]:
    im=Image.open(src).convert('RGB'); W,H=im.size; d=ImageDraw.Draw(im)
    for p in range(0,101,5):
        x=W*p/100; y=H*p/100
        col=(255,0,0) if p%10==0 else (255,255,0)
        d.line([(x,0),(x,H)],fill=col,width=1); d.line([(0,y),(W,y)],fill=col,width=1)
        if p%10==0:
            d.text((x+2,2),str(p),fill=(255,0,0),font=f); d.text((2,y+2),str(p),fill=(255,0,0),font=f)
    im.save(src.replace('attempts/','/tmp/grid_'))
