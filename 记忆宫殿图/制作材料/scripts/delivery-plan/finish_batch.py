import json,sys,shutil,math
import cv2,numpy as np
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
B=Path('/workspace/ep/palace-next-batch');A=B/'work'/'delivery-plan'/'generated-sources'
sys.path.insert(0,str(B/'work'));import compose_final_batch as comp
sources={'03':'8976d58861f4fc66d908b939065704c7c04c19a850a394b434aa622a7c47a68e.jpg','04':'02ab399cf9ce6cb9b95566b3fe39d3d2ca28127e4469eecd33fc276fa9168d0c.jpg','05':'c18de0eb6321900f91fab057acefc13bec2469473a9f41ec04210d2abb0ef0e8.jpg','06':'4afc4a533791543605be10abb867d27ee56d4ec4371cf3d687b93d837914e081.jpg'}
# Positions measured from actual final backgrounds, not merely requested targets.
P={
'03':[(8.3,62.5,76),(11.2,41,49),(19,24,34),(29.5,27,35),(38.4,22.4,30),(49.7,22,31),(60.8,26.6,31),(72.1,24,33),(87.5,18.8,31),(89.2,38.4,49),(91.6,54.3,61),(90.3,76,88)],
'04':[(6.5,69,80),(8.5,48.2,54),(18.5,49.4,52),(20.5,35,48),(28.5,39,45),(37.5,41,47),(48,35.3,38.5),(66.3,33.5,37),(74.5,44,46),(81.6,42.5,46),(93.8,42.5,48),(87.3,51.3,54),(90.5,78.2,85),(97.3,80,89)],
'05':[(8.7,67,73),(8,38,52),(18,24.5,29),(28,22.3,29),(38.5,22.4,29),(45.8,22.5,27),(53,22.1,27),(61,22.3,28),(69.2,21,28),(79.5,21.2,28),(89,40.5,48),(91.1,59.8,63),(91,71.6,74),(93,84,86),(93.7,94.2,97)],
'06':[(8,64,80),(9.5,52,55),(14.5,31.5,41),(22,24.5,33),(32,27.5,32),(42,23.5,31),(52.5,26.5,32),(62.2,26.2,32),(71.5,29.5,34),(79.7,25.8,33),(86.3,37.3,44),(94.4,36.4,43),(88.9,60,65),(93.3,76.5,81),(92.5,90,95)]}
notes={
'03':['左下站立男人','左上长椅读书女人','远处三位游人','圆盘和三角晷针的日晷','板上的无字月历格，单格淡红标记','流动清水的喷泉','桌上的食物篮','红色汽车','低矮单层小屋','穿工装修剪绿篱的园丁','右边打开的钱盒，露出纸币','右下并坐交谈的两位朋友'],
'04':['金奖杯','大圆面包','高脚小碟中的小马卡龙','冒热气铜咖啡壶','冰桶','包装中的新白杯','后方搁架上开心果碗','小台钟','金桔','小飞机模型','挥手招财猫','青柠','棋盘右侧白色棋子（棋≈起，仅取起）','竖拇指摆件'],
'05':['纸鹤','挂着的一件白衬衫','盖盒','短稻穗','罐子里的梨','挂在墙上的钟','空白木门牌','全家福','丝带礼盒','并排的两只泰迪熊','右侧迷你画架和空白画布','砧板生姜','两只脚印','浅空碗','无高把手浅藤篮里的鸡蛋'],
'06':['太湖石','拿铁','郁金香花束','风筝与线轴','切开西瓜','打开的蓝色保温箱','展开报纸','收音机','红喇叭','青花瓷花坛','空木椅（凳≈等）','小石狮','茶炉上的开水铜壶','已停住的木轮手推车','浅碗中的柑橘']}
revs={'03':'v3','04':'v3','05':'v4','06':'v3'}
for k,src in sources.items():
 out=B/k/revs[k];out.mkdir(exist_ok=True)
 im=Image.open(A/src).convert('RGB').resize((2560,1440),Image.Resampling.LANCZOS)
 if k=='03':
  # A no-text calendar, not a blank generic sign: small factual semantic retouch.
  d=ImageDraw.Draw(im);x0,y0,x1,y1=[int(n*2.5) for n in (369,150,417,182)]
  d.rectangle((x0,y0,x1,y1),fill='#e2d8be')
  cw=(x1-x0)/7;ch=(y1-y0)/5
  for row in range(5):
   for col in range(7):
    fill='#bb6b59' if (row,col)==(2,3) else '#b7af98'
    px=x0+col*cw;py=y0+row*ch
    d.rectangle((px+2,py+2,px+cw-2,py+ch-2),fill=fill)
  # Local photoreal cash-detail edit generated from this exact source crop; not vector symbols.
  cash=Image.open(A/'77d6b199e9bdae023f9af728c45574c3d7b1f08a07d2f8adb8873de28d78e053.jpg').convert('RGB').resize((270,202),Image.Resampling.LANCZOS)
  mask=Image.new('L',cash.size,0);md=ImageDraw.Draw(mask);md.rectangle((9,9,260,192),fill=255);mask=mask.filter(ImageFilter.GaussianBlur(6))
  im.paste(cash,(2210,770),mask)
 # Small final same-scene retouches. Source and target rectangles are retained for audit.
 def feather_paste(p,xy,r=6):
  m=Image.new('L',p.size,0);dd=ImageDraw.Draw(m);dd.rectangle((r,r,p.width-r-1,p.height-r-1),fill=255);m=m.filter(ImageFilter.GaussianBlur(r/2));im.paste(p,xy,m)
 def rr(t):return tuple(round(v*2.5) for v in t)
 def clone_floor(bounds,source_x,poly=None):
  global im
  q=rr(bounds);sx=round(source_x*2.5);w=q[2]-q[0];h=q[3]-q[1]
  p=orig.crop((sx,q[1],sx+w,q[3]));mask=Image.new('L',(w,h),0);md=ImageDraw.Draw(mask)
  if poly:md.polygon([(round(x*2.5)-q[0],round(y*2.5)-q[1]) for x,y in poly],fill=255)
  else:md.rectangle((4,4,w-5,h-5),fill=255)
  src=cv2.cvtColor(np.asarray(p),cv2.COLOR_RGB2BGR);dst=cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
  dst=cv2.seamlessClone(src,dst,np.asarray(mask),(q[0]+w//2,q[1]+h//2),cv2.NORMAL_CLONE)
  im=Image.fromarray(cv2.cvtColor(dst,cv2.COLOR_BGR2RGB))
 if k=='05':
  orig=im.copy()
  # Remove misplaced bowl plus the partially obscured right footprint; reconstruct floor.
  clone_floor((925,378,1023,451),775)
  # Restore the second shoeprint by mirroring the intact left shoeprint at same scale.
  p=orig.crop(rr((887,411,918,444))).transpose(Image.Transpose.FLIP_LEFT_RIGHT);feather_paste(p,rr((930,418))[:2],5)
  # Actual empty bowl moved beneath footprints; keep the natural ceramic rim and contact shadow.
  p=orig.crop(rr((944,384,1017,434))).resize((round(68*2.5),round(20*2.5)),Image.Resampling.LANCZOS);feather_paste(p,rr((918,484))[:2],4)
 if k=='06':
  orig=im.copy()
  # Clean floor patches exclude chair/lion and cart; no rectangular source objects are copied.
  for r in [(881,282,934,374),(879,336,981,383)]:
   clone_floor(r,700)
  dd=ImageDraw.Draw(im);dd.line([rr((915,278))[:2],rr((909,304))[:2]],fill='#57412b',width=10)
  # Alpha-matted kettle excludes the chair leg and all surrounding floor.
  sr=(887,312,933,369);p=orig.crop(rr(sr));m=Image.new('L',p.size,0);md=ImageDraw.Draw(m)
  poly=[(905,313),(914,313),(920,319),(924,329),(930,332),(929,342),(924,345),(925,355),(921,365),(898,364),(891,357),(891,342),(890,329),(896,322),(900,319)]
  md.polygon([(round((x-sr[0])*2.5),round((y-sr[1])*2.5)) for x,y in poly],fill=255);m=m.filter(ImageFilter.GaussianBlur(1))
  size=(round(40*2.5),round(39*2.5));p=p.resize(size,Image.Resampling.LANCZOS);m=m.resize(size,Image.Resampling.LANCZOS)
  # Subtle contact shadow and steam, both in physical kettle footprint.
  sh=Image.new('RGBA',im.size);sd=ImageDraw.Draw(sh);sd.ellipse(rr((895,393,932,402)),fill=(25,24,20,75));sh=sh.filter(ImageFilter.GaussianBlur(5));im=Image.alpha_composite(im.convert('RGBA'),sh).convert('RGB')
  im.paste(p,rr((891,358))[:2],m)
  steam=Image.new('RGBA',im.size);sd=ImageDraw.Draw(steam);sd.line([rr((910,359))[:2],rr((907,354))[:2],rr((911,351))[:2],rr((909,347))[:2]],fill=(244,242,231,140),width=5);steam=steam.filter(ImageFilter.GaussianBlur(3));im=Image.alpha_composite(im.convert('RGBA'),steam).convert('RGB')
  # Orange mask avoids the nearby cart wheel; source wheel is never erased or duplicated.
  sr=(907,482,985,554);q=rr(sr);mask=Image.new('L',(q[2]-q[0],q[3]-q[1]),0);md=ImageDraw.Draw(mask)
  poly=[(945,488),(955,493),(962,505),(973,508),(981,518),(980,540),(970,551),(929,552),(913,540),(908,518),(918,506),(933,504),(934,494)]
  md.polygon([(round((x-sr[0])*2.5),round((y-sr[1])*2.5)) for x,y in poly],fill=255);mask=mask.filter(ImageFilter.GaussianBlur(2))
  # Removal mask deliberately includes entire old rim and its antialiasing, but excludes cart wheel above.
  clone_floor((897,477,1003,566),750,[(924,483),(961,483),(965,496),(987,503),(995,521),(991,558),(907,560),(900,540),(902,508),(924,499)])
  obj=orig.crop(q).resize((round(78*2.5),round(61*2.5)),Image.Resampling.LANCZOS);mask=mask.resize(obj.size,Image.Resampling.LANCZOS);im.paste(obj,rr((907,513))[:2],mask)
 im.save(out/'background.jpg',quality=96)
 old='v3' if k=='05' else 'v2';data=json.load(open(B/'work'/'items'/f'{k}_{old}.json'))
 for i,(it,(cx,top,ay)) in enumerate(zip(data['items'],P[k])):
  it.update(cxPct=cx,topPct=top,ayPct=ay,note=notes[k][i],cardScale=.74)
  it.pop('cardDxPx',None);it.pop('extraRaisePx',None)
  if k=='03' and it['word']=='money': it['cardDxPx']=67
  if k=='04':it['cardScale']=.65
  if k=='05':
   it['cardScale']=.7 if i<11 else .58 if i==12 else .5 if i==14 else .62
  if k=='06':it['cardScale']=.58 if i==14 else .58 if i==13 else .62 if i==12 else .67 if i>=10 else .74
 # no card moves are used to conceal wrong physical routes
 data['revision']=revs[k];json.dump(data,open(out/'items.json','w'),ensure_ascii=False,indent=2)
 review,laid=comp.compose_one(out/'background.jpg',data['items'])
 review.save(out/'review.jpg',quality=94)
 # Three separate routes; no bogus end-to-start line.
 rt=review.copy();d=ImageDraw.Draw(rt,'RGBA')
 for field,col,width in [('top',(249,180,40,230),5),('anchor',(36,116,230,210),5),('label',(14,122,95,230),4)]:
  pts=[]
  for n,it in enumerate(laid):
   pts.append((it['cxPct']/100*2560,it['topPct']/100*1440) if field=='top' else (it['cxPct']/100*2560,it['ayPct']/100*1440) if field=='anchor' else (it['lx'],it['ly']))
  d.line(pts,fill=col,width=width)
 rt.save(out/'route_review.jpg',quality=94)
 doc={'version':'palace-batch1-overlay','topic':k,'revision':revs[k],'canvas':{'width':2560,'height':1440},'note':'仅预览，未部署。objectAnchor与labelDot分开。','labelDotStyle':{'diameterPx':15,'outlinePx':2.5,'gapFromCardBottomToRingTopPx':6,'centerOffsetBelowCardPx':16},'spots':[]}
 for it in laid:
  doc['spots'].append({'wordId':it['wordId'],'word':it['word'],'ipa':it['ipa'],'zh':it['zh'],'objectAnchor':{'xPct':it['cxPct'],'yPct':it['ayPct'],'xPx':round(it['cxPct']*25.6),'yPx':round(it['ayPct']*14.4),'note':it['note']},'objectTop':{'xPct':it['cxPct'],'yPct':it['topPct']},'labelDot':{'xPct':round(it['lx']/25.6,3),'yPct':round(it['ly']/14.4,3),'xPx':round(it['lx']),'yPx':round(it['ly']),'role':'underCardLabel_notObjectHotspot'},'card':{'cardPos':'above','cardScale':it['scale'],'boxPx':list(it['box'])},'propNote':it['note']})
 json.dump(doc,open(out/'spots.json','w'),ensure_ascii=False,indent=2)
 print(k,comp.issues_for(laid))
 review.resize((1536,864),Image.Resampling.LANCZOS).save(B/'work'/'delivery-plan'/f'{k}_review.jpg',quality=94)
