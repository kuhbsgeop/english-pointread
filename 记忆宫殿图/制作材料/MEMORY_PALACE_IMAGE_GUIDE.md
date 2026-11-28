# 记忆宫殿实景图制作与音频点读接入交接文档

本文档为**可执行交接规范**，用于指导团队批量制作“英语沟通过雅思 · English Point Read”各高频词主题的**记忆宫殿实景图**，并说明如何将图片、引导红点、正上方单词卡片与项目现有的**离线音频点读系统**无缝接入。

---

## 一、核心制作流程总览（两阶段分离，严禁一步出图）

为了彻底避免 AI 生图把中文、音标（IPA）写错或画糊，并保证后续“点读热区”坐标 100% 精准，所有记忆宫殿图必须拆成两步完成：

1. **阶段一：AI 生成“纯无字实景底图”**
   - 画面中**严禁出现任何文字、字母、音标、数字序号、箭头或连接线**。
   - 必须包含该组所有词的记忆道具，且**每个道具正上方必须留出干净的墙面/地面留白**。
2. **阶段二：脚本叠加“引导小红点 + 统一正上方单词卡”并导出成品图 & 坐标 JSON**
   - 统一在 `2560 × 1440`（16:9）画布上叠加：
     - 物品焦点上的**引导小红点**（`#E53935` + `2.5px` 白边）；
     - 统一位于红点**正上方**的单词卡（与 `index.html` `.word-thumb` 样式完全一致）。
   - 同时输出一份**点读热区 JSON**（直接记录每个词的 `wordId` 与 `(xPct, yPct)`）。
3. **阶段三：接入 `index.html` 音频点读**
   - 在主题详情页（`#topic-detail`）嵌入记忆宫殿交互区：点击红点或词卡直接调用项目现有 `playClip(wordId, el)` 播放 `assets/audio/{wordId}.mp3`，并支持“宫殿顺时针连读”与“隐藏词卡记忆自测模式”。

---

## 二、视觉与构图硬性规范（验收必查 7 条）

交付给设计/生图/开发执行人员时，必须逐条按以下标准验收：

1. **实景摄影质感 + 宽敞不拥挤**
   - 使用 24mm 广角自然光实景室内外空间（如欧式阳光画廊、图书馆大厅、复古咖啡馆、空港大厅等，可随主题换场景）。
   - 画面中央保留大片空旷地面/通道，**所有道具沿外围单圈排开**，道具之间拉开足够间距。
2. **固定路线：从左往右顺时针（单圈环绕）**
   - 路线固定为：**中左 → 左上 → 后墙（从左到右）→ 右上 → 中右 → 右下 → 底部前景（从右到左）**。
   - 不允许内部嵌套折返，确保学习者一眼顺着外圈走完所有词。
3. **卡片方向绝对统一（全部在物品正上方）**
   - **所有单词卡必须统一位于对应物品与小红点的正上方**（水平居中对齐 `dotX%`），不允许有的卡在物品左边、有的在右边、有的在下面。
   - 因此底图构图时：**后墙及靠上方的道具高度必须压在画面顶部 32%–42% 以下**，确保每个道具正上方都有至少 `15%–18%` 高度的干净墙面或地面留白放卡片。
4. **物品焦点叠加“引导小红点”**
   - 每个记忆道具的视觉中心叠加 1 颗小红点：
     - `2560 × 1440` 画布下直径 `15px`（或响应式 `0.58%` 宽）；
     - 填充 `#E53935`，描边 `2.5px solid #FFFFFF`，阴影 `0 3px 8px rgba(0, 0, 0, 0.36)`。
   - 作用：视觉上明确锁定“哪个红点对应正上方哪张卡”，也是点读模式的天然点击锚点。
5. **必须融入“中文意思 / 中文谐音”具象物**
   - 抽象高频词单靠英文语义不够直观，**必须把中文释义或中文谐音的实体物品放进实景中**（材质、光影、透视与环境完全融合，不能做成贴纸）：
     - 示例：`no`（中文：不；没有）→ 除了“空玻璃罐 + 空鸟笼（没有）”，旁边**专门铺一块折叠好的素色“布”**（“布”谐音“不”）。
     - 示例：`a`（音标 `/ə/`，一个）→ 孤零零的一个红苹果旁站一只小白瓷**“鹅”**（`/ə/` 谐音“鹅”）。
     - 示例：`for`（为了；给）→ 礼盒下挂一枚红色中国结（`for` 谐音**“福”**，送福给人）。
