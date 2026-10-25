#!/usr/bin/env python3
"""Curated conversational and IELTS 5–6 sentence alternatives.
Every pattern has three natural, distinct real-world examples; voice files
must be regenerated whenever this source changes.
"""
import json
from pathlib import Path
SOURCE=Path(__file__).resolve().parents[1]/"assets/sentence_patterns.js"
ROWS="""sp00|my visa application|我的签证申请|the hotel reservation|酒店预订|my interview preparation|面试准备
sp01|checking the address|核对一下地址|speaking more slowly|说慢一点|explaining that again|再解释一遍
sp02|order takeaway|点外卖|book a doctor's appointment|预约医生|change my seat|换个座位
sp03|pay by card|刷卡付款|use the Wi-Fi|使用无线网络|leave my bag|把包放这里
sp04|the nearest bus stop|最近的公交站|a quiet place to study|安静学习的地方|the information desk|咨询台
sp05|which platform to use|该用哪个站台|when registration closes|报名何时截止|why the payment failed|付款为什么失败
sp06|submit my assignment|提交作业|reply to the customer|回复客户|catch the early train|赶上早班火车
sp07|reschedule my appointment|重新安排预约|get a refund|申请退款|attend the meeting online|线上参加会议
sp08|confirm the booking|确认预订|check the price|核对价格|compare the options|比较选项
sp09|your detailed explanation|你的详细解释|letting me know in advance|提前告知|your quick response|及时回复
sp10|the city centre|市中心|the train station|火车站|the nearest hospital|最近的医院
sp11|an ATM|自动取款机|the departure gate|登机口|the customer service desk|客服柜台
sp12|reach the airport|到机场|complete the online form|填完网上表格|prepare for the speaking test|准备口语考试
sp13|a return ticket|一张往返票|home delivery|送货上门服务|a monthly transport pass|月票
sp14|a vegetarian meal|素食餐|a room for tonight|今晚的客房|an earlier appointment|更早的预约时间
sp15|this instruction|这条说明|a refundable ticket|可退款车票|sustainable development|可持续发展
sp16|the postcode|邮政编码|the last question|最后一个问题|the meeting time|开会时间
sp17|this membership plan|这个会员计划|this course level|这个课程级别|this payment method|这种付款方式
sp18|the bus is running|公交是否运行|the information is accurate|信息是否准确|the deadline has changed|截止日期是否有变
sp19|a local restaurant|本地餐馆|an affordable hotel|价格实惠的酒店|a beginner-friendly course|适合初学者的课程
sp20|visit my grandparents|看望祖父母|volunteer at a local event|参加本地志愿活动|explore a nearby town|探索附近城镇
sp21|cook a simple meal|做简单的饭|go for a walk|去散步|review new vocabulary|复习新词汇
sp22|improve my pronunciation|改善发音|manage my time better|更好地管理时间|reduce my screen time|减少屏幕使用时间
sp23|live in a small town|住在小城镇|take the bus to work|坐公交上班|eat out every Friday|每周五外出就餐
sp24|call you back|给你回电话|finish the report|完成报告|join the discussion|加入讨论
sp25|stay home and rest|在家休息|take public transport|坐公共交通|study at the library|在图书馆学习
sp26|the rising cost of living|不断上涨的生活成本|a shortage of affordable housing|经济适用住房不足|poor communication|沟通不畅
sp27|the flexible schedule|灵活的时间安排|the supportive team|互相支持的团队|the chance to learn new skills|学习新技能的机会
sp28|the final exam|期末考试|a delayed flight|航班延误|my job interview|工作面试
sp29|stay physically active|保持身体活跃|respect different cultures|尊重不同文化|practice speaking regularly|规律练习口语
sp30|reading short stories|阅读短篇故事|hiking in nature|在自然中徒步|learning new recipes|学习新菜谱
sp31|public transport|公共交通|online banking|网上银行|studying at home|在家学习
sp32|learning English|学英语|playing badminton|打羽毛球|working part-time|兼职工作
sp33|exploring local parks|逛本地公园|keeping a personal journal|写个人日记|watching documentaries|看纪录片
sp34|peaceful and welcoming|宁静又热情|busy but convenient|繁忙但便利|modern and culturally diverse|现代且文化多元
sp35|the affordable food|实惠的食物|the excellent transport links|便利的交通网络|the strong sense of community|浓厚的社区归属感
sp36|I used to|我以前|I would like to|我希望|people in my family do|我的家人
sp37|my work schedule|我的工作日程|the travel budget|旅行预算|the level of difficulty|难度
sp38|last weekend|上周末|during the summer holiday|暑假期间|when I started university|刚上大学时
sp39|speaking confidently|自信地表达|managing stress|管理压力|organising my ideas|组织想法
sp40|an unforgettable journey|一段难忘的旅程|a teacher who inspired me|一位启发过我的老师|a skill I learned recently|一项最近学会的技能
sp41|it makes daily life easier|它让日常生活更轻松|it improves mental well-being|它有益心理健康|it creates more job opportunities|它创造更多工作机会
sp42|students can access online resources|学生能获取线上资源|families can spend quality time together|家人能够高质量地相处|cities can improve cycling routes|城市可以改善自行车道
sp43|education should be accessible|教育应当普及|public health deserves more attention|公共健康值得更多关注|green spaces benefit communities|绿地有益社区
sp44|it may increase living costs|它可能增加生活成本|not everyone has internet access|并非人人都有网络|it can reduce face-to-face interaction|它可能减少面对面交流
sp45|communication is much faster|交流速度快得多|people have more career options|人们有更多职业选择|environmental awareness has grown|环保意识提高了
sp46|greater flexibility at work|工作更灵活|access to better education|能获得更好的教育|lower transport costs|交通成本更低
sp47|the loss of personal privacy|个人隐私受到侵蚀|an increase in waste|垃圾增加|unequal access to technology|获取科技的机会不平等
sp48|healthier daily habits|更健康的日常习惯|a stronger local economy|更强的地方经济|better academic performance|更好的学业表现
sp49|the benefits outweigh the costs|利大于弊|a balanced approach is best|平衡的方法最好|long-term planning is essential|长期规划很重要
"""
groups={"雅思口语 Part 1：个人经历":"个人经历","雅思口语 Part 2/3：阐述观点":"观点表达"}
text=SOURCE.read_text(encoding="utf-8")
prefix,s=text.split("window.SENTENCE_PATTERNS = ",1)
data=json.loads(s.strip().removesuffix(";"))
mapped={}
for line in ROWS.strip().splitlines():
    fields=line.split("|")
    assert len(fields)==7, (fields[0],len(fields))
    key=fields[0];mapped[key]=[[fields[1],fields[2]],[fields[3],fields[4]],[fields[5],fields[6]]]
assert len(mapped)==50
seen=set()
for group in data["groups"]:
    group["name"]=groups.get(group["name"],group["name"])
    for pattern in group["patterns"]:
        key=pattern["id"];assert key in mapped
        pattern["choices"]=mapped[key]
        assert "{x}" in pattern["en"]
        for choice in pattern["choices"]:
            assert all(choice) and choice[0].lower() not in seen, (key,choice)
            seen.add(choice[0].lower())
data["version"]="20261025.2"
data["description"]="原创日常高频 + 雅思口语5–6级表达，50句型/150个真实高频替换句；所有音频与例句对应。"
SOURCE.write_text(prefix+"window.SENTENCE_PATTERNS = "+json.dumps(data,ensure_ascii=False,indent=2)+";\n",encoding="utf-8")
print("CURATED",len(mapped),"patterns and",len(seen),"distinct phrases")
