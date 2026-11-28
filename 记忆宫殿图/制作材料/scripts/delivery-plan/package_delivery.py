import json,math,sys,shutil
from pathlib import Path
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
B=Path('/workspace/ep/palace-next-batch');sys.path.insert(0,str(B/'work'));import compose_final_batch as comp
manifest=json.load(open(B/'manifest.json'));official=json.load(open('/workspace/ep/palace-all/topics.json'))
selected={'02':'v2','03':'v3','04':'v3','05':'v4','06':'v3'}
notes={
'02':['保留原 v2：本轮没有把新生成但缺物/多物的候选图冒充完成稿。','严格质量保留项：上沿物高差仍有约8–12个百分点的起伏；live→eat 有约8%画宽内收；know 的原框下点靠知了头部很近。未把02标为无保留合格。'],
'03':['已实质重建整座公园；女人在男人上方，钱盒移到右边并与园丁、朋友顺序下行；两位朋友再移至右下。','日晷改成圆盘/三角晷针；day 的泛空牌改成无文字月历格；园丁有工装和修剪动作；钱盒内景用原图局部参考重新生成写实纸钞和硬币堆，避免误认为普通文件盒。','钱盒框仅为避开园丁右臂向右偏67px，仍在钱盒上方，真实物体锚点没有跟着标签伪移。','剩余自然浅波：上沿time/day/food/car/house物体顶缘有约3–8%高度差；无大横折或回到草坪中央。'],
'04':['小马卡龙改高脚小碟；happy 高气球改为低搁架上的开心果，去掉高峰及占中间的大凳。','sorry 明确绑定棋盘右侧白棋子，卡片在该棋子上方，不把整个大棋盘假装移位。','happy 用中文名称片段“开心→开心果”，不是开心情绪的直译，也不是英文谐音。','剩余自然浅波：new→happy约6%上升；big→small仅约1%下探。'],
'05':['重建成宽阔明亮房间：上沿物品水平铺开，clock与门牌并列，礼盒不再先落到房间中央再回升。','短白衬衫下缘与纸鹤卡留出空隙；右侧画架、姜、脚印、空碗、蛋篮实质按高度下排。','蛋篮无高提把，no→but已向下；最后两件小静物做同场景局部缩放/地板修整，并非只移动空标签。','剩余小问题：空碗较浅、蛋篮与but卡偏小，需全尺寸放大看；右侧无大折返。钟面仍有微小自然表盘数字（不是词卡乱码）。'],
'06':['重建为湖边回廊石台，左上顺序清晰；增加了真实空座椅，未把缺失物用空标签顶替。','右侧由石狮→小开水壶/炉→小停住的手推车→柑橘继续下行；壶和车均实际缩小/重排，不是挪标签。','移除了双壶失败稿、旧壶阴影、旧柑橘碗沿残影；物体抠图带明确alpha形状，未把车轮复制到橘子上方。','剩余小问题：小壶和末两词卡较小；狮→壶约5.5%画宽内收、壶→车约4.4%回外沿，是右侧局部浅弧，不是旧稿15%大横折。柑橘为浅碗盛放，没有网兜。']}
status={'02':'retained_with_known_noncompliance','03':'deliverable_review','04':'deliverable_review','05':'deliverable_review','06':'deliverable_review'}
qa={}
for k,v in selected.items():
 out=B/k/v;doc=json.load(open(out/'spots.json'));sp=doc['spots'];words=official[int(k)-1]['words'];assert [x['word'] for x in sp]==[x[0] for x in words];assert [x['zh'] for x in sp]==[x[2] for x in words]
 q={'officialWordOrder':True,'officialChineseMeanings':True,'count':len(sp),'revision':v,'status':status[k],'notes':notes[k]}
 def crossing(pts):
  res=[]
  for i in range(len(pts)-1):
   for j in range(i+2,len(pts)-1):
    if comp.segs_intersect(pts[i],pts[i+1],pts[j],pts[j+1]):res.append([i+1,j+1])
  return res
 q['crossings']={}
 for field in ['objectAnchor','labelDot','objectTop']:
  if all(field in s for s in sp):q['crossings'][field]=crossing([(s[field]['xPct'],s[field]['yPct']) for s in sp])
 q['cardOverlaps']=[];q['cardBoundsErrors']=[]
 for i,s in enumerate(sp):
  a=s['card']['boxPx'];x,y=s['labelDot']['xPx'],s['labelDot']['yPx']
  if min(a)<0 or a[2]>2560 or a[3]>1440:q['cardBoundsErrors'].append(s['word'])
  assert abs(x-(a[0]+a[2])/2)<1 and abs(y-a[3]-16)<1
  for t in sp[i+1:]:
   b=t['card']['boxPx']
   if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]:q['cardOverlaps'].append([s['word'],t['word']])
 qa[k]=q
 if k=='02':continue
 # Keep the original semantic explanations but update actual drawn props and associations.
 old='v3' if k=='05' else 'v2';prev=(B/k/old/'mapping.md').read_text();bridges={}
 for line in prev.splitlines():
  if line.startswith('|'):
   p=[x.strip() for x in line.strip('|').split('|')]
   if len(p)>=7 and p[0].isdigit():bridges[p[1]]=p[-1]
 data=json.load(open(out/'items.json'));meta=manifest['topics'][k];word_meta={w['word']:w for w in meta['words']}
 if k=='04':
  word_meta['happy']['type']='中文名称片段联想（非完整直译/非英文谐音）';bridges['happy']='开心果的中文名称含“开心”，以可辨的开心果记“开心”；不是把开心情绪直接画出来，也不是英文发音谐音。'
 if k=='03':
  bridges.update(day='无文字月历格和单日标记提示“一天/日子”，不是普通空白告示牌。',house='低矮的单层小屋直义表达房子，不再依赖高屋顶形成路线峰。',time='圆形日晷盘与三角晷针提示时间。')
 if k=='06':
  word_meta['wait']['type']='情境联想（等候座椅，非椅字谐音）';bridges['wait']='空等候座椅提示等候；实物有靠背，不强说“椅”与“等”谐音。'
  bridges['talk']='坛 tán = 谈 tán，完全同音，仅取“谈”；实物为坛形青花插花容器，不是英语发音联想。'
  bridges['feel']='柑 gān ≈ 感 gǎn，声母韵母相同、声调不同，仅取“感”；当前画面是浅碗中柑橘，无网兜。'
  bridges['start']='取“开始”的“开”：开水壶和轻微蒸汽提示烧开；属于情境/关键词片段，不是整个“开始”的同音。'
 rows=[]
 for i,it in enumerate(data['items'],1):
  w=word_meta[it['word']];w['prop']=it['note'];rows.append(f"| {i} | {it['word']} | {it['ipa']} | {it['zh']} | {w['type']} | {it['note']} | {bridges.get(it['word'],'以中文意思作物品或情境提示，不使用英文谐音。')} |")
 hdr=f"# 主题{k} {meta['title']} / {v}\n\n官方目录词序与中文义逐项核对；美式音标沿用 american_ipa.json。\n只供图稿检查；未部署、未改Mac、代码、音频或01。\n\n"
 table='| 顺序 | 英文 | 美式IPA | 中文 | 联想类型 | 当前实际画面 | 桥梁与局限 |\n|---|---|---|---|---|---|---|\n'+'\n'.join(rows)
 (out/'mapping.md').write_text(hdr+table+'\n\n## 本轮实质调整及保留项\n'+'\n'.join('- '+n for n in notes[k])+'\n')
 scene={'03':'宽阔秋日社区公园，中央草坪留白','04':'晴朗海边咖啡露台，中央地板留白','05':'暖日光明亮居室，宽阔中央木地板留白','06':'中式湖边园林，弧形石台与宽阔中央石地留白'}[k]
 prompt=f'''主题{k} {meta['title']}：最终复现提示词 / {v}
说明：这是最终复现方案，不冒充每次API逐字历史。实际采用构图预布置→GenerateImage无词卡场景→少量同场景实物局部修整→脚本叠卡。原图与旧稿保留。无新增主题，无部署。

生成一张16:9、2560×1440的统一写实插画：{scene}。同一光源、材质、透视，物体与场景协调，不拼贴、不分格。先锁定以下官方目录及中文意思，再选实物。能直义就直义；否则使用中文同音/近音或已诚实标注的中文片段/情境联想，绝不使用英文发音谐音，不把局部对应说成整词完全同音。非人物主题不增加真人；主题03只有字义所需少量人物，不画一圈人。

空间先排物体本身而非只排空标签：顺时针倒U，从左下沿左侧上行，再上沿向右，再右侧下行；中心与底部中间宽敞留白。禁止路线交叉、明显横折、反复大上下峰。少量自然浅波允许。每件物品的顶缘先留出卡片和框下点空间，必要时调整支架/尺寸，不用移空标签掩盖错位。

按目录顺序的全部中文义→实物示例：
'''+table+'\n\n实际物体布局（画幅百分比，cx/顶缘/主体锚点；最终应以真实生成图重新量测）：\n'
 prompt+='\n'.join(f"{i+1}. {it['word']}: {it['cxPct']} / {it['topPct']} / {it['ayPct']} — {it['note']}" for i,it in enumerate(data['items']))
 prompt+='''\n\n生成阶段不要画单词、音标、中文词卡、红点、箭头、UI、水印。场景生成后逐物检查有无缺物、多物、残影。局部细节只使用本主题原图同位置裁片重绘后柔边融合；少量同图修整必须实际移动物体并清理旧位，不只挪词框。\n后期叠卡：三行英文、美式IPA、中文；白底圆角；对应物正上方靠近、不遮物。红点统一红心直径15px、白边2.5px，外环顶距词框底6px，圆心距框底16px。红点绝不能作为物体热点；objectAnchor记录真实物体主体，labelDot记录框下点，两者分开。字体随空间局部缩放，优先不重叠；最终全尺寸审查。\n当前实际修整与保留项：\n'''+ '\n'.join('- '+n for n in notes[k])+'\n'
 (out/'prompt_full.txt').write_text(prompt)
 (out/'quality.json').write_text(json.dumps(q,ensure_ascii=False,indent=2))
 meta.update(revision=v,revisionPath=f'{k}/{v}',status=status[k],latestQuality=q)
 # Relative full paths make selected outputs unambiguous.
 meta['currentFiles']={n:f'{k}/{v}/{n}' for n in ['review.jpg','route_review.jpg','background.jpg','spots.json','mapping.md','prompt_full.txt']}