6. **三无禁令**
   - **无连接线 / 虚线 / 箭头**
   - **无数字编号（1, 2, 3…）**
   - **底图无任何 AI 自绘文字**（所有文字一律由第二阶段程序渲染）
7. **分辨率与文件体积控制**
   - 开发/渲染画布：`2560 × 1440`（16:9，电脑大屏清晰锐利）。
   - 进包部署格式建议：静态网页/Android 离线包/微信小程序建议转成高质量 **WebP（质量 86–90）或 JPG（质量 88）**，单张体积控制在 `250KB–500KB`，避免拖慢加载与超小程序包体积。

---

## 三、第 5 组《功能词 · 的、和、去》15 词记忆桩与坐标对照（已验证定稿）

词表来源：`index.html` `WORD_GROUPS_2[0]`（第 5 个主题目录）。

| 顺时针序 | 单词 | 音标 | 音频 ID（`assets/audio/`） | 中文释义 | 英文/场景记忆桩 + 中文谐音/意象道具组合 | 锚点 `dot (x%, y%)` | 卡片距红点偏移 `gapPx` (2560×1440) |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| 1 | `the` | `/ðə/` | `w2_the.mp3` | 这；那 | 两只黄铜手指雕塑（一只指近处、一只指远处“这/那”）+ 旁放折扇（“折”谐音“这”） | `(6.5%, 55.5%)` | `58px` |
| 2 | `a` | `/ə/` | `w2_a.mp3` | 一个 | 白色大理石柱上单独**一个**红苹果 + 小白瓷**鹅**（`/ə/` 谐音“鹅”） | `(16.2%, 60.8%)` | `42px` |
| 3 | `and` | `/ənd/` | `w2_and.mp3` | 和；与 | 两个紧扣的金色圆环 + 青瓷小**盒**（“盒”谐音“和”） | `(17.5%, 39.5%)` | `64px` |
| 4 | `to` | `/tuː/` | `w2_to.mp3` | 到；去 | 面向阳光拱门的复古自行车 + 车筐内陶瓷小**兔**与空白地**图**（`to` 谐音“兔/图”） | `(28.5%, 39.0%)` | `125px` |
| 5 | `in` | `/ɪn/` | `w2_in.mp3` | 在……里 | 透明玻璃箱**里面**坐着橙色小狐狸 + 盒内银色小**印**章（`in` 谐音“印”） | `(40.0%, 42.0%)` | `82px` |
| 6 | `on` | `/ɒn/` | `w2_on.mp3` | 在……上 | 木架最**上面**亮着的黄色台灯 + 木雕小山峰（突出“高处/上面”） | `(52.2%, 34.5%)` | `68px` |
| 7 | `at` | `/ət/` | `w2_at.mp3` | 在（地点） | 墙上红色立体地图定位图钉 + 下方小隔板上的微缩木质**驿亭**（具体地点） | `(63.0%, 32.8%)` | `62px` |
| 8 | `of` | `/əv/` | `w2_of.mp3` | ……的 | 镶嵌金色皇冠徽章的专属木书柜 + 顶上展示架的圆形**白玉佩**（专属信物“的”） | `(74.4%, 31.8%)` | `65px` |
| 9 | `for` | `/fɔː/` | `w2_for.mp3` | 为了；给 | 方凳上系红丝带的白色礼盒 + 下方悬挂的红色**中国结**（`for` 谐音“福”，送福给对方） | `(83.6%, 42.5%)` | `72px` |
| 10 | `with` | `/wɪð/` | `w2_with.mp3` | 和……一起 | 大理石圆桌上并排冒热气的两只咖啡杯 + 一对依偎的木雕小鸟（“一起”） | `(90.5%, 57.5%)` | `68px` |
| 11 | `can` | `/kæn/` | `w2_can.mp3` | 能；会 | 银色易拉罐（`can` 双关）+ 镀铬哑铃 + 绿色玉雕对勾（“能行/可以”） | `(94.0%, 77.8%)` | `38px` |
| 12 | `will` | `/wɪl/` | `w2_will.mp3` | 将要；会 | 低矮木圆桌上的水晶球 + 卷轴 + 黄铜**沙漏**（时间流向未来“将要”） | `(81.5%, 81.5%)` | `72px` |
| 13 | `not` | `/nɒt/` | `w2_not.mp3` | 不 | 黄铜立柱上紧紧缠绕打死结的粗红绳（`knot` 谐音 `not`）+ 旁靠木制红叉（“不/禁止”） | `(65.8%, 80.5%)` | `138px` |
| 14 | `no` | `/nəʊ/` | `w2_no.mp3` | 不；没有 | 完全空的透明玻璃罐 + 敞开空鸟笼（“没有”）+ 旁边铺叠整齐的米白素**布**（“布”谐音“不”） | `(33.2%, 84.0%)` | `128px` |
| 15 | `but` | `/bʌt/` | `w2_but.mp3` | 但是 | 绿仙人掌紧挨盛开明黄花朵 + 两盆间放微型**跷跷板**（强烈对比与转折“但是”） | `(10.8%, 79.5%)` | `118px` |

