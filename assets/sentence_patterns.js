/* Original ESL/IETLS 5–6 dialogue patterns: independent of video content. */
window.SENTENCE_PATTERNS = {
  "version": "20261025.1",
  "description": "原创日常与雅思5–6分高频句型，50种表达结构，150个替换后的可朗读句子。",
  "groups": [
    {
      "name": "礼貌请求与回应",
      "id": "g0",
      "patterns": [
        {
          "id": "sp00",
          "en": "Could you help me with {x}?",
          "zh": "你能帮我处理{x}吗？",
          "choices": [
            [
              "this form",
              "这张表格"
            ],
            [
              "my booking",
              "我的预订"
            ],
            [
              "the directions",
              "路线"
            ]
          ],
          "grammar": "Could you + 动词：礼貌提出请求"
        },
        {
          "id": "sp01",
          "en": "Would you mind {x}?",
          "zh": "你介意{x}吗？",
          "choices": [
            [
              "opening the window",
              "开一下窗"
            ],
            [
              "speaking more slowly",
              "说慢一点"
            ],
            [
              "waiting a minute",
              "等一分钟"
            ]
          ],
          "grammar": "Would you mind + -ing"
        },
        {
          "id": "sp02",
          "en": "I'd like to {x}, please.",
          "zh": "我想{x}，谢谢。",
          "choices": [
            [
              "order a coffee",
              "点一杯咖啡"
            ],
            [
              "book a table",
              "订一张桌子"
            ],
            [
              "make an appointment",
              "预约"
            ]
          ],
          "grammar": "I'd like to + 动词，比 I want 更礼貌"
        },
        {
          "id": "sp03",
          "en": "Can I {x} here?",
          "zh": "我可以在这里{x}吗？",
          "choices": [
            [
              "pay by card",
              "刷卡付款"
            ],
            [
              "sit down",
              "坐下"
            ],
            [
              "charge my phone",
              "给手机充电"
            ]
          ],
          "grammar": "Can I + 原形动词：询问许可"
        },
        {
          "id": "sp04",
          "en": "I'm looking for {x}.",
          "zh": "我正在找{x}。",
          "choices": [
            [
              "the station",
              "车站"
            ],
            [
              "a pharmacy",
              "药店"
            ],
            [
              "a quiet place",
              "安静的地方"
            ]
          ],
          "grammar": "be looking for：寻找"
        },
        {
          "id": "sp05",
          "en": "Could you tell me {x}?",
          "zh": "你能告诉我{x}吗？",
          "choices": [
            [
              "where the exit is",
              "出口在哪里"
            ],
            [
              "when it starts",
              "它什么时候开始"
            ],
            [
              "how much it costs",
              "它多少钱"
            ]
          ],
          "grammar": "间接疑问句使用陈述语序"
        },
        {
          "id": "sp06",
          "en": "I need to {x} before noon.",
          "zh": "我需要在中午前{x}。",
          "choices": [
            [
              "send this email",
              "发这封邮件"
            ],
            [
              "finish my homework",
              "完成作业"
            ],
            [
              "catch the train",
              "赶上火车"
            ]
          ],
          "grammar": "need to + 动词"
        },
        {
          "id": "sp07",
          "en": "Is it possible to {x}?",
          "zh": "可以{x}吗？",
          "choices": [
            [
              "change the date",
              "改日期"
            ],
            [
              "get a refund",
              "退款"
            ],
            [
              "join online",
              "在线参加"
            ]
          ],
          "grammar": "Is it possible to：委婉请求"
        },
        {
          "id": "sp08",
          "en": "Let me {x} first.",
          "zh": "让我先{x}。",
          "choices": [
            [
              "check the details",
              "核对细节"
            ],
            [
              "ask the manager",
              "问一下经理"
            ],
            [
              "think about it",
              "考虑一下"
            ]
          ],
          "grammar": "Let me + 原形动词"
        },
        {
          "id": "sp09",
          "en": "Thanks for {x}.",
          "zh": "谢谢你{x}。",
          "choices": [
            [
              "your help",
              "你的帮助"
            ],
            [
              "letting me know",
              "告诉我"
            ],
            [
              "your patience",
              "耐心等待"
            ]
          ],
          "grammar": "for + 名词或 -ing"
        }
      ]
    },
    {
      "name": "问路购物与日常问题",
      "id": "g1",
      "patterns": [
        {
          "id": "sp10",
          "en": "How do I get to {x}?",
          "zh": "我怎么去{x}？",
          "choices": [
            [
              "the airport",
              "机场"
            ],
            [
              "the city centre",
              "市中心"
            ],
            [
              "the museum",
              "博物馆"
            ]
          ],
          "grammar": "How do I get to：问路线"
        },
        {
          "id": "sp11",
          "en": "Where can I find {x}?",
          "zh": "哪里能找到{x}？",
          "choices": [
            [
              "a taxi",
              "出租车"
            ],
            [
              "the timetable",
              "时刻表"
            ],
            [
              "the customer service desk",
              "客服台"
            ]
          ],
          "grammar": "Where can I find：问地点"
        },
        {
          "id": "sp12",
          "en": "How long does it take to {x}?",
          "zh": "{x}需要多久？",
          "choices": [
            [
              "get there",
              "到那里"
            ],
            [
              "finish this task",
              "完成这项任务"
            ],
            [
              "learn the basics",
              "学会基础"
            ]
          ],
          "grammar": "How long：询问耗时"
        },
        {
          "id": "sp13",
          "en": "How much does {x} cost?",
          "zh": "{x}多少钱？",
          "choices": [
            [
              "this ticket",
              "这张票"
            ],
            [
              "the delivery",
              "配送"
            ],
            [
              "a monthly pass",
              "月票"
            ]
          ],
          "grammar": "How much：问价格"
        },
        {
          "id": "sp14",
          "en": "Do you have {x} available?",
          "zh": "你们还有{x}吗？",
          "choices": [
            [
              "a smaller size",
              "小一号"
            ],
            [
              "a room tonight",
              "今晚的房间"
            ],
            [
              "a vegetarian option",
              "素食选择"
            ]
          ],
          "grammar": "available：是否有货/空位"
        },
        {
          "id": "sp15",
          "en": "What does {x} mean?",
          "zh": "{x}是什么意思？",
          "choices": [
            [
              "this word",
              "这个词"
            ],
            [
              "that sign",
              "那个标志"
            ],
            [
              "this instruction",
              "这条说明"
            ]
          ],
          "grammar": "What does ... mean：澄清含义"
        },
        {
          "id": "sp16",
          "en": "Could you repeat {x}, please?",
          "zh": "请再说一遍{x}好吗？",
          "choices": [
            [
              "the address",
              "地址"
            ],
            [
              "the question",
              "问题"
            ],
            [
              "the last sentence",
              "最后一句"
            ]
          ],
          "grammar": "repeat：请求重复"
        },
        {
          "id": "sp17",
          "en": "What's the difference between {x} and the other one?",
          "zh": "{x}和另一个有什么区别？",
          "choices": [
            [
              "this plan",
              "这个方案"
            ],
            [
              "this size",
              "这个尺寸"
            ],
            [
              "the basic course",
              "基础课程"
            ]
          ],
          "grammar": "difference between A and B"
        },
        {
          "id": "sp18",
          "en": "I'm not sure whether {x}.",
          "zh": "我不确定{x}。",
          "choices": [
            [
              "the shop is open",
              "商店是否营业"
            ],
            [
              "this is correct",
              "这是否正确"
            ],
            [
              "I have enough time",
              "时间够不够"
            ]
          ],
          "grammar": "whether：表示是否"
        },
        {
          "id": "sp19",
          "en": "Could you recommend {x}?",
          "zh": "你能推荐{x}吗？",
          "choices": [
            [
              "a local restaurant",
              "一家当地餐馆"
            ],
            [
              "an easier way",
              "一个简单办法"
            ],
            [
              "a good book",
              "一本好书"
            ]
          ],
          "grammar": "recommend + 名词"
        }
      ]
    },
    {
      "name": "表达想法和安排",
      "id": "g2",
      "patterns": [
        {
          "id": "sp20",
          "en": "I'm planning to {x} this weekend.",
          "zh": "我计划这周末{x}。",
          "choices": [
            [
              "visit my parents",
              "看望父母"
            ],
            [
              "study at home",
              "在家学习"
            ],
            [
              "take a short trip",
              "短途旅行"
            ]
          ],
          "grammar": "be planning to：近期计划"
        },
        {
          "id": "sp21",
          "en": "I usually {x} after work.",
          "zh": "我通常下班后{x}。",
          "choices": [
            [
              "cook dinner",
              "做晚饭"
            ],
            [
              "go for a walk",
              "散步"
            ],
            [
              "listen to podcasts",
              "听播客"
            ]
          ],
          "grammar": "usually：一般现在时的习惯"
        },
        {
          "id": "sp22",
          "en": "I've been trying to {x}.",
          "zh": "我一直在努力{x}。",
          "choices": [
            [
              "improve my English",
              "提高英语"
            ],
            [
              "sleep earlier",
              "早点睡"
            ],
            [
              "save more money",
              "多存钱"
            ]
          ],
          "grammar": "have been trying to：持续尝试"
        },
        {
          "id": "sp23",
          "en": "I used to {x}, but not now.",
          "zh": "我以前常{x}，现在不了。",
          "choices": [
            [
              "live near here",
              "住在附近"
            ],
            [
              "drive to work",
              "开车上班"
            ],
            [
              "eat out often",
              "经常外食"
            ]
          ],
          "grammar": "used to：过去习惯"
        },
        {
          "id": "sp24",
          "en": "If I have time, I'll {x}.",
          "zh": "如果有时间，我会{x}。",
          "choices": [
            [
              "call you back",
              "给你回电话"
            ],
            [
              "review my notes",
              "复习笔记"
            ],
            [
              "visit the park",
              "去公园"
            ]
          ],
          "grammar": "If + 一般现在时，主句 will"
        },
        {
          "id": "sp25",
          "en": "I'd rather {x} today.",
          "zh": "今天我宁愿{x}。",
          "choices": [
            [
              "stay at home",
              "待在家"
            ],
            [
              "take the bus",
              "坐公交"
            ],
            [
              "do it tomorrow",
              "明天再做"
            ]
          ],
          "grammar": "would rather + 原形动词"
        },
        {
          "id": "sp26",
          "en": "The main problem is {x}.",
          "zh": "主要问题是{x}。",
          "choices": [
            [
              "the cost",
              "成本"
            ],
            [
              "the lack of time",
              "时间不足"
            ],
            [
              "poor communication",
              "沟通不畅"
            ]
          ],
          "grammar": "The main problem is：说明问题"
        },
        {
          "id": "sp27",
          "en": "One good thing is {x}.",
          "zh": "一个好处是{x}。",
          "choices": [
            [
              "the flexible schedule",
              "时间灵活"
            ],
            [
              "the friendly staff",
              "员工友善"
            ],
            [
              "the easy access",
              "交通便利"
            ]
          ],
          "grammar": "One good thing is：表达优点"
        },
        {
          "id": "sp28",
          "en": "I'm worried about {x}.",
          "zh": "我有点担心{x}。",
          "choices": [
            [
              "the deadline",
              "截止时间"
            ],
            [
              "the weather",
              "天气"
            ],
            [
              "my exam result",
              "考试结果"
            ]
          ],
          "grammar": "be worried about + 名词"
        },
        {
          "id": "sp29",
          "en": "It's important to {x}.",
          "zh": "{x}很重要。",
          "choices": [
            [
              "practice regularly",
              "定期练习"
            ],
            [
              "get enough rest",
              "充分休息"
            ],
            [
              "listen carefully",
              "认真听"
            ]
          ],
          "grammar": "It is + 形容词 + to：表达价值"
        }
      ]
    },
    {
      "name": "雅思口语 Part 1：个人经历",
      "id": "g3",
      "patterns": [
        {
          "id": "sp30",
          "en": "In my free time, I enjoy {x}.",
          "zh": "空闲时我喜欢{x}。",
          "choices": [
            [
              "reading novels",
              "读小说"
            ],
            [
              "cycling",
              "骑车"
            ],
            [
              "cooking",
              "做饭"
            ]
          ],
          "grammar": "enjoy + -ing，描述爱好"
        },
        {
          "id": "sp31",
          "en": "I prefer {x} because it's convenient.",
          "zh": "我更喜欢{x}，因为方便。",
          "choices": [
            [
              "public transport",
              "公共交通"
            ],
            [
              "online classes",
              "网课"
            ],
            [
              "shopping locally",
              "在附近购物"
            ]
          ],
          "grammar": "prefer + 名词/-ing + because"
        },
        {
          "id": "sp32",
          "en": "I started {x} two years ago.",
          "zh": "我两年前开始{x}。",
          "choices": [
            [
              "learning English",
              "学英语"
            ],
            [
              "working here",
              "在这里工作"
            ],
            [
              "playing tennis",
              "打网球"
            ]
          ],
          "grammar": "started + -ing：过去时间"
        },
        {
          "id": "sp33",
          "en": "I often spend time {x}.",
          "zh": "我经常花时间{x}。",
          "choices": [
            [
              "walking outdoors",
              "户外步行"
            ],
            [
              "talking with family",
              "和家人聊天"
            ],
            [
              "reading the news",
              "看新闻"
            ]
          ],
          "grammar": "spend time + -ing"
        },
        {
          "id": "sp34",
          "en": "I would describe my hometown as {x}.",
          "zh": "我会说我的家乡{x}。",
          "choices": [
            [
              "peaceful",
              "很宁静"
            ],
            [
              "crowded but lively",
              "拥挤但热闹"
            ],
            [
              "modern and diverse",
              "现代又多元"
            ]
          ],
          "grammar": "describe ... as：描述特征"
        },
        {
          "id": "sp35",
          "en": "One thing I like about my area is {x}.",
          "zh": "我喜欢住处的一点是{x}。",
          "choices": [
            [
              "the green spaces",
              "绿地多"
            ],
            [
              "the transport links",
              "交通方便"
            ],
            [
              "the local markets",
              "本地市场"
            ]
          ],
          "grammar": "One thing I like about：具体展开"
        },
        {
          "id": "sp36",
          "en": "I don't do it as often as {x}.",
          "zh": "我不像{x}那样经常做这件事。",
          "choices": [
            [
              "I used to",
              "以前"
            ],
            [
              "I'd like to",
              "我希望"
            ],
            [
              "my colleagues do",
              "同事们"
            ]
          ],
          "grammar": "as ... as：频率比较"
        },
        {
          "id": "sp37",
          "en": "It depends on {x}.",
          "zh": "这取决于{x}。",
          "choices": [
            [
              "the weather",
              "天气"
            ],
            [
              "my schedule",
              "日程"
            ],
            [
              "the distance",
              "距离"
            ]
          ],
          "grammar": "It depends on：避免绝对化"
        },
        {
          "id": "sp38",
          "en": "The last time I did that was {x}.",
          "zh": "我上次做这件事是在{x}。",
          "choices": [
            [
              "last Saturday",
              "上周六"
            ],
            [
              "during my holiday",
              "假期期间"
            ],
            [
              "a few months ago",
              "几个月前"
            ]
          ],
          "grammar": "the last time + 过去时间"
        },
        {
          "id": "sp39",
          "en": "I'd like to get better at {x}.",
          "zh": "我希望在{x}方面进步。",
          "choices": [
            [
              "speaking English",
              "英语口语"
            ],
            [
              "time management",
              "时间管理"
            ],
            [
              "public speaking",
              "公开演讲"
            ]
          ],
          "grammar": "get better at + -ing"
        }
      ]
    },
    {
      "name": "雅思口语 Part 2/3：阐述观点",
      "id": "g4",
      "patterns": [
        {
          "id": "sp40",
          "en": "I'd like to talk about {x}.",
          "zh": "我想谈谈{x}。",
          "choices": [
            [
              "a memorable trip",
              "一次难忘旅行"
            ],
            [
              "a helpful teacher",
              "一位帮助过我的老师"
            ],
            [
              "a useful skill",
              "一项实用技能"
            ]
          ],
          "grammar": "Part 2：自然开场"
        },
        {
          "id": "sp41",
          "en": "One reason is that {x}.",
          "zh": "其中一个原因是{x}。",
          "choices": [
            [
              "it saves time",
              "它节省时间"
            ],
            [
              "it builds confidence",
              "它建立自信"
            ],
            [
              "it reduces stress",
              "它减轻压力"
            ]
          ],
          "grammar": "reason is that + 从句"
        },
        {
          "id": "sp42",
          "en": "For example, {x}.",
          "zh": "例如，{x}。",
          "choices": [
            [
              "students can learn online",
              "学生能线上学习"
            ],
            [
              "families can cook together",
              "家人可以一起做饭"
            ],
            [
              "cities can add bike lanes",
              "城市可以增设自行车道"
            ]
          ],
          "grammar": "用一个具体例子支持观点"
        },
        {
          "id": "sp43",
          "en": "From my point of view, {x}.",
          "zh": "在我看来，{x}。",
          "choices": [
            [
              "health comes first",
              "健康最重要"
            ],
            [
              "education should be practical",
              "教育应当实用"
            ],
            [
              "public transport is essential",
              "公共交通非常重要"
            ]
          ],
          "grammar": "观点表达，语气比 I think 稍正式"
        },
        {
          "id": "sp44",
          "en": "On the other hand, {x}.",
          "zh": "另一方面，{x}。",
          "choices": [
            [
              "it can be expensive",
              "它可能很贵"
            ],
            [
              "some people disagree",
              "有些人不同意"
            ],
            [
              "it takes extra time",
              "它需要更多时间"
            ]
          ],
          "grammar": "对比另一面"
        },
        {
          "id": "sp45",
          "en": "Compared with the past, {x}.",
          "zh": "与过去相比，{x}。",
          "choices": [
            [
              "life is more convenient",
              "生活更便利"
            ],
            [
              "people travel more often",
              "人们旅行更频繁"
            ],
            [
              "information spreads faster",
              "信息传播更快"
            ]
          ],
          "grammar": "Compared with：比较变化"
        },
        {
          "id": "sp46",
          "en": "The biggest advantage is {x}.",
          "zh": "最大的优点是{x}。",
          "choices": [
            [
              "greater flexibility",
              "灵活性更高"
            ],
            [
              "lower costs",
              "费用更低"
            ],
            [
              "better access to information",
              "更容易获取信息"
            ]
          ],
          "grammar": "advantage：突出核心优势"
        },
        {
          "id": "sp47",
          "en": "A possible drawback is {x}.",
          "zh": "可能的缺点是{x}。",
          "choices": [
            [
              "the lack of privacy",
              "缺乏隐私"
            ],
            [
              "a higher price",
              "价格较高"
            ],
            [
              "less face-to-face contact",
              "面对面交流更少"
            ]
          ],
          "grammar": "drawback：客观说明不足"
        },
        {
          "id": "sp48",
          "en": "I believe this could lead to {x}.",
          "zh": "我认为这可能导致{x}。",
          "choices": [
            [
              "better results",
              "更好的结果"
            ],
            [
              "more traffic",
              "更多交通拥堵"
            ],
            [
              "healthier habits",
              "更健康的习惯"
            ]
          ],
          "grammar": "could lead to：推测结果"
        },
        {
          "id": "sp49",
          "en": "Overall, I would say {x}.",
          "zh": "总体来说，我认为{x}。",
          "choices": [
            [
              "the benefits outweigh the costs",
              "利大于弊"
            ],
            [
              "balance is important",
              "平衡很重要"
            ],
            [
              "the change is positive",
              "改变是积极的"
            ]
          ],
          "grammar": "Overall：总结观点"
        }
      ]
    }
  ]
};
