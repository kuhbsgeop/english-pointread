"""Short contextual exchanges for supplementary word cards.

The hand-authored sample bank intentionally mixes practical conversations
with common IELTS speaking / reading follow-up questions. The remaining
cards rotate their prompts by topic, grammatical role and word index;
unlike a dictionary definition, each has two speakable turns.
"""
import hashlib

from ielts45_minis_v2 import CUSTOM_V2


# Custom context for commonly used expressions (target word occurs in the English).
CUSTOM = {
    "parent": ("I spoke to a parent at the school meeting.", "我在家长会上和一位家长聊了聊。", "Did they have any questions about the new term?", "他们对新学期有什么疑问吗？"),
    "father": ("My father taught me to ride a bike.", "我父亲教我骑自行车。", "That's a lovely memory. How old were you?", "真是美好的回忆。你那时多大？"),
    "mother": ("I called my mother after the exam.", "考试后我给妈妈打了电话。", "Was she pleased with your results?", "她对你的成绩满意吗？"),
    "brother": ("Does your brother live nearby?", "你哥哥住得近吗？", "No, but we video-call every weekend.", "不近，不过我们每周末视频通话。"),
    "sister": ("My sister is learning to drive.", "我姐姐正在学开车。", "Really? Is she enjoying the lessons?", "真的吗？她喜欢这些课程吗？"),
    "neighbour": ("Our new neighbour brought us some cake.", "新邻居给我们送来了蛋糕。", "That's kind. Have you invited them over?", "真友好。你邀请他们来家里了吗？"),
    "guest": ("We have a guest staying tonight.", "今晚有位客人住在我们家。", "I'll prepare the spare room.", "那我来准备客房。"),
    "apartment": ("Is your apartment near the station?", "你的公寓离车站近吗？", "Yes, it's only a ten-minute walk.", "近，步行只要十分钟。"),
    "kitchen": ("The kitchen is too small for two people.", "厨房太小，两个人待不下。", "Maybe we could move the table.", "也许可以把桌子挪走。"),
    "rent": ("Has your rent gone up this year?", "今年房租涨了吗？", "A little, so I'm trying to save money.", "涨了一点，所以我在努力存钱。"),
    "landlord": ("Have you told the landlord about the broken window?", "窗户坏了，你告诉房东了吗？", "Yes, a repair person is coming tomorrow.", "告诉了，维修人员明天来。"),
    "receipt": ("Could I have a receipt, please?", "请给我一张收据好吗？", "Of course. Would you like it by email?", "当然。要发到邮箱吗？"),
    "discount": ("Is there a student discount on this ticket?", "这张票有学生折扣吗？", "Yes, please show your student card.", "有，请出示学生证。"),
    "menu": ("I can't find anything vegetarian on the menu.", "菜单上找不到素食。", "Let's ask the waiter for a recommendation.", "我们问问服务员有没有推荐吧。"),
    "ingredient": ("Does this soup contain any milk?", "这汤里有牛奶吗？", "Let me check the ingredient list for you.", "我帮你看看配料表。"),
    "portion": ("The portion looks quite large.", "这一份看起来很多。", "We could share it and order a salad.", "我们可以分着吃，再点份沙拉。"),
    "traffic": ("The traffic is terrible this morning.", "今天早上路上太堵了。", "We should take the train next time.", "下次我们该坐火车。"),
    "bus": ("Does this bus stop near the library?", "这辆公交车停在图书馆附近吗？", "Yes, get off at the next stop.", "是的，下一站下车。"),
    "platform": ("Which platform does the train leave from?", "火车从哪个站台出发？", "Platform four, but check the screen.", "四号站台，不过再看看屏幕。"),
    "delay": ("Our flight has a two-hour delay.", "我们的航班延误了两小时。", "That's disappointing. Can we get a meal voucher?", "真让人失望。我们能拿到餐券吗？"),
    "booking": ("I made a booking for two nights.", "我预订了两晚。", "Certainly. Could you confirm your surname?", "好的，请确认一下您的姓氏。"),
    "reservation": ("I'd like to change my reservation.", "我想修改预订。", "No problem. What date would suit you?", "没问题。哪天对您合适？"),
    "receptionist": ("The receptionist said our room was ready.", "前台说我们的房间准备好了。", "Great. Let's leave our bags there.", "太好了，我们把行李放那儿吧。"),
    "accommodation": ("Is accommodation included in the course fee?", "课程费用包含住宿吗？", "No, students arrange their own rooms.", "不包含，学生需要自己安排住宿。"),
    "refund": ("Can I get a refund if I cancel?", "如果取消能退款吗？", "Yes, as long as you cancel today.", "能，只要今天取消。"),
    "vacancy": ("Is there a vacancy for a part-time assistant?", "还有兼职助理的职位空缺吗？", "Yes, you can apply online.", "有，你可以在线申请。"),
    "interview": ("How did your job interview go?", "你的工作面试怎么样？", "Pretty well. They asked about my experience.", "还不错，他们问了我的经验。"),
    "salary": ("Is the salary enough to cover your rent?", "工资够付房租吗？", "Just about, but I also need to save.", "勉强够，但我还要存钱。"),
    "employer": ("Does your employer offer training?", "雇主提供培训吗？", "Yes, we have a short course each month.", "提供，我们每个月都有短期课程。"),
    "budget": ("We need a budget for our holiday.", "度假得先做预算。", "Let's compare travel and hotel costs.", "我们比较一下交通和住宿费用吧。"),
    "research": ("Have you started your research project?", "你开始研究项目了吗？", "Yes, I'm collecting information from the library.", "开始了，我正在图书馆收集资料。"),
    "survey": ("How many people answered your survey?", "有多少人回答了你的问卷？", "About fifty, mostly local students.", "大约五十人，主要是本地学生。"),
    "essay": ("What's the main idea of your essay?", "你的短文主要讲什么？", "How technology changes the way we study.", "科技如何改变我们的学习方式。"),
    "certificate": ("Will I receive a certificate after the course?", "结课后有证书吗？", "Yes, if you complete all the assignments.", "有，只要完成全部作业。"),
    "nurse": ("The nurse told me to rest for two days.", "护士让我休息两天。", "Then you should probably stay at home.", "那你最好待在家里。"),
    "symptom": ("Is a headache your only symptom?", "头疼是你唯一的症状吗？", "No, I also feel very tired.", "不是，我还觉得很累。"),
    "prescription": ("Where can I collect my prescription?", "我在哪里取处方药？", "At the pharmacy next to the clinic.", "在诊所旁边的药房。"),
    "dentist": ("I have an appointment with the dentist.", "我预约了牙医。", "Good luck! I hope it's just a check-up.", "祝顺利！希望只是检查。"),
    "plastic": ("Why are they reducing plastic bags?", "他们为什么减少塑料袋？", "To protect wildlife and cut waste.", "为了保护野生动物并减少垃圾。"),
    "wildlife": ("Have you seen much wildlife in this park?", "你在公园里见过很多野生动物吗？", "Yes, especially birds in the early morning.", "见过，尤其是清晨的鸟类。"),
    "flood": ("The flood damaged several houses.", "洪水损坏了几栋房屋。", "I hope the families are safe.", "希望那些家庭都平安。"),
    "climate": ("Do you think the climate is changing?", "你觉得气候在变化吗？", "Yes, summers seem hotter than before.", "是的，夏天似乎比以前更热了。"),
    "privacy": ("Are you worried about your privacy online?", "你担心网上的隐私吗？", "A little. I never share my password.", "有点，我从不分享密码。"),
    "browser": ("This website won't open in my browser.", "这个网站在我的浏览器里打不开。", "Try checking your internet connection.", "试试检查网络连接。"),
    "news": ("Did you see the news about the new railway?", "你看到新铁路的新闻了吗？", "Yes, it may reduce traffic in the city.", "看到了，它可能缓解城市交通。"),
    "hobby": ("What's a hobby you picked up recently?", "你最近培养了什么爱好？", "I started taking photos on weekend walks.", "我开始在周末散步时拍照。"),
    "festival": ("What's your favourite local festival?", "你最喜欢本地哪个节日？", "The spring festival, because families get together.", "春节，因为家人可以团聚。"),
    "concert": ("How was the concert last night?", "昨晚音乐会怎么样？", "Amazing! The singer was excellent.", "太棒了，歌手唱得很好。"),
    "nervous": ("I always feel nervous before speaking tests.", "口语考试前我总是紧张。", "Try taking a slow breath before you answer.", "回答前试着慢慢呼吸。"),
    "confident": ("You sound more confident in English now.", "你现在说英语更自信了。", "Thanks! Practising every day really helps.", "谢谢！每天练习确实有用。"),
    "lonely": ("Did you feel lonely when you moved here?", "刚搬来这里时你觉得孤单吗？", "At first, but I made friends at work.", "开始有点，但我在工作中交了朋友。"),
    "comfortable": ("Is this chair comfortable enough?", "这把椅子坐着舒服吗？", "Yes, I could study here for hours.", "舒服，我能在这里学习好几个小时。"),
    "agree": ("I think public transport should be cheaper.", "我觉得公共交通应该更便宜。", "I agree. It would help students a lot.", "我同意，这会很方便学生。"),
    "achieve": ("How do you plan to achieve your English goal?", "你打算怎样实现英语目标？", "I'll practise listening and speaking every day.", "我会每天练听力和口语。"),
    "describe": ("Could you describe the place where you grew up?", "你能描述一下你长大的地方吗？", "It's a quiet town with a small river.", "那是个有条小河的安静小镇。"),
    "explain": ("Can you explain why you chose this course?", "你能解释为什么选这门课吗？", "Because it fits my work schedule.", "因为它适合我的工作安排。"),
    "although": ("I enjoyed the trip, although it rained.", "虽然下雨了，我还是很喜欢这次旅行。", "That's a good example of a contrast.", "这是表达转折的好例子。"),
    "however": ("The bus is cheap. However, it is often late.", "公交车便宜，不过经常晚点。", "True. The train is more reliable.", "确实，火车更可靠。"),
    "therefore": ("I missed the bus; therefore, I was late.", "我错过了公交车，因此迟到了。", "Next time, leave a little earlier.", "下次早点出发。"),
    "instead": ("Let's walk instead of driving.", "我们别开车了，走过去吧。", "Good idea. The weather is lovely.", "好主意，天气真好。"),
    "unless": ("You can't enter unless you have a ticket.", "除非有票，否则不能进。", "Then I'd better book one online.", "那我最好在网上订一张。"),
    "weekend": ("What do you usually do at the weekend?", "周末你通常做什么？", "I visit my family or go cycling.", "我会看望家人或骑车。"),
    "fortnight": ("The next class is in a fortnight.", "下节课在两周后。", "So we have plenty of time to prepare.", "那我们有充足时间准备。"),
    "quarter": ("Let's meet at a quarter past nine.", "我们九点一刻见吧。", "Perfect. I'll be there on time.", "好，我会准时到。"),
    "average": ("What's the average travel time?", "平均通勤时间是多少？", "About forty minutes on weekdays.", "工作日大约四十分钟。"),
    "synonym": ("Can you find a synonym for 'important'?", "能找到important的同义词吗？", "Yes, 'significant' can work in some contexts.", "能，某些语境下可用significant。"),
    "heading": ("Which heading matches the second paragraph?", "哪个标题符合第二段？", "The one about changes in education.", "关于教育变化的那个。"),
    "graph": ("What does this graph show?", "这张图表显示什么？", "The number of visitors over five years.", "五年来访客数量的变化。"),
    "government": ("Should the government invest more in buses?", "政府应该多投资公交吗？", "I think so. It could reduce traffic.", "我认为应该，这样可能缓解拥堵。"),
    "volunteer": ("Have you ever worked as a volunteer?", "你当过志愿者吗？", "Yes, I helped at a community event.", "当过，我在社区活动中帮过忙。"),
    "poverty": ("What could schools do to reduce poverty?", "学校能如何帮助减少贫困？", "They could offer more affordable training.", "可以提供更多负担得起的培训。"),
}