---

## 四、可直接交给执行人员的 AI 生图详细提示词

> **推荐模型**：Flux.1 Pro / Midjourney v6.1 / GPT Image / Gemini Image（16:9 横屏）。
> **注意**：先用英文 Prompt 生底图；如果使用中文生图工具，改用 4.2 的中文 Prompt。生图后**必须人工复查：无文字、无编号、无连线、15 个物品全部齐全、后墙和每个物品上方都留有空白区域**。

### 4.1 英文版详细 Prompt（主用，还原精度最高）

```text
A wide-angle 16:9 photorealistic architectural interior photograph of a spacious, sunlit cream-stone European courtyard gallery with tall arched windows on the left and right, a glass skylight ceiling showing blue sky and soft clouds, and a large open travertine tile floor in the center. Natural warm morning sunlight casts soft realistic shadows.

CRITICAL LAYOUT & COMPOSITION RULES:
- Leave a wide empty travertine floor in the center of the room.
- Arrange EXACTLY 15 distinct realistic memory-palace prop clusters along the outer perimeter in a single spacious CLOCKWISE ring.
- Keep a generous blank area of clean cream wall or clean floor DIRECTLY ABOVE every single prop cluster (at least 18% of image height above each prop) so rectangular UI labels can be overlaid directly above each item later; place the back-wall props lower (around 34%-42% from top) so the cream wall above them stays empty.
- STRICTLY NO TEXT, NO LETTERS, NO NUMBERS, NO LABELS, NO ARROWS, NO CONNECTING LINES, NO SIGNS, NO WATERMARKS anywhere in the image.

Place the 15 prop clusters in exact clockwise order around the perimeter:
1. (Far mid-left by tall arched window): two sculpted brass pointing hands on a low stone plinth with a folded paper hand fan resting beside them.
2. (Left-inner on a short white marble pedestal): a single glossy red apple sitting right next to a small white porcelain goose figurine.
3. (Upper-left on a dark wood console table): two large interlocking matte gold rings standing upright beside a small celadon ceramic box.
4. (Top-left near a sunlit side arch): a classic vintage bicycle with a small white ceramic rabbit figurine and a blank rolled parchment map peeking out of its front wicker basket.
5. (Back-wall left-center on a low wooden display stand, leaving plenty of blank cream wall above): a cute orange plush fox sitting INSIDE a clear glass cube display box with a small silver metal seal stamp inside beside the fox.
6. (Back-wall center on a medium-height open wooden shelf, leaving plenty of blank cream wall above): a bright yellow desk lamp and a small wooden mountain carving strictly ON TOP of the shelf.
7. (Back-wall right-center, leaving plenty of blank cream wall above): a glossy red 3D map-pin mounted on the cream wall with a small wooden miniature pavilion on a small wall ledge directly below it.
8. (Upper-right against back-right wall): a dark wood bookcase featuring a golden crown emblem inlaid on its side and a round white jade pendant displayed on a stand on top.
9. (Far mid-right on a small wooden stool): a crisp white gift box tied with a red satin ribbon bow and a traditional red Chinese silk knot tassel hanging next to it.
10. (Lower-right-inner on a round marble bistro table): two ceramic coffee mugs gently steaming side by side with a pair of tiny wooden bird figurines perched together beside them.
11. (Lower-right floor near right wall): a sleek silver aluminum soda can next to a small chrome dumbbell and a small green jade checkmark-shaped sculpture.
12. (Bottom-right low round wooden table): a clear glass crystal ball on a brass stand, a rolled blank scroll tied with twine, and a small brass hourglass.
13. (Bottom-center-right floor): a brass stanchion post wrapped tightly in thick red rope tied into a heavy knot, with a small wooden X-cross plaque leaning at its base.
14. (Bottom-center-left floor): a completely empty clear glass jar beside an empty open wire birdcage, right next to a neatly folded piece of natural beige linen cloth spread cleanly on the floor.
15. (Bottom-left floor): a spiky green potted cactus right next to a terracotta pot of bright blooming yellow flowers with a tiny wooden miniature seesaw between the two pots.

Shot on a 24mm full-frame lens, crisp sharp focus front-to-back, natural daylight photography, ultra-clean commercial set design, zero text or artifacts.
```

