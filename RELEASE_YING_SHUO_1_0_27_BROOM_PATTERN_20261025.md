# 英说点读 1.0.27 · 播放按钮与浏览记录清理

**日期：** 2026-10-25

## 用户需求及实现

- 取消高频词卡的“隔卡回忆”：已删除页面区块、动态生成、触发逻辑和样式，原收藏、已浏览信息、单词/例句/小对话/情景拓展及其整卡和整主题朗读完全保留。旧的本地间隔回忆键不再读取或更新；没有清除其他学习状态。
- 高频句型的每个主题第一页右上角保留循环符号，点击后反复朗读**整个主题**的所有句型和替换句；第 2 页及之后右上角显示播放三角形，按钮标题/无障碍名称均为“播放本页”，只调用当前卡片的 3 个录音，**只播放一次**，不会自动切卡、不会循环；句间 2 秒。播放中按钮可以停止。
- 新增扫把图标 + 确认弹窗：高频词主题**总目录**清除全部词卡已浏览；具体主题的**词卡目录右上角**仅清除当前主题的已浏览；自然拼读目录清除该栏目已浏览；高频句型目录清除该栏目已浏览及旧复习排序。拒绝确认不产生任何修改。均**不清除收藏**、不影响其他栏目的浏览记录。
- 自然拼读采用独立本地已浏览状态，卡片翻阅后对应缩略图显示“✓ 已浏览”；高频句型主题目录显示本主题已浏览/总数计数，重开应用保留，使用扫把可清空。

## 回归和构建

- `scripts/check_broom_and_pattern_controls.py` 手机浏览器自动化通过：57 主题、1267 词卡无隔卡回忆；四种扫把按钮确认/取消/范围生效、不删除收藏；自然拼读浏览标记；高频句型第1页完整循环 10×3 音频，第2/3页仅3音频不循环、2秒间隔、未横跳；无页面脚本异常。
- `scripts/check_all_word_scenes.py`、`scripts/check_sentence_patterns.py`、`scripts/check_home_launch.py`、`scripts/check_dialogue_playback_order.cjs`、`scripts/check_inline_js.py` 和 `git diff --check` 通过。删除旧的、专门测试已取消“隔卡回忆”的过时脚本。
- Android：`versionCode=28`、`versionName=1.0.27`，正式签名 apk 与 lint 均通过，包名 `com.liangziheikeji.englishpointread`。

## 服务器与微信

- Windows 服务器部署并验证 `WINDOWS_RELEASE_DONE=1.0.27`、`WINDOWS_OTA=28/1.0.27`，旧版备份 `C:\PayPal\codex\english-pointread-release-backups\before-1.0.27-20261025110059`。
- H5 `https://www.liangziheikeji.com/english-pointread/?v=20261025-controls-broom-127`，SHA-256 `1a1d1b0f3caf2be4cd6a7aecc2e376cad7c544464e4e7e407fba3bd6da0f5e32`，公网与本地一致。
- 安卓 APK `https://www.liangziheikeji.com/english-pointread/app/EnglishCommunicationIELTS-1.0.27.apk`，SHA-256 `f592d20fbc02d41a1ef5aa69254fe81c79d9f34f7b08b4ed88b8d45145253583`，公网与本地一致，OTA JSON 已切换 versionCode 28。
- 微信英语独立 AppID `wxe4d3fc54862089bc`，Windows `miniprogram-ci` 上传开发版 **1.0.20** 成功，返回 `CI_PROGRESS=upload:done`、`FINAL_ENGLISH_UPLOAD_DONE=1.0.20`；对应 HTML 1.0.27。独立 Windows 源码已同步到 `C:\PayPal\codex\english-pointread-miniprogram` 并在 `C:\PayPal\codex\english-pointread-release-backups\mini-before-20261025.127-20261025110158` 保存同步前备份。
- **上传成功不代表提审成功**：本次尚未获得微信审核提交回执；需要在英说点读微信公众平台的版本管理中提交审核。未操作银享惠小程序。