NOUN = [
    ("We mentioned '{w}' in class this morning.", "我们今天早上在课上提到了“{zh}”。", "Could you give a real-life example?", "你能举个生活中的例子吗？"),
    ("I'd like to learn a little more about '{w}'.", "我想多了解一些关于“{zh}”的知识。", "Let's look for a simple explanation.", "我们找个简单的解释吧。"),
    ("The reading passage uses the word '{w}'.", "这篇阅读文章里使用了“{zh}”这个词。", "Does the next sentence explain it?", "下一句解释了这个词吗？"),
    ("Where might we come across the word '{w}' in daily life?", "日常生活中哪里可能遇到“{zh}”？", "Perhaps in a conversation or an article.", "可能在对话或文章中。"),
    ("We could choose '{w}' for our vocabulary discussion.", "我们可以选“{zh}”作为词汇讨论题。", "Yes, everybody can share an example.", "好，每个人都可以举例。"),
    ("Have you heard anyone use the word '{w}' recently?", "你最近听到别人用“{zh}”这个词吗？", "Yes, someone mentioned it at work.", "听过，工作时有人提过。"),
    ("I'm preparing a short presentation that includes '{w}'.", "我准备的简短演讲会用到“{zh}”。", "Try linking it to a personal experience.", "试试把它联系到个人经历。"),
    ("Can you use '{w}' in an IELTS speaking answer?", "雅思口语回答里能用“{zh}”吗？", "If it fits your meaning, absolutely.", "只要意思合适，当然可以。"),
    ("Could we use '{w}' when comparing two places?", "比较两个地方时能用“{zh}”吗？", "Possibly. Let's try it in a full sentence.", "有可能。试着用完整句子说一下。"),
    ("I saw the word '{w}' in an online article.", "我在网上的文章里见到“{zh}”这个词。", "Was its meaning clear from the context?", "根据上下文能看懂意思吗？"),
]
ADJ = [
    ("Would the description '{w}' fit this experience?", "用“{zh}”形容这次经历合适吗？", "It depends on how the person felt.", "要看当事人的感受。"),
    ("How would you explain '{w}' to a friend?", "你会怎样给朋友解释“{zh}”？", "I'd give an example from everyday life.", "我会举一个日常生活的例子。"),
    ("Is the word '{w}' more positive or negative?", "“{zh}”这个词偏正面还是负面？", "That can change with the context.", "这会随着语境而变化。"),
    ("I noticed '{w}' in your speaking answer.", "我注意到你口语回答里用了“{zh}”。", "Does it sound natural there?", "那样用听起来自然吗？"),
    ("What could we describe with the word '{w}'?", "我们可以用“{zh}”形容什么？", "Let's think of a familiar situation.", "想想熟悉的场景吧。"),
    ("Have you used '{w}' to compare two options?", "你用过“{zh}”来比较两个选择吗？", "Not yet, but I'd like to try.", "还没有，不过我想试试。"),
    ("The teacher used '{w}' in today's example.", "老师在今天的例句中用了“{zh}”。", "That helps me remember the meaning.", "那有助于我记住意思。"),
    ("Can you make a short sentence with '{w}'?", "你能用“{zh}”造个短句吗？", "Sure. Give me a second to think.", "当然，让我想一下。"),
]
VERB = [
    ("I heard the verb '{w}' in a conversation today.", "我今天在对话里听到了动词“{zh}”。", "What was the speaker talking about?", "说话的人在谈什么？"),
    ("Would '{w}' sound natural in this situation?", "这个场景用“{zh}”自然吗？", "Maybe. Let's try a complete sentence.", "也许，先试试说一个完整句子。"),
    ("Could you give an example using '{w}'?", "你能举一个使用“{zh}”的例子吗？", "I'll make it about something familiar.", "我用熟悉的事情举例。"),
    ("Where did you learn the word '{w}'?", "你在哪里学到“{zh}”这个词的？", "From a conversation at work.", "从工作中的一次对话学到的。"),
    ("How could we practise using '{w}' in pairs?", "我们两个人怎样练习“{zh}”？", "One person can ask, and the other can answer.", "一个人提问，另一个人回答。"),
    ("Is '{w}' common in everyday English?", "“{zh}”在日常英语里常用吗？", "Let's listen for it in the next dialogue.", "下一段对话里留意一下。"),
    ("I want to remember how to use '{w}'.", "我想记住“{zh}”的用法。", "Try saying it aloud in your own sentence.", "试着用自己的句子大声说出来。"),
    ("I don't know when to use '{w}'.", "我不确定什么时候用“{zh}”。", "Ask yourself what action you want to describe.", "想想你要描述什么动作。"),
]
LINK = [
    ("The word '{w}' came up in today's reading.", "今天的阅读里出现了“{zh}”这个词。", "Let's see how it connects the ideas.", "我们看看它怎样连接不同的观点。"),
    ("Can I use '{w}' in my speaking answer?", "口语回答中能用“{zh}”吗？", "Yes, if the meaning fits your point.", "能，只要意思符合你的观点。"),
    ("I keep seeing '{w}' in practice questions.", "我练习做题时总看到“{zh}”。", "Try reading the sentences around it.", "试试读一读它前后的句子。"),
    ("Does '{w}' show a contrast or a reason?", "“{zh}”表示转折还是原因？", "Check the two ideas before and after it.", "看看它前后两个观点。"),
    ("I'd like to use '{w}' more naturally.", "我想更自然地使用“{zh}”。", "Start with short sentences, not long ones.", "先练短句，别急着写长句。"),
    ("Did you notice '{w}' in that conversation?", "你注意到对话里的“{zh}”了吗？", "Yes, it changed how I understood the answer.", "注意到了，它影响了我对回答的理解。"),
]
TIME = [
    ("The timetable mentions {w}.", "时间安排里提到了{zh}。", "Let's confirm the exact date or time.", "我们确认一下准确日期或时间。"),
    ("Do we need to remember {w} for the listening test?", "听力考试里需要记住{zh}吗？", "Yes, details like these can matter.", "需要，这类细节很重要。"),
    ("I heard the word '{w}' in the announcement.", "我在广播里听到了“{zh}”。", "Write it down before the next question.", "在下一题开始前记下来。"),
    ("Could you explain what {w} means here?", "这里的{zh}是什么意思？", "Let's check the whole sentence first.", "先看看完整句子。"),
    ("My notes say {w}, but I'm not sure.", "我的笔记上写着{zh}，但我不确定。", "Listen again and check the details.", "再听一遍，核对细节。"),
    ("We should practise using {w} accurately.", "我们应该练习准确使用{zh}。", "Good idea. It often appears in dates and figures.", "好主意，它经常出现在日期和数字里。"),
]


def make_mini(word, chinese, group_index, item_index):
    key = word.lower()
    if key in CUSTOM_V2:
        a, az, b, bz = CUSTOM_V2[key]
        return [(a, az), (b, bz)]
    if key in CUSTOM:
        a, az, b, bz = CUSTOM[key]
        return [(a, az), (b, bz)]
    if group_index == 11:
        patterns = ADJ
    elif group_index == 12:
        patterns = VERB
    elif group_index == 13:
        patterns = LINK
    elif group_index == 14:
        patterns = TIME
    else:
        patterns = NOUN
    # Stable, non-sequential choice prevents a group sounding like a
    # single Q&A script repeated through the alphabet.
    pos = int(hashlib.sha256(key.encode("utf-8")).hexdigest()[:6], 16) % len(patterns)
    a, az, b, bz = patterns[pos]
    return [(a.format(w=word, zh=chinese), az.format(w=word, zh=chinese)),
            (b.format(w=word, zh=chinese), bz.format(w=word, zh=chinese))]