### 4.2 中文版详细 Prompt（中文生图工具 / 外包美术参考）

```text
一张 16:9 宽屏、写实摄影风格的高清建筑室内空间图：宽敞明亮的米白色石灰岩欧式画廊庭院，左右两侧有高大的拱形落地窗，顶部是可以看到蓝天白云的玻璃天窗，地面铺设干净浅米色洞石地砖，清晨柔和的自然阳光从左侧照入，形成真实细腻的光影。

【核心构图与留白规则（必须严格遵守）】
1. 画面正中央保留大面积完全空旷的干净地面，不放任何家具或杂物。
2. 全图只沿外圈从左往右顺时针依次摆放以下 15 组写实记忆道具，彼此间距宽松、互不遮挡。
3. 每一组道具的正上方都必须留出至少占画面高度 18% 的干净纯色墙面或干净地面留白（后墙一排道具压低放在距顶部 34%–42% 高度），方便后期在正上方统一叠加单词卡片。
4. 画面中严禁出现任何文字、英文字母、数字序号、音标、箭头、连接线、指示牌或水印。

【15 组道具按顺时针依次摆放】
1.（最左中靠大拱窗）：低石台上两只黄铜手势雕塑（指这指那），旁放一把小纸折扇。
2.（左偏内白色短大理石方柱上）：单独一颗光滑红苹果，紧挨一只小白瓷鹅摆件。
3.（左上深色木边桌上）：两个互扣的哑光金圆环，旁边放一只小青瓷圆盒。
4.（后墙最左靠近拱门处）：一辆复古自行车，前车筐和后座附近有空白羊皮卷地图和白色陶瓷小兔摆件。
5.（后墙偏左矮木展示台上，上方留白）：透明玻璃立方展示箱里面坐着橙色小狐狸玩偶，盒内旁边放一枚银色小印章。
6.（后墙正中开放木书架上，上方留白）：书架最上面放着一盏亮着的黄色台灯和一座微缩木雕小山峰。
7.（后墙偏右墙面，上方留白）：墙面装一个红色立体 3D 地图定位图钉，正下方小壁架上放一座微缩木质小驿亭。
8.（后墙最右深色木书柜）：侧面镶嵌金色皇冠徽章，柜顶托架上放一块圆形白玉佩。
9.（右中木方凳上）：系红色缎带的白色方礼盒，凳边垂挂一枚红色中国结流苏挂坠。
10.（右下偏内圆大理石小桌）：两只并排冒热气的陶瓷咖啡杯，杯旁站着一对依偎的木雕小鸟。
11.（右下靠墙地面）：一个银色铝制易拉罐，旁边放小哑铃和绿色玉雕对勾小摆件。
12.（最右下矮圆木桌）：黄铜底座玻璃水晶球、绑麻绳的空白卷轴，以及一个黄铜小沙漏。
13.（底部前景偏右地面）：黄铜矮立柱上缠绕打死结的粗红绳，底座旁靠一块无字木质 X 形交叉牌。
14.（底部前景偏左地面）：完全透明的空玻璃罐、一扇门敞开的空金属鸟笼，紧挨着铺放一块折叠整齐的米白色素棉麻“布”。
15.（最左下前景地面）：左一盆带刺绿色仙人掌、右一盆盛开的明黄色花朵，两盆中间地面放一个微型木质小跷跷板。

24mm 全画幅广角镜头实景拍摄，前后景清晰锐利，商业置景级写实质感，绝对无任何文字。
```

