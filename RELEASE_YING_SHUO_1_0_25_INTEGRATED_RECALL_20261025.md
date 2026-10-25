# 英说点读 1.0.25 — 词卡融入间隔主动回忆（2026-10-25）

## 学习流程改动
- 用户发现“替换表达”独立模式大量直接复用 `WORD_DIALOGUES`，与词卡中的两段对话完全重复。此版删除独立“替换表达”选项和后台重复练习面板，不再为每个词创建第二张相同的问答卡片。
- 保留 57 主题、1,267 词卡原有单词、例句、小对话、整卡空白点读、主题顺序读和完整音频序列；高频句型 50 句型/150 个替换短语及对应语音保持不变。
- 在词卡内部加入轻量的“隔卡回忆”：仅第 6、12、18…张卡片存在候选；必须先浏览前 5 张不同词卡才能解锁，避免连续立刻重复。候选必须来自本主题已录制的独立 `TOPIC_LEARNING` 新场景，且与主题内原 `WORD_DIALOGUES` 完整问答不同。无合适素材不生成。
- 目前有 **107 个候选位置，覆盖 39 个主题**；其他主题不强行拼凑英语或录音。先仅显示中文问答，按“显示英文”才揭晓英语，可按“听示范”播放独立两条真实录音，问答间隔 2 秒。操作按钮均停止事件冒泡，不会误触整卡原录音。
- “记住了”按 1/3/7/14/30 天升级复习间隔，未到期不显示；“稍后再练”延后 6 小时。状态独立存入 `english-pointread:context-recall:v1`，不清除旧的词卡、收藏和进度。
- 旧的 `practice-word:<wordId>` 收藏自动迁移为 `word:<wordId>`，仍可通过收藏复习入口进入原词卡。历史里指向旧 practice 模式的记录由 `openTopicPager` 恢复为本主题相应原词卡，不重新打开已删除页面。
- 本版没有生成新的英语音频，无需变更既有音频缓存或触碰任何收款、音响/银享惠业务。

## 验证与发布
- `scripts/check_integrated_recall.py` 手机 Chrome 测试通过：57 主题/1267 张词卡完整；0 个重复练习面板或旧模式入口；107 个候选，不能跳过前五张直接出现；正常浏览5张后出现独立情景题；显示英文/听示范2秒间隔/间隔记录/当天不重复；迁移旧收藏；重新启动仍首页。
- `scripts/check_sentence_patterns.py`、`scripts/check_home_launch.py`、`scripts/check_inline_js.py`、`scripts/check_dialogue_playback_order.cjs`、`git diff --check` 通过。
- Android `:android-app:assembleRelease :android-app:lintRelease` 构建通过，`versionCode=26`、`versionName=1.0.25`、包名 `com.liangziheikeji.englishpointread`，使用原证书签名 SHA-256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a`。
- APK SHA-256 `a249aa3e784444e361a537cef2b20bd058997d29376e3ed5442b1708bcd8308a`；H5 HTML SHA-256 `ba25cbf5d1a83bce2cc208f87b5d0016d5646fe1f31c5d36aa5e874858d7fb08`。
- Windows 服务器 `47.106.237.107` 先校验全部 staged 哈希、备份旧 H5/OTA `C:\PayPal\codex\english-pointread-release-backups\before-1.0.25-20261025094852` 后更新，校验成功。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-integrated-recall-125` 公网 SHA 与本地一致。
- Android `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.25.apk` 公网 SHA 与本地一致，`app/latest.json` 返回 26 / 1.0.25 与上面 SHA。主题语音抽查 `assets/audio/topic_learning/tpl_00_0_q.m4a` 返回 HTTP 200。

## 微信：源码已经备份，仍受上传授权阻塞
- 英说点读独立小程序 AppID `wxe4d3fc54862089bc`，Windows 上传目标版本号 `1.0.19`，描述 `YingShuoDianDuIntegratedRecall125`。
- 本次小程序 ZIP `english-mini-20261025.125.zip` SHA-256 `fb773a4f2fad610b02a1c485c9311eb700e42a403cd428599483e697f3d3ec42`。
- Windows staging `C:\PayPal\codex\english-pointread-staging\1.0.25`；已同步英语独立工程 `C:\PayPal\codex\english-pointread-miniprogram`，旧版备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.125-20261025095043`。
- Windows miniprogram-ci 编译完成并发起目标 AppID 的微信上传请求，但微信返回 `41001 access_token missing`，**没有上传成功回执，也没有提交审核**。应检查英语小程序专属代码上传密钥及授权；不能把 Windows 工程同步误认为微信开发版上传成功，绝不可操作银享惠小程序。
