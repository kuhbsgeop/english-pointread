# 记忆宫殿地点规划 v3（2026-11-14 用户新规则）

## Layout & style rules (round 4, apply to ALL future topics)
- REFERENCE STYLE = topic 06 (lakeside garden pavilion): open, spacious, natural daytime scene; props scattered naturally over the whole frame with lots of breathing room. No rows/displays/stalls lined up.
- One word per vertical column (x band) ideally. If two cards share an x band, their dots must be >=30% of image height apart (two depth zones: far zone dots ~30-50%, near zone ~70-90%, empty middle).
- Cards tight to dots (gap 18px on 2560x1440, cardPos above/below), no card overlaps, cards never cover props.
- Automated check: build.py runs layout_check.py -> SEVERE (overlap / same-band dy<15% / out of canvas) must be fixed; warn (same-band dy 15-30%) minimise; report min horizontal gap between row neighbours.
- Density: more words -> bigger/wider, more spacious scene (wider view, smaller props) so word density per area stays like topics 03-06. Target min horizontal gap between neighbouring cards >= 3%.
- Route loop gap (ENFORCED by layout_check.py): start top-left, wind clockwise, end well to the bottom/right; first and last dot must be >= 35% of the image diagonal apart, and no other card or dot may lie on the straight line between them. Plan a clearly EMPTY patch (e.g. a bare path / open paving in the lower-left) in the image prompt so this gap is visible.
- Three-height layouts are allowed when needed (high: things hanging/perched; ground near bottom), keeping the >=30% rule between shared columns.
- Split: <=~20 words -> 1 image, >20 -> 2 images, never more than 2. Bright daytime only.
- Concrete nouns/people = the real thing (real people doing everyday actions, real RMB etc.); abstract words = meaning or Chinese homophone props. No text in the AI image.

## Cross-topic uniqueness (check before every new prompt)
No signature element may repeat across topics: no second lake/river/sea/pond (any water body as scenery), no second pavilion, pagoda, rooftop, park fountain, beach, etc. Small props may repeat only if they are required by different words and not a landmark. Before writing a prompt, scan this list and pick a location whose landmarks/backdrop are all new; add its signature list here after approval.

| Topic | Location | Signature elements (do NOT reuse as scenery/landmark) |
|---|---|---|
| 01 | old-town rooftop garden terrace, spring morning | rooftop terrace + brick parapet, distant ancient pagoda, old grey-tile town roofs, crabapple blossom tree, bamboo laundry pole, stone koi basin, telescope, wicker chair |
| 02 | northern Chinese family siheyuan courtyard, late-summer morning | enclosed brick-paved courtyard seen from inside (NOT a rooftop, no pagoda), fruit/jujube tree, grey-tile side rooms, open living-room door, carpenter bench; no lake/river, no pavilion |
| 03 | city park, autumn afternoon | maple/autumn tree park lawn, sundial, stone drinking fountain, park bench, two-storey house behind iron fence, picnic blanket, cotton-candy cart, red car |
| 04 | seaside café terrace, noon | sea/coast view, white walls + blue-white tiles, wooden deck, café bar counter, balloons, railing |
| 05 | sunlit apartment entrance + living room | indoor flat, coat rack, entry bench, footprints on wood floor, easel, kitchen counter, armchair |
| 06 | lakeside classical garden pavilion, spring | LAKE, red-pillar pavilion, weeping willows, Taihu rock, stone lion, picnic table, lanterns |

## 全局规则
- 拆分：≤20 词左右 → 1 张图；>20 词 → 2 张图（最多 2 张，平均分）。
- 全部明亮白天/晴天，不用夜景、阴天、暗色。每张图一个不同的真实地点 + 不同色调。
- 道具要像真实生活场景里本来就在那里、被自然使用（不摆地摊式陈列、不悬空、不网格排列）。
- 具体名词 = 直接画真实的东西本身（money=真人民币/钱包；car=真汽车；house=真房子；water=真水）。
- 具体的人/角色（man/woman/friend/people/teacher/doctor/worker/parent/nurse…）= 画真实的人，在场景里自然做日常动作（比例自然，脸和手不变形）。
- 抽象词 = 意思相近的实物 或 中文谐音实物（如 on→墙上的钟，no→布）。
- 卡片紧贴红点：红点在道具顶部，卡片底边在红点正上方 18px（≈1.25%）；上方放不下或会挡住别的道具时，卡片放在红点正下方（cardPos=below）。

## 已完成（7 张，含 05 v3）
- 01 代词·疑问词（14）→ 晴朗春日上午老城屋顶花园露台（远处古塔；路线开头结尾在左下砖地留空，不改底图）
- 02 核心动词（20，单图）→ 晴朗夏末上午的北方人家四合院院子（果树、砖地、北屋；左下砖地留空）
- 03 日常名词（12）→ 晴朗金秋公园，真人（散步的男士、读书的女士、游人、两位朋友）、真钱、真车、真房子
- 04 形容词·日常用语（14）→ 正午海边咖啡馆
- 05 功能词（15）→ 阳光公寓玄关客厅（v3 已确认）
- 06 核心动词·拿给看（15）→ 春日湖边古典园林凉亭