### 4.3 其他主题组批量写 Prompt 的替换方法

后续制作第 1~57 组中的任意主题时，**空间模板（大厅、天窗、中央空地、15/N 点位外环、上方留白规则、三无禁令）保持不变**，只需更换两组内容：
1. **换场景外壳**（避免审美疲劳，增强不同主题宫殿的空间区分度）：如居家日常词用“阳光客厅”，饮食词用“法式开放厨房与餐厅”，交通词用“玻璃穹顶复古火车站/机场候机厅”，职场/学校词用“现代木质图书馆大厅”。
2. **替换顺时针道具清单**：按 `词数 N` 平均分配在单圈外环坐标上，每个词同时设计 **1 个场景语义/谐音物 + 1 个中文意象/谐音物**。

---

## 五、第二阶段：程序化叠加“小红点 + 正上方卡片”生产脚本规范

底图验收通过后，严禁用 PS 手工拖字（极易出现卡片大小不齐、音标缺字、位置偏移），统一使用无头 Chrome（或 Playwright）渲染固定 HTML 模板生成 `2560 × 1440` 成品图。

### 5.1 核心 CSS 定位规则（保证所有卡片 100% 统一在正上方）

```css
.loci-dot {
  position: absolute;
  width: 15px;
  height: 15px;
  border-radius: 50%;
  background: #E53935;
  border: 2.5px solid #FFFFFF;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.36);
  transform: translate(-50%, -50%);
  z-index: 20;
}

.word-thumb {
  position: absolute;
  /* 关键：以红点 x 为中心，向上抬升到红点正上方 */
  transform: translate(-50%, -100%);
  min-width: 152px;
  padding: 12px 19px;
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.96);
  border: 2px solid #ddd9cc;
  box-shadow: 0 8px 24px rgba(29, 36, 33, 0.16);
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  justify-content: center;
  gap: 2px;
  z-index: 10;
}
.t-word { font-size: 34px; font-weight: 800; color: #1d2421; line-height: 1.12; }
.t-ipa  { font-size: 21px; font-weight: 600; color: #0e7a5f; line-height: 1.25; font-family: "DejaVu Sans", "Noto Sans", sans-serif; }
.t-zh   { font-size: 21px; font-weight: 500; color: #4f5851; line-height: 1.28; white-space: nowrap; }
```

每个单词只传入 2 个布局参数：`dot (dx, dy)` 与避开物品自身高度的垂直偏移 `gapPx`：

```html
<div class="loci-dot" style="left: {dx}%; top: {dy}%;"></div>
<div class="word-thumb" style="left: {dx}%; top: calc({dy}% - {gapPx}px);">
  <span class="t-word">{word}</span>
  <span class="t-ipa">{ipa}</span>
  <span class="t-zh">{zh}</span>
</div>
```

---

## 六、音频点读接入方案（`english-pointread` 开发规范）

本仓库已有完整的离线词库与音频播放引擎，不需要新增任何后端或额外录音，直接复用现有音频文件与播放方法即可。

### 6.1 已有资产与函数盘点（`index.html`）

1. **离线音频目录**：`var AUDIO = "assets/audio/";`（`index.html:1239`）
   - 第 5 组 15 个词对应的单词音频均已就绪：`assets/audio/w2_the.mp3` ～ `assets/audio/w2_but.mp3`（与 `WORD_GROUPS_2[0].words` 中每项第 4 个字段 `w[3]` 一一对应）。
