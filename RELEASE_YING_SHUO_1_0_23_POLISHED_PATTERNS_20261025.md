# 英说点读 1.0.23 · 高频句型图标、整卡点读与雅思高频替换（2026-10-25）

## 新版内容与音频
- 修复底部「高频句型」导航此前无 `mask-image` 导致出现绿色实心方块的问题；现使用与其他选项匹配的线条式对话图标。
- 「高频句型」从五类目录进入全屏学习卡，删除单卡顶部重复的英文句式标题和底部冗余语法说明，保留每卡三句英文、高亮替换短语、中文和右上角收藏/整主题循环。
- 修复卡片整卡点读：点击整个翻页层的非交互空白（含句型卡内部）依次播放当前卡片三段英语录音，段间约 2 秒；单句按钮仅播该句，收藏及整主题循环不触发整卡事件。
- 全部 50 个核心句型的 150 个替换短语逐条审阅，替换为更贴近日常交流、学业、购物、工作、旅行、社区、环保及雅思口语 Part 1/2/3 的常见表达。150 个替换短语均唯一、避免近距离反复；两个雅思目录类别缩短为「个人经历」「观点表达」。
- 原来的 `assets/audio/sentence_patterns` 保留不改。本次新录音共 154 个（150 句 + 四段词卡复习备用音频），写入新目录 `assets/audio/sentence_patterns_v2`；H5 新词句 ID 始终请求 v2 音频，防止旧安卓 WebView 缓存播放旧词句。学习进度、收藏、首页启动、单句点读与整组 2 秒间隔均保持兼容。

## 验证
- Chrome 手机屏幕实测 `scripts/check_sentence_patterns.py` 通过：卡片目录与五组分类、线条式 icon mask、被删的卡片文字、全屏三行可点读、非按钮空白整卡 2 秒朗读、收藏、30句整组循环、短距离去重、首页重进与隔天复习。
- `scripts/check_inline_js.py`、`scripts/check_home_launch.py`、`scripts/check_dialogue_playback_order.cjs` 与 `git diff --check` 通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 成功，应用名称「英说点读」；versionCode **24**、versionName **1.0.23**、包名不变，证书 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a` 与旧版一致；APK SHA-256 `d297b12aab3eba3255495e2b85d84ebaee999c7424f5cdbf8f351262ef5fc041`。
- 发布时先检查六个 Windows staging 文件的 SHA-256，复制并统计新版 154 音频，再更新数据脚本和 APK，最后切换网页和 OTA。原版备份位置：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.23-20261025085149`。

## 已发布（公网验证）
- H5：`https://www.liangziheikeji.com/english-pointread/?v=20261025-patterns-polished-123`；SHA-256 `9c713089dcc214f9196f199db6073f5a1fda3ec3c75ce7bddefcce6eb04d89bf` 与本地一致。
- Android APK：`https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.23.apk`；SHA-256 同本地。
- OTA 元数据：`/english-pointread/app/latest.json` 指向 versionCode 24、versionName 1.0.23，携带上述 SHA-256。
- 新句型数据：`/english-pointread/assets/sentence_patterns.js?v=20261025-patterns-2`；SHA-256 `5047f7136543e6a9ab71575905214e63983b020687d6e9b475f3ff895dacb61b`，公网一致。
- 新录音 `/english-pointread/assets/audio/sentence_patterns_v2/*.m4a` 全部复制 154 份，公网抽查 `sp00_0`、`sp20_2`、`sp49_2` 文件哈希与本地完全一致。
- 旧银享惠收款/播报系统未作任何更改。

## 微信小程序：准备完成，等待授权（不能宣称送审）
- 目标 AppID：**`wxe4d3fc54862089bc`（英说点读）**，并非银享惠小程序；拟上传开发版版本号 **`1.0.19`**（用户微信后台原有 1.0.18）。
- 最新小程序源码 ZIP `english-mini-20261025.123.zip` SHA-256 `c437334470b288f52df8e940dfffdeb0267255ce9830a7da6e40f54edd2bfa88`。
- Windows staging `C:\PayPal\codex\english-pointread-staging\1.0.23`；已校验 ZIP 并同步到独立 Windows 工程 `C:\PayPal\codex\english-pointread-miniprogram`，原版备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.123-20261025085312`。
- 经 Windows 服务器 `47.106.237.107` 的 `miniprogram-ci` 重新编译成功，但微信项目属性查询/上传接口返回 **`41001 access_token missing`**，无成功上传回执，未送审，也没有审核单号。应由该 AppID 管理员核实专属代码上传密钥/微信开发者工具登录授权及代码上传权限；换好密钥后可在上方 staging 中重跑单独英语小程序上传脚本。不应冒用银享惠程序、不能把 staging 完成当成微信送审。