manifest['currentBest']={k:f'{k}/{v}' for k,v in selected.items()};manifest['updated']=datetime.now().astimezone().isoformat();manifest['deliveryReviewTopics']=['03','04','05','06'];manifest['retainedWithKnownNoncompliance']=['02'];manifest['firstBatchHonestStatus']='03/v3、04/v3、05/v4、06/v3已经实质重排，可交付看图预览；02/v2按委托保留，但原有8–12%高度起伏、live→eat内收和know点贴头等尚未达严格标准，不声称02–06全体无保留终稿。新02候选有额外物/错误物，没有选用。其余具体小问题逐图见quality.json。未开始07，未部署，未改Mac/代码/音频/01。'
manifest['topics']['02']['status']=status['02'];manifest['topics']['02']['latestQuality']=qa['02']
if not (B/'manifest_before_delivery_revision.json').exists(): (B/'manifest_before_delivery_revision.json').write_text((B/'manifest.json').read_text())
(B/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));(B/'quality_delivery.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2))
# Preserve previous contact sheets.
for name in ['contact_sheet.jpg','route_contact_sheet.jpg']:
 dst=B/(name.replace('.jpg','_before_delivery_revision.jpg'))
 if not dst.exists():shutil.copy2(B/name,dst)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24)
for route,name in [(False,'contact_sheet.jpg'),(True,'route_contact_sheet.jpg')]:
 sheet=Image.new('RGB',(1920,3*580),'#252825');d=ImageDraw.Draw(sheet)
 for n,(k,v) in enumerate(selected.items()):
  x=(n%2)*960;y=(n//2)*580;im=Image.open(B/k/v/'review.jpg').convert('RGB')
  if route:
   dd=ImageDraw.Draw(im,'RGBA');sp=json.load(open(B/k/v/'spots.json'))['spots']
   for key,col in [('objectAnchor',(35,115,235,230)),('objectTop',(245,177,35,235)),('labelDot',(12,155,111,235))]:
    if all(key in s for s in sp):dd.line([(s[key]['xPct']*25.6,s[key]['yPct']*14.4) for s in sp],fill=col,width=5)
  im=im.resize((960,540),Image.Resampling.LANCZOS);sheet.paste(im,(x,y+40));d.text((x+12,y+7),f'{k}/{v}  '+('RETAINED - ISSUES' if k=='02' else 'REVIEW READY'),font=f,fill='white')
 sheet.save(B/name,quality=94)
(B/'delivery_report.md').write_text('# 02–06 首批收束报告\n\n'+manifest['firstBatchHonestStatus']+'\n\n'+ '\n\n'.join('## '+k+'/'+v+'\n'+'\n'.join('- '+n for n in notes[k]) for k,v in selected.items())+'\n\n路线诊断色：蓝=真实物体主体锚点，黄=物体顶缘，绿=框下点。不能仅凭零交叉宣称没有回折。02保留问题没有被隐藏。\n')
print(json.dumps(qa,ensure_ascii=False,indent=2))