2. **全局单词音频映射**：`WORD_AUDIO[wordLower] = w[3]`；每个单词卡对象保存在 `WORD_CARD_BY_ID[w[3]]`（`index.html:2607`）。
3. **核心播放 API（直接调用，自带打断旧音、清理旧高亮、状态同步）**：
   - **单点发音**：`playClip(wordId, targetEl)`（`index.html:1523`）
     - 自动递增 `playToken`、调用 `halt()` 停止当前音频、为 `targetEl` 添加 `.playing` 高亮类并在播放结束后移除。
   - **顺序/循环连读**：`playChain(ids, els, gapMs, opts)`（`index.html:1592`）
     - 传入顺时针排列的 `ids` 与热区元素数组 `els`，自动逐个高亮对应红点/卡片并按 `gapMs`（建议 `380ms`）顺时针播完整个记忆宫殿。
   - **停止播放**：`stopPlayback()`（`index.html:1562`）。
   - **已浏览标记**：`markWordVisited(WORD_CARD_BY_ID[wordId])`（`index.html:2528`）——可选在点读时同步把该词记为“已浏览”。

### 6.2 数据配置文件结构（建议新增 `assets/palace_scenes.js` 或 JSON）

建议将各主题的宫殿底图与热区数据解耦独立维护，按主题键名（如 `"topic-1-0"`，即 `WORD_BATCHES[1].groups[0]`，也可按 `group.name` 匹配）配置：

```js
// assets/palace_scenes.js
window.PALACE_SCENES = {
  "功能词 · 的、和、去": {
    bgImage: "assets/scenes/palace_05_bg.webp", // 阶段一无字底图（推荐）
    aspectRatio: "16 / 9",
    hotspots: [
      { id: "w2_the",  word: "the",  ipa: "ðə",  zh: "这；那",     x: 6.5,  y: 55.5, gapPct: 4.0 },
      { id: "w2_a",    word: "a",    ipa: "ə",   zh: "一个",       x: 16.2, y: 60.8, gapPct: 2.9 },
      { id: "w2_and",  word: "and",  ipa: "ənd", zh: "和；与",     x: 17.5, y: 39.5, gapPct: 4.4 },
      { id: "w2_to",   word: "to",   ipa: "tuː", zh: "到；去",     x: 28.5, y: 39.0, gapPct: 8.7 },
      { id: "w2_in",   word: "in",   ipa: "ɪn",  zh: "在……里",   x: 40.0, y: 42.0, gapPct: 5.7 },
      { id: "w2_on",   word: "on",   ipa: "ɒn",  zh: "在……上",   x: 52.2, y: 34.5, gapPct: 4.7 },
      { id: "w2_at",   word: "at",   ipa: "ət",  zh: "在（地点）", x: 63.0, y: 32.8, gapPct: 4.3 },
      { id: "w2_of",   word: "of",   ipa: "əv",  zh: "……的",     x: 74.4, y: 31.8, gapPct: 4.5 },
      { id: "w2_for",  word: "for",  ipa: "fɔː", zh: "为了；给",   x: 83.6, y: 42.5, gapPct: 5.0 },
      { id: "w2_with", word: "with", ipa: "wɪð", zh: "和……一起", x: 90.5, y: 57.5, gapPct: 4.7 },
      { id: "w2_can",  word: "can",  ipa: "kæn", zh: "能；会",     x: 94.0, y: 77.8, gapPct: 2.6 },
      { id: "w2_will", word: "will", ipa: "wɪl", zh: "将要；会",   x: 81.5, y: 81.5, gapPct: 5.0 },
      { id: "w2_not",  word: "not",  ipa: "nɒt", zh: "不",         x: 65.8, y: 80.5, gapPct: 9.6 },
      { id: "w2_no",   word: "no",   ipa: "nəʊ", zh: "不；没有",   x: 33.2, y: 84.0, gapPct: 8.9 },
      { id: "w2_but",  word: "but",  ipa: "bʌt", zh: "但是",       x: 10.8, y: 79.5, gapPct: 8.2 }
    ]
  }
};
```

> **为什么推荐页面用“无字底图 + HTML 叠层词卡/红点”做点读？**
> 1. 手机竖屏或不同电脑屏宽下，纯 CSS 百分比叠层可以自适应字号、保证文字永远高清矢量不模糊；
> 2. 点击热区和卡片都能直接绑定事件与 `.playing` 发声动画光圈；
> 3. 支持一键切换 **“显示词卡（学习）” / “隐藏词卡只留小红点（看物背词自测）”**，点击小红点先试着回忆，再听发音或翻看词卡。

