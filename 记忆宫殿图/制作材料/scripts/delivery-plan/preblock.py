from PIL import Image,ImageDraw
from pathlib import Path
P=Path('/workspace/ep/palace-next-batch/work/delivery-plan')
def load(path):return Image.open(path).convert('RGB').resize((1024,576))
# Park: move actual friend group laterally before the final generative harmonization.
im=load('/cursor/stores/user/grok-bot/agents/42d8b9dc-ec28-409b-a122-0e39bac81b9c/assets/6f200819ac0dd6b9d0fecd5caa48bcf66837e747a888e74b657f07a271061f81.jpg')
piece=im.crop((696,431,881,576));grass=im.crop((440,431,565,576));im.paste(grass,(696,431));im.paste(piece,(824,431));im.save(P/'03_preblocked.jpg')
# Interior: photo-based spatial blocking; harmonized by GenerateImage, never final pasted output.
im=load('/cursor/stores/user/grok-bot/agents/42d8b9dc-ec28-409b-a122-0e39bac81b9c/assets/0a6cd0180da8c1c0a3ca10cdeb6febb22b2ba3f40725640c81a9157391a46e2a.jpg')
orig=im.copy(); d=ImageDraw.Draw(im)
ops=[((464,44,536,118),(435,126,491,183)),((460,124,530,199),(515,126,567,190)),((561,122,642,201),(587,126,660,197)),((238,77,331,194),(247,114,321,194)),((849,177,958,343),(876,230,944,288)),((880,322,1008,391),(900,345,995,368)),((892,395,990,439),(914,415,984,432)),((915,439,994,489),(916,484,992,502)),((910,488,1021,560),(915,551,1010,575))]
# erase using nearby surface patches; source objects isolated as patches and final image model relights them
for src,dst in ops:
 if src[1]<300:
  col=orig.getpixel((550,min(300,src[1]+20))); d.rectangle(src,fill=col)
 else:
  # sample clean floor at same height, shift hue integrated later
  patch=orig.crop((500,src[1],500+src[2]-src[0],src[3]));im.paste(patch,(src[0],src[1]))
for src,dst in ops:
 patch=orig.crop(src).resize((dst[2]-dst[0],dst[3]-dst[1]),Image.Resampling.LANCZOS);im.paste(patch,(dst[0],dst[1]))
im.save(P/'05_preblocked.jpg')
