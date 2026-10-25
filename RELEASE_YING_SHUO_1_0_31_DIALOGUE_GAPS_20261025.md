# 英说点读 1.0.31 · 对话间隔统一（2026-10-25）

## 用户要求
- 高频词卡中“情景拓展”与“小对话”两个相邻对话段，朗读完成一段后停顿 **1,500ms** 再读另一段。
- 各段内的 A/B 上下两句，以及其他有上下问答的对话，A/B 相邻行之间停顿 **1,000ms**。
- 保留单词与例句原有的短停顿、高频句型原有 2,000ms 变式间隔、单击空白播放与再次点击停止、空格翻页点读、收藏、循环等。

## 技术实现
- `index.html` 新增 `dialogueGapBetween(current,next,normalGap)` 和 `dialogueGapAt(els,index,normalGap)`：从每段录音所对应的实际 DOM `.card-dlg` 判断是否属于同一问答（1000ms）或切换至另一个对话段（1500ms）。其他片段仍沿用原有 gap。该机制使用音频顺序而非仅依赖 DOM 对话节点排列，避免插入情景拓展后顺序不一致。
- 高频词整卡与循环、自然拼读整卡与循环、单独点击对话标题播放、整主题顺序读/循环以及主题目录整组读使用统一对话间隔；独立对话列表的整段读/循环也改为 1000ms。
- 保持高频句型每页三句原有 2000ms 节奏。

## 验证
- `scripts/check_dialogue_gap_timing.py` 使用移动视口 Chromium 验证第8张示例词卡音频顺序为单词/例句/情景 A,B/小对话 A,B，实际 gap 序列 **[240,240,1000,1500,1000] ms**。分别验证单独播放两组对话时 A/B gap 为 1000ms、整主题 1000/1500ms 不变、自然拼读问答1000ms、非对话高频句型2000ms。
- `scripts/check_all_word_scenes.py` 和 `scripts/check_dialogue_playback_order.cjs` 的旧 2 秒期望同步更新成 1.5 秒，自动化测试通过。
- `scripts/check_blank_tap_toggle.py`、`scripts/check_broom_and_pattern_controls.py`、`scripts/check_space_after_page_flip.py`、`scripts/check_inline_js.py` 及 Git diff 校验通过。
- 安卓正式签名 `:android-app:assembleRelease :android-app:lintRelease` 成功：versionCode=32，versionName=1.0.31，原应用签名 SHA256 `ee3a7e6304ea3713995ca1f923be737cda0d57cda6024ec99bff924ba064f38a` 保持。

## 发布
- Windows 更新前备份 `C:\PayPal\codex\english-pointread-release-backups\before-1.0.31-20261025152528`；`WINDOWS_RELEASE_DONE=1.0.31`，OTA `32/1.0.31`。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-dialogue-pauses-131`，公网 HTML SHA256 `d677d3b837be0307b0547df38a9d41bdf760d4fcb1439d2cccccab65b6a9e8a0` 与本地一致。
- 安卓 APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.31.apk` SHA256 `f2c68de8380ab8f0f8668e4f09bcbfb687aad0cd6e6936de71e39723b3c3c016`，公网与签名构建完全一致。
- 微信英说点读独立小程序 AppID `wxe4d3fc54862089bc`：Windows `miniprogram-ci` 上传开发版 **1.0.24** 成功，`CI_PROGRESS=upload:done`、`FINAL_ENGLISH_UPLOAD_DONE=1.0.24`，并同步 Windows 独立工程。旧版备份 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.131-20261025152628`。
- **微信开发版上传成功并不意味着已提交审核或审核通过。** 未操作银享惠等项目。