### 6.3 网页端交互接入逻辑（接入 `#topic-detail`）

在 `openTopicCollection(topic)`（`index.html:2759`）中检测 `window.PALACE_SCENES[topic.group.name]` 是否存在，存在则渲染 `#topic-palace-panel`（放在 `#topic-detail-actions` 下方、`#topic-detail-words` 上方或切换标签页中）：

1. **点击点读（Hotspot + Card 联合热区）**
   - 每个点位同时渲染：
     - 红点按钮（扩大透明点击热区至至少 `44px × 44px` 满足移动端触控要求，视觉上仍只显示中心小圆点）；
     - 正上方对应的 `.palace-card` 按钮。
   - **单击事件**：
     ```js
     node.addEventListener("click", function (e) {
       e.stopPropagation();
       playClip(spot.id, node); // 调用现有引擎播放 assets/audio/{spot.id}.mp3 并高亮 node.playing
       if (WORD_CARD_BY_ID[spot.id]) markWordVisited(WORD_CARD_BY_ID[spot.id]);
     });
     ```
   - **双击或卡角“详情”按钮（可选）**：打开该词的全屏翻页卡 `openTopicPager(topic, "words", idx)`，继续看例句和 A/B 对话。
2. **宫殿顺时针漫游播放（接入现有控制栏）**
   - 提供 **“▶ 宫殿顺时针听读”** / **“↻ 宫殿循环”** 按钮（使用现有 `wireToggle` 注册到 `autoBtns`）：
     ```js
     var ids = scene.hotspots.map(function (h) { return h.id; });
     var els = hotspotNodes; // 按顺时针顺序的 DOM 节点
     playChain(ids, els, 420, { loop: isLoop, scroll: false });
     ```
   - 这样点击某个红点时能自动打断连读（`playClip` 内部已调用 `halt()` 和 `resetAutoBtns()`），点击页面原有“顺序读/循环读”时也会自动清理宫殿热区高亮，状态完全互通。
3. **点击空白底图停止播放**
   - 监听宫殿容器背景点击事件：`stopPlayback()`，与项目现有的 `blank-tap-stop` 习惯保持一致。
4. **“隐藏卡片 · 看图回忆”开关（强烈推荐）**
   - 在宫殿右上角放一个轻量开关 `[ ] 隐藏词卡自测`。勾选后仅隐藏 `.palace-card`，保留所有物品上的**引导小红点**；用户看着“布”想出 `no` 后点一下红点听发音验证，记忆效果最好。
5. **多端兼容注意事项（Web / Android APK / 微信小程序）**
   - **资源路径**：保持相对路径 `assets/scenes/...`，确保打包进 `android-app/src/main/assets/` 及小程序 WebView 后离线可用（不依赖外网 CDN）。
   - **窄屏适配（`< 640px` 手机竖屏）**：16:9 宫殿图在手机横屏/平板/电脑上看最舒服；手机竖屏下若容器宽度不足，建议支持**横向滚动浏览或双指缩放 / 点击全屏横看按钮**，防止卡片文字被等比缩得过小（最小字号不低于 `10px–11px`）。
   - **测试脚本补充**：接入后建议在 `scripts/` 下仿照 `check_topic_collection.py` 增加检查项，校验：① `PALACE_SCENES` 中每个 `id` 都能在 `assets/audio/` 找到对应 `.mp3`；② 所有热区 `x/y` 在 `0–100` 区间且可点击触发 `playClip`。

---

## 七、交付物检查清单（每完成 1 组勾选）

- [ ] 底图（无文字、无连线、无编号，16:9 高清，含中文谐音/意象道具）
- [ ] 合成预览图（`2560 × 1440`，红点精准落位、卡片全部统一在正上方且无互相遮挡）
- [ ] 热区坐标 JSON / JS 条目（顺时针排列，核对 `wordId` 与 `index.html` 一致）
- [ ] 离线音频核验（所有 `assets/audio/{wordId}.mp3` 存在且点击有声）
- [ ] PC 端与手机端真机点读测试通过
