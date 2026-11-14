#!/usr/bin/env python3
"""Build compact topic-specific substitution lessons and offline voice clips.

Each lesson has one reusable grammatical frame and three *grammatically valid*
substitutions. Generated variants are explicitly highlighted by the UI.
Audio is regenerated only when missing; source content is curated below.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import tempfile
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from topic_scenes import TOPIC_SCENES

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "assets/topic_learning.js"
AUDIO = ROOT / "assets/audio/topic_learning"

# name, grammar explanation, why question/answer works, EN Q/A, ZH Q/A, choices
ROWS = [
 ("代词 · 疑问词","现在进行时：is + coming","Is 引出一般疑问句；Yes 后用 is 回答正在发生的安排。","Is {x} coming with us?","Yes, {x} is on the way.","{x}会和我们一起来吗？","会，{x}已经在路上了。",[("he","他"),("she","她"),("your friend","你的朋友")]),
 ("核心动词","情态动词：Can + 动词原形","Can 提出礼貌请求；回答用 Sure + 行动。","Can you {x} it for me?","Sure, I'll {x} it now.","你能帮我{x}它吗？","当然，我现在就{x}它。",[("get","拿来"),("make","制作"),("check","检查")]),
 ("日常名词","数量：enough + 不可数名词","Do we have enough... 用于确认资源是否充足。","Do we have enough {x} for today?","Yes, we've got enough {x}.","今天的{x}够用吗？","够，我们有足够的{x}。",[("water","水"),("food","食物"),("time","时间")]),
 ("形容词 · 日常用语","现在时：Is it + 形容词","用 Is it 询问当前情况；用 It's 简短回答。","Is it {x} outside today?","Yes, it's quite {x} today.","今天外面{x}吗？","是的，今天挺{x}的。",[("hot","热"),("cold","冷"),("warm","暖和")]),
 ("功能词 · 的、和、去","介词：at / in / on","时间、地点介词要连同搭配一起记忆，不能只替换单个介词。","Shall we meet {x}?","Yes, let's meet {x}.","我们{x}见面好吗？","好，我们{x}见。",[("at school","在学校"),("in the park","在公园里"),("on Monday","周一")]),
 ("核心动词 · 拿、给、看","将来意愿：will + 动词原形","What will you do... 问下一步；I'll 用动作回答。","What will you do before deciding?","I'll {x} first.","你决定之前准备做什么？","我会先{x}。",[("think","想一想"),("listen","听一听"),("wait","等一等")]),
 ("日常名词 · 家和身体","一般过去时：did + 动词原形","Where did you leave...? 问过去的位置；回答用 left。","Where did you leave the {x}?","I left the {x} on the table.","你把{x}放哪里了？","我把{x}放桌上了。",[("book","书"),("bag","包"),("key","钥匙")]),
 ("形容词 · 新老快慢","过去时：Was it + 形容词","Was 询问过去状态；回答用 was，注意和 is 区分。","Was the task {x}?","It was {x}, but I finished it.","这项任务{x}吗？","确实{x}，但我完成了。",[("easy","简单"),("hard","困难"),("long","耗时长")]),
 ("疑问 · 连接词","间接问句：how / why / when","在 Can you explain 后，疑问词引出从句，语序保持陈述语序。","Can you explain {x} it happened?","Yes, I'll explain {x} it happened.","你能解释它是{x}发生的吗？","能，我来解释它是{x}发生的。",[("how","如何"),("why","为什么"),("when","何时")]),
 ("动作动词 · 跑、走、读、写","现在进行时：are + -ing","Are you ...? 询问现在或近期安排；回答用 am + -ing。","Are you {x} to school today?","Yes, I'm {x} to school today.","你今天{x}去学校吗？","是的，今天我{x}去学校。",[("walking","步行"),("running","跑步"),("driving","开车")]),
 ("家庭 · 食物名词","将来安排：Is ... coming","用现在进行时询问已安排的来访。","Is your {x} coming to dinner?","Yes, my {x} will join us.","你的{x}要来吃晚饭吗？","要，我的{x}会一起来。",[("mother","妈妈"),("father","爸爸"),("sister","姐妹")]),
 ("感受 · 天气形容词","状态：Are you feeling...","Feeling 描述暂时的感受，回答可补充原因。","Are you feeling {x} today?","Yes, I'm a little {x} today.","你今天感觉{x}吗？","是的，今天我有点{x}。",[("tired","累"),("hungry","饿"),("busy","忙")]),
 ("人称 · 数量词","宾格代词：him / her / them","动词 send 后用宾格，不能用 he / she / they。","Did you send {x} the invitation?","Yes, I sent {x} the details.","你把邀请发给{x}了吗？","发了，我把详情发给{x}了。",[("him","他"),("her","她"),("them","他们")]),
 ("动作动词 · 玩、学、问","现在进行时：are + -ing","现在进行时也可以表示近期已经计划的活动。","Are you {x} after class?","Yes, I'm {x} with friends.","下课后你准备{x}吗？","是的，我准备和朋友一起{x}。",[("swimming","游泳"),("dancing","跳舞"),("playing","玩耍")]),
 ("身体 · 地点名词","健康问答：Does + 名词 + hurt","Does 后 hurt 用原形；回答用 It hurts。","Does your {x} hurt?","Yes, my {x} hurts a little.","你的{x}疼吗？","有一点，我的{x}有点疼。",[("foot","脚"),("leg","腿"),("arm","手臂")]),
 ("数字 · 时间","数值确认：Is ... + 数量","雅思听力要重点捕捉数字，留意相似发音。","Is the ticket {x} pounds?","Yes, it costs {x} pounds.","票价是{x}英镑吗？","对，票价是{x}英镑。",[("ten","十"),("eleven","十一"),("twelve","十二")]),
 ("方位 · 方向词","位置介词：near / behind / outside","Is ...? 问位置，回答用 is + 地点。","Is the station {x} the hotel?","Yes, it's {x} the hotel.","车站在酒店{x}吗？","是的，就在酒店{x}。",[("near","附近"),("behind","后面"),("outside","外面")]),
 ("核心动词 · 买、卖、付钱","建议：Should we + 动词原形","Should we 用于提出建议，动词保持原形。","Should we {x} the old bicycle?","Yes, let's {x} it this weekend.","我们要不要{x}这辆旧自行车？","好啊，这周末就{x}它。",[("sell","卖掉"),("move","搬走"),("carry","搬运")]),
 ("自然 · 世界名词","过去时：Did you see...?","Did 后 see 不变形，回答可用 saw。","Did you see the {x} yesterday?","Yes, I saw the {x} from my window.","你昨天看到{x}了吗？","看到了，我从窗户看见{x}。",[("moon","月亮"),("sun","太阳"),("rain","雨")]),
 ("日常用语 · 谢谢、再见","礼貌用语：say + 表达","同一个请求可以替换不同的礼貌表达。","Could you say {x} to the guests?","Of course, I'll say {x}.","你能跟客人说{x}吗？","当然，我会说{x}。",[("hello","你好"),("goodbye","再见"),("thanks","谢谢")]),
 ("雅思 · 教育话题","现在进行时：are studying","雅思口语 Part 1 常问学习专业、学科和近期安排。","Are you studying {x} this semester?","Yes, I'm taking {x} this semester.","你这学期正在学{x}吗？","对，我这学期选了{x}。",[("history","历史"),("science","科学"),("economics","经济学")]),
 ("雅思 · 工作话题","现在进行时：are applying","用 are applying for 说明正在申请某种职位。","Are you applying for a {x} role?","Yes, I'm applying for a {x} role.","你正在申请{x}岗位吗？","是，我正在申请{x}岗位。",[("manager","经理"),("customer service","客服"),("sales","销售")]),
 ("雅思 · 学习动词","建议与表达：Could you + 动词","考试中可以用不同动词让回答更明确。","Could you {x} your answer?","Sure, I'll {x} it now.","你能{x}你的答案吗？","当然，我现在就{x}。",[("explain","解释"),("improve","改进"),("prepare","准备")]),
 ("雅思 · 学校生活","名词搭配：a + 单数名词","课程和学习用品是听力对话的高频情境。","Do we need a {x} for class?","Yes, please bring a {x} tomorrow.","上课需要一件{x}吗？","需要，明天请带一件{x}。",[("textbook","课本"),("notebook","笔记本"),("pencil","铅笔")]),
 ("雅思 · 健康话题","现在进行时：are doing","Are you doing ...? 问目前采用的运动习惯。","Are you doing {x} this week?","Yes, I'm doing {x} to stay healthy.","你这周在做{x}吗？","是，我做{x}来保持健康。",[("exercise","锻炼"),("yoga","瑜伽"),("strength training","力量训练")]),
 ("雅思 · 身体与就医","症状描述：Is ... the main symptom?","问诊时先确认主要症状，再问持续时间。","Is {x} the main symptom?","Yes, {x} is what worries me most.","主要症状是{x}吗？","是的，最让我担心的是{x}。",[("a fever","发烧"),("a cough","咳嗽"),("pain","疼痛")]),
 ("雅思 · 旅行话题","将来安排：Are you + -ing","现在进行时用于已经安排好的未来行程。","Are you {x} abroad this summer?","Yes, I'm {x} abroad in July.","你今年夏天要去国外{x}吗？","是，我七月会去国外{x}。",[("travelling","旅行"),("flying","乘飞机"),("studying","学习")]),
 ("雅思 · 出行与住宿","交通方式：taking the ...","taking the + 交通工具用来描述出行安排。","Are you taking the {x} to the hotel?","Yes, I'm taking the {x} this evening.","你准备坐{x}去酒店吗？","是的，我今晚坐{x}去。",[("taxi","出租车"),("bus","公交车"),("train","火车")]),
 ("雅思 · 科技话题","工具用途：Are you using...?","雅思口语可以通过解释工具用途扩展回答。","Are you using {x} for this project?","Yes, I'm using {x} to organise the work.","你在这个项目里用{x}吗？","对，我用{x}来整理工作。",[("a website","网站"),("an app","应用"),("a computer","电脑")]),
 ("雅思 · 上网动词","现在进行时：are + -ing","在技术支持场景要区分上传、下载和分享。","Are you {x} the file now?","Yes, I'm {x} the file right now.","你现在正在{x}文件吗？","是的，我现在正在{x}文件。",[("downloading","下载"),("uploading","上传"),("sharing","分享")]),
 ("雅思 · 环境话题","表达观点：worried about + 名词","雅思 Part 3 可从问题、原因和解决方案扩展观点。","Are you worried about {x}?","Yes, {x} affects our community.","你担心{x}的问题吗？","担心，{x}会影响我们的社区。",[("pollution","污染"),("climate change","气候变化"),("waste","废弃物")]),
 ("雅思 · 问题与解决","建议：Should we + 动词原形","环境类回答先提出具体措施，再解释好处。","Should we {x} this material?","Yes, let's {x} it instead of wasting it.","我们应该{x}这种材料吗？","应该，我们{x}它，别浪费。",[("reuse","重复使用"),("recycle","回收"),("save","保存")]),
 ("在线学习 · 课程与作业","现在进行时：are + -ing","用 -ing 问近期学习任务进度。","Are you {x} the assignment today?","Yes, I'm {x} it before the deadline.","你今天正在{x}作业吗？","是的，我会在截止日期前{x}它。",[("submitting","提交"),("reviewing","检查"),("finishing","完成")]),
 ("在线学习 · 课堂工具","工具：using the ...","描述当前网课使用的设备和交流方式。","Are you using the {x} for class?","Yes, I'm using the {x} right now.","你上课正在用{x}吗？","是，我现在正在用{x}。",[("microphone","麦克风"),("headset","耳机"),("chat","聊天框")]),
 ("在线学习 · 学习动作","现在进行时：are + -ing","用于说正在参与的课堂活动。","Are you {x} in the workshop?","Yes, I'm {x} in today's session.","你正在研讨会中{x}吗？","是的，我在今天的活动中{x}。",[("participating","参与"),("presenting","展示"),("speaking","发言")]),
 ("在线学习 · 时间与进度","过去进行时：was + -ing","过去某个时间正在发生的事：was reviewing 等。","What were you doing when class started?","I was {x}.","课程开始的时候，你正在做什么？","当时我正在{x}。",[("reviewing my notes","复习笔记"),("checking the calendar","查看日历"),("updating my schedule","更新计划")]),
 ("在线学习 · 提问与理解","礼貌请求：Could you...?","不懂时先明确要求解释、概括还是澄清。","Could you {x} the main idea?","Of course, I'll {x} it briefly.","你能{x}主要意思吗？","当然，我简要{x}一下。",[("explain","解释"),("summarise","概括"),("clarify","澄清")]),
 ("在线学习 · 小组讨论","目前安排：are meeting","询问小组成员目前是否准备开会。","Are you meeting your {x} now?","Yes, I'm meeting my {x} online.","你现在在跟{x}开会吗？","是的，我正在网上跟{x}开会。",[("team","团队"),("partner","搭档"),("leader","组长")]),
 ("在线学习 · 网络与设备","完成时：Have you checked...?","故障排查中询问对方是否已经做过某项检查。","Have you checked the {x}?","Yes, I've checked the {x} twice.","你检查过{x}了吗？","检查过，我已经查了两遍{x}。",[("connection","连接"),("signal","信号"),("battery","电池")]),
 ("在线学习 · 写作与邮件","现在进行时：are working on","描述目前正在写的不同类型材料。","Are you working on the {x}?","Yes, I'm working on the {x} tonight.","你正在写{x}吗？","是的，我今晚在写{x}。",[("essay","论文"),("draft","草稿"),("paragraph","段落")]),
 ("家庭人物与个人信息","来访安排：Is ... visiting","在雅思口语中可以扩展家人和邻里的日常关系。","Is your {x} visiting this weekend?","Yes, my {x} is staying for dinner.","你的{x}这周末要来吗？","是的，我的{x}会留下吃饭。",[("relative","亲戚"),("neighbour","邻居"),("guest","客人")]),
 ("家庭生活与日常习惯","现在进行时：are cleaning","结合家务场景练可替换名词。","Are you cleaning the {x} today?","Yes, I'm cleaning the {x} this afternoon.","你今天正在打扫{x}吗？","是的，我今天下午打扫{x}。",[("kitchen","厨房"),("balcony","阳台"),("window","窗户")]),
 ("食物饮食与购物","礼貌点餐：Would you like...?","服务场景里要区分一份饭、点心和饮料。","Would you like a {x}?","Yes, a {x} would be lovely.","你要来一份{x}吗？","好呀，来一份{x}正合适。",[("snack","点心"),("meal","正餐"),("sandwich","三明治")]),
 ("城市交通与问路","过去进行时：was + -ing","过去某一时间正在做什么，常用于解释迟到原因。","What were you doing when the bus arrived?","I was {x}.","公交车到的时候你正在做什么？","我当时正在{x}。",[("waiting at the stop","在车站等"),("checking the route","查看路线"),("calling a taxi","叫出租车")]),
 ("旅行住宿及雅思听力预约","酒店预订：Do you have...?","雅思听力常出现预订信息核对，注意冠词 a。","Do you have a {x} for tonight?","Yes, I've got a {x} for tonight.","你今晚有{x}吗？","有，我今晚预订了{x}。",[("reservation","预订"),("booking","订单"),("room","房间")]),
 ("工作求职和金钱","申请：applying for a...","不同职位名词可放入相同求职句型。","Are you applying for a {x}?","Yes, I sent an application for a {x}.","你正在申请{x}吗？","对，我已经投了{x}的申请。",[("position","职位"),("vacancy","空缺岗位"),("training course","培训课程")]),
 ("学校课程与学术基础","学习安排：attending the...","雅思校园类听力常出现课程、讲座、辅导。","Are you attending the {x}?","Yes, I'm attending the {x} on Friday.","你要参加{x}吗？","对，我周五要参加{x}。",[("seminar","研讨会"),("tutorial","辅导课"),("lecture","讲座")]),
 ("健康医疗运动","医生问诊：Do you have...?","用 a/an + 症状询问健康状况。","Do you have {x}?","Yes, I've had {x} since yesterday.","你有{x}吗？","有，从昨天开始我就{x}。",[("a headache","头痛"),("a fever","发烧"),("an injury","受伤")]),
 ("自然环境与天气","现在完成时：Has ... affected...?","描述自然灾害已造成的影响，用 has + 过去分词。","Has the {x} affected the town?","Yes, the {x} has damaged several roads.","{x}影响了镇子吗？","影响了，{x}损坏了几条道路。",[("storm","暴风雨"),("flood","洪水"),("drought","干旱")]),
 ("科技沟通与媒体","网络隐私：sharing ... online","描述正在传播的内容，也要关注隐私。","Are you sharing the {x} online?","No, I'm keeping the {x} private.","你正在网上分享{x}吗？","没有，我不公开{x}。",[("recording","录音"),("video","视频"),("message","消息")]),
 ("爱好休闲与文化","偏好表达：prefer + -ing","雅思口语 Part 1 常用 prefer 描述兴趣。","Do you prefer {x} at weekends?","Yes, I enjoy {x} with friends.","周末你更喜欢{x}吗？","是的，我喜欢和朋友{x}。",[("cycling","骑车"),("swimming","游泳"),("running","跑步")]),
 ("情绪性格观点与日常形容词","情绪：feeling + 形容词","用具体原因延伸雅思口语回答，不止说 yes。","Are you feeling {x} about the exam?","A little {x}, but I'm well prepared.","你对考试感到{x}吗？","有点{x}，不过我准备充分。",[("nervous","紧张"),("anxious","焦虑"),("confident","自信")]),
 ("雅思口语常见行动动词","将来进行时：will be + -ing","描述将来某个时间正在进行的安排，而非现在正在做。","What will you be doing this time tomorrow?","I'll be {x}.","明天这个时候你正在做什么？","那时我会正在{x}。",[("arranging a meeting","安排会议"),("collecting feedback","收集反馈"),("preparing a presentation","准备演讲")]),
 ("句子衔接比较与原因结果","对比：however / whereas / while","雅思写作使用连接表达时须关注句子位置和标点。","Which word shows a contrast: {x}?","The word {x} can show a contrast.","哪个词可以表达对比：{x}？","{x}可以用于表达对比。",[("however","然而"),("whereas","而"),("while","而")]),
 ("听力数字时间方位和单位","安排：free on + 日期","听力里要重点听清日期与时间的变化。","Are you free on {x}?","Yes, I'm available on {x}.","你{x}有空吗？","有，我{x}有空。",[("Monday","周一"),("Friday","周五"),("Saturday","周六")]),
 ("雅思听读题型常用词","题型确认：Is it a...?","读题前先确认单选、多选、判断或简答。","Is it a {x} question?","Yes, it's a {x} question.","这是一道{x}题吗？","是的，是一道{x}题。",[("multiple-choice","选择"),("true-or-false","判断"),("short-answer","简答")]),
 ("社会教育与社区观点","雅思 Part 3：Should + 动词","用公共政策相关话题提出可解释的观点。","Should the government invest more in {x}?","Yes, investing in {x} could benefit everyone.","政府应该增加对{x}的投资吗？","应该，投资{x}能让大家受益。",[("education","教育"),("healthcare","医疗"),("public transport","公共交通")]),
 ("雅思写作观点与论证","观点论证：One ... is ...","写作 Task 2 先点明方面、后果或原因，再用 because 展开理由。","What is one {x} of this issue?","One {x} is the high cost.","这个问题的一个{x}是什么？","一个{x}是成本太高。",[("aspect","方面"),("consequence","后果"),("cause","原因")]),
 ("雅思图表趋势与数据","描述趋势：There was a + 形容词 + rise","Task 1 用“形容词 + 名词”说明变化幅度，比只说 go up 更准确。","What kind of change does the graph show?","There was a {x} rise in sales.","图表显示了什么样的变化？","销量出现了{x}上升。",[("steady","平稳的"),("sharp","急剧的"),("gradual","逐渐的")]),
]


def make_data():
    assert len(ROWS) == 59, len(ROWS)
    data, tasks = [], []
    for ti, (title, grammar, explain, q, a, qz, az, choices) in enumerate(ROWS):
        assert "{x}" in q + a and "{x}" in qz + az, title
        assert len(choices) == 3 and len(set(x for x, _ in choices)) == 3, title
        cases = []
        for vi, (en, zh) in enumerate(choices):
            question = q.replace("{x}", en)
            answer = a.replace("{x}", en)
            qzh = qz.replace("{x}", zh)
            azh = az.replace("{x}", zh)
            qid, aid = f"tpl_{ti:02d}_{vi}_q", f"tpl_{ti:02d}_{vi}_a"
            cases.append({"term":en,"zh":zh,"q":[question,qzh,qid],"a":[answer,azh,aid]})
            tasks.extend([(qid,question),(aid,answer)])
        entry={"title":title,"grammar":grammar,"explain":explain,
               "qTemplate":q,"aTemplate":a,"choices":cases}
        if title in TOPIC_SCENES:
            tag, turns = TOPIC_SCENES[title]
            assert len(turns) == 6, title
            lines=[]
            for li,(en,zh) in enumerate(turns,1):
                sid=f"tsc_{ti:02d}_{li}"
                lines.append(["A" if li % 2 else "B",en,zh,sid])
                tasks.append((sid,en))
            entry["scene"]={"tag":tag,"lines":lines}
        data.append(entry)
    assert len({aid for aid,_ in tasks}) == len(tasks)
    missing=set(TOPIC_SCENES)-{d["title"] for d in data}
    assert not missing, missing
    return data,tasks


def render(task):
    aid,sentence=task
    target=AUDIO/(aid+".m4a")
    if target.is_file() and target.stat().st_size>900:
        return
    with tempfile.TemporaryDirectory(prefix="topic_tts_") as td:
        raw=Path(td)/"voice.aiff"
        ready=Path(td)/"voice.m4a"
        scene_b = aid.startswith("tsc_") and int(aid.rsplit("_",1)[1]) % 2 == 0
        voice, rate = ("Daniel","155") if aid.startswith("tsc_") and not scene_b else ("Samantha","153" if scene_b else "158")
        subprocess.run(["say","-v",voice,"-r",rate,"-o",str(raw),sentence],check=True,
                       stderr=subprocess.PIPE)
        if scene_b:
            from rebuild_card_answers import soften_aiff
            pcm=Path(td)/"pcm.aiff"; clean=Path(td)/"clean.wav"
            subprocess.run(["afconvert","-f","AIFF","-d","BEI16",str(raw),str(pcm)],check=True,stderr=subprocess.PIPE)
            soften_aiff(pcm,clean)
            raw=clean
        subprocess.run(["afconvert","-f","m4af","-d","aac","-b","64000",str(raw),str(ready)],
                       check=True,stderr=subprocess.PIPE)
        if ready.stat().st_size<900: raise ValueError("Empty sound "+aid)
        ready.replace(target)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audio",action="store_true")
    parser.add_argument("--jobs",type=int,default=8)
    args=parser.parse_args()
    data,tasks=make_data()
    TARGET.write_text("window.TOPIC_LEARNING = "+json.dumps(data,ensure_ascii=False,separators=(",",":"))+";\n",encoding="utf-8")
    print("Generated",len(data),"topic lesson frames,",len(tasks),"audio IDs",flush=True)
    if args.audio:
        AUDIO.mkdir(parents=True,exist_ok=True)
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            for i,_ in enumerate(pool.map(render,tasks),1):
                if i%50==0 or i==len(tasks): print("Voice",i,"/",len(tasks),flush=True)
        assert all((AUDIO/(name+".m4a")).is_file() for name,_ in tasks)
        print("PASS: all substitution audio clips ready")

if __name__=="__main__":main()
