# 英说点读 1.0.33 · 雅思 6+ 词汇与对话内容更新（2026-11-14）

## 变更范围
- 新增 119 个雅思 6 分以上常用词（含音标），其中 52 个组成 2 个新主题：58「雅思写作观点与论证」、59「雅思图表趋势与数据」。主题 57 → 59，全部卡片 1267 → 1386，IELTS 词 648 → 767。
- 重写 41–57 号主题模板化小对话及其余重复对话；767 张 IELTS 卡改用独立例句 `i45s_*`，22 张基础卡修正“例句与对话同句”，全卡不再重复读同一句。
- 6–59 号主题情景对话按本主题词重写（`scripts/topic_scenes.py`，`tsc_*` 共 324 句，每段用到 6–14 个本主题词）。
- 卡片朗读节奏：单词后停 1.5 秒读例句，例句后停 2 秒读小对话，两段小对话之间间隔不变（实测 [1503, 2001, 1002, 1502, 1002] ms）。
- 音频：按 `data/audio_regen_manifest_20261114.json`（2565 ID / 3215 文件）用原 macOS 声音重录（Samantha 153 / Daniel 155 / Samantha 158，11 个旧 mp3 用 Samantha 153），另补 4 个原先缺失的 `answers/up_{he,she,man,woman}_2.m4a`。缓存参数 `AUDIO_REVISION=20261114-content-v3`、`ielts45.js?v=20261114-content-v3`、`topic_learning.js?v=20261114-scenes-v2`。
- Android：`AUDIO_REVISION=20261114`，新整包 `EnglishCommunicationIELTS-audio-20261114.zip`（8257 个音频，145,137,240 字节），旧缓存/旧包后台清理；versionCode 34 / 1.0.33。

## 验证（Mac，python3 3.9.6）
- new_audio 3215 个文件齐全、均 >1KB；afinfo 格式与原资产一致（AAC 22050 Hz 单声道；mp3 24000 Hz 单声道）；字符/秒中位数 16.2，无异常时长。
- 补缺构建 `build_ielts45 --audio`、`build_topic_learning --audio` 无新增；`rebuild_card_answers` 只补 4 个原缺失 up_* 回答。
- PASS：check_ielts45 --require-audio（mp3 断言数改为 1.0.32 已发布的 2812）、check_card_answers（1385）、check_all_word_scenes（59/1386）、check_topic_word_only（59，需 `PLAYWRIGHT_CHROME_CHANNEL=chrome`）、check_dialogue_gap_timing、check_broom_and_pattern_controls、check_inline_js、check_audio_recovery、check_blank_tap_toggle、check_home_launch、check_sentence_patterns、check_space_after_page_flip、`node check_dialogue_playback_order.cjs` 3/3、check_android_download_apk（白名单补 sentence_patterns.js，自 1.0.21 起已打包）。
- 已知失败（1.0.32 同样失败，与本次无关）：check_topic_learning（`topic.practice.deck` 已不存在）；check_android_offline_apk（1.0.11 离线整包时代的检查，自 1.0.12 起 APK 不含音频，用线上 1.0.32 APK 同样失败）。
- Gradle 8.9 `:android-app:assembleRelease :android-app:lintRelease` BUILD SUCCESSFUL（本机 Gradle 缓存为空、dl.google.com 直连不通，使用临时 init 脚本走阿里云 Maven 镜像；未改仓库构建配置）。
- APK `versionCode=34`, `versionName=1.0.33`，apksigner v2 通过，签名证书 SHA256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`（与历次一致）。

## 哈希
- index.html：`eb83dfe8b7648ec35d97bc1d7366ca97acf293071c9a77378aefc28772d2d116`（本地 = Windows IIS = 公网）
- assets/ielts45.js：`d74bab97ff796e83b5458010073f8ef778bcd2f334d90aa916bfc32173c3e18f`
- assets/topic_learning.js：`a6b8af06fd8bd6fddb08cf6d0810c5a866c2d08f0886d6c528b0b489022bc50f`
- assets/sentence_patterns.js（未变）：`5047f7136543e6a9ab71575905214e63983b020687d6e9b475f3ff895dacb61b`
- APK 1.0.33：`055ba46d6a7c5023d82beb327a631ed004f62175548b7666cdc9e6be3da72758`（本地 = 公网）
- 音频包 20261114.zip：`851631f5c252094867d2e237552af9ad33b663717da1e59937124cadd5a4b379`（本地 = 公网）
- app/latest.json：`0f88dadf023a4e7e24da1bfaf506404d255e650c0d6213464fd111fe7aa08c0d`

## 发布
- 顺序：备份 → 上传音频（新增 1700、变更 1538，按 SHA256 与服务器比对，全部校验通过；服务器原有 6 个本地没有的文件保留未动）和音频包 → JS 后 index.html（临时文件 + 原子替换）→ APK → 公网校验 → 最后原子更新 latest.json。
- H5：https://www.liangziheikeji.com/english-pointread/?v=20261114-content-133
- 安卓 OTA `34/1.0.33`：https://www.liangziheikeji.com/english-pointread/app/latest.json ；APK：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.33.apk
- 音频包：https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-audio-20261114.zip
- Windows 备份：`C:\PayPal\codex\english-pointread-release-backups\before-1.0.33-202611142224`（index.html、assets/*.js、app/latest.json、完整 assets/audio 6563 个文件），另有 `app\latest.json.bak-1.0.32-before-1.0.33`。
- 微信独立小程序 AppID `wxe4d3fc54862089bc`：web-view 地址改为 `?v=20261114-content-133`，从 `C:\PayPal\codex\english-pointread-staging\1.0.33\wechat-miniprogram` 用 `miniprogram-ci`（node 20.20.2）上传开发版 `1.0.26`，返回 `upload:done` 和 `FINAL_ENGLISH_UPLOAD_DONE=1.0.26`；Windows 独立工程已同步。备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261114.133-202611142248`。
- **开发版上传成功不代表已提交微信审核或审核通过**；未提交审核。未修改银享惠支付、音响或其他项目。
- 真机安装、OTA 覆盖升级、整包下载和小程序 web-view 音频仍需人工实机验收。