## 单图主题（33 个：07–15、17–40）
- 07 家和身体 → 校门口林荫街角（晨光）
- 08 新老快慢 → 古董钟表/旧物店（午后阳光）
- 09 疑问·连接词 → 草原蒙古包营地（晴天）  ←原“水乡码头”含水体，已改
- 10 跑走读写 → 体育场跑道看台（蓝天）
- 11 家庭·食物 → 乡村厨房灶台（真人一家人做饭）
- 12 感受·天气 → 山顶观景台（晴天云海）
- 13 人称·数量词 → 幼儿园游戏室（糖果色）
- 14 玩学问 → 少年宫美术/舞蹈教室
- 15 身体·地点 → 社区诊所候诊大厅（明亮）
- 17 方位 → 明亮的地上轻轨换乘大厅
- 18 买卖付钱 → 白天美食街（彩色遮阳伞）
- 19 自然·世界 → 天文馆/地球科学馆穹顶大厅（白天）  ←原“湖边”与06重复，已改
- 20 谢谢再见 → 机场到达口（晨光）
- 21 教育 → 大学图书馆阅览大厅
- 22 工作 → 现代开放式办公室（玻璃幕墙）
- 23 学习动词 → 阳光书房阁楼（天窗）
- 24 学校生活 → 小学教室（真人老师和学生）
- 25 健康 → 明亮落地窗健身房
- 26 身体就医 → 医院病房走廊（真人医生护士病人）
- 27 旅行 → 机场出发大厅
- 28 出行住宿 → 公路服务区与房车营地（晴天）  ←原“渡轮码头”含水体，已改
- 29 科技 → 电子产品体验店
- 30 上网动词 → 明亮的学校电脑教室
- 31 环境 → 森林木栈道（晨光绿色）
- 32 问题与解决 → 社区垃圾分类广场（晴天）
- 33 课程与作业 → 居家书桌窗边
- 34 课堂工具 → 网课录播室
- 35 学习动作 → 咖啡自习区
- 36 时间与进度 → 日历墙工作室
- 37 提问与理解 → 美术馆展厅
- 38 小组讨论 → 会议室
- 39 网络与设备 → 明亮的IT服务台
- 40 写作与邮件 → 老邮局营业厅

## 双图主题（20 个，每个 2 张）
- 16 数字·时间（34=17+17）→ 阳光钟楼内部 / 白天菜市场称重摊
- 41 家庭人物与个人信息（44=22+22）→ 社区活动中心 / 婚礼草坪（多真人）
- 42 家庭生活与日常习惯（47=24+23）→ 公寓客厅厨房 / 阳台洗衣房与楼道
- 43 食物饮食与购物（51=26+25）→ 超市 / 面包房餐厅
- 44 城市交通与问路（48=24+24）→ 城市十字路口 / 火车站站台大厅（白天）
- 45 旅行住宿及雅思听力预约（43=22+21）→ 酒店大堂前台 / 古城城墙景点（原“海岛”与04海景重复，已改）
- 46 工作求职和金钱（39=20+19）→ 银行营业厅 / 招聘会
- 47 学校课程与学术基础（34=17+17）→ 大学讲堂 / 实验室
- 48 健康医疗运动（33=17+16）→ 药房诊所 / 网球场
- 49 自然环境与天气（37=19+18）→ 沙漠胡杨林（金秋）/ 风电光伏农场（原“海岸沙滩”与04重复，已改）
- 50 科技沟通与媒体（30=15+15）→ 广播电台直播间 / 共享办公空间
- 51 爱好休闲与文化（44=22+22）→ 白天剧院大堂 / 城市体育公园
- 52 情绪性格观点与日常形容词（49=25+24）→ 游乐园 / 动物园（原“幼儿园”与13重复，已改）
- 53 雅思口语常见行动动词（31=16+15）→ 建筑工地 / 手工作坊
- 54 句子衔接比较与原因结果（54=27+27）→ 植物园温室 / 物流仓库（原“码头”含水体，已改）
- 55 听力数字时间方位和单位（38=19+19）→ 科技馆 / 五金建材店量具区（原“菜市场”与16重复，已改）
- 56 雅思听读题型常用词（45=23+22）→ 考试中心走廊 / 历史博物馆大厅（原“科技馆”与55重复，已改）
- 57 社会教育与社区观点（48=24+24）→ 市政厅广场 / 社区公益集市
- 58 雅思写作观点与论证（30=15+15）→ 法院台阶广场 / 辩论赛礼堂
- 59 雅思图表趋势与数据（22=11+11）→ 证券交易厅 / 气象站（22 词仅略超 20，也可改成单图）

## 密度提醒（>40 词 → 每张 21–27 个道具，比现在的 20 个更密）
41(22/张)、42(24)、43(26)、44(24)、45(22)、51(22)、52(25)、54(27)、56(23)、57(24)。
其中 43（26/张）、52（25/张）、54（27/张，且多为抽象副词/连词）最难做到清晰不拥挤。

合计剩余：33 张单图 + 20×2 = 73 张。
