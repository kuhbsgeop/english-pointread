# 英说点读 1.0.34 · 记忆宫殿看图点读 + 主题名去标签（2026-11-14）

## 变更范围
- 高频词主题 1–6 的主题词目录页（`#topic-detail`）在单词列表下方、综合情景上方新增「记忆宫殿 · 看图点读」：共 7 张无文字实景底图（核心动词 2 张，其余各 1 张，每个主题最多 2 张），90 个词。
  - 红点和词卡用 HTML/CSS 按百分比叠在底图上，点红点或词卡调用 `playClip(wordId)` 发音并记为已浏览；点图片空白处停止。
  - 「▶ 顺时针连读」「↻ 宫殿循环」走 `playChain`（420 ms 间隔，自动横向滚到当前词）；「隐藏词卡自测」只隐藏词卡，保留红点。
  - 手机宽度下图片最小 760 px 宽，可左右滑动，词卡单词字号至少 12 px；字号按图片宽度缩放（CSS 变量，不依赖 container query）。
  - 数据 `assets/palace_scenes.js`（按主题名索引），底图 `assets/scenes/palace_*_bg.webp`（2560×1440）。没有宫殿数据的主题保持不变。
- 主题名称去掉“雅思”等无关标签，只保留主题内容（目录、主题页标题、卡片翻页标题、主题课、情景对话同步；学习进度按词 ID 存储，不受影响）：
  - 雅思 · 教育话题 → 教育话题
  - 雅思 · 工作话题 → 工作话题
  - 雅思 · 学习动词 → 学习动词
  - 雅思 · 学校生活 → 学校生活
  - 雅思 · 健康话题 → 健康话题
  - 雅思 · 身体与就医 → 身体与就医
  - 雅思 · 旅行话题 → 旅行话题
  - 雅思 · 出行与住宿 → 出行与住宿
  - 雅思 · 科技话题 → 科技话题
  - 雅思 · 上网动词 → 上网动词
  - 雅思 · 环境话题 → 环境话题
  - 雅思 · 问题与解决 → 问题与解决
  - 旅行住宿及雅思听力预约 → 旅行住宿与预约
  - 雅思口语常见行动动词 → 常见行动动词
  - 雅思听读题型常用词 → 听读题目常用词
  - 雅思写作观点与论证 → 观点与论证
  - 雅思图表趋势与数据 → 图表趋势与数据
  - 分批名（隐藏）：第 6/7/8 批去掉“雅思”，“雅思 4–5 · 主题词 N”改为“扩展主题词 N”。对话页标题（如“对话九 · 雅思口语 Part 1”）不是主题名，本次未改。
- Android 1.0.34（versionCode 35）：`syncDownloadedLearningAssets` 额外打包 `palace_scenes.js` 和 7 张 webp；`MainActivity` 拦截 `assets/palace_scenes.js`、`assets/scenes/*.webp` 从 APK 读取，离线可看。APK 4,558,324 字节（无音频）。
- 缓存参数：`ielts45.js`、`topic_learning.js`、`palace_scenes.js` 均为 `?v=20261114-palace-134`；底图 URL 带同一参数。

## 验证
- 新增 `scripts/check_memory_palace.py`（390 px 和 1280 px）：6 个主题 / 7 张图 / 90 词；每个热区 ID 都是该主题的词并有音频；红点位置与 x/y 误差 <0.6%；点词卡/红点 `playClip` 收到正确 ID；连读顺序与数据一致、按钮切换停止；循环；隐藏词卡；位置在单词列表下方、情景上方；无宫殿数据的主题不显示。PASS。
- 与 1.0.33 相同的基线：check_ielts45 --require-audio、check_card_answers、check_all_word_scenes、check_topic_word_only、check_dialogue_gap_timing、check_broom_and_pattern_controls、check_inline_js、check_audio_recovery、check_blank_tap_toggle、check_home_launch、check_sentence_patterns、check_space_after_page_flip、check_dialogue_playback_order 3/3、check_android_download_apk 均 PASS；check_topic_learning（practice.deck）和 check_android_offline_apk（离线整包时代）照旧失败。
- 59 个主题名唯一，无“雅思/IELTS/Part/分”；ielts45.js、topic_learning.js 与上一版相比只有名称变化。
- Gradle assembleRelease + lintRelease 成功；签名证书 SHA256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。

## 哈希
- index.html `0127b7697eddedfeb8bb137a1c6b8edbbeb2227a5654b650240920e79c408c90`（本地 = IIS = 公网）
- assets/ielts45.js `06f078890ba410ef986231b190ee6ffe3f3aeb0295b651b7095509828dd7f575`
- assets/topic_learning.js `f3e7ddbc54e1bc5d866a07ad763b4a8925fdacf8ce2d0ee41f19cbc631af7519`
- assets/palace_scenes.js `a40034430dfd3ceb6b1d625f8b0432ce0fcfb2ff0f4ce3aee550c6f432aba072`
- APK 1.0.34 `4da398227784d8dc7c3614b22aecc87b0302a6407e5956301386fdaa43180f0a`（本地 = 公网）
- app/latest.json `384c23a805e03389f357b0b470d02f7bf37aa6cffe8e3759c52d2cc23a51030c`

## 发布
- H5：https://www.liangziheikeji.com/english-pointread/?v=20261114-palace-134
- 新增 `assets/scenes/`（7 张 webp + 仅作用于该目录的 `web.config`：.webp → image/webp，公网返回 200 image/webp）。
- 安卓 OTA 35/1.0.34：https://www.liangziheikeji.com/english-pointread/app/latest.json ；APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.34.apk
- Windows 备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.34-202611142326`（index.html、assets/*.js、app/latest.json）；`app\latest.json.bak-1.0.33-before-1.0.34`。音频没有变化。
- 微信小程序 `wxe4d3fc54862089bc`：web-view `?v=20261114-palace-134`，开发版 `1.0.27` 上传 `upload:done` / `FINAL_ENGLISH_UPLOAD_DONE=1.0.27`；独立工程已同步，备份 `mini-before-20261114.134-202611142328`。未提交审核。未改动其他项目。
- 待真机验收：微信 web-view 和安卓 WebView 中横向滑动、点读和离线看图。
