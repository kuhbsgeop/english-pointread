# 英说点读 1.0.35 · 记忆宫殿 1–6 定稿图 + 全屏看图 + 进度保存 + 常亮 + 无声自愈（2026-11-15）

## 变更
- 记忆宫殿主题 1–6 换用用户确认的底图：01 屋顶花园（首尾留空）、02 北方四合院（20 词一张图，替换原 02a/02b，词卡全部在红点上方）、03–06 定稿版。`palace_scenes.js` 新增 `cardPos`，渲染器优先按指定方向放词卡（放不下才换方向）。
- 全屏看图：点图片空白处打开，只有右上角 × 关闭；手机竖屏 CSS 旋转 90° 横屏（小程序/H5 手机），安卓原生横屏，桌面大图。
- 点读进度按主题保存（最后一个词、未读完的连读、隐藏词卡、循环模式），刷新后恢复。
- 看图/点读时屏幕常亮（Wake Lock / 安卓 FLAG_KEEP_SCREEN_ON / 小程序 setKeepScreenOn）。
- 音频自愈：AudioContext 关闭/挂起、<audio> 卡住时自动重建，不需要重启。
- 新增 648 个词补全美式音标（不再显示“点读发音”）。
- 单词目录「顺序读 / 循环读」每个词间隔 1.5 秒（TOPIC_COLLECTION_WORD_GAP_MS = 1500）。
- 缓存参数 `?v=20261115-palace-135`；Android versionCode 36 / 1.0.35。

## 验证
- PASS：check_all_word_scenes、check_android_download_apk、check_audio_recovery、check_audio_self_heal、check_blank_tap_toggle、check_broom_and_pattern_controls、check_card_answers、check_dialogue_gap_timing、check_home_launch、check_ielts45（含 --require-audio）、check_inline_js、check_memory_palace、check_palace_viewer、check_sentence_patterns、check_space_after_page_flip、check_topic_word_only（预期间隔改为 1500）、check_topic_word_seq_gap。
- 与 1.0.34（189ace8）相同的旧失败（旧版 UI 选择器，非本次引入）：check_android_offline_apk、check_apple_nav、check_bottom_home_nav、check_clean_card_header、check_directory_pager、check_keyboard_resume、check_mobile_loop_controls、check_pager_modes、check_per_word_practice、check_phonics_click_audio、check_topic_collection、check_topic_learning。
- 签名证书 SHA256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- 公网冒烟（Chrome headless，390 手机 / 微信 UA / 1280 桌面）：主题 02 底图 2560×1440 加载，20 张词卡全部在红点上方，点红点 w_like.mp3 200 并播放，全屏打开（手机旋转）且 × 关闭，59 个主题无“点读发音”，顺序读实测间隔 1520 ms。

## 哈希（本地 = IIS = 公网）
- index.html `11d3afa1be53aff7ebc17df373db8ba993a24f4e69e100d1d9792b817d9aaa1c`
- assets/ielts45.js `fbe0925522b6ca9395a5b3b9c44128628fe18bebbb50ce9739105b21a74c74e2`
- assets/palace_scenes.js `ed0b357950d190044a516089cb9cd34bbdf2b33a0a4dc82c0aee19a727c948f0`
- assets/scenes/palace_02_bg.webp `7da194cf3e5f734fdbc3dc6a6f9dfd8d58ec108797bbff597cbfc9479b374f46`
- APK 1.0.35 `3e86e39f2507bdebc0e93fca006c9720d95a5574427bafbbe523186c9e96be05`（3,987,606 字节）
- app/latest.json `2933425a647a61f5f562edfe2d90e0935dd71dae7ed915471550b9fb17ea5c64`

## 发布
- H5：https://www.liangziheikeji.com/english-pointread/?v=20261115-palace-135
- 安卓 OTA 36/1.0.35：https://www.liangziheikeji.com/english-pointread/app/latest.json ；APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.35.apk
- Windows 备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.35-202611151117`（index.html、assets/*.js、assets/scenes/*、app/latest.json）；`app\latest.json.bak-1.0.34-before-1.0.35`。服务器上旧 02a/02b 图保留未删（已不引用）。
- 微信小程序 `wxe4d3fc54862089bc`：web-view `?v=20261115-palace-135`，开发版 `1.0.28` 上传 `upload:done`（267,366 字节）；独立工程备份 `mini-before-20261115.135-202611151129`。未提交审核。
